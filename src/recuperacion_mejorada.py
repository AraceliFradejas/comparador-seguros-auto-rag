"""Recupero por producto y equilibro páginas para conservar contexto en mis comparaciones."""
import re
import json
from recuperacion import ROOT
from recuperacion import tokens

# Identifico productos presentes en mi corpus; no equiparo marcas con todos los productos del grupo.
ALIASES={
    'allianz_auto':['allianz auto','allianz'],
    'mutua_todo_riesgo':['mutua todo riesgo','mutua madrilena','mutua'],
    'mapfre_corporativo_0900ab44c391e066':['mapfre me000q','mapfre'],
    'axa_direct_mi_coche':['mi coche direct','axa direct'],
    'generali_genesis_auto_enero2026':['genesis auto','genesis'],
}

# Retiro palabras funcionales y nombres de producto de la consulta léxica,
# una vez fijado el ámbito documental. No utilizo páginas ni respuestas gold.
QUERY_STOPWORDS=set('a al algo ambos ambas ante bajo cada como compara comparar con cual cuales cuando de del desde donde el ella ellas ellos en entre es esa ese esta este estos estas hay incluye la las le les lo los me mi mis o para por que quien quienes se segun si sin sobre su sus un una unas unos y ya cuanto cuantos cuanto cuesta documento documentos cobertura coberturas condicionado condiciones'.split())


def content_query(question):
    text=' '.join(tokens(question))
    aliases=[a for values in ALIASES.values() for a in values]
    aliases+=['linea directa','complementarias','generales','me000q']
    for alias in sorted(aliases,key=len,reverse=True):
        text=re.sub(r'(?<!\w)'+re.escape(alias)+r'(?!\w)',' ',text)
    useful=[t for t in text.split() if t not in QUERY_STOPWORDS]
    return ' '.join(useful)


def detect_documents(question):
    text=' '.join(tokens(question))
    found=[]
    for doc,aliases in ALIASES.items():
        if any(re.search(r'(?<!\w)'+re.escape(alias)+r'(?!\w)',text) for alias in aliases):
            found.append(doc)
    if re.search(r'(?<!\w)linea directa(?!\w)',text):
        if re.search(r'\bcomplementarias?\b',text):found.append('linea_directa_complementarias')
        elif re.search(r'\bgenerales\b',text):found.append('linea_directa_generales')
        else:found.extend(['linea_directa_generales','linea_directa_complementarias'])
    return found


def balanced_pages(index,pages,question,top_k=5,document_ids=None,max_words=1200):
    if top_k<=0 or max_words<=0:
        raise ValueError('Necesito límites positivos')
    docs=list(dict.fromkeys(detect_documents(question) if document_ids is None else document_ids))
    known={c['document_id'] for c in index.chunks}
    if any(d not in known for d in docs):
        raise ValueError('Selecciono un documento que no está en mi corpus')
    if len(docs)>top_k:
        raise ValueError('No puedo garantizar una evidencia por documento con este top_k')
    # Si no reconozco un producto, conservo la búsqueda general y lo dejo registrado.
    groups=[]
    lexical_query=content_query(question)
    for doc in docs or [None]:
        ranked=index.search(lexical_query,len(index.chunks),doc) if lexical_query else []
        seen=set();unique=[]
        for hit in ranked:
            key=(hit['document_id'],hit['page_pdf'])
            if key not in seen:
                seen.add(key);unique.append(hit)
        groups.append(unique)
    result=[]
    depth=0
    while len(result)<top_k and any(depth<len(g) for g in groups):
        for group in groups:
            if depth>=len(group):continue
            hit=group[depth];key=(hit['document_id'],hit['page_pdf'])
            page=pages.get(key)
            if page is None:raise ValueError('No encuentro la página de un fragmento recuperado')
            words=page['text'].split()
            result.append(dict(hit,text=' '.join(words[:max_words]),
                               context_kind='pagina_recuperada',parent_page_words=len(words),
                               context_truncated=len(words)>max_words))
            if len(result)==top_k:break
        depth+=1
    return result,{'documentos_detectados':docs,'seleccion':'explicita' if document_ids is not None else 'alias_en_pregunta',
                   'consulta_lexica':lexical_query,'version_recuperacion':'paginas_equilibradas_v2_consulta_contenido',
                   'sin_producto_reconocido':not docs,'paginas_contexto':len(result),
                   'paginas_truncadas':sum(x['context_truncated'] for x in result)}


def load_pages():
    return {(p['document_id'],p['page_pdf']):p for p in map(json.loads,(ROOT/'data/processed/paginas.jsonl').read_text().splitlines())}
