"""Preparo y consulto mi primera referencia léxica local con citas por página PDF."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[1]


def tokens(text):
    normalized = ''.join(c for c in unicodedata.normalize('NFKD', text.lower()) if not unicodedata.combining(c))
    return re.findall(r'[a-z0-9]+', normalized)


def fragment_page(text, size=220, overlap=40):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError('Necesito tamaño positivo y solapamiento menor que tamaño')
    words = text.split()
    result = []
    for start in range(0, len(words), size - overlap):
        result.append(' '.join(words[start:start + size]))
        if start + size >= len(words):
            break
    return result


def prepare(originals):
    manifest = json.loads((ROOT / 'docs/manifest_fuentes_preliminar.json').read_text())
    protocol = json.loads((ROOT / 'docs/protocolo_recuperacion_v1.json').read_text())
    mapping = {d['id']: d for d in manifest['documentos']}
    chunks, pages_out, skipped = [], [], []
    for doc_id in protocol['seleccion_tecnica_provisional']:
        item = mapping[doc_id]
        if item['estado'] != 'candidato_documental':
            raise ValueError(f'No puedo indexar la referencia excluida {doc_id}')
        path = originals / item['archivo']
        if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256_esperado']:
            raise ValueError(f'He detectado un original distinto en {doc_id}')
        raw = subprocess.run(['pdftotext', '-enc', 'UTF-8', '-eol', 'unix', str(path), '-'],
                             check=True, capture_output=True).stdout.decode('utf-8')
        pages = raw.split('\f')
        if pages and not pages[-1].strip():
            pages.pop()
        if len(pages) != item['paginas_esperadas']:
            raise ValueError(f'No coincide la separación de páginas en {doc_id}')
        for page_number, page in enumerate(pages, 1):
            page = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', page)
            page = ' '.join(page.split())
            meta = {'document_id': doc_id, 'page_pdf': page_number,
                    'source_url': item['url'], 'reference': item['referencia'],
                    'source_sha256': item['sha256_esperado']}
            pages_out.append(dict(meta, text=page))
            if len(tokens(page)) < 10:
                skipped.append({'document_id': doc_id, 'page_pdf': page_number})
                continue
            for position, fragment in enumerate(fragment_page(page, protocol['fragmentacion']['palabras'], protocol['fragmentacion']['solapamiento']), 1):
                chunks.append(dict(meta, chunk_id=f'{doc_id}:p{page_number}:c{position}', text=fragment))
    output = ROOT / 'data/processed'
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in [('paginas.jsonl', pages_out), ('fragmentos.jsonl', chunks)]:
        (output / name).write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
    report = {'documentos': len(protocol['seleccion_tecnica_provisional']), 'paginas_pdf': len(pages_out),
              'fragmentos': len(chunks), 'paginas_no_indexadas_por_texto_escaso': skipped,
              'fragmentos_sha256': hashlib.sha256((output / 'fragmentos.jsonl').read_bytes()).hexdigest(),
              'paginas_sha256': hashlib.sha256((output / 'paginas.jsonl').read_bytes()).hexdigest(),
              'protocolo_sha256': hashlib.sha256((ROOT / 'docs/protocolo_recuperacion_v1.json').read_bytes()).hexdigest(),
              'contenido_textual_publicado': False, 'generacion_LLM': False}
    (ROOT / 'docs/preparacion_corpus_v1.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))


class BM25:
    def __init__(self, chunks, k1=1.5, b=.75):
        if k1 <= 0 or not 0 <= b <= 1:
            raise ValueError('Parámetros BM25 fuera de rango')
        self.chunks, self.k1, self.b = chunks, k1, b
        self.counts = [Counter(tokens(c['text'])) for c in chunks]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.average = sum(self.lengths) / len(chunks) if chunks else 1
        self.df = Counter(term for c in self.counts for term in c)

    def search(self, query, top_k=5, document_id=None):
        if top_k <= 0:
            raise ValueError('Necesito un top_k positivo')
        terms = sorted(set(tokens(query)))
        results = []
        for chunk, count, length in zip(self.chunks, self.counts, self.lengths):
            if document_id is not None and chunk['document_id'] != document_id:
                continue
            score = 0.
            for term in terms:
                freq = count.get(term, 0)
                if freq:
                    inverse = math.log(1 + (len(self.chunks) - self.df[term] + .5) / (self.df[term] + .5))
                    score += inverse * freq * (self.k1 + 1) / (freq + self.k1 * (1 - self.b + self.b * length / self.average))
            if score > 0:
                results.append(dict(chunk, score=score))
        return sorted(results, key=lambda r: (-r['score'], r['chunk_id']))[:top_k]


def load_index():
    path = ROOT / 'data/processed/fragmentos.jsonl'
    config = json.loads((ROOT / 'docs/protocolo_recuperacion_v1.json').read_text())['recuperacion']
    return BM25([json.loads(line) for line in path.read_text().splitlines()], config['k1'], config['b'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    build = sub.add_parser('preparar')
    build.add_argument('--directorio-originales', type=Path, required=True)
    search = sub.add_parser('buscar')
    search.add_argument('pregunta')
    search.add_argument('--documento')
    search.add_argument('--top-k', type=int, default=5)
    args = parser.parse_args()
    if args.command == 'preparar':
        prepare(args.directorio_originales)
    else:
        print(json.dumps(load_index().search(args.pregunta, args.top_k, args.documento), ensure_ascii=False, indent=2))
