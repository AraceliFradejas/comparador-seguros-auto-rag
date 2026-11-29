"""Mido la localización de páginas en desarrollo; no evalúo respuestas generadas."""
import hashlib
import json
from recuperacion import ROOT, load_index


def evaluate():
    protocol_path = ROOT / 'docs/protocolo_recuperacion_v1.json'
    questions_path = ROOT / 'evaluation/preguntas_desarrollo_v1.json'
    protocol = json.loads(protocol_path.read_text())
    questions = json.loads(questions_path.read_text())
    index = load_index()
    corpus_sha = hashlib.sha256((ROOT / 'data/processed/fragmentos.jsonl').read_bytes()).hexdigest()
    preparation = json.loads((ROOT / 'docs/preparacion_corpus_v1.json').read_text())
    if corpus_sha != preparation['fragmentos_sha256'] or hashlib.sha256(protocol_path.read_bytes()).hexdigest() != preparation['protocolo_sha256']:
        raise ValueError('Necesito preparar el corpus con el protocolo actual antes de evaluar')
    summaries, detailed = {}, []
    for mode in ['sin_filtro', 'con_filtro_documento']:
        metrics = []
        for q in questions:
            if q['split'] != 'desarrollo':
                raise ValueError('No utilizo preguntas finales en esta evaluación de desarrollo')
            relevant = {(q['document_id'], p) for p in q['gold_pages_pdf']}
            hits = index.search(q['question'], protocol['recuperacion']['top_k'],
                                q['document_id'] if mode == 'con_filtro_documento' else None)
            positions = [i for i, h in enumerate(hits, 1) if (h['document_id'], h['page_pdf']) in relevant]
            recovered = {(h['document_id'], h['page_pdf']) for h in hits} & relevant
            record = {'question_id':q['id'], 'modo':mode, 'acierto_top5':int(bool(positions)),
                      'reciproco_rango':1 / min(positions) if positions else 0,
                      'cobertura_paginas':len(recovered) / len(relevant),
                      'hits':[{'chunk_id':h['chunk_id'], 'document_id':h['document_id'],
                               'page_pdf':h['page_pdf'], 'score':h['score']} for h in hits]}
            metrics.append(record)
            detailed.append(record)
        summaries[mode] = {'preguntas':len(metrics), 'aciertos_top5':sum(m['acierto_top5'] for m in metrics),
                           **{key:sum(m[key] for m in metrics) / len(metrics) for key in ['acierto_top5','reciproco_rango','cobertura_paginas']}}
    report = {'fase':'desarrollo', 'protocolo_sha256':hashlib.sha256(protocol_path.read_bytes()).hexdigest(),
              'preguntas_sha256':hashlib.sha256(questions_path.read_bytes()).hexdigest(),
              'corpus_sha256':corpus_sha,'resultados':summaries,
              'limite':'Evalúo localización de páginas en una muestra pequeña y dirigida; no cobertura completa de cláusula, generación ni test independiente.'}
    (ROOT / 'results').mkdir(exist_ok=True)
    (ROOT / 'results/recuperacion_desarrollo_v1.json').write_text(json.dumps(detailed,ensure_ascii=False,indent=2)+'\n')
    (ROOT / 'docs/resultados_recuperacion_v1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    evaluate()
