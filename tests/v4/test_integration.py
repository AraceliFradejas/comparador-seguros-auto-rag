import pytest
from unittest.mock import patch
from v4.orchestrator import compare,cache_key
from v4.schemas import Status
from v4.fixtures import example
from v4.llm_adapter import Policy

def test_partial_error_preserves_other_products(comparison):
    quote='Esta cláusula de asistencia es un ejemplo sintético para integración.'
    def retrieve(index,pages,q,p,c):return [{'document_id':p.product_id,'page_pdf':1,'text':quote,'source_url':'https://example.org/fixture'}],{}
    def extract(task,*a,**kw):
        if task['product']['product_id']=='B':raise TimeoutError()
        return {'criterion_id':task['criterion']['criterion_id'],'status':'INCLUDED','value':None,'unit':None,'conditions':[],'exclusions':[],
            'supports':[{'source_id':'E1','excerpt':quote}],'explanation':'Mi ejemplo'},[]
    with patch('v4.orchestrator.retrieve',side_effect=retrieve):
        r=compare('Comparo asistencia del seguro',comparison.products,comparison.criteria,None,None,'fixture',{},extractor=extract)
    assert len(r.cells)==9
    assert sum(c.status==Status.TECHNICAL_ERROR for c in r.cells)==3
    assert sum(c.status==Status.INCLUDED for c in r.cells)==6

@pytest.mark.parametrize('field',['question','corpus','model','modality','criterion','mode'])
def test_cache_changes_semantic_identity(comparison,field):
    args=['Comparo asistencia',comparison.products,comparison.criteria,'hash',{},'auto']
    first=cache_key(*args)
    if field=='question':args[0]+=' hotel'
    if field=='corpus':args[3]='other'
    if field=='model':args[4]={'OPENAI_MODEL':'another'}
    if field=='modality':args[1]=(comparison.products[0].model_copy(update={'modality_id':'otra'}),)
    if field=='criterion':args[2]=comparison.criteria[:1]
    if field=='mode':args[5]='gemini'
    assert cache_key(*args)!=first

def test_empty_retrieval_unknown_without_llm(comparison):
    with patch('v4.orchestrator.retrieve',return_value=([],{})):
        r=compare('Comparo asistencia del seguro',comparison.products,comparison.criteria,None,None,'fixture',{},extractor=lambda *a,**k:pytest.fail('No llamo sin evidencia'))
    assert all(c.status==Status.UNKNOWN for c in r.cells)

@pytest.mark.parametrize('n',range(1,7))
def test_query_product_limit(comparison,n):
    ps=tuple(comparison.products[i%3].model_copy(update={'product_id':str(i),'document_ids':(str(i),)}) for i in range(n))
    with patch('v4.orchestrator.retrieve',return_value=([],{})):
        r=compare('Comparo asistencia del seguro',ps,comparison.criteria,None,None,'fixture',{})
    assert len(r.cells)==n*3
