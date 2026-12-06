"""Ejecuto extracción sobre grupos fijados; registro errores y no la confundo con juicio semántico humano."""
import argparse,hashlib,json,sys,time
from datetime import datetime,timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from generacion import settings
from v4.criteria import catalog
from v4.rag_adapter import resources,products,retrieve
from v4.llm_adapter import extract,Policy
from v4.evidence_validator import validate_fact
from v4.telemetry import PaidBudget
from v4.normalization import extract_validated

def run(split,one_per_group=False):
    code_hash=hashlib.sha256(''.join(hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'src/v4').glob('*.py'))).encode()).hexdigest()
    gold_path=ROOT/'evaluation/v4/comparison_gold.json'
    expected=json.loads((gold_path.parent/'split_manifest.json').read_text())['gold_sha256']
    if hashlib.sha256(gold_path.read_bytes()).hexdigest()!=expected:raise ValueError('Gold modificado después de congelar')
    cases=[c for c in json.loads(gold_path.read_text())['cases'] if c['split']==split]
    if one_per_group:cases=[c for c in cases if c['id'].endswith('_1')]
    index,pages,version=resources();ps={p.product_id:p for p in products()};cs={c.criterion_id:c for c in catalog()};cfg=settings()
    ledger=PaidBudget(ROOT/'results/v4/presupuesto_api.json',10)
    work=[]
    for case in cases:
        product=ps[case['product_id']].model_copy(update={'modality_id':'completa' if case['product_id']=='axa_direct_mi_coche' and case['criterion_id']=='hotel' else 'documentada'})
        criterion=cs[case['criterion_id']]
        hits,_=retrieve(index,pages,case['question'],product,criterion)
        evidence=[{'source_id':f'E{i}','document_id':h['document_id'],'page_pdf':h['page_pdf'],'text':h['text']} for i,h in enumerate(hits,1)]
        task={'question':case['question'],'product':product.model_dump(mode='json'),'criterion':criterion.model_dump(mode='json')}
        for provider in ['openai','gemini']:work.append((case,product,criterion,hits,evidence,task,provider))
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    dest=ROOT/'results/v4'/(( 'development_pilot' if one_per_group else split)+'_'+run_id)
    dest.mkdir(parents=True,exist_ok=True)
    records=[]
    def job(args):
        case,product,criterion,hits,evidence,task,provider=args
        def guarded(*a,**kw):return ledger.call(*a,**kw)
        start=time.perf_counter()
        cell,ev,logs,rejections=extract_validated(task,evidence,cfg,product,criterion,hits,version,case['id']+'_'+provider+'_',mode=provider,policy=Policy(attempts=1),caller=guarded)
        row={'case_id':case['id'],'group':case['group'],'provider':provider,'gold':case['gold_status'],'predicted':'TECHNICAL_ERROR',
            'latency_ms':(time.perf_counter()-start)*1000,'corpus_hash':version,'gold_sha256':expected,
            'retrieved_pages':[{'document_id':h['document_id'],'page_pdf':h['page_pdf']} for h in hits],
            'all_gold_pages_retrieved':all(any(h['document_id']==case['gold_document'] and h['page_pdf']==p for h in hits) for p in case['gold_pages']) if case['gold_pages'] else None,
            'provider_metadata':logs,'semantic_review':'Pendiente de contraste de condiciones, alcance y significado; no lo resuelvo por igualdad de estado.'}
        if cell:
            row.update(predicted=cell.status.value,cell=cell.model_dump(mode='json'),evidence=[e.model_dump(mode='json') for e in ev])
        row['validation_rejections']=rejections
        (dest/(case['id']+'_'+provider+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2))
        return row
    with ThreadPoolExecutor(max_workers=2) as pool:
        for future in as_completed([pool.submit(job,w) for w in work]):
            row=future.result();records.append(row)
            print(row['case_id'],row['provider'],row['predicted'],'gold',row['gold'],flush=True)
    records.sort(key=lambda r:(r['case_id'],r['provider']))
    report={'split':split,'run_id':run_id,'code_hash':code_hash,'pilot_one_per_group':one_per_group,'corpus_hash':version,'gold_sha256':expected,
        'groups':len({r['group'] for r in records}),'queries':len(cases),'calls_cases':len(records),'records':records,
        'scope':'Comparo extracción de estados sobre los mismos contextos. La igualdad de estado no acredita fidelidad semántica. Las paráfrasis comparten cláusulas y no son independientes. No es recomendación ni exactitud universal.'}
    for provider in ['openai','gemini']:
        rs=[r for r in records if r['provider']==provider]
        report[provider]={'state_correct':sum(r['gold']==r['predicted'] for r in rs),'cells':len(rs),'state_accuracy':sum(r['gold']==r['predicted'] for r in rs)/len(rs) if rs else None,'technical_errors':sum(r['predicted']=='TECHNICAL_ERROR' for r in rs)}
    (dest/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!='records'},ensure_ascii=False))
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--split',choices=['development','reserved'],default='development');parser.add_argument('--pilot',action='store_true');args=parser.parse_args()
    run(args.split,args.pilot)
