"""Genero un informe local de resultados para documentar mis evidencias visuales."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
STYLE='<style>body{margin:0;background:#f3f5f6;color:#173248;font:16px/1.5 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:28px 32px}header{border-bottom:1px solid #c9d3db;padding-bottom:18px}h1{font-size:30px;line-height:1.2;margin:8px 0 12px}h2{font-size:20px}.eyebrow{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#49687c}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:22px 0}.card{background:white;border:1px solid #d8e0e5;padding:14px 18px;border-radius:8px}.value{font-size:28px;font-weight:700}.label,figcaption{font-size:13px;color:#496173}figure{margin:0;background:white;padding:16px;border:1px solid #d8e0e5;border-radius:8px}img{display:block;max-width:100%;margin:auto;max-height:430px}.note{background:#fff5e7;border-left:4px solid #d8913c;padding:12px 16px;font-size:14px;margin-top:18px}footer{font-size:12px;margin-top:14px;color:#496173}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:8px;border-bottom:1px solid #d8e0e5}</style>'
data=json.loads((ROOT/'docs/resultados_comparacion_llm_v1.json').read_text())
title='Comparador documental de seguros de Autos'
cards=[('5 formatos','PDF · HTML · JSON · CSV · Markdown'),('24 consultas','Ocho casos × tres modelos · Piloto controlado'),('21 pruebas','Comprobaciones de código registradas')]
image='../figures/modelos_coste_latencia.png'
caption='Represento métricas registradas de mi piloto. Luna es mi opción habitual; Sol es seleccionable y Gemini queda como alternativa técnica.'
note='Evalúo un piloto dirigido con evidencias completas e idénticas. No demuestra superioridad general ni calidad end-to-end. He registrado matices de alcance en respuestas de Luna y Sol.'
html='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+title+'</title>'+STYLE+'<main><header><div class="eyebrow">Máster de Data Science con IA · BIG school · 29 noviembre 2026</div><h1>'+title+'</h1><div>Araceli Fradejas Muñoz · Informe local de resultados</div></header><section class="cards">'+''.join('<div class="card"><div class="value">'+v+'</div><div class="label">'+label+'</div></div>' for v,label in cards)+'</section><figure><img src="'+image+'" alt="Visualización de mis resultados registrados"><figcaption>'+caption+'</figcaption></figure><div class="note">'+note+'</div><footer>Documento de evidencia de solo lectura. No es una aplicación publicada ni una comparación comercial de seguros.</footer></main></html>'
output=ROOT/'docs/evidencias/informe_local.html'
output.parent.mkdir(exist_ok=True)
output.write_text(html)
print(output)
