from pathlib import Path
import streamlit as st

def header():
    st.markdown('<div class="v4-hero"><p>AUTO INSURANCE INTELLIGENCE · V4</p><h1>Mi comparación. Mis prioridades.</h1><p>Comparo documentación pública con evidencias, condiciones e incertidumbre explícitas.</p></div>',unsafe_allow_html=True)

def footer():
    # HTML estático propio; nunca interpolo preguntas, citas o respuestas externas.
    st.divider()
    st.markdown('''<footer class="v4-footer"><h2>Auto Insurance Intelligence</h2><p>RAG · Data Science · Explicabilidad</p><p>Araceli Fradejas Muñoz<br>Trabajo Fin de Máster de Data Science con IA · BIG school · 2026</p><nav aria-label="Mis redes"><a href="https://github.com/AraceliFradejas/comparador-seguros-auto-rag">Mi repositorio</a> · <a href="https://github.com/AraceliFradejas">GitHub</a> · <a href="https://www.linkedin.com/in/araceli-fradejas-munoz-transformaciondigital/">LinkedIn</a> · <a href="https://x.com/AraceliFradejas">X</a> · <a href="https://medium.com/@araceli.fradejas">Medium</a> · <a href="https://www.youtube.com/@aracelifradejasmunoz2758">YouTube</a></nav><p>© 2026 Araceli Fradejas Muñoz. Mi evolución V4 conserva las versiones V1–V3. Desarrollo un proyecto académico independiente con documentación pública; no confirmo contratación individual ni realizo una oferta o asesoramiento profesional de seguros.</p></footer>''',unsafe_allow_html=True)

def evidence_panel(result):
    with st.expander('Consulto las evidencias del snapshot'):
        if not result.evidence_registry:st.info('Este resultado no contiene citas acreditadas.')
        for ev in result.evidence_registry:
            st.markdown(f'**{ev.source_id} · PDF {ev.page_pdf}**')
            st.caption(ev.product_id+' · '+ev.modality_id+' · '+ev.version)
            st.text(ev.excerpt)
            st.link_button('Consulto el documento público',ev.source_url)
    st.caption('Compruebo identidad y literalidad; una cita existente no certifica por sí sola el significado contractual.')
