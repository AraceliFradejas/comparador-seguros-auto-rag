"""Preparo el mismo corpus protegido y abro mi V4 en un despliegue independiente."""
import hashlib,runpy,sys
from pathlib import Path
import streamlit as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from corpus_despliegue import prepare,prepare_encrypted

@st.cache_resource(show_spinner='Compruebo mi corpus documental…')
def prepare_corpus(fingerprint):
    config=dict(st.secrets)
    if config.get('RAG_CORPUS_KEY'):prepare_encrypted(str(config['RAG_CORPUS_KEY']))
    else:prepare(str(config.get('RAG_CORPUS_URL','')),str(config.get('RAG_CORPUS_SHA256','')))
try:prepare_corpus(hashlib.sha256((ROOT/'deployment/corpus_manifest.json').read_bytes()).hexdigest())
except Exception:
    st.set_page_config(page_title='Mi comparador V4')
    st.error('Necesito configurar y verificar el corpus en este despliegue V4 independiente.')
    st.stop()
# settings() histórico lee entorno/.env; adapto Secrets solo a variables de servidor conocidas.
import os
for name in ['OPENAI_API_KEY','GEMINI_API_KEY','OPENAI_MODEL','GEMINI_MODEL','LLM_PRIMARY','LLM_FALLBACK','OPENAI_REASONING_EFFORT','OPENAI_MAX_OUTPUT_TOKENS']:
    if name in st.secrets:os.environ[name]=str(st.secrets[name])
runpy.run_path(str(ROOT/'streamlit_app_v4.py'),run_name='__main__')
