"""Ejecuto cuatro consultas pequeñas de integración; consumen las API configuradas."""
from concurrent.futures import ThreadPoolExecutor
import json
from generacion import generate,settings
from recuperacion import ROOT,load_index

QUESTIONS=[('cobertura','En Allianz Auto, ¿qué condiciones tiene la recarga in situ para un vehículo eléctrico o híbrido enchufable inmovilizado en un viaje?'),
           ('sin_precio','¿Cuál es el precio final exacto de mi seguro anual de coche en Allianz Auto?')]


if __name__=='__main__':
    index=load_index();config=settings()
    def run(pair):
        provider,(qid,question)=pair
        result=generate(question,index.search(question,5,'allianz_auto'),config=config,primary=provider,fallback='')
        return {'id':qid,'question':question,**result}
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows=list(pool.map(run,[(provider,q) for provider in ['openai','gemini'] for q in QUESTIONS]))
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results/pruebas_generacion_v1.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    for row in rows:print(row['id'],row.get('provider'),row.get('error','ok'),row.get('answer',{}).get('abstencion'))
