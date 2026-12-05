"""Preparo mi corpus antes de abrir la interfaz pública de demostración."""
import hashlib
from pathlib import Path
import runpy
import sys
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from corpus_despliegue import prepare, prepare_encrypted

@st.cache_resource(show_spinner="Preparo mi corpus documental…")
def prepare_corpus(manifest_fingerprint):
    config = dict(st.secrets)
    if config.get("RAG_CORPUS_KEY"):
        prepare_encrypted(str(config["RAG_CORPUS_KEY"]))
    else:
        prepare(str(config.get("RAG_CORPUS_URL", "")), str(config.get("RAG_CORPUS_SHA256", "")))

try:
    prepare_corpus(hashlib.sha256((ROOT / "deployment/corpus_manifest.json").read_bytes()).hexdigest())
except Exception:
    st.set_page_config(page_title="Comparador documental de seguros de auto")
    st.error("La demostración necesita que configure y verifique su corpus en el servidor.")
    st.caption("Consulto docs/publicacion_streamlit.md. No muestro credenciales ni claves de transporte en los errores.")
    st.stop()
runpy.run_path(str(ROOT / "streamlit_app.py"), run_name="__main__")
