"""Propongo criterios del catálogo; una propuesta siempre requiere confirmación en la interfaz."""
import json,re,unicodedata
from pathlib import Path
from .schemas import Criterion

ROOT=Path(__file__).resolve().parents[2]

def normalize(text):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(c)).split())

def catalog():
    return tuple(Criterion.model_validate(c) for c in json.loads((ROOT/'evaluation/v4/criteria_catalog.json').read_text())['criteria'])

def propose(question):
    q=normalize(question)
    found=[c for c in catalog() if any(re.search(r'(?<!\w)'+re.escape(normalize(w))+r'(?!\w)',q) for w in (c.label,*c.synonyms))]
    return found[:8]

def validate_question(question):
    q=question.strip()
    if not 8<=len(q)<=2000:raise ValueError('Escribo una consulta de entre 8 y 2.000 caracteres')
    if re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\b\d{8}[A-Z]\b|\bES\d{2}[\d ]{20,}\b',q,re.I):
        raise ValueError('No introduzco datos identificativos')
    if not any(w in normalize(q) for w in ['segur','asistencia','cobert','vehicul','coche','poliza','robo','luna','conductor','franquicia','bateria','indemniza','recarga','remolque','incendio','defensa','kilometro']):
        raise ValueError('Mi consulta debe referirse a documentación de seguros de Autos')
    return q
