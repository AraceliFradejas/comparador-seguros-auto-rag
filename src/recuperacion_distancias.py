"""Amplío mi consulta de distancias y conservo páginas relacionadas sin fijar compañía ni página."""
import re
import hashlib
import json
from functools import lru_cache
from recuperacion import ROOT
from recuperacion import BM25, tokens
from recuperacion_mejorada import balanced_pages, content_query


def distance_question(question):
    terms=set(tokens(question))
    return bool(terms & {'km','kilometro','kilometros','distancia','distancias'}) and bool(terms & {'asistencia','viaje','carretera','grua','remolque','ocupantes'})


def distance_pages(index, pages, question, document_ids, max_pages=12, max_words=1200):
    if max_pages < 1 or max_words < 1:
        raise ValueError('Necesito límites positivos')
    known={c['document_id'] for c in index.chunks}
    if not document_ids or any(d not in known for d in document_ids):
        raise ValueError('Necesito productos presentes en mi corpus')
    overrides=column_overrides()
    selected=[]
    for key,p in pages.items():
        if key[0] not in document_ids:continue
        override=overrides.get(key)
        if override and override['source_sha256']!=p.get('source_sha256'):raise ValueError('No coincide la procedencia de la lectura por columnas')
        selected.append(override or p)
    pages={**pages,**{(p['document_id'],p['page_pdf']):p for p in selected}}
    page_index=BM25([dict(p,chunk_id=f"{p['document_id']}:p{p['page_pdf']}") for p in selected])
    queries=[content_query(question),'asistencia viaje carretera km kilometro kilometros domicilio',
             'asistencia personas ocupantes ambito territorial','asistencia vehiculo reparacion remolque']
    scores={}
    for query in queries:
        for rank,hit in enumerate(page_index.search(query,len(selected)),1):
            key=hit['document_id'],hit['page_pdf']
            scores[key]=scores.get(key,0)+1/(60+rank)
    normalized={ (p['document_id'],p['page_pdf']):' '.join(tokens(p['text'])) for p in selected }
    # Expando km/kilómetro y separo la distancia de cifras de combustible, edad o capital.
    seeds=[k for k,t in normalized.items() if re.search(r'\b(?:km|kilometros?)\b',t)
           and re.search(r'\b(?:asistencia|ocupantes)\b',t)]
    seeds.sort(key=lambda k:(-scores.get(k,0),k))
    order=[]; reasons={}
    def add(key,reason):
        if key in normalized and key not in reasons:
            order.append(key);reasons[key]=reason
    # Conservo primero la prestación preguntada aunque su regla use «más próximo»
    # o «menos recorrido» y no incluya la unidad km. Evito sustituirla por otra garantía.
    specific=page_index.search(content_query(question),len(selected))
    specific=[h for h in specific if 'indice' not in tokens(h['text'])[:12] and not re.search(r'\.{6,}',h['text'])]
    for hit in specific[:3]: add((hit['document_id'],hit['page_pdf']),'consulta_especifica')
    # Completo con ámbito, distancias y continuaciones sin fijar páginas por compañía.
    for key in seeds: add(key,'distancia_con_asistencia_u_ocupantes')
    # Conservo la continuación inmediata: una condición puede terminar en la página siguiente.
    for key in seeds: add((key[0],key[1]+1),'continuacion_de_regla')
    # Busco encabezados de artículos citados por las reglas recuperadas, no números predefinidos.
    referenced={}
    for key in seeds[:1]:
        # Distingo remisiones en prosa de los encabezados de artículos.
        for match in re.finditer(r'\bart[ií]culos?\s+(\d+)((?:\s*(?:,|y)\s*\d+)*)',pages[key]['text']):
            target=referenced.setdefault(key[0],[])
            target.extend(n for n in map(int,re.findall(r'\d+',match.group())) if n not in target)
    for doc,numbers in referenced.items():
        for number in numbers:
            for p in selected:
                if 'indice' in tokens(p['text'])[:12] or re.search(r'\.{6,}',p['text']):continue
                headings={int(m.group(1)) for m in re.finditer(r'(?:ART[IÍ]CULO|Artículo|Articulo)\s+(\d+)\.\s+[A-ZÁÉÍÓÚÑ]',p['text'])}
                if p['document_id']==doc and number in headings:
                    key=doc,p['page_pdf'];add(key,'articulo_remitido');add((key[0],key[1]+1),'continuacion_articulo_remitido')
    # Si hay reglas de distancia, no lleno el presupuesto con páginas de temas ajenos.
    if not seeds:
        for key in sorted(scores,key=lambda k:(-scores[k],k)): add(key,'consulta_ampliada')
    chosen=order[:max_pages]
    hits=[]
    for d,n in chosen:
        p=pages[d,n];words=p['text'].split()
        hits.append(dict(p,chunk_id=f'{d}:p{n}',score=scores.get((d,n),0),text=' '.join(words[:max_words]),
                         context_kind=reasons[d,n],reading_order=p.get('reading_order','extraccion_base_v1'),parent_page_words=len(words),context_truncated=len(words)>max_words))
    return hits,{'version_recuperacion':'v3_distancias_clausulas_relacionadas','consultas':queries,
                 'documentos_detectados':document_ids,'paginas_contexto':len(hits),
                 'paginas_truncadas':sum(h['context_truncated'] for h in hits),
                 'max_paginas':max_pages,'candidatos_con_distancia':len(seeds),'limite_alcanzado':len(order)>max_pages}


@lru_cache(maxsize=1)
def column_overrides():
    report=ROOT/'docs/preparacion_lectura_columnas_v2.json'
    if not report.exists():return {}
    path=ROOT/'data/processed/lectura_columnas_v2.jsonl'
    if not path.exists():raise ValueError('Necesito preparar la lectura por columnas con src/preparar_lectura_columnas.py')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=json.loads(report.read_text())['lectura_columnas_sha256']:
        raise ValueError('Mi lectura por columnas no coincide con su registro')
    rows=[json.loads(line) for line in path.read_text().splitlines()]
    return {(p['document_id'],p['page_pdf']):p for p in rows}
