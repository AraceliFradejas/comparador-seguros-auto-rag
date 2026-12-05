"""Preparo mi corpus privado antes de abrir la interfaz pública de demostración."""
from pathlib import Path
import runpy
import sys
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from corpus_despliegue import prepare

try:
    # Acceder a secrets permite que Streamlit exponga las claves raíz como entorno.
    config = dict(st.secrets)
    prepare(str(config.get("RAG_CORPUS_URL", "")), str(config.get("RAG_CORPUS_SHA256", "")))
except Exception:
    st.set_page_config(page_title="Comparador documental de seguros de auto")
    st.error("La demostración necesita que configure y verifique su corpus en el servidor.")
    st.caption("Consulto docs/publicacion_streamlit.md. No muestro credenciales ni URL privadas en los errores.")
    st.stop()
runpy.run_path(str(ROOT / "streamlit_app.py"), run_name="__main__")
