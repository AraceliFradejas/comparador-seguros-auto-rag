"""Contrasto citas registradas con páginas del corpus; no evalúo significado ni llamo a APIs."""
import sys,json,hashlib
from pathlib import Path
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'src'))
from validacion_citas import normalize
pages={}
for f in ['paginas.jsonl','lectura_columnas_v2.jsonl']:
 for line in (r/'data/processed'/f).read_text().splitlines():
  row=json.loads(line)
  if 'text' in row and 'document_id' in row and 'page_pdf' in row:pages.setdefault((row['document_id'],row['page_pdf']),[]).append(normalize(row['text']))
rows=[]
for f in ['development_results.json','reserved_results.json']:
 report=json.loads((r/'evaluation/v4'/f).read_text())
 for row in report['records']:
  checks=[]
  for ev in row.get('evidence',[]):
   literal=any(normalize(ev['excerpt']) in text for text in pages.get((ev['document_id'],ev['page_pdf']),[]))
   checks.append({'document_id':ev['document_id'],'page_pdf':ev['page_pdf'],'source_id':ev['source_id'],'literal_in_recorded_page':literal})
  rows.append({'case_id':row['case_id'],'provider':row['provider'],'predicted':row['predicted'],'citations':checks,'semantic_fidelity':'No la deduzco de esta comprobación literal.'})
result={'autora':'Araceli Fradejas Muñoz','fecha':'2026-12-06','tipo':'Auditoría automática posterior de citas registradas','records':rows,'summary':{'answers':len(rows),'technical_errors':sum(x['predicted']=='TECHNICAL_ERROR' for x in rows),'citations':sum(len(x['citations']) for x in rows),'literal_failures':sum(not c['literal_in_recorded_page'] for x in rows for c in x['citations'])},'scope':'Contrasto extractos con páginas del corpus público local; no es una revisión semántica ni una nueva ejecución de proveedores. Un error técnico carece de respuesta y no demuestra exclusión.'}
(r/'evaluation/v4/auditoria_citas_registradas.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['summary'])
print([x for x in rows if any(not c['literal_in_recorded_page'] for c in x['citations'])][:2])
