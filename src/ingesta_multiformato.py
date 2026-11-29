"""Unifico cinco formatos conservando su procedencia y tipo de evidencia."""
import argparse
import csv
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from recuperacion import ROOT


class VisibleHTML(HTMLParser):
    ignored = {'script', 'style', 'noscript', 'svg', 'nav', 'header', 'footer'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in self.ignored:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in self.ignored:
            self.hidden = max(0, self.hidden - 1)
        if not self.hidden:
            self.parts.append(' ')

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def visible_html(raw):
    parser = VisibleHTML()
    parser.feed(raw)
    return ' '.join(' '.join(parser.parts).split())


def metadata_record(item, fmt, source):
    fields = ['id', 'aseguradora', 'marca', 'producto', 'referencia', 'url', 'estado']
    text = '\n'.join(f'{key}: {item.get(key) or ""}' for key in fields)
    return {'kind':'metadatos', 'document_id':item['id'], 'page_pdf':None, 'text':text,
            'provenance':[{'format':fmt, 'source':source}], 'coverage_evidence':False}


def deduplicate(records):
    merged = {}
    for record in records:
        canonical = dict(record)
        canonical['text_sha256'] = hashlib.sha256(record['text'].encode()).hexdigest()
        key = (record['kind'], record['document_id'], record.get('page_pdf'), canonical['text_sha256'])
        if key not in merged:
            merged[key] = canonical
        else:
            for source in record['provenance']:
                if source not in merged[key]['provenance']:
                    merged[key]['provenance'].append(source)
    return list(merged.values())


def ingest(html_path):
    records = []
    # PDF: utilizo la extracción por página ya contrastada con el manifiesto.
    corpus = json.loads((ROOT / 'docs/preparacion_corpus_v1.json').read_text())
    fragments = ROOT / 'data/processed/fragmentos.jsonl'
    if hashlib.sha256(fragments.read_bytes()).hexdigest() != corpus['fragmentos_sha256']:
        raise ValueError('He detectado un corpus de recuperación distinto')
    pages_path = ROOT / 'data/processed/paginas.jsonl'
    if hashlib.sha256(pages_path.read_bytes()).hexdigest() != corpus['paginas_sha256']:
        raise ValueError('He detectado una extracción por páginas distinta')
    for line in pages_path.read_text().splitlines():
        page = json.loads(line)
        records.append({'kind':'pagina_pdf', 'document_id':page['document_id'], 'page_pdf':page['page_pdf'],
                        'text':page['text'], 'coverage_evidence':True,
                        'provenance':[{'format':'PDF', 'source':page['source_url'], 'reference':page['reference'],
                                       'sha256':page['source_sha256'], 'page_pdf':page['page_pdf']}]})
    # JSON y CSV: son dos representaciones del mismo catálogo.
    manifest = json.loads((ROOT / 'docs/manifest_fuentes_preliminar.json').read_text())
    for item in manifest['documentos']:
        records.append(metadata_record(item, 'JSON', 'docs/manifest_fuentes_preliminar.json'))
    with (ROOT / 'docs/registro_fuentes.csv').open(newline='') as stream:
        for item in csv.DictReader(stream):
            records.append(metadata_record(item, 'CSV', 'docs/registro_fuentes.csv'))
    html_meta = json.loads((ROOT / 'docs/fuente_html_v1.json').read_text())
    raw = html_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != html_meta['sha256']:
        raise ValueError('He detectado una versión HTML distinta')
    text = visible_html(raw.decode('utf-8'))
    if not text.strip():
        raise ValueError('No he extraído contenido HTML')
    records.append({'kind':'pagina_documentacion', 'document_id':'web_linea_directa_condiciones',
                    'page_pdf':None, 'text':text, 'coverage_evidence':False,
                    'provenance':[{'format':'HTML', 'source':html_meta['url'], 'sha256':html_meta['sha256']}]})
    guide = ROOT / 'docs/guia_consulta.md'
    text = re.sub(r'^#{1,6}\s+', '', guide.read_text(), flags=re.MULTILINE)
    records.append({'kind':'guia_metodologica', 'document_id':'mi_guia_consulta', 'page_pdf':None,
                    'text':text, 'coverage_evidence':False,
                    'provenance':[{'format':'Markdown', 'source':'docs/guia_consulta.md',
                                   'sha256':hashlib.sha256(guide.read_bytes()).hexdigest()}]})
    merged = deduplicate(records)
    path = ROOT / 'data/processed/multiformato_v1.jsonl'
    path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in merged))
    report = {'formatos':sorted({p['format'] for r in merged for p in r['provenance']}),
              'registros_antes_de_unificar':len(records), 'registros_unificados':len(merged),
              'duplicados_de_representacion_unificados':len(records)-len(merged),
              'registros_por_tipo':{kind:sum(r['kind']==kind for r in merged) for kind in sorted({r['kind'] for r in merged})},
              'sha256_salida':hashlib.sha256(path.read_bytes()).hexdigest(),
              'limite':'He procesado cinco formatos; todavía no he integrado esta salida en embeddings, vector store o generación LLM. Solo los registros PDF son candidatos a evidencia de cláusulas, pendiente validación de contenido.'}
    (ROOT / 'docs/ingesta_multiformato_v1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    ingest(parser.parse_args().html)
