"""Comparo tres modelos con las mismas páginas públicas y registro coste estimado."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib
import json
from statistics import mean
from datetime import datetime, timezone
from generacion import ROOT,settings,generate,SYSTEM


def estimated_cost(usage,rates):
    if not usage:return None
    inputs=usage.get('input_tokens',0)
    cached=usage.get('input_tokens_details',{}).get('cached_tokens',0)
    return ((inputs-cached)*rates['entrada']+cached*rates['entrada_cache']+usage.get('output_tokens',0)*rates['salida'])/1_000_000


def contexts(case,pages):
    return [pages[(s['document_id'],s['page_pdf'])] for s in case['sources']]


if __name__=='__main__':
    protocol_path=ROOT/'docs/protocolo_comparacion_llm_v1.json'
    cases_path=ROOT/'evaluation/casos_comparacion_llm_v1.json'
    protocol=json.loads(protocol_path.read_text());cases=json.loads(cases_path.read_text())
    pages={}
    for line in (ROOT/'data/processed/paginas.jsonl').read_text().splitlines():
        row=json.loads(line);pages[(row['document_id'],row['page_pdf'])]=row
    config=settings();jobs=[]
    for index,case in enumerate(cases):
        models=protocol['modelos'];models=models[index%len(models):]+models[:index%len(models)]
        jobs.extend((case,model) for model in models)
    def run(job):
        case,model=job;chunks=contexts(case,pages)
        current=dict(config,OPENAI_MODEL=model,OPENAI_REASONING_EFFORT='low',OPENAI_MAX_OUTPUT_TOKENS='3200')
        result=generate(case['question'],chunks,config=current,primary='openai',fallback='')
        return {'case_id':case['id'],'requested_model':model,'context_sha256':hashlib.sha256(json.dumps(chunks,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
                'cost_estimated_usd':estimated_cost(result.get('usage'),protocol['tarifas_USD_por_millon'][model]),**result}
    rows=[]
    run_dir=ROOT/'results/comparaciones_llm'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run_dir.mkdir(parents=True,exist_ok=False)
    destination=run_dir/'respuestas.json'
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(run,job) for job in jobs]
        for future in as_completed(futures):
            row=future.result();rows.append(row)
            rows.sort(key=lambda r:(r['case_id'],r['requested_model']))
            destination.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
            print(row['case_id'],row['requested_model'],row.get('error','ok'),flush=True)
    summaries={}
    expected={c['id']:c['abstencion_esperada'] for c in cases}
    for model in protocol['modelos']:
        group=[r for r in rows if r['requested_model']==model];valid=[r for r in group if 'answer' in r]
        summaries[model]={'consultas':len(group),'respuestas_estructuradas_validas':len(valid),
            'coincidencias_abstencion_esperada':sum(r['answer']['abstencion']==expected[r['case_id']] for r in valid),
            'latencia_media_segundos':mean(r['seconds'] for r in valid) if valid else None,
            'coste_estimado_USD':sum(r['cost_estimated_usd'] or 0 for r in group),
            'costes_desconocidos':sum(r['cost_estimated_usd'] is None for r in group),
            'tokens_entrada':sum(r.get('usage',{}).get('input_tokens',0) for r in group),
            'tokens_salida_incluido_razonamiento':sum(r.get('usage',{}).get('output_tokens',0) for r in group)}
    report={'fase':'piloto_desarrollo_evidencia_controlada','resultados':summaries,
            'protocolo_sha256':hashlib.sha256(protocol_path.read_bytes()).hexdigest(),
            'casos_sha256':hashlib.sha256(cases_path.read_bytes()).hexdigest(),
            'prompt_sha256':hashlib.sha256(SYSTEM.encode()).hexdigest(),
            'revision_semantica':'Pendiente; estructura y abstención esperada no demuestran fidelidad.','coste':'Estimación por tokens y tarifas estándar registradas; no equivale a factura. No asigno coste cero a una llamada fallida sin uso conocido.'}
    (run_dir/'resumen.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Conservo esta nueva ejecución en',run_dir)
    print(json.dumps(report,ensure_ascii=False,indent=2))
