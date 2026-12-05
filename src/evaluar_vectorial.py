"""Comparo BM25, coseno y fusión por rangos solo en mis preguntas de desarrollo."""
import argparse
import json
from pathlib import Path
from recuperacion import ROOT, load_index
from vectorial import VectorSearch, rrf, sha


def evaluate(model_path):
    protocol_path=ROOT/'docs/protocolo_vectorial_v1.json'
    config=json.loads(protocol_path.read_text())
    questions_path=ROOT/'evaluation/preguntas_desarrollo_v1.json'
    questions=json.loads(questions_path.read_text())
    if any(q['split']!='desarrollo' for q in questions):raise ValueError('Solo evalúo desarrollo en este script')
    lexical=load_index()
    vector=VectorSearch(model_path)
    summaries,details={},[]
    try:
        queries=vector.encode_queries([q['question'] for q in questions])
        for filtered in [False,True]:
            mode='con_filtro_documento' if filtered else 'sin_filtro'
            mode_records={method:[] for method in config['metodos']}
            for q,embedding in zip(questions,queries):
                doc=q['document_id'] if filtered else None
                a=lexical.search(q['question'],config['candidatos_por_metodo'],doc)
                b=vector.search_vector(embedding,document_id=doc,limit=config['candidatos_por_metodo'])
                results={'BM25':a[:5],'vectorial_coseno':b[:5],
                         'hibrido_RRF':rrf([a,b],config['RRF']['constante'],config['top_k'])}
                for method,hits in results.items():
                    gold={(q['document_id'],p) for p in q['gold_pages_pdf']}
                    positions=[rank for rank,h in enumerate(hits,1) if (h['document_id'],h.get('page_pdf')) in gold]
                    found={(h['document_id'],h.get('page_pdf')) for h in hits}&gold
                    record={'id':q['id'],'modo':mode,'metodo':method,'acierto':int(bool(positions)),
                            'MRR5':1/min(positions) if positions else 0,'cobertura_paginas':len(found)/len(gold),
                            'hits':[{'chunk_id':h['chunk_id'],'document_id':h['document_id'],'page_pdf':h.get('page_pdf'),'score':h['score']} for h in hits]}
                    mode_records[method].append(record)
                    details.append(record)
            summaries[mode]={method:{'preguntas':len(rows),'aciertos':sum(r['acierto'] for r in rows),
                **{key:sum(r[key] for r in rows)/len(rows) for key in ['acierto','MRR5','cobertura_paginas']}} for method,rows in mode_records.items()}
    finally:vector.close()
    report={'fase':'desarrollo','resultados':summaries,'protocolo_sha256':sha(protocol_path),
            'preguntas_sha256':sha(questions_path),'corpus_pdf_sha256':sha(ROOT/'data/processed/fragmentos.jsonl'),
            'limite':'Mido localización de páginas en 14 preguntas dirigidas, sin generación LLM ni test independiente. No mezclo el índice multiformato con esta comparación PDF.'}
    (ROOT/'docs/resultados_vectoriales_v1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'results').mkdir(parents=True,exist_ok=True)
    (ROOT/'results/comparacion_vectorial_v1.json').write_text(json.dumps(details,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modelo-local',type=Path,required=True)
    evaluate(parser.parse_args().modelo_local)
