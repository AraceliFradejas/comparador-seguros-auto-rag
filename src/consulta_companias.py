"""Organizo una pregunta en respuestas separadas por los productos públicos de mi corpus."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import re
from generacion import generate
from recuperacion import tokens
from recuperacion_mejorada import balanced_pages,detect_documents

PRODUCTS=[
    ('Mutua Madrileña · Todo Riesgo',['mutua_todo_riesgo']),
    ('MAPFRE · ME000Q',['mapfre_corporativo_0900ab44c391e066']),
    ('Allianz · Auto',['allianz_auto']),
    ('Direct (AXA) · Mi Coche',['axa_direct_mi_coche']),
    ('Génesis (Generali) · Auto',['generali_genesis_auto_enero2026']),
    ('Línea Directa · Generales y complementarias',['linea_directa_generales','linea_directa_complementarias']),
]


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
        scoped=('Respondo exclusivamente para el producto '+label+'. Si la pregunta solicita comparar compañías, '
                'explico solo el caso de este producto, sin inventar el de las otras. Mantengo las condiciones y límites '
                'de la prestación preguntada y no la sustituyo por otra similar. Las otras compañías se consultan por separado: '
                'no comento su ausencia ni las incluyo en esta respuesta. Pregunta: '+question)
        jobs.append({'producto':label,'documentos':docs,'pregunta_acotada':scoped,'hits':hits,'diagnostico':diagnostic})
    return jobs


def answer_job(job,config,caller=generate):
    result=caller(job['pregunta_acotada'],job['hits'],config=config,primary=config.get('LLM_PRIMARY','openai'),
                  fallback=config.get('LLM_FALLBACK','gemini') if config.get('GEMINI_API_KEY') else '')
    return {'producto':job['producto'],'documentos':job['documentos'],**result}
