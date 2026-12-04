"""Comparo mi recuperación básica y mejorada en desarrollo, sin llamadas API ni páginas gold inyectadas."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
from statistics import mean
from recuperacion import ROOT,load_index
from recuperacion_mejorada import balanced_pages
from evaluar_e2e import retrieval_metrics

if __name__=='__main__':
    cases_path=ROOT/'evaluation/casos_e2e_desarrollo_v1.json'
    cases=json.loads(cases_path.read_text())
    if any(c['split']!='desarrollo_e2e' for c in cases):raise ValueError('Solo evalúo desarrollo')
    index=load_index()
    pages={(p['document_id'],p['page_pdf']):p for p in map(json.loads,(ROOT/'data/processed/paginas.jsonl').read_text().splitlines())}
    rows=[]
    for case in cases:
        a=index.search(case['question'],5)
        b,meta=balanced_pages(index,pages,case['question'])
        rows.append({'id':case['id'],'basica':retrieval_metrics(case,a),'mejorada':retrieval_metrics(case,b),
                     'seleccion_mejorada':meta,'hits_mejorados':[{'document_id':h['document_id'],'page_pdf':h['page_pdf'],'context_truncated':h['context_truncated']} for h in b]})
    summaries={}
    for method in ['basica','mejorada']:
        group=[r[method] for r in rows if r[method]['paginas_referencia']]
        summaries[method]={'casos_con_referencia':len(group),'todas_paginas':sum(x['todas_paginas_en_top5'] for x in group),
                           'cobertura_media_paginas':mean(x['cobertura_paginas'] for x in group)}
    report={'autora':'Araceli Fradejas Muñoz','fase':'Comparo desarrollo conocido; no test final ni calidad de generación.',
            'casos_sha256':hashlib.sha256(cases_path.read_bytes()).hexdigest(),
            'corpus_sha256':hashlib.sha256((ROOT/'data/processed/fragmentos.jsonl').read_bytes()).hexdigest(),
            'codigo_mejora_sha256':hashlib.sha256((ROOT/'src/recuperacion_mejorada.py').read_bytes()).hexdigest(),
            'resultados':summaries,'casos':rows,'llamadas_API':0,
            'limites':'He desarrollado la mejora con conocimiento de fallos anteriores. No atribuyo causalmente el resultado a un componente aislado ni confundo páginas recuperadas con fidelidad. Mi selector es un diccionario explícito de productos, no un clasificador general.'}
    run=ROOT/'results/mejora_recuperacion'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');run.mkdir(parents=True,exist_ok=False)
    (run/'comparacion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summaries,ensure_ascii=False,indent=2));print('Conservo mi ejecución en',run)
