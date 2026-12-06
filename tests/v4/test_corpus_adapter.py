from unittest.mock import patch
import pytest
from v4.rag_adapter import products,resources,retrieve,verify_corpus
from v4.criteria import catalog
from pathlib import Path
pytestmark=pytest.mark.skipif(not (Path(__file__).resolve().parents[2]/'data/processed/paginas.jsonl').exists(),reason='El corpus completo se prepara localmente, no lo redistribuyo en CI')

def test_existing_corpus_identity_and_products():
    ps=products()
    assert len(ps)==6 and sum(len(p.document_ids) for p in ps)==7
    idx,pages,v=resources()
    assert len(idx.chunks)==811 and len(pages)==311 and len(v)==64

@pytest.mark.parametrize('question',['¿Qué asistencia desde km 0 tiene mi seguro?','¿Qué incluye la defensa jurídica de mi seguro?'])
def test_reuses_retrieval_and_product_boundaries(question):
    idx,pages,v=resources();p=products()[0];c=catalog()[0]
    hits,diag=retrieve(idx,pages,question,p,c)
    assert all(h['document_id'] in p.document_ids for h in hits)
