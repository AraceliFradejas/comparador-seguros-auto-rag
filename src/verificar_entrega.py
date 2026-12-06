"""Compruebo integridad y limpieza de mi entrega sin API ni credenciales."""
import hashlib,json,re,subprocess
from pathlib import Path
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[1]

def verify():
    files=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    errors=[];links=0
    for name in set(files):
        p=ROOT/name
        if not p.is_file():continue
        if p.suffix.lower()=='.docx' or name.startswith(('materiales_video/','.venv/')):
            errors.append('Archivo ajeno a mi entrega técnica: '+name)
        if p.suffix.lower() not in {'.md','.py','.json','.ipynb','.toml','.yml','.yaml','.txt','.example'}:continue
        text=p.read_text(errors='replace')
        if re.search(r'(?:sk-[A-Za-z0-9_-]{35,}|AIza[0-9A-Za-z_-]{35})',text):
            errors.append('Posible credencial en '+name)
        if p.suffix=='.md':
            text=re.sub(r'```.*?```','',text,flags=re.S)
            for link in re.findall(r'\]\(([^)]+)\)',text):
                link=link.split('#')[0].strip('<>')
                if not link or ':' in link or link.startswith('//'):continue
                links+=1
                if not (p.parent/unquote(link)).exists():errors.append('Enlace local roto en '+name+': '+link)
    record=json.loads((ROOT/'docs/publicacion_memoria.json').read_text())
    expected_hash=record.get('sha256') or record['memoria_pdf']['sha256']
    pdfs=list((ROOT/'docs').glob('Memoria_*.pdf'))
    if len(pdfs)!=1:errors.append('Necesito una única memoria PDF canónica')
    elif hashlib.sha256(pdfs[0].read_bytes()).hexdigest()!=expected_hash:errors.append('Hash de memoria diferente del registro')
    if errors:raise ValueError('\n'.join(errors))
    result={'autora':'Araceli Fradejas Muñoz','resultado':'correcto','enlaces_locales':links,'memoria_sha256':expected_hash,'api_calls':0,'alcance':'Integridad de archivos, enlaces relativos y limpieza; no verifico disponibilidad de webs externas ni fidelidad semántica.'}
    print(json.dumps(result,ensure_ascii=False,indent=2));return result
if __name__=='__main__':verify()
