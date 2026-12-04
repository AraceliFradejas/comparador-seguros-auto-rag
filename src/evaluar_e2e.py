"""Evalúo mi RAG completo en desarrollo sin proporcionar páginas de referencia al generador."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from statistics import mean
import time
from generacion import ROOT, SYSTEM, generate, settings
from recuperacion import load_index
from comparar_modelos_llm import estimated_cost


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def retrieval_metrics(case, hits):
    gold = {(s['document_id'], s['page_pdf']) for s in case['sources']}
    found = {(h['document_id'], h.get('page_pdf')) for h in hits}
    return {'paginas_referencia': len(gold), 'paginas_en_top5': len(gold & found),
            'cobertura_paginas': len(gold & found) / len(gold) if gold else None,
            'todas_paginas_en_top5': gold <= found if gold else None}


def summarise(rows):
    valid = [r for r in rows if 'answer' in r]
    positive = [r for r in rows if not r['abstencion_esperada']]
    negative = [r for r in rows if r['abstencion_esperada']]
    gold = [r for r in rows if r['recuperacion']['paginas_referencia']]
    costs = [r['coste_estimado_USD'] for r in rows if r['coste_estimado_USD'] is not None]
    return {'casos':len(rows), 'respuestas_estructuradas_validas':len(valid),
            'errores':len(rows)-len(valid),
            'respondibles':len(positive),
            'respondibles_con_respuesta':sum('answer' in r and not r['answer']['abstencion'] for r in positive),
            'no_respondibles':len(negative),
            'no_respondibles_con_abstencion':sum('answer' in r and r['answer']['abstencion'] for r in negative),
            'coincidencias_abstencion_esperada':sum(r['answer']['abstencion']==r['abstencion_esperada'] for r in valid),
            'casos_con_referencia':len(gold),
            'casos_todas_paginas_en_top5':sum(r['recuperacion']['todas_paginas_en_top5'] for r in gold),
            'cobertura_media_paginas':mean(r['recuperacion']['cobertura_paginas'] for r in gold) if gold else None,
            'latencia_media_recorrido_segundos':mean(r['segundos_recorrido'] for r in rows) if rows else None,
            'latencia_media_generacion_segundos':mean(r['seconds'] for r in valid) if valid else None,
            'coste_estimado_conocido_USD':sum(costs) if costs else None,
            'casos_coste_desconocido':sum(r['coste_estimado_USD'] is None for r in rows),
            'llamadas_intentadas':sum(len(r.get('attempts',[])) for r in rows),
            'tokens_entrada':sum(r.get('usage',{}).get('input_tokens',0) for r in rows),
            'tokens_salida':sum(r.get('usage',{}).get('output_tokens',0) for r in rows)}


def evaluate(execute=False):
    protocol_path=ROOT/'docs/protocolo_e2e_desarrollo_v1.json'
    cases_path=ROOT/'evaluation/casos_e2e_desarrollo_v1.json'
    protocol=json.loads(protocol_path.read_text());cases=json.loads(cases_path.read_text())
    if len(cases)!=protocol['casos'] or len(cases)>protocol['max_llamadas']:
        raise ValueError('No coincide el límite fijado antes de ejecutar')
    if any(c['split']!='desarrollo_e2e' for c in cases):
        raise ValueError('Solo evalúo desarrollo con este script')
    lexical=load_index();prepared=[]
    for case in cases:
        start=time.perf_counter();hits=lexical.search(case['question'],protocol['recuperacion']['top_k'])
        prepared.append((case,hits,time.perf_counter()-start))
    if not execute:
        print(json.dumps({'estado':'He preparado recuperación; no he llamado a ninguna API.',
              'casos':len(prepared),'max_llamadas':protocol['max_llamadas'],
              'con_todas_paginas':sum(retrieval_metrics(c,h)['todas_paginas_en_top5'] is True for c,h,_ in prepared)},ensure_ascii=False))
        return
    config=dict(settings(),OPENAI_MODEL=protocol['modelo'],OPENAI_REASONING_EFFORT=protocol['razonamiento'],
                OPENAI_MAX_OUTPUT_TOKENS=str(protocol['max_output_tokens']))
    prices=json.loads((ROOT/'docs/protocolo_comparacion_llm_v1.json').read_text())
    rates=prices['tarifas_USD_por_millon'][protocol['modelo']]
    run_dir=ROOT/'results/e2e_desarrollo'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run_dir.mkdir(parents=True,exist_ok=False)
    run_manifest={'autora':'Araceli Fradejas Muñoz','fase':protocol['fase'],
                  'casos_sha256':digest(cases_path),'protocolo_sha256':digest(protocol_path),
                  'corpus_sha256':digest(ROOT/'data/processed/fragmentos.jsonl'),
                  'prompt_sha256':hashlib.sha256(SYSTEM.encode()).hexdigest(),
                  'configuracion':{k:protocol[k] for k in ['modelo','razonamiento','max_output_tokens','fallback','recuperacion']},
                  'tarifas_historicas_fecha':prices['fecha_tarifas']}
    (run_dir/'manifest.json').write_text(json.dumps(run_manifest,ensure_ascii=False,indent=2)+'\n')
    def run(job):
        case,hits,retrieval_seconds=job
        start=time.perf_counter()
        result=generate(case['question'],hits,config=config,primary='openai',fallback='')
        return {'case_id':case['id'],'tipo':case['tipo'],'question':case['question'],
                'abstencion_esperada':case['abstencion_esperada'],
                'recuperacion':retrieval_metrics(case,hits),
                'contexto_sha256':hashlib.sha256(json.dumps(hits,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),
                'hits':[{'chunk_id':h['chunk_id'],'document_id':h['document_id'],'page_pdf':h.get('page_pdf'),'score':h['score']} for h in hits],
                'segundos_recuperacion':retrieval_seconds,
                'segundos_recorrido':retrieval_seconds+time.perf_counter()-start,
                'coste_estimado_USD':0 if result.get('provider')=='local' else estimated_cost(result.get('usage'),rates),**result}
    rows=[]
    with ThreadPoolExecutor(max_workers=protocol['concurrencia']) as pool:
        for future in as_completed([pool.submit(run,job) for job in prepared]):
            row=future.result();rows.append(row);rows.sort(key=lambda r:r['case_id'])
            (run_dir/'respuestas.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
            print(row['case_id'],row.get('error','ok'),flush=True)
    report={**run_manifest,'resultados':summarise(rows),
            'revision_semantica':'Pendiente; no convierto estructura, citas existentes o abstención en una puntuación de fidelidad.',
            'limites':'Reutilizo preguntas conocidas; evalúo BM25 sin filtro y no todos los métodos. Estimo coste con tarifas históricas; no es factura. La latencia no incluye descarga, preparación o espera en cola.'}
    (run_dir/'resumen.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('He conservado esta ejecución en',run_dir)
    print(json.dumps(report['resultados'],ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ejecutar-api',action='store_true',help='Realizo hasta 20 llamadas de pago; sin esta opción solo preparo la recuperación.')
    evaluate(parser.parse_args().ejecutar_api)
