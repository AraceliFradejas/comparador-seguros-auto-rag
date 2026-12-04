"""Respondo a una pregunta mostrando por separado cada producto documentado."""
from pathlib import Path
import sys
from concurrent.futures import ThreadPoolExecutor,as_completed
import streamlit as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from recuperacion import load_index
from recuperacion_mejorada import load_pages
from generacion import settings
from consulta_companias import prepare_queries,answer_job,PRODUCTS

st.set_page_config(page_title='Mi comparador de seguros · Araceli Fradejas',page_icon='📚',layout='wide')
st.markdown('''<style>.block-container{max-width:1000px;padding-top:4.5rem}div[data-testid="stExpander"]{background:var(--secondary-background-color)}</style>''',unsafe_allow_html=True)
st.caption('ARACELI FRADEJAS MUÑOZ · TFM DE DATA SCIENCE CON IA')
st.title('Comparo seguros de Autos')
st.write('Pregunto sobre una cobertura y consulto qué recoge la documentación de cada compañía.')
ready=(ROOT/'data/processed/fragmentos.jsonl').exists() and (ROOT/'data/processed/paginas.jsonl').exists()
with st.form('pregunta_sencilla'):
    question=st.text_area('Mi pregunta',placeholder='Por ejemplo: ¿Qué cubre la asistencia si mi coche eléctrico se queda sin batería?',height=110,max_chars=2000,key='pregunta_simple')
    submitted=st.form_submit_button('Consulto las compañías',type='primary',disabled=not ready)
st.caption('Si menciono compañías concretas, consulto esas; si no, consulto los seis productos disponibles. Al pulsar genero respuestas nuevas y consumo API. No introduzco datos personales.')
if not ready:
    st.info('Necesito preparar los documentos públicos para responder preguntas nuevas. Sigo las instrucciones del notebook RAG.')
if submitted:
    st.session_state.pop('comparacion_simple',None)
    if not question.strip():
        st.warning('Escribo una pregunta para consultar.')
    else:
        config=settings()
        primary=config.get('LLM_PRIMARY','openai')
        if not config.get('OPENAI_API_KEY' if primary=='openai' else 'GEMINI_API_KEY'):
            st.error('Necesito configurar mi clave API en el archivo .env local. No la escribo en la pregunta.')
        else:
            try:
                jobs=prepare_queries(load_index(),load_pages(),question.strip())
                results=[]
                with st.spinner('Consulto la documentación de cada producto…'):
                    with ThreadPoolExecutor(max_workers=2) as pool:
                        for future in as_completed([pool.submit(answer_job,job,config) for job in jobs]):
                            results.append(future.result())
                order={label:i for i,(label,_) in enumerate(PRODUCTS)}
                results.sort(key=lambda r:order[r['producto']])
                st.session_state['comparacion_simple']={'pregunta':question.strip(),'resultados':results}
            except (OSError,ValueError,KeyError):
                st.error('No he podido completar la consulta. Reviso mi configuración y las versiones de los documentos.')
            finally:
                del config
current=st.session_state.get('comparacion_simple')
if current:
    st.divider()
    st.markdown('**Mi consulta:** '+current['pregunta'])
    for row in current['resultados']:
        with st.container(border=True):
            st.subheader(row['producto'])
            answer=row.get('answer')
            if answer is None:
                st.error('No he obtenido una respuesta validada para este producto. Este fallo técnico no significa que la cobertura no exista.')
                continue
            if answer['abstencion']:
                st.info('No puedo confirmarlo con las evidencias recuperadas. '+answer['motivo'])
            else:
                for claim in answer['afirmaciones']:
                    st.markdown(claim['texto'])
            cited={i for claim in answer['afirmaciones'] for i in claim['evidencias']}
            with st.expander('Veo las fuentes de esta respuesta'):
                sources=[s for s in row.get('sources',[]) if s['id'] in cited]
                if not sources:st.caption('No atribuyo una cobertura a una fuente cuando me abstengo.')
                for source in sources:
                    st.markdown(f"**{source['id']} · página PDF {source.get('page_pdf')}**")
                    if source.get('reference'):st.caption('Mi referencia: '+source['reference'])
                    url=source.get('source_url')
                    if url and url.startswith('https://'):st.link_button('Abro el documento público',url)
    st.caption('He generado estas respuestas para la consulta mostrada. No las actualizo hasta que vuelva a pulsar el botón.')
st.divider()
st.caption('Comparo los productos y versiones incluidos en mi corpus; sus modalidades pueden ser distintas. No confirmo garantías contratadas ni sustituyo las condiciones particulares. Reviso siempre el alcance de las citas.')
with st.expander('Cómo preparo mi defensa'):
    st.write('Conservo el notebook paso a paso y la demo detallada de evaluación. Puedo abrir esta última con:')
    st.code('python -m streamlit run demo_detallada.py --server.address 127.0.0.1 --server.port 8502',language='bash')
