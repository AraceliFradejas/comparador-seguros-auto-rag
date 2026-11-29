"""Compruebo los originales públicos locales contra mi manifiesto documental."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def audit(originals):
    manifest = json.loads((ROOT / 'docs/manifest_fuentes_preliminar.json').read_text())
    verified = []
    for item in manifest['documentos']:
        row = dict(item)
        row['integridad'] = 'sin_original_local'
        row['paginas_comprobadas'] = None
        if item['archivo']:
            path = originals / item['archivo']
            binary = path.read_bytes()
            digest = hashlib.sha256(binary).hexdigest()
            if not binary.startswith(b'%PDF-'):
                raise ValueError(f"No encuentro un PDF válido en {item['id']}")
            if digest != item['sha256_esperado']:
                raise ValueError(f"Detecto una versión distinta en {item['id']}")
            info = subprocess.run(['pdfinfo', str(path)], check=True, capture_output=True, text=True).stdout
            match = re.search(r'^Pages:\s+(\d+)', info, flags=re.MULTILINE)
            if not match:
                raise ValueError(f"No puedo comprobar las páginas de {item['id']}")
            pages = int(match.group(1))
            if pages != item['paginas_esperadas']:
                raise ValueError(f"No coinciden las páginas de {item['id']}")
            row.update(integridad='hash_y_paginas_coinciden', paginas_comprobadas=pages)
        verified.append(row)
    out = ROOT / 'docs'
    with (out / 'registro_fuentes.csv').open('w', newline='') as stream:
        fields = ['id', 'aseguradora', 'marca', 'producto', 'tipo_documento', 'url', 'pagina_origen',
                  'fecha_acceso', 'referencia', 'fecha_edicion_impresa', 'sha256_esperado',
                  'paginas_comprobadas', 'estado', 'integridad', 'vigencia_confirmada']
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        writer.writerows(verified)
    report = {
        'alcance': 'He comprobado identidad binaria y número de páginas de los originales locales. No he verificado íntegramente sus cláusulas ni su vigencia contractual.',
        'referencias': len(verified),
        'originales_comprobados': sum(r['integridad'] == 'hash_y_paginas_coinciden' for r in verified),
        'paginas_originales_comprobados': sum(r['paginas_comprobadas'] or 0 for r in verified),
        'estados': dict(Counter(r['estado'] for r in verified)),
        'contenido_extraido_publicado': False,
        'RAG_implementado': False,
    }
    (out / 'auditoria_catalogo.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directorio-originales', type=Path, required=True)
    audit(parser.parse_args().directorio_originales)
