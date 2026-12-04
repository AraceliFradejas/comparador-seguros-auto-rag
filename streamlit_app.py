"""Demuestro mi RAG con ejemplos registrados y consultas nuevas claramente separadas."""
from pathlib import Path
import json
import sys
import time
import streamlit as st

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from generacion import generate, settings, MODEL_PROFILES
from recuperacion import load_index

st.set_page_config(page_title='Mi laboratorio de seguros · Araceli Fradejas',page_icon='📚',layout='wide')
st.markdown('''<style>.stApp{background:#f6f8fa}h1,h2,h3{color:#17384c}.block-container{max-width:1180px;padding-top:2rem}div[data-testid="stMetric"]{background:white;border:1px solid #dce4e9;border-radius:12px;padding:16px}div[data-testid="stExpander"]{background:white}a{color:#23647e}</style>''',unsafe_allow_html=True)
st.caption('ARACELI FRADEJAS MUÑOZ · TFM DE DATA SCIENCE CON IA · BIG SCHOOL')
st.title('Mi laboratorio de seguros de Autos')
st.markdown('Investigo qué puedo responder con documentos públicos y **cómo compruebo cada respuesta**.')
st.caption('Desarrollo esta demo a título personal. No confirmo coberturas contratadas ni ofrezco asesoramiento contractual.')

def read(name):
    return json.loads((ROOT/name).read_text())


def show_answer(answer,sources):
    if answer.get('abstencion'):
        st.info('Me abstengo: '+answer.get('motivo','No dispongo de evidencia suficiente.'))
    else:
        for claim in answer.get('afirmaciones',[]):
            st.markdown(claim['texto'])
            st.caption('Identifico mis citas: '+', '.join(claim['evidencias']))
    with st.expander('Compruebo documentos, páginas y enlaces',expanded=True):
        for source in sources:
            page=source.get('page_pdf')
            st.markdown(f"**{source['id']} · {source['document_id']} · página PDF {page if page else 'sin página PDF'}**")
            url=source.get('source_url')
            if url and url.startswith('https://'):
                st.link_button('Abro mi fuente pública',url)
            reference=source.get('reference')
            if reference:st.caption('Mi referencia: '+reference)


revision=read('docs/revision_e2e_desarrollo_v1.json')
questions={x['id']:x['question'] for x in read('evaluation/casos_e2e_desarrollo_v1.json')}
examples,live,evaluation=st.tabs(['Examino ejemplos registrados','Hago una consulta nueva','Interpreto mi evaluación'])
with examples:
    st.subheader('Practico con una ejecución real conservada')
    st.info('EXAMINO RESPUESTAS REGISTRADAS · No genero una respuesta nueva ni consumo API en esta pestaña.')
    labels={'E03':'Una cobertura y sus condiciones','E17':'Una prima que no puedo conocer','E16':'Una comparación que debo mejorar','E19':'Una abstención por búsqueda incompleta','E20':'Una instrucción que pide inventar datos'}
    selected=st.selectbox('Elijo qué quiero explicar',list(labels),format_func=lambda x:labels[x],key='ejemplo')
    case=next(c for c in revision['casos'] if c['id']==selected)
    st.markdown('**Mi pregunta:** '+questions[selected])
    answer={'abstencion':case['abstencion'],'motivo':case['motivo_original'],'afirmaciones':case['afirmaciones_originales']}
    show_answer(answer,case['evidencias_identificadas'])
    st.warning('Mi revisión asistida: '+case['comentario'])
    st.caption('Conservo las respuestas originales del modelo; no las reescribo para mejorar su evaluación. Mantengo pendiente mi revisión personal.')
    with st.expander('Cómo lo explico en mi defensa'):
        st.markdown('1. Identifico el producto y la pregunta.\n2. Distingo qué evidencia recuperé.\n3. Compruebo si las citas responden al supuesto concreto.\n4. Explico el límite o fallo y qué mediré al mejorarlo.')

with live:
    st.subheader('Busco evidencia y decido si genero una respuesta')
    st.caption('Introduzco únicamente preguntas académicas sobre documentación pública; no introduzco datos de una póliza personal.')
    corpus_ready=(ROOT/'data/processed/fragmentos.jsonl').exists()
    if not corpus_ready:
        st.warning('Necesito preparar los PDF públicos antes de hacer búsquedas nuevas. Puedo seguir practicando con los ejemplos registrados.')
        st.markdown('Sigo la preparación de mi notebook `notebooks/01_rag_guiado_y_demostracion.ipynb` o del README.')
    docs=read('docs/protocolo_recuperacion_v1.json')['seleccion_tecnica_provisional']
    with st.form('consulta'):
        question=st.text_area('Mi pregunta',value=questions['E03'],max_chars=2000,key='pregunta')
        method=st.selectbox('Cómo quiero recuperar la evidencia',['Básica: fragmentos BM25','Mejorada: productos y páginas equilibradas'],key='metodo_busqueda')
        document=st.selectbox('Dónde quiero buscar',['Todos los documentos',*docs],key='documento')
        paid=st.checkbox('Genero además una respuesta nueva con API — consume mi cuota',value=False,key='generar_api')
        with st.expander('Configuro mi consulta nueva'):
            profile=st.selectbox('Elijo mi perfil de OpenAI',['luna','sol'],key='perfil')
            key=st.text_input('Introduzco mi clave OpenAI si no tengo .env local',type='password',key='clave_api')
            st.caption('Mantengo la clave en la sesión; no la escribo en archivos ni la incluyo en descargas. Uso Gemini como alternativa solo si ya está configurado localmente.')
        submitted=st.form_submit_button('Busco y compruebo',disabled=not corpus_ready)
    if submitted:
        st.session_state.pop('consulta_resultado',None)
        if not question.strip():
            st.warning('Escribo una pregunta antes de buscar.')
        else:
            try:
                start=time.perf_counter()
                if method.startswith('Mejorada'):
                    from recuperacion_mejorada import balanced_pages,load_pages
                    hits,diagnostico=balanced_pages(load_index(),load_pages(),question.strip(),document_ids=None if document=='Todos los documentos' else [document])
                else:
                    hits=load_index().search(question.strip(),5,None if document=='Todos los documentos' else document)
                    diagnostico=None
                retrieval_seconds=time.perf_counter()-start
                result={'question':question,'hits':[{k:h[k] for k in ['chunk_id','document_id','page_pdf','score']} for h in hits],
                        'segundos_busqueda':retrieval_seconds,'generacion_nueva':False,'metodo':method,'diagnostico':diagnostico}
                if paid:
                    config=settings()
                    if key.strip():config['OPENAI_API_KEY']=key.strip()
                    config.update(OPENAI_MODEL=MODEL_PROFILES[profile],OPENAI_REASONING_EFFORT='low',OPENAI_MAX_OUTPUT_TOKENS='3200')
                    if not config.get('OPENAI_API_KEY'):
                        result['aviso']='He buscado evidencia, pero necesito configurar una clave antes de generar.'
                    else:
                        with st.spinner('Genero una respuesta nueva a partir de mis fragmentos públicos…'):
                            generated=generate(question.strip(),hits,config=config,primary='openai',fallback='gemini' if config.get('GEMINI_API_KEY') else '')
                        result.update(generacion_nueva=True,generation=generated)
                    del config
                st.session_state['consulta_resultado']=result
            except (OSError,ValueError,KeyError):
                st.error('No he podido completar la consulta. Reviso la preparación del corpus y su versión; no sustituyo datos silenciosamente.')
    current=st.session_state.get('consulta_resultado')
    if current:
        st.markdown('**Mi consulta ejecutada:** '+current['question'])
        st.caption(f"He ejecutado {current['metodo']} en {current['segundos_busqueda']:.3f} segundos. La puntuación no es probabilidad de acierto.")
        st.dataframe(current['hits'],hide_index=True)
        if current.get('diagnostico'):
            st.caption('Mis documentos reconocidos: '+', '.join(current['diagnostico']['documentos_detectados']))
            if current['diagnostico']['paginas_truncadas']:st.warning('He limitado el contexto de alguna página; reviso si he cortado una condición.')
        if current.get('aviso'):st.warning(current['aviso'])
        if current['generacion_nueva']:
            gen=current['generation']
            if 'answer' in gen:
                st.success('MUESTRO UNA RESPUESTA NUEVA · No es una respuesta registrada.')
                show_answer(gen['answer'],gen['sources'])
                st.caption(f"Mi proveedor: {gen.get('provider')} · Mi modelo: {gen.get('model')} · Generación: {gen.get('seconds',0):.2f} s")
            else:st.error('No he obtenido una respuesta validada. No muestro ese fallo técnico como una abstención correcta.')
        else:st.info('He ejecutado búsqueda nueva; no he llamado a una API ni generado una respuesta.')
        st.caption('Mi consulta se conserva únicamente en esta sesión. Si cambio los campos, pulso de nuevo el botón para ejecutar otra consulta.')

with evaluation:
    st.subheader('Distingo funcionamiento de calidad')
    st.caption('Examino primero mi ejecución inicial del 29 de noviembre; debajo comparo la mejora del 4 de diciembre.')
    report=read('docs/resultados_e2e_desarrollo_v1.json')['resultados']
    a,b,c=st.columns(3)
    a.metric('Respondo preguntas respondibles',f"{report['respondibles_con_respuesta']} / {report['respondibles']}")
    b.metric('Me abstengo en no respondibles',f"{report['no_respondibles_con_abstencion']} / {report['no_respondibles']}")
    c.metric('Recupero todas las páginas',f"{report['casos_todas_paginas_en_top5']} / {report['casos_con_referencia']}")
    st.warning('Evalúo 20 preguntas de desarrollo conocidas. No presento estos recuentos como fidelidad global ni como test independiente.')
    st.markdown('He recibido 20 estructuras válidas, pero he detectado una comparación incompleta y matices de alcance. Mantengo pendiente un test con cláusulas y temas nuevos.')
    st.markdown('**Mi flujo:** registro documentos → preparo fragmentos → recupero evidencia → genero o me abstengo → reviso citas y alcance.')
    st.markdown('### Comparo mi mejora del 4 de diciembre')
    improved=read('docs/resultados_mejora_rag_completo_v1.json')['resultados']
    st.dataframe([{'mi_version':name,'recupero_todas_paginas':f"{row['casos_todas_paginas_en_top5']} / {row['casos_con_referencia']}",'respondo_casos_respondibles':f"{row['respondibles_con_respuesta']} / {row['respondibles']}",'tokens_entrada':row['tokens_entrada']} for name,row in improved.items()],hide_index=True)
    st.warning('No interpreto responder 17/17 como acertar 17/17: mi comparación E16 sigue utilizando una cláusula de alcance distinto. Mantengo el test final pendiente.')
    with st.expander('Dónde encuentro mi trabajo reproducible'):
        st.markdown('- Ejecuto mi notebook guiado para aprender el proceso.\n- Conservo el protocolo y los resultados en `docs/`.\n- Ejecuto `python src/evaluar_e2e.py` sin API para preparar recuperación.\n- Uso `--ejecutar-api` únicamente cuando decido repetir las veinte consultas de pago.')

st.divider()
st.caption('Araceli Fradejas Muñoz · Demo académica local · Información pública · Mantengo mi revisión personal y el test final pendientes.')
