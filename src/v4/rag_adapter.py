"""Adapto el corpus y la recuperación existentes; no duplico el buscador V3."""
import hashlib,json
from pathlib import Path
from consulta_companias import PRODUCTS
from recuperacion import load_index
from recuperacion_mejorada import load_pages,balanced_pages
from recuperacion_distancias import distance_pages,distance_question
from .schemas import Product

ROOT=Path(__file__).resolve().parents[2]

def corpus_version():
    paths=[ROOT/'data/processed'/n for n in ('paginas.jsonl','fragmentos.jsonl','lectura_columnas_v2.jsonl')]
    if not all(p.exists() for p in paths):raise ValueError('Necesito el corpus público verificado')
    return hashlib.sha256(''.join(hashlib.sha256(p.read_bytes()).hexdigest() for p in paths).encode()).hexdigest()

def verify_corpus():
    from corpus_despliegue import expected
    for name,digest in expected().items():
        p=ROOT/'data/processed'/name
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError('El corpus no coincide con la versión documentada')
    return corpus_version()

def products():
    manifest=json.loads((ROOT/'docs/manifest_fuentes_preliminar.json').read_text())
    refs={d['id']:d for d in manifest['documentos']}
    return tuple(Product(product_id=docs[0],label=label,document_ids=tuple(docs),version='; '.join(str(refs[d].get('referencia','No localizada')) for d in docs)) for label,docs in PRODUCTS)

def retrieve(index,pages,question,product,criterion):
    scoped=question+'\nPrestación concreta: '+criterion.definition
    if distance_question(scoped):hits,diag=distance_pages(index,pages,scoped,list(product.document_ids))
    else:hits,diag=balanced_pages(index,pages,scoped,document_ids=list(product.document_ids))
    return hits,diag

def resources():
    version=verify_corpus()
    return load_index(),load_pages(),version
