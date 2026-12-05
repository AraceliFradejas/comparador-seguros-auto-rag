"""Organizo una pregunta en respuestas separadas por los productos públicos de mi corpus."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import re
import json
import unicodedata
from generacion import generate
from recuperacion_distancias import distance_question,distance_pages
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
        if distance_question(question):
            hits,diagnostic=distance_pages(index,pages,question,docs)
        else:
            hits,diagnostic=balanced_pages(index,pages,question,document_ids=docs)
        scoped=product_question(question,label)
        jobs.append({'producto':label,'documentos':docs,'pregunta_acotada':scoped,'hits':hits,'diagnostico':diagnostic})
    return jobs


def answer_job(job,config,caller=generate):
    scoped_config=dict(config,RAG_PRODUCT_SCOPE=job['producto'])
    verified=job.get('diagnostico',{}).get('version_recuperacion')=='v3_distancias_clausulas_relacionadas'
    if verified: scoped_config['RAG_POLICY_VERSION']='v2_distancias'
    def request(question):
        return caller(question,job['hits'],config=scoped_config,primary=config.get('LLM_PRIMARY','openai'),
                      fallback=config.get('LLM_FALLBACK','gemini') if config.get('GEMINI_API_KEY') else '')
    from validacion_citas import minimum_distances,distances
    required=minimum_distances([h['text'] for h in job['hits']]) if verified else set()
    def completeness(result):
        answer=result.get('answer')
        if verified and answer and not answer['abstencion']:
            described=distances(' '.join(c['texto'] for c in answer['afirmaciones']))
            result=dict(result,umbrales_contexto=sorted(required),umbrales_no_resumidos=sorted(required-described))
        return result
    def checked_request(question):
        result=completeness(request(question))
        codes={'ancla_invalida','ancla_no_literal','cita_sin_ancla','distancia_sin_ancla','apoyos_ausentes','umbrales_sin_describir'}
        statuses={a.get('status') for a in result.get('attempts',[])}
        if verified and 'error' in result and statuses & codes:
            rejected=result
            payload=json.dumps(result.get('validation_rejections',[]),ensure_ascii=False)
            result=completeness(request(question+'\nMi comprobación local ha rechazado el borrador por '+', '.join(sorted(statuses & codes))+
                           '. Corrijo una sola vez: copio las citas literalmente de cada evidencia, asocio todos y solo los identificadores apoyados y no añado distancias sin ancla. '+
                           'Contrasto también estos candidatos de umbral detectados en el contexto, sin atribuirlos a otra prestación: '+', '.join(sorted(required))+'. '+
                           'Reviso estas salidas rechazadas como borradores, no como fuentes: '+payload))
            result=dict(result,reparacion_local=rejected)
        return result
    result=checked_request(job['pregunta_acotada'])
    if verified and 'answer' in result and not result['answer']['abstencion']:
        draft=result
        focused=('Me ciño al kilometraje de inicio de la asistencia: vehículo, personas, islas, modalidades y requisitos específicos de traslado por robo u hotel. '
                 'Respondo con un máximo de seis afirmaciones breves. No desarrollo radios de remolque, elección de taller, recambios, llaves, importes, duraciones ni incompatibilidades de otras prestaciones. '
                 'Esos datos no cambian el inicio general; no los incluyo por aparecer en páginas cercanas. '
                 'Conservo las excepciones expresas de los umbrales que sí describo. ')
        if not re.search(r'\b(?:desde|inicio|empieza|comienza)\b',' '.join(tokens(job['pregunta_acotada']))):
            focused=('Respondo a la prestación y distancia concretas de la pregunta con un máximo de seis afirmaciones breves. '
                     'No sustituyo esa prestación por otras garantías de traslado ni añado el ámbito general o las reglas de otras modalidades si no resuelven lo preguntado. '
                     'Distingo proximidad al destino, coste del traslado y radio de remolque. Conservo medios, requisitos y condiciones de la prestación solicitada. ')
        review_question=(job['pregunta_acotada']+
            '\nReviso críticamente el siguiente borrador, que no es una fuente. Devuelvo la respuesta final corregida, con el mismo esquema y anclas literales. '+
            'Compruebo cada remisión a artículos, cada umbral y cada excepción frente a las evidencias originales. No confirmo una frase por el mero hecho de tener cita. '+
            'Si la regla dice artículos X e Y no añado otro apartado. Elimino afirmaciones no respaldadas y conservo todas las distancias relevantes para vehículo y personas. '+
            'Contrasto todos estos candidatos de distancia localizados en las fuentes: '+', '.join(sorted(required))+'. '+
            'Selecciono únicamente los umbrales de la prestación preguntada; separo los correspondientes a otras prestaciones. '+
            'No utilizo una regla de asistencia sanitaria urgente como si fuera el ámbito de toda asistencia a personas. '+
            focused+
            'No omito condiciones de modalidades diferentes. Si no puedo responder con respaldo suficiente, me abstengo. Borrador: '+json.dumps(draft['answer'],ensure_ascii=False))
        scoped_config=dict(scoped_config,OPENAI_MODEL=config.get('OPENAI_REVIEW_MODEL','gpt-6.2-sol'),OPENAI_REASONING_EFFORT='low',OPENAI_MAX_OUTPUT_TOKENS='6000')
        result=checked_request(review_question)
        result=dict(result,borrador=draft,revision='Sol revisa el mismo contexto y las anclas; no es evaluador independiente')
    return {'producto':job['producto'],'documentos':job['documentos'],**result}
