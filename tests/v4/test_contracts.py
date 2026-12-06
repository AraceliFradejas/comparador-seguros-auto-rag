import pytest
from pydantic import ValidationError
from v4.schemas import ComparisonResult,Evidence,CoverageCell,Status,Criterion
from v4.evidence_validator import validate_fact,safe_url
from v4.criteria import validate_question,catalog,propose
from v4.export import csv_safe,csv_bytes,json_bytes,pdf_bytes
from v4.scoring import recommend

@pytest.mark.parametrize('mutation',['missing','duplicate','cross_product','cross_modality','fake_id','corpus'])
def test_snapshot_identity_rejections(comparison,mutation):
    data=comparison.model_dump(mode='json')
    if mutation=='missing':data['cells'].pop()
    if mutation=='duplicate':data['cells'].append(data['cells'][0])
    if mutation=='cross_product':data['cells'][0]['evidence_ids']=[data['cells'][3]['evidence_ids'][0]]
    if mutation=='cross_modality':data['cells'][0]['modality_id']='otra'
    if mutation=='fake_id':data['cells'][0]['evidence_ids']=['inventada']
    if mutation=='corpus':data['evidence_registry'][0]['corpus_hash']='otro'
    with pytest.raises(ValidationError):ComparisonResult.model_validate(data)

@pytest.mark.parametrize('status',[Status.INCLUDED,Status.CONDITIONAL,Status.OPTIONAL,Status.EXCLUDED,Status.CONFLICTING])
def test_facts_require_sources(status):
    with pytest.raises(ValidationError):CoverageCell(product_id='A',modality_id='m',criterion_id='c',status=status)

@pytest.mark.parametrize('page',[-1,0])
def test_page_positive(comparison,page):
    d=comparison.evidence_registry[0].model_dump();d['page_pdf']=page
    with pytest.raises(ValidationError):Evidence.model_validate(d)

@pytest.mark.parametrize('url',['http://example.org','https://evil.example/','javascript:alert(1)','https://user:pass@example.org'])
def test_url_allowlist(url):
    with pytest.raises(ValueError):safe_url(url,{'https://example.org/'})

@pytest.mark.parametrize('question',['','hola','Dime mi saldo bancario','Mi seguro ES1212341234123412341234','Mi seguro 12345678A','Mi seguro correo@example.org'])
def test_question_guard(question):
    with pytest.raises(ValueError):validate_question(question)

def test_catalog_unique_and_dynamic():
    c=catalog();assert len({x.criterion_id for x in c})==len(c)
    assert 'asistencia_vehiculo' in {x.criterion_id for x in propose('¿Qué asistencia tiene mi coche?')}

@pytest.mark.parametrize('prefix',['=','+','-','@','\t=','\r+','\n@','  ='])
def test_spreadsheet_injection(prefix):assert csv_safe(prefix+'1').startswith("'")

def test_snapshot_exports(comparison,prefs):
    assert b'SINT' in json_bytes(comparison,recommend(comparison,prefs))
    assert len(csv_bytes(comparison).decode('utf-8-sig').splitlines())==10
    assert pdf_bytes(comparison,recommend(comparison,prefs)).startswith(b'%PDF')

def test_literal_extract_and_wrong_page_document(comparison):
    p=comparison.products[0];c=comparison.criteria[0]
    quote='Esta es mi cláusula sintética de asistencia al vehículo.'
    hit={'document_id':'A','page_pdf':1,'text':quote,'source_url':'https://example.org/fixture'}
    fact={'criterion_id':c.criterion_id,'status':'INCLUDED','value':None,'unit':None,'conditions':[],'exclusions':[],
        'supports':[{'source_id':'E1','excerpt':quote}],'explanation':'Mi dato sintético'}
    cell,ev=validate_fact(fact,p,c,[hit],'h','P1')
    assert cell.evidence_ids==('P1E1',)
    for bad in ['otro texto sin respaldo literal en la fuente','<script>contenido inventado</script>']:
        f=dict(fact,supports=[{'source_id':'E1','excerpt':bad}])
        with pytest.raises(ValueError):validate_fact(f,p,c,[hit],'h','P1')
