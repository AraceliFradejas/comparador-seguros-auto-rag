"""Reúno mi consulta y la comparación visual en dos pestañas."""
import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import pandas as pd
import streamlit as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from generacion import settings
from recuperacion import load_index
from recuperacion_mejorada import load_pages
from consulta_companias import prepare_queries,answer_job,PRODUCTS
from v4.criteria import catalog,propose,validate_question
from v4.rag_adapter import products,resources
from v4.orchestrator import compare,cache_key
from v4.schemas import ComparisonResult
from v4.comparison import rows,LABELS
from v4 import charts
from v4.export import csv_bytes,json_bytes,pdf_bytes
from v4.fixtures import example
from ui_v4.components import header,footer,evidence_panel
from ui_v4.comparison_table import traffic_table,brand_strip

st.set_page_config(page_title='Comparo seguros de auto · Araceli',page_icon='📚',layout='wide')
st.markdown('<style>'+(ROOT/'assets/styles_v4.css').read_text()+'</style>',unsafe_allow_html=True)
header()

@st.cache_resource
def cached_resources(fingerprint):return resources()

def draw(fig,key):
    if fig is not None:st.plotly_chart(fig,use_container_width=True,key=key)

def simple_query():
    st.subheader('Pregunto y leo la respuesta de cada compañía')
    st.write('Escribo mi pregunta y recibo las respuestas por separado, con sus fuentes.')
    st.html(brand_strip(products()))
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
            try:
                question=validate_question(question)
            except ValueError as exc:
                st.warning(str(exc))
                return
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
                with st.expander('Consulto las fuentes'):
                    sources=[s for s in row.get('sources',[]) if s['id'] in cited]
                    if not sources:st.caption('No he encontrado información suficiente para responder con seguridad.')
                    for source in sources:
                        st.markdown(f"**{source['id']} · página PDF {source.get('page_pdf')}**")
                        if source.get('reference'):st.caption('Mi referencia: '+source['reference'])
                        url=source.get('source_url')
                        if url and url.startswith('https://'):st.link_button('Abro el documento público',url)
        st.caption('He generado estas respuestas para la consulta mostrada. No las actualizo hasta que vuelva a pulsar el botón.')


TOPICS={
    'Asistencia en viaje':['asistencia_vehiculo','asistencia_personas','remolque','hotel'],
    'Vehículo de sustitución y movilidad':['sustitucion','taxi','hotel'],
    'Robo':['robo_total','robo_parcial','accesorios'],
    'Coche eléctrico':['bateria','cable','recarga'],
    'Daños propios y franquicia':['franquicia','vandalismo'],
    'Otras coberturas':['incendio','lunas','conductor','defensa'],
}

def comparison_view():
    st.subheader('Comparo un tema entre las compañías')
    st.write('Elijo un tema y genero una tabla con las coberturas, sus condiciones y varios gráficos. ')
    topic=st.selectbox('Tema que quiero comparar',list(TOPICS),key='v4_topic')
    question=st.text_input('Mi pregunta sobre este tema',placeholder='Por ejemplo: ¿Qué cubre la asistencia en viaje?',key='v4_question')
    all_products=products();all_criteria=catalog();labels={p.product_id:p.label for p in all_products}
    selected=st.multiselect('Compañías y productos',[p.product_id for p in all_products],default=[p.product_id for p in all_products],format_func=labels.get,key='v4_products')
    st.caption('Comparo los productos documentados, que pueden tener modalidades distintas. Las condiciones y las diferencias se conservan en el resultado.')
    with st.expander('Personalizo las coberturas y modalidades · opcional'):
        ids=st.multiselect('Coberturas del tema',[c.criterion_id for c in all_criteria],default=TOPICS[topic],format_func=lambda x:next(c.label for c in all_criteria if c.criterion_id==x),max_selections=8,key='criteria_'+topic)
        st.caption('Reviso las coberturas seleccionadas antes de generar la tabla. Puedo dejar la modalidad sin concretar; no se asume equivalencia entre productos.')
        chosen=[]
        for product in all_products:
            if product.product_id in selected:
                modality=st.selectbox('Modalidad · '+product.label,['sin_concretar','todo_riesgo','terceros','terceros_ampliado','estandar','completa','garantia_opcional'],format_func=lambda x:x.replace('_',' ').capitalize(),key='mod_'+product.product_id)
                chosen.append(product.model_copy(update={'modality_id':modality}))
    st.caption('Al generar la tabla utilizo API. Los gráficos reutilizan el resultado sin nuevas llamadas.')
    if st.button('Genero la tabla y los gráficos',type='primary',key='v4_submit',disabled=not (chosen and ids)):
        try:
            q=validate_question(question.strip() or '¿Qué coberturas de seguros de auto se describen sobre '+topic.lower()+'?')
            cfg=settings();criteria=[c for c in all_criteria if c.criterion_id in ids]
            index,pages,version=cached_resources((ROOT/'deployment/corpus_manifest.json').read_text())
            key=cache_key(q,chosen,criteria,version,cfg,'auto')
            cache=st.session_state.setdefault('v4_cache',{})
            if key in cache:
                result=ComparisonResult.model_validate_json(cache[key])
                st.info('Recupero esta comparación sin nuevas llamadas a la API.')
            else:
                remaining=96-st.session_state.get('v4_calls',0)
                if remaining<=0:raise ValueError('He agotado el límite de consultas de esta sesión.')
                from v4.llm_adapter import Policy
                with st.spinner('Consulto los documentos y preparo la comparación…'):
                    result=compare(q,chosen,criteria,index,pages,version,cfg,mode='auto',policy=Policy(max_calls=min(24,remaining)))
                st.session_state['v4_calls']=st.session_state.get('v4_calls',0)+sum('attempt' in m for m in result.provider_metadata)
                cache[key]=result.model_dump_json()
            st.session_state['v4_snapshot']=result
            st.session_state['v4_result_topic']=topic
        except (ValueError,OSError):
            st.error('No he podido generar la comparación. Reviso mi pregunta, la configuración y los documentos disponibles.')
    result=st.session_state.get('v4_snapshot')
    if result is None:
        st.info('La tabla y los gráficos aparecerán aquí al generar mi primera comparación.')
        return
    st.divider()
    st.markdown('**Comparación guardada:** '+result.question)
    if st.session_state.get('v4_result_topic')!=topic and not result.mode.startswith('SINT'):
        st.info('Estoy viendo la comparación anterior. Para comparar el tema seleccionado, vuelvo a generar la tabla.')
    if result.mode.startswith('SINT'):st.warning('Ejemplo ficticio A/B/C: estos datos no representan coberturas de aseguradoras reales.')
    if result.errors:st.warning('Algunas respuestas tienen incidencias. Las identifico en la tabla; un fallo técnico no significa que la cobertura esté excluida.')
    data=pd.DataFrame(rows(result))
    st.html(traffic_table(result))
    st.caption('🟢 Sí, incluido · 🟠 Con condiciones u opcional · 🔴 No incluido expresamente · ⚪ Por confirmar. El semáforo refleja los documentos, no una contratación individual. Los detalles de cada respuesta aparecen debajo.')
    with st.expander('Leo las condiciones y la explicación de cada respuesta'):
        st.dataframe(data[['producto','criterio','estado_texto','valor','unidad','condiciones','exclusiones','explicacion']].rename(columns={'producto':'Producto','criterio':'Cobertura','estado_texto':'Resultado','valor':'Valor','unidad':'Unidad','condiciones':'Condiciones','exclusiones':'Exclusiones','explicacion':'Explicación'}),hide_index=True,use_container_width=True)
    st.subheader('La comparación en gráficos')
    st.caption('Todos los gráficos utilizan esta misma tabla y se actualizan sin nuevas llamadas a la API.')
    with st.container(border=True):
        st.markdown('**Mapa de coberturas**')
        st.caption('Comparo el estado de cada cobertura entre los productos, conservando las condiciones y los datos pendientes.')
        draw(charts.build_heatmap_figure(result),'heatmap')
    with st.container(border=True):
        st.markdown('**Resumen de coberturas por compañía**')
        draw(charts.build_states_figure(result),'states')
    quantitative=[c for c in result.criteria if c.direction!='presence']
    if quantitative:
        with st.container(border=True):
            st.markdown('**Límites y cantidades documentadas**')
            cid=st.selectbox('Cantidad que comparo',[c.criterion_id for c in quantitative],format_func=lambda x:next(c.label for c in quantitative if c.criterion_id==x))
            draw(charts.build_quantitative_figure(result,criterion_id=cid),'quantity')

    evidence_panel(result)
    st.download_button('Descargo la tabla CSV',csv_bytes(result),'comparacion_v4.csv','text/csv')
    with st.expander('Guardo los datos o el informe de esta comparación'):
        st.download_button('Descargo los datos JSON',json_bytes(result),'comparacion_v4.json','application/json')
        if st.button('Preparo el informe PDF',key='v4_pdf'):
            st.session_state['v4_pdf_bytes']=(result.query_id,pdf_bytes(result))
        pdf=st.session_state.get('v4_pdf_bytes')
        if pdf and pdf[0]==result.query_id:st.download_button('Descargo el informe PDF',pdf[1],'comparacion_v4.pdf','application/pdf')

consulta,comparativa=st.tabs(['1 · Mi consulta','2 · Comparativa visual'])
with consulta:simple_query()
with comparativa:comparison_view()
with st.expander('Sobre mi proyecto y ejemplo de funcionamiento'):
    st.write('Soy Araceli Fradejas Muñoz. Conecto mi experiencia de más de 27 años en seguros con un proyecto académico de Data Science con IA. Utilizo documentación pública y declaro la asistencia de IA en el desarrollo.')
    if st.button('Consulto la comparación de hotel registrada',key='v4_registered'):
        st.session_state['v4_snapshot']=ComparisonResult.model_validate_json((ROOT/'evaluation/v4/demostracion_hotel_cobertura.json').read_text())
        st.session_state['v4_result_topic']='Asistencia en viaje'
        st.rerun()
    st.caption('La comparación registrada procede de una ejecución con OpenAI del 6 de diciembre de 2026. La cargo sin nuevas llamadas; no es una consulta en directo.')
    if st.button('Cargo un ejemplo ficticio sin usar API',key='v4_fixture'):
        st.session_state['v4_snapshot']=example()
        st.session_state['v4_result_topic']='Ejemplo ficticio'
        st.rerun()
    st.caption('El ejemplo utiliza productos A/B/C inventados. Lo consulto en «Comparativa visual». Los protocolos y resultados técnicos se conservan en la documentación del proyecto.')
footer()
