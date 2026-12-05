"""Conservo la lectura de izquierda a derecha cuando detecto dos columnas separadas."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from recuperacion import ROOT


def ordered_columns(xml_bytes):
    xml_bytes=re.sub(rb'[\x00-\x08\x0b\x0c\x0e-\x1f]',b'',xml_bytes)
    root=ET.fromstring(xml_bytes)
    page=next(x for x in root.iter() if x.tag.endswith('page'))
    width,height=float(page.attrib['width']),float(page.attrib['height'])
    left=[];right=[];cross=[]
    for line in (x for x in page.iter() if x.tag.endswith('line')):
        text=' '.join((w.text or '') for w in line)
        if not text.strip():continue
        if float(line.attrib['yMin'])>height*.94 and re.fullmatch(r'\d+(?:\s*/\s*\d+)?',text.strip()):continue
        item=(float(line.attrib['yMin']),float(line.attrib['xMin']),text)
        if float(line.attrib['xMax'])<=width/2+4:left.append(item)
        elif float(line.attrib['xMin'])>=width/2-4:right.append(item)
        else:cross.append(item)
    total=len(left)+len(right)+len(cross)
    # No fuerzo las tablas anchas a una lectura de dos columnas.
    if min(len(left),len(right))<8 or len(cross)>total*.12:return None
    if any(height*.25<y<height*.94 for y,_,_ in cross):return None
    prefix=[x for x in cross if x[0]<=height*.25]
    suffix=[x for x in cross if x[0]>=height*.94]
    lines=sorted(prefix)+sorted(left)+sorted(right)+sorted(suffix)
    text='\n'.join(x[2] for x in lines)
    text=re.sub(r'(\w)-\s*\n\s*(\w)',r'\1\2',text)
    return ' '.join(text.split())


def prepare(originals):
    pages=[json.loads(line) for line in (ROOT/'data/processed/paginas.jsonl').read_text().splitlines()]
    for doc in {p['document_id'] for p in pages}:
        expected=next(p['source_sha256'] for p in pages if p['document_id']==doc)
        if hashlib.sha256((originals/(doc+'.pdf')).read_bytes()).hexdigest()!=expected:
            raise ValueError('El PDF no coincide con mi corpus público registrado')
    def extract(page):
        n=page['page_pdf'];path=originals/(page['document_id']+'.pdf')
        raw=subprocess.check_output(['pdftotext','-f',str(n),'-l',str(n),'-bbox-layout',str(path),'-'],stderr=subprocess.DEVNULL)
        text=ordered_columns(raw)
        return dict(page,text=text,reading_order='columnas_izquierda_derecha_v2') if text is not None else None
    with ThreadPoolExecutor(max_workers=4) as pool:out=[p for p in pool.map(extract,pages) if p is not None]
    path=ROOT/'data/processed/lectura_columnas_v2.jsonl'
    path.write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in out))
    report={'autora':'Araceli Fradejas Muñoz','metodo':'pdftotext -bbox-layout; ordeno columna izquierda antes de derecha solo si ambas tienen al menos 8 líneas, cruces <=12% y sin cruces en el cuerpo central. No fuerzo tablas anchas.',
            'poppler':subprocess.run(['pdftotext','-v'],capture_output=True,text=True).stderr.splitlines()[0],
            'paginas_originales':len(pages),'paginas_con_lectura_por_columnas':len(out),
            'paginas_reordenadas':[{'document_id':p['document_id'],'page_pdf':p['page_pdf']} for p in out],
            'lectura_columnas_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'limites':'La detección es heurística. No equivale a una auditoría visual de todas las páginas ni resuelve cualquier tabla o diseño.'}
    (ROOT/'docs/preparacion_lectura_columnas_v2.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Conservo',len(out),'páginas con orden de lectura por columnas; mantengo intactos mis dos JSONL de v1.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directorio-originales',type=Path,required=True)
    args=parser.parse_args();prepare(args.directorio_originales)
