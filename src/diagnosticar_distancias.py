"""Registro mi regresión de desarrollo de distancias, separada del test reservado de la primera versión."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
from consulta_companias import prepare_queries,answer_job
from generacion import settings
from recuperacion import ROOT,load_index
from recuperacion_mejorada import load_pages


def run(question,output):
    config=settings()
    config.update(OPENAI_REASONING_EFFORT='low',OPENAI_MAX_OUTPUT_TOKENS='3200')
    paths=['src/consulta_companias.py','src/generacion.py','src/recuperacion_distancias.py','src/validacion_citas.py',
           'src/recuperacion.py','src/recuperacion_mejorada.py','data/processed/paginas.jsonl','data/processed/fragmentos.jsonl','data/processed/lectura_columnas_v2.jsonl',
           'src/preparar_lectura_columnas.py']
    record={'autora':'Araceli Fradejas Muñoz','fecha_utc':datetime.now(timezone.utc).isoformat(),
            'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'pregunta':question,'tipo':'Regresión de desarrollo de un caso ya diagnosticado; no es una nueva evaluación reservada.',
            'huellas':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
            'configuracion_publica':{k:config.get(k) for k in ['OPENAI_MODEL','GEMINI_MODEL','LLM_PRIMARY','LLM_FALLBACK','OPENAI_REASONING_EFFORT','OPENAI_MAX_OUTPUT_TOKENS']},
            'resultados':[]}
    jobs=prepare_queries(load_index(),load_pages(),question)
    output.parent.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(answer_job,j,config):j for j in jobs}
        for future in as_completed(futures):
            job=futures[future];result=future.result()
            row=dict(result,diagnostico=job['diagnostico'],hits=[{k:h.get(k) for k in ['document_id','page_pdf','context_kind','context_truncated']} for h in job['hits']])
            record['resultados'].append(row)
            output.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
            print(result['producto'], 'error' if 'error' in result else ('abstención' if result['answer']['abstencion'] else 'respuesta revisada'),flush=True)
    return record


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pregunta')
    parser.add_argument('--salida',type=Path,required=True)
    args=parser.parse_args()
    run(args.pregunta,args.salida)
