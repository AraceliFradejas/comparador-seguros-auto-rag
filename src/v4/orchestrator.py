"""Construyo un snapshot completo; aíslo errores por producto y conservo la versión del corpus."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
import hashlib,json,time
from .criteria import validate_question
from .schemas import ComparisonResult,CoverageCell,Status
from .rag_adapter import retrieve
from .evidence_validator import validate_fact
from .llm_adapter import extract,Policy,Budget,SYSTEM
from .normalization import extract_validated

def cache_key(question,products,criteria,version,config,mode):
    public={k:config.get(k) for k in ['OPENAI_MODEL','GEMINI_MODEL','LLM_PRIMARY','LLM_FALLBACK','OPENAI_REASONING_EFFORT']}
    return hashlib.sha256(json.dumps({'question':' '.join(question.split()),'products':[p.model_dump(mode='json') for p in products],
        'criteria':[c.model_dump(mode='json') for c in criteria],'corpus':version,'models':public,'mode':mode,
        'schema':'4.0.0','validation_revision':'2026-12-06-quantity-basis-v2',
        'extractor_prompt_sha256':hashlib.sha256(SYSTEM.encode()).hexdigest(),
        'retrieval':'v3_distancias_clausulas_relacionadas'},sort_keys=True).encode()).hexdigest()

def compare(question,products,criteria,index,pages,version,config,mode='auto',policy=None,extractor=extract):
    question=validate_question(question);policy=policy or Policy()
    if not 1<=len(products)<=6 or not 1<=len(criteria)<=8:raise ValueError('Selecciono de 1 a 6 productos y de 1 a 8 criterios')
    if len({p.product_id for p in products})!=len(products) or len({c.criterion_id for c in criteria})!=len(criteria):raise ValueError('No duplico identidades')
    key=cache_key(question,products,criteria,version,config,mode)
    budget=Budget(policy.max_calls);start=time.monotonic()
    def job(pi,product):
        cells=[];registry=[];logs=[];errors=[]
        for ci,criterion in enumerate(criteria):
            prefix=f'P{pi}C{ci}'
            try:
                hits,diag=retrieve(index,pages,question,product,criterion)
                if not hits:
                    cells.append(CoverageCell(product_id=product.product_id,modality_id=product.modality_id,criterion_id=criterion.criterion_id,status=Status.UNKNOWN,explanation='No recupero evidencia para esta prestación'))
                    continue
                evidence=[{'source_id':f'E{i}','document_id':h['document_id'],'page_pdf':h['page_pdf'],'text':h['text']} for i,h in enumerate(hits,1)]
                task={'question':question,'product':product.model_dump(mode='json'),'criterion':criterion.model_dump(mode='json')}
                if extractor is extract:
                    cell,ev,telemetry,rejections=extract_validated(task,evidence,config,product,criterion,hits,version,prefix,mode=mode,policy=policy,budget=budget,start=start)
                    fact=None
                else:
                    fact,telemetry=extractor(task,evidence,config,mode=mode,policy=policy,budget=budget,start=start)
                logs.extend(dict(t,product_id=product.product_id,criterion_id=criterion.criterion_id,query_id=key,corpus_hash=version,schema_version='4.0.0') for t in telemetry)
                if extractor is not extract:
                    if fact is None:raise ValueError('incidencia_proveedor')
                    cell,ev=validate_fact(fact,product,criterion,hits,version,prefix)
                elif cell is None:raise ValueError('incidencia_proveedor')
                cells.append(cell);registry.extend(ev)
            except Exception:
                # No expongo excepciones ni cuerpos de proveedor al navegador.
                errors.append(product.product_id+':'+criterion.criterion_id+':sin_resultado_validado')
                cells.append(CoverageCell(product_id=product.product_id,modality_id=product.modality_id,criterion_id=criterion.criterion_id,status=Status.TECHNICAL_ERROR,explanation='No he obtenido un hecho validado; no implica exclusión'))
        return cells,registry,logs,errors
    results={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(job,i,p):i for i,p in enumerate(products)}
        for future in as_completed(futures):results[futures[future]]=future.result()
    groups=[results[i] for i in range(len(products))]
    return ComparisonResult(query_id=key,question=question,products=tuple(products),criteria=tuple(criteria),
        cells=tuple(c for g in groups for c in g[0]),evidence_registry=tuple(e for g in groups for e in g[1]),
        provider_metadata=tuple(t for g in groups for t in g[2]),errors=tuple(e for g in groups for e in g[3]),
        corpus_version=version,created_at=datetime.now(timezone.utc).isoformat())
