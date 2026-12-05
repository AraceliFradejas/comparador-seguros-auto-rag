"""Registro mi evaluación real de la misma ruta por producto que utiliza Streamlit."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
from datetime import datetime, timezone

from recuperacion import ROOT, load_index
from recuperacion_mejorada import load_pages
from consulta_companias import prepare_queries, answer_job
from generacion import settings


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    temporary.replace(path)


def run(cases_path, output):
    cases=json.loads(cases_path.read_text())
    config=settings()
    paths=[cases_path,ROOT/'data/processed/paginas.jsonl',ROOT/'data/processed/fragmentos.jsonl']
    paths += [ROOT/'src'/name for name in ['evaluar_interfaz.py','consulta_companias.py','generacion.py','recuperacion.py','recuperacion_mejorada.py','recuperacion_distancias.py','validacion_citas.py','preparar_lectura_columnas.py']]
    overlay=ROOT/'data/processed/lectura_columnas_v2.jsonl'
    if overlay.exists():paths.append(overlay)
    fingerprint={str(p.relative_to(ROOT)):sha(p) for p in paths}
    # Registro únicamente opciones públicas; nunca claves ni el contenido de .env.
    public_config={k:config.get(k) for k in ['OPENAI_MODEL','GEMINI_MODEL','LLM_PRIMARY','LLM_FALLBACK','OPENAI_REASONING_EFFORT','OPENAI_MAX_OUTPUT_TOKENS']}
    output.mkdir(parents=True,exist_ok=True)
    manifest_path=output/'manifest.json'
    if manifest_path.exists():
        previous=json.loads(manifest_path.read_text())
        if previous['huellas']!=fingerprint or previous['configuracion_publica']!=public_config:
            raise ValueError('No mezclo ejecuciones de código, casos o configuración diferentes')
    else:
        write(manifest_path,{'autora':'Araceli Fradejas Muñoz','inicio_utc':datetime.now(timezone.utc).isoformat(),
            'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'huellas':fingerprint,'configuracion_publica':public_config,
            'metodo':'Ejecuto prepare_queries y answer_job, las mismas funciones de la interfaz. No automatizo la valoración semántica.',
            'costes':'Registro tokens y tiempos reales; no aplico tarifas históricas como actuales.'})
    path=output/'respuestas.json'
    rows=json.loads(path.read_text()) if path.exists() else []
    done={(r['caso'],r['producto']) for r in rows}
    index=load_index();pages=load_pages()
    for case in cases:
        jobs=prepare_queries(index,pages,case['question'])
        pending=[j for j in jobs if (case['id'],j['producto']) not in done]
        # Dos solicitudes como máximo; no relanzo los productos ya guardados.
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[(j,pool.submit(answer_job,j,config)) for j in pending]
            for job,future in futures:
                result=future.result()
                rows.append({'caso':case['id'],'pregunta':case['question'],
                    'pregunta_acotada':job['pregunta_acotada'],'diagnostico':job['diagnostico'],
                    'hits':[{k:h.get(k) for k in ['document_id','page_pdf','score','context_truncated']} for h in job['hits']],**result})
                write(path,rows)
        print(case['id'], 'registrado',flush=True)
    summary=[]
    for case in cases:
        answers=[r for r in rows if r['caso']==case['id']]
        retrieved={(h['document_id'],h['page_pdf']) for r in answers for h in r['hits']}
        refs={(s['document_id'],s['page_pdf']) for s in case['sources']}
        summary.append({'caso':case['id'],'llamadas':len(answers),'errores':sum('error' in r for r in answers),
            'todas_paginas_referencia':refs<=retrieved if refs else None,
            'abstenciones':[r.get('answer',{}).get('abstencion') for r in answers],
            'abstencion_esperada':case['abstencion_esperada'],
            'revision_semantica':'Pendiente de contrastar cada afirmación, sus citas y todos los criterios con el documento.'})
    write(output/'resumen_automatico.json',summary)
    print('Registro completo. La estructura y la recuperación no demuestran por sí solas corrección semántica.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--casos',type=Path,required=True)
    parser.add_argument('--salida',type=Path,required=True)
    args=parser.parse_args()
    run(args.casos.resolve(),args.salida.resolve())
