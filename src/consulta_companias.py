"""Organizo una pregunta en respuestas separadas por los productos públicos de mi corpus."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import re
import unicodedata
from generacion import generate
from recuperacion import tokens
from recuperacion_mejorada import balanced_pages,detect_documents,ALIASES

PRODUCTS=[
    ('Mutua Madrileña · Todo Riesgo',['mutua_todo_riesgo']),
    ('MAPFRE · ME000Q',['mapfre_corporativo_0900ab44c391e066']),
    ('Allianz · Auto',['allianz_auto']),
    ('Direct (AXA) · Mi Coche',['axa_direct_mi_coche']),
    ('Génesis (Generali) · Auto',['generali_genesis_auto_enero2026']),
    ('Línea Directa · Generales y complementarias',['linea_directa_generales','linea_directa_complementarias']),
]


def product_question(question,label):
    """Separo el ámbito de producto del enunciado de comparación, sin cambiar sus cifras."""
    text=''.join(c for c in unicodedata.normalize('NFKD',question) if not unicodedata.combining(c))
    aliases=[a for values in ALIASES.values() for a in values]
    aliases+=['linea directa','mapfre me000q','axa','generali']
    for alias in sorted(set(aliases),key=len,reverse=True):
        text=re.sub(r'(?<!\w)'+re.escape(alias)+r'(?!\w)','',text,flags=re.IGNORECASE)
    text=re.sub(r'\bcompar(?:a|ar|acion)\b','consulta',text,flags=re.IGNORECASE)
    text=re.sub(r'\b(?:ambos|ambas)\s+(?:documentos|productos|companias)\b','este producto',text,flags=re.IGNORECASE)
    text=re.sub(r'\s+',' ',text).strip()
    return ('Consulto exclusivamente '+label+'. Mi cuestión documental es: '+text+
            '\nIndico la respuesta y conservo las condiciones, excepciones y remisiones de la misma cláusula que limitan su alcance. No describo otras compañías.')


def select_products(question):
    docs=set(detect_documents(question));text=' '.join(tokens(question))
    # Si el usuario menciona un grupo, consulto exclusivamente el producto disponible y lo identifico.
    if re.search(r'\baxa\b',text):docs.add('axa_direct_mi_coche')
    if re.search(r'\bgenerali\b',text):docs.add('generali_genesis_auto_enero2026')
    return [(label,[d for d in ids if d in docs]) for label,ids in PRODUCTS if docs.intersection(ids)] if docs else PRODUCTS


def prepare_queries(index,pages,question):
    if not question.strip():raise ValueError('Necesito una pregunta')
    jobs=[]
    for label,docs in select_products(question):
        hits,diagnostic=balanced_pages(index,pages,question,document_ids=docs)
        scoped=product_question(question,label)
        jobs.append({'producto':label,'documentos':docs,'pregunta_acotada':scoped,'hits':hits,'diagnostico':diagnostic})
    return jobs


def answer_job(job,config,caller=generate):
    scoped_config=dict(config,RAG_PRODUCT_SCOPE=job['producto'])
    result=caller(job['pregunta_acotada'],job['hits'],config=scoped_config,primary=config.get('LLM_PRIMARY','openai'),
                  fallback=config.get('LLM_FALLBACK','gemini') if config.get('GEMINI_API_KEY') else '')
    return {'producto':job['producto'],'documentos':job['documentos'],**result}
