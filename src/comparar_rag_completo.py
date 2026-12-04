"""Comparo dos recorridos completos sobre las mismas preguntas conocidas, sin inyectar gold."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
import hashlib,json,time
from statistics import mean
from generacion import ROOT,SYSTEM,generate,settings
from recuperacion import load_index
from recuperacion_mejorada import balanced_pages,load_pages
from evaluar_e2e import retrieval_metrics,summarise

if __name__=='__main__':
    p=ROOT/'docs/protocolo_mejora_rag_v1.json';protocol=json.loads(p.read_text())
    cases_path=ROOT/'evaluation/casos_e2e_desarrollo_v1.json';cases=json.loads(cases_path.read_text())
    if len(cases)*2!=protocol['max_llamadas']:raise ValueError('Reviso el límite de llamadas fijado')
    if any(c['split']!='desarrollo_e2e' for c in cases):raise ValueError('No utilizo test final')
    index=load_index();pages=load_pages();jobs=[]
    for i,c in enumerate(cases):
        for method in (['basica','mejorada'] if i%2==0 else ['mejorada','basica']):
            start=time.perf_counter()
            if method=='basica':hits=index.search(c['question'],5);meta=None
            else:hits,meta=balanced_pages(index,pages,c['question'])
            jobs.append((c,method,hits,time.perf_counter()-start,meta))
    run=ROOT/'results/comparacion_rag_completo'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');run.mkdir(parents=True,exist_ok=False)
    sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
    manifest={'autora':'Araceli Fradejas Muñoz','fecha_ejecucion_UTC':run.name,'fase':'Desarrollo conocido, comparación de paquetes completos; no test final.',
              'protocolo_sha256':sha(p),'casos_sha256':sha(cases_path),'codigo_mejora_sha256':sha(ROOT/'src/recuperacion_mejorada.py'),
              'corpus_sha256':sha(ROOT/'data/processed/fragmentos.jsonl'),'paginas_sha256':sha(ROOT/'data/processed/paginas.jsonl'),
              'prompt_sha256':hashlib.sha256(SYSTEM.encode()).hexdigest(),'configuracion':protocol}
    (run/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    config=dict(settings(),OPENAI_MODEL=protocol['modelo'],OPENAI_REASONING_EFFORT='low',OPENAI_MAX_OUTPUT_TOKENS='3200')
    def call(job):
        case,method,hits,seconds,meta=job;start=time.perf_counter()
        result=generate(case['question'],hits,config=config,primary='openai',fallback='')
        return {'case_id':case['id'],'metodo':method,'abstencion_esperada':case['abstencion_esperada'],
                'recuperacion':retrieval_metrics(case,hits),'seleccion':meta,'coste_estimado_USD':None,
                'segundos_recorrido':seconds+time.perf_counter()-start,
                'hits':[{'document_id':h['document_id'],'page_pdf':h['page_pdf']} for h in hits],**result}
    rows=[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for future in as_completed([pool.submit(call,j) for j in jobs]):
            row=future.result();rows.append(row);rows.sort(key=lambda r:(r['case_id'],r['metodo']))
            (run/'respuestas.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
            print(row['case_id'],row['metodo'],row.get('error','ok'),flush=True)
    report={**manifest,'resultados':{m:summarise([r for r in rows if r['metodo']==m]) for m in ['basica','mejorada']},
            'revision_semantica':'Mantengo pendiente revisión asistida y personal; no equiparo abstención esperada con fidelidad.',
            'costes':'No asigno una estimación monetaria sin revisar tarifas vigentes; conservo tokens y llamadas, no supongo coste cero.'}
    (run/'resumen.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Conservo mi ejecución en',run);print(json.dumps(report['resultados'],ensure_ascii=False,indent=2))
