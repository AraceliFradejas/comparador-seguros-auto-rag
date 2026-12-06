from unittest.mock import patch
import pytest
from v4.normalization import extract_validated
from v4.evidence_validator import validate_fact
from v4.schemas import Status

def test_bounded_repair_with_same_evidence(comparison):
    p,c=comparison.products[0],comparison.criteria[0]
    quote='Esta cláusula sintética describe mi ejemplo de asistencia.'
    hit={'document_id':'A','page_pdf':1,'text':quote,'source_url':'https://example.org/fixture'}
    fact={'criterion_id':c.criterion_id,'status':'INCLUDED','value':None,'unit':None,'conditions':[],'exclusions':[],
          'supports':[{'source_id':'E1','excerpt':quote}],'explanation':'Mi ejemplo'}
    bad=dict(fact,supports=[{'source_id':'E2','excerpt':quote}])
    with patch('v4.normalization.extract',side_effect=[(bad,[]),(fact,[])]) as call:
        cell,ev,logs,rejections=extract_validated({},[hit],{},p,c,[hit],'h','P')
        assert cell.status==Status.INCLUDED and len(rejections)==1 and call.call_count==2
        assert call.call_args.args[1]==[hit]

def test_repeated_source_with_distinct_passages_is_valid(comparison):
    p,c=comparison.products[0],comparison.criteria[0]
    a='Primera cláusula sintética de mi ejemplo documental.';b='Segunda cláusula sintética de mi ejemplo documental.'
    hit={'document_id':'A','page_pdf':1,'text':a+' '+b,'source_url':'https://example.org/fixture'}
    fact={'criterion_id':c.criterion_id,'status':'CONDITIONAL','value':None,'unit':None,'conditions':['mi condición'],'exclusions':[],
        'supports':[{'source_id':'E1','excerpt':a},{'source_id':'E1','excerpt':b}],'explanation':'Mi ejemplo'}
    cell,ev=validate_fact(fact,p,c,[hit],'h','P')
    assert len(set(cell.evidence_ids))==2
    fact['supports'][1]['excerpt']=a
    with pytest.raises(ValueError):validate_fact(fact,p,c,[hit],'h','P')

def test_repair_shares_deadline_and_call_budget(comparison):
    p,c=comparison.products[0],comparison.criteria[0]
    quote='Esta cláusula sintética describe mi ejemplo de asistencia.'
    hit={'document_id':'A','page_pdf':1,'text':quote,'source_url':'https://example.org/fixture'}
    fact={'criterion_id':c.criterion_id,'status':'INCLUDED','value':None,'unit':None,'conditions':[],'exclusions':[],
          'supports':[{'source_id':'E1','excerpt':'Este extracto inventado no aparece en mi fuente.'}],'explanation':'Ejemplo'}
    with patch('v4.normalization.extract',return_value=(fact,[])) as call:
        extract_validated({},[hit],{},p,c,[hit],'h','P')
    first,second=[x.kwargs for x in call.call_args_list]
    assert first['budget'] is second['budget']
    assert first['start']==second['start']
