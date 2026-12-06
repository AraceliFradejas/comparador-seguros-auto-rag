"""Demuestro comparación documental y decisión explicable; conservo mis entrypoints anteriores."""
import json,sys
from pathlib import Path
import streamlit as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from generacion import settings
from v4.criteria import catalog,propose,validate_question
from v4.rag_adapter import products,resources
from v4.orchestrator import compare,cache_key
from v4.schemas import Preference,ComparisonResult
from v4.scoring import recommend
from v4.comparison import rows,pros_cons
from v4 import charts
from v4.export import csv_bytes,json_bytes,pdf_bytes
from v4.fixtures import example
from ui_v4.components import header,footer,evidence_panel

st.set_page_config(page_title='Mi comparador explicable V4 · Araceli',page_icon='📊',layout='wide')
st.markdown('<style>'+(ROOT/'assets/styles_v4.css').read_text()+'</style>',unsafe_allow_html=True)
header()
view=st.radio('Mi recorrido',['Inicio','Consulta inteligente','Comparador','Mi recomendación','Laboratorio Data Science','Sobre el proyecto'],horizontal=True,key='v4_view')

@st.cache_resource
def cached_resources(fingerprint):return resources()

def current():return st.session_state.get('v4_snapshot')

def draw(fig,key):
    if fig is not None:st.plotly_chart(fig,use_container_width=True,key=key)

if view=='Inicio':
    st.subheader('De la cláusula a una comparación que puedo explicar')
    st.write('Identifico producto, modalidad y edición. Comparo hechos, conservo condiciones y separo lo documentado de lo pendiente. Después exploro prioridades mediante un cálculo determinista.')
    meta=json.loads((ROOT/'docs/preparacion_corpus_v1.json').read_text())
    a,b,c=st.columns(3);a.metric('Productos documentados',len(products()));b.metric('Páginas del corpus base',meta['paginas_pdf']);c.metric('Fragmentos del corpus base',meta['fragmentos'])
    st.caption('Estos indicadores describen el corpus histórico, no una evaluación de V4.')
    if st.button('Exploro un ejemplo sintético sin API',key='v4_fixture'):
        st.session_state['v4_snapshot']=example()
        st.success('He cargado un ejemplo sintético A/B/C, sin aseguradoras reales ni métricas documentales.')
    st.info('No introduzco nombres, pólizas, teléfonos, cotizaciones o expedientes personales.')

elif view=='Consulta inteligente':
    question=st.text_area('Mi pregunta documental',max_chars=2000,key='v4_question',placeholder='¿Qué asistencia y opciones de hotel describen estos seguros de Autos?')
    all_products=products();all_criteria=catalog();labels={p.product_id:p.label for p in all_products}
    selected=st.multiselect('Productos que quiero comparar',[p.product_id for p in all_products],default=[p.product_id for p in all_products[:2]],format_func=labels.get,key='v4_products')
    # La modalidad forma parte de la identidad; el LLM no la elige silenciosamente.
    chosen=[]
    for product in all_products:
        if product.product_id in selected:
            modality=st.selectbox('Modalidad documental de '+product.label,['sin_concretar','todo_riesgo','terceros','terceros_ampliado','estandar','completa','garantia_opcional'],key='mod_'+product.product_id)
            chosen.append(product.model_copy(update={'modality_id':modality}))
            st.caption(product.version+' · La selección no acredita que el documento contenga esta modalidad; si no la puedo distinguir, no la puntúo como equivalente.')
    if st.button('Propongo criterios del catálogo',key='v4_propose'):
        st.session_state['v4_criteria']=[c.criterion_id for c in propose(question)]
    ids=st.multiselect('Confirmo y edito los criterios (máximo ocho)',[c.criterion_id for c in all_criteria],format_func=lambda x:next(c.label for c in all_criteria if c.criterion_id==x),key='v4_criteria',max_selections=8)
    mode=st.selectbox('Proveedor de extracción',['auto','openai','gemini'],key='v4_mode')
    confirmed=st.checkbox('He revisado los productos, modalidades y criterios de esta consulta',key='v4_confirm')
    st.caption('Al extraer consumo API. Puedo recalcular preferencias después sin nuevas llamadas. Límite local: 24 intentos por consulta, dos productos simultáneos, 96 intentos por sesión.')
    previous=current()
    if previous and question.strip()!=previous.question:st.warning('La pregunta editada difiere del resultado conservado. La comparación anterior sigue identificada con su pregunta original.')
    if st.button('Extraigo y comparo hechos documentales',key='v4_submit',disabled=not confirmed):
        try:
            q=validate_question(question)
            if not chosen or not ids:raise ValueError('Selecciono productos y criterios')
            if st.session_state.get('v4_calls',0)>=96:raise ValueError('He agotado el presupuesto de esta sesión')
            cfg=settings();criteria=[c for c in all_criteria if c.criterion_id in ids]
            fp=(ROOT/'deployment/corpus_manifest.json').read_text()
            index,pages,version=cached_resources(fp)
            key=cache_key(q,chosen,criteria,version,cfg,mode)
            cache=st.session_state.setdefault('v4_cache',{})
            if key in cache:
                result=ComparisonResult.model_validate_json(cache[key]);st.info('Recupero el snapshot de esta sesión sin API.')
            else:
                from v4.llm_adapter import Policy
                remaining=96-st.session_state.get('v4_calls',0)
                with st.spinner('Recupero y extraigo evidencias por producto…'):
                    result=compare(q,chosen,criteria,index,pages,version,cfg,mode=mode,policy=Policy(max_calls=min(24,remaining)))
                st.session_state['v4_calls']=st.session_state.get('v4_calls',0)+sum('attempt' in m for m in result.provider_metadata)
                cache[key]=result.model_dump_json()
            st.session_state['v4_snapshot']=result
            st.success('Conservo el resultado de esta consulta. Puedo abrir el comparador y sus fuentes.')
            if result.errors:st.warning('Hay celdas con incidencias; conservo los productos que sí han respondido.')
        except (ValueError,OSError):st.error('No he podido completar la comparación. Reviso pregunta, corpus, productos y configuración; no muestro trazas internas.')

elif view in {'Comparador','Mi recomendación'}:
    result=current()
    if result is None:st.info('Primero preparo una consulta o abro el ejemplo sintético desde Inicio.')
    else:
        st.caption('Modo: '+result.mode+' · Snapshot '+result.query_id[:12]+' · '+result.created_at)
        st.write('Mi pregunta: '+result.question)
        if result.mode.startswith('SINT'):st.warning('Todos los datos A/B/C de este ejemplo son sintéticos; no representan coberturas ni resultados del corpus.')
        prefs=[]
        with st.expander('Mis preferencias y requisitos',expanded=view=='Mi recomendación'):
            st.caption('Confirmo condiciones solo después de leerlas. Una garantía opcional no incluye una prima conocida. Las cantidades utilizan las escalas de utilidad del catálogo; puedo revisarlas en el laboratorio.')
            for criterion in result.criteria:
                a,b,c,d=st.columns([3,1,1,2])
                a.write(criterion.label)
                conditions=sorted({x for cell in result.cells if cell.criterion_id==criterion.criterion_id for x in cell.conditions})
                for condition in conditions:a.caption(condition)
                weight=b.slider('Peso '+criterion.label,0,5,3,key='weight_'+criterion.criterion_id)
                mandatory=c.checkbox('Obligatorio',key='mandatory_'+criterion.criterion_id)
                context=d.selectbox('Condiciones '+criterion.label,['Pendientes','Confirmo todas','No se cumplen'],key='context_'+criterion.criterion_id)
                optional=d.checkbox('Acepto contratación adicional si es opcional',key='optional_'+criterion.criterion_id)
                target=None
                if mandatory and criterion.direction!='presence':target=a.number_input('Umbral obligatorio '+str(criterion.unit),min_value=0.,key='target_'+criterion.criterion_id)
                prefs.append(Preference(criterion_id=criterion.criterion_id,weight=weight,mandatory=mandatory,target=target,context_confirmed={'Pendientes':None,'Confirmo todas':True,'No se cumplen':False}[context],accept_optional=optional))
        rec=recommend(result,prefs)
        st.session_state['v4_recommendation']=rec
        data=rows(result)
        if view=='Comparador':
            a,b,c,d=st.columns(4);a.metric('Productos',len(result.products));b.metric('Criterios',len(result.criteria));c.metric('Celdas con citas',sum(bool(x.evidence_ids) for x in result.cells));d.metric('Celdas pendientes o técnicas',sum(x.status.value in {'UNKNOWN','CONFLICTING','TECHNICAL_ERROR','NOT_COMPARABLE'} for x in result.cells))
            st.dataframe(data,use_container_width=True,hide_index=True)
            family=st.selectbox('Familia del mapa',['Todas']+sorted({c.family for c in result.criteria}))
            draw(charts.build_heatmap_figure(result,family=None if family=='Todas' else family),'heatmap')
            with st.expander('Otros gráficos y alternativa textual'):
                draw(charts.build_states_figure(result),'states');draw(charts.build_evidence_figure(result),'evidence')
                quantitative=[c for c in result.criteria if c.direction!='presence']
                if quantitative:
                    cid=st.selectbox('Límite cuantitativo',[c.criterion_id for c in quantitative])
                    draw(charts.build_quantitative_figure(result,criterion_id=cid),'quantity')
                    draw(charts.build_quantitative_figure(result,criterion_id=cid,dot=True),'dot')
                st.dataframe(data,hide_index=True)
            for p in result.products:
                with st.expander('Ventajas, limitaciones y pendientes: '+p.label):
                    for group,entries in pros_cons(result)[p.product_id].items():
                        st.markdown('**'+group.capitalize()+'**')
                        for item in entries:st.write(item['text']+'; '+', '.join(item['evidence_ids']))
        else:
            st.subheader('Mi resultado bajo estas prioridades')
            st.info(rec.explanation)
            if rec.winner:st.success('Ganador robusto del cálculo: '+next(p.label for p in result.products if p.product_id==rec.winner))
            st.caption('Los intervalos expresan información pendiente; no son intervalos estadísticos ni confianza probabilística. Las condiciones se confirman para esta simulación, no como contratación real.')
            draw(charts.build_ranking_figure(result,prefs),'rank');draw(charts.build_contributions_figure(result,prefs),'contributions')
            st.dataframe([r.model_dump(mode='json',exclude={'contributions'}) for r in rec.ranking],hide_index=True)
            cid=st.selectbox('Criterio para sensibilidad',[c.criterion_id for c in result.criteria])
            draw(charts.build_sensitivity_figure(result,prefs,cid),'sensitivity')
            pid=st.selectbox('Producto para tornado',[p.product_id for p in result.products])
            draw(charts.build_tornado_figure(result,prefs,pid),'tornado')
            radar=charts.build_radar_figure(result,prefs)
            if radar is None:st.caption('No dibujo un radar con utilidades incompletas, más de tres productos o menos de tres criterios.')
            else:draw(radar,'radar')
            quantitative=[c.criterion_id for c in result.criteria if c.direction!='presence']
            if len(quantitative)>=2:draw(charts.build_pareto_figure(result,prefs,*quantitative[:2]),'pareto')
        evidence_panel(result)
        st.download_button('Descargo CSV de la matriz',csv_bytes(result),'comparacion_v4.csv','text/csv')
        st.download_button('Descargo JSON del snapshot y mis prioridades',json_bytes(result,rec),'comparacion_v4.json','application/json')
        if st.button('Preparo el PDF del mismo snapshot',key='v4_pdf'):
            st.session_state['v4_pdf_bytes']=(result.query_id,rec.model_dump_json(),pdf_bytes(result,rec))
        pdf=st.session_state.get('v4_pdf_bytes')
        if pdf and pdf[:2]==(result.query_id,rec.model_dump_json()):st.download_button('Descargo mi informe PDF',pdf[2],'comparacion_v4.pdf','application/pdf')

elif view=='Laboratorio Data Science':
    st.subheader('Mis experimentos y sus límites')
    st.write('Distingo pruebas de código con fixtures sintéticas, evaluación documental y llamadas reales. Los resultados históricos V1–V3 conservan sus propios conjuntos y no constituyen una métrica de V4.')
    st.dataframe([c.model_dump(mode='json') for c in catalog()],hide_index=True)
    report=ROOT/'docs/v4/resultados_offline.json'
    if report.exists():st.json(json.loads(report.read_text()))
    else:st.info('Todavía no hay un informe offline registrado para esta versión.')
    benchmark=ROOT/'evaluation/v4/provider_benchmark.json'
    if benchmark.exists():
        bench=json.loads(benchmark.read_text());st.json(bench)
        draw(charts.build_benchmark_figure(bench.get('records',[])),'benchmark')
    st.caption('Un objetivo del 95 % no es un resultado medido. No ejecuto benchmark dual por defecto ni hago llamadas al abrir esta vista.')

else:
    st.subheader('Mi proyecto y su arquitectura')
    st.write('Soy Araceli Fradejas Muñoz. Conecto mi experiencia de más de 27 años en seguros con un proyecto académico de Data Science con IA. Utilizo exclusivamente documentación pública y declaro la asistencia de IA en el desarrollo.')
    st.code('Pregunta → productos y criterios confirmados → recuperación por prestación → extracción → validación → matriz → preferencias → restricciones e intervalos → explicación y exportación')
    st.write('La V4 añade decisión multicriterio determinista. No he entrenado un LLM, no tarifico y no confirmo coberturas personales. Mantengo desconocidos, conflictos y errores separados de exclusiones.')
footer()
