import pytest
from v4.schemas import Criterion,Preference,Status
from v4.scoring import utility,requirement,pareto
from v4 import charts
from v4.evidence_validator import validate_fact

@pytest.mark.parametrize('direction',['higher','lower'])
@pytest.mark.parametrize('value',[-1,0,50,100,150])
def test_linear_utility_clips_and_direction(comparison,direction,value):
    c=Criterion(criterion_id='movilidad',family='Ejemplo',label='Cantidad',definition='Cantidad comparable por siniestro',kind='money',unit='EUR/siniestro',direction=direction,utility_min=0,utility_max=100)
    cell=comparison.cells[1].model_copy(update={'value':value,'unit':c.unit})
    pref=Preference(criterion_id=c.criterion_id)
    l,u,_=utility(cell,c,pref);expected=min(1,max(0,value/100))
    assert l==u==pytest.approx(expected if direction=='higher' else 1-expected)

@pytest.mark.parametrize('direction',['higher','lower'])
@pytest.mark.parametrize('value',[25,50,75])
def test_mandatory_numeric_threshold(comparison,direction,value):
    c=Criterion(criterion_id='movilidad',family='Ejemplo',label='Cantidad',definition='Cantidad por siniestro',kind='money',unit='EUR/siniestro',direction=direction,utility_min=0,utility_max=100)
    cell=comparison.cells[1].model_copy(update={'value':value,'unit':c.unit})
    pref=Preference(criterion_id=c.criterion_id,mandatory=True,target=50)
    state,_=requirement(cell,c,pref)
    assert (state=='ELIGIBLE')==(value>=50 if direction=='higher' else value<=50)

def test_wrong_unit_is_uncertain(comparison):
    c=Criterion(criterion_id='x',family='E',label='E',definition='E',kind='distance',unit='km/remolque',direction='higher',utility_min=0,utility_max=200)
    cell=comparison.cells[1].model_copy(update={'value':50,'unit':'km/domicilio'})
    assert utility(cell,c,Preference(criterion_id='x'))[:2]==(0,1)

def test_numeric_charts_and_radar_complete(comparison,prefs):
    criteria=tuple(Criterion(criterion_id=c.criterion_id,family='E',label=c.label,definition=c.definition,kind='duration',unit='dias',direction='higher',utility_min=0,utility_max=7) for c in comparison.criteria)
    cells=tuple(c.model_copy(update={'status':Status.INCLUDED,'value':i+1,'unit':'dias','validation_status':'literal_checked'}) for i,c in enumerate(comparison.cells))
    r=comparison.model_copy(update={'criteria':criteria,'cells':cells})
    assert charts.build_quantitative_figure(r,criterion_id='movilidad') is not None
    assert charts.build_quantitative_figure(r,criterion_id='movilidad',dot=True) is not None
    assert charts.build_radar_figure(r,prefs) is not None
    assert charts.build_pareto_figure(r,prefs,'movilidad','comodidad') is not None
    with pytest.raises(ValueError):pareto(r,prefs,'movilidad','movilidad')

def test_unverified_and_exploratory_not_accredited(comparison):
    c=comparison.criteria[1];p=Preference(criterion_id=c.criterion_id)
    assert utility(comparison.cells[1].model_copy(update={'validation_status':'unverified'}),c,p)[:2]==(0,1)
    assert utility(comparison.cells[1],c.model_copy(update={'exploratory':True}),p)[:2]==(0,1)

def test_optional_requires_acceptance_and_conditions(comparison):
    cell=comparison.cells[1].model_copy(update={'status':Status.OPTIONAL,'conditions':('Mi requisito',)})
    c=comparison.criteria[1]
    assert utility(cell,c,Preference(criterion_id=c.criterion_id,accept_optional=True))[:2]==(0,1)
    assert utility(cell,c,Preference(criterion_id=c.criterion_id,accept_optional=True,context_confirmed=True))[:2]==(1,1)

def test_quantitative_fact_literal_and_units(comparison):
    product=comparison.products[0]
    c=Criterion(criterion_id='n',family='E',label='Límite',definition='Euros por siniestro',kind='money',unit='EUR/siniestro',direction='higher',utility_min=0,utility_max=600)
    quote='Mi límite sintético es 300 euros por siniestro, en este ejemplo.'
    hit={'document_id':'A','page_pdf':1,'text':quote,'source_url':'https://example.org/fixture'}
    fact={'criterion_id':'n','status':'INCLUDED','value':300,'unit':'EUR/siniestro','conditions':[],'exclusions':[],'supports':[{'source_id':'E1','excerpt':quote}],'explanation':'Mi ejemplo'}
    assert validate_fact(fact,product,c,[hit],'h','P')[0].value==300
    for update in [{'unit':'EUR/persona'},{'value':301},{'value':'300'}]:
        with pytest.raises(ValueError):validate_fact(dict(fact,**update),product,c,[hit],'h','P')

@pytest.mark.parametrize('quote',[
    'El radio máximo es 300 kilómetros por siniestro, en mi ejemplo.',
    'El máximo es 300 euros por persona; no indico un límite por siniestro.',
    'El límite es 1300 euros por siniestro y la distancia es 300 km.',
    'El límite es 300.50 euros por siniestro, no trescientos exactos.',
])
def test_quantity_does_not_borrow_number_or_basis(comparison,quote):
    c=Criterion(criterion_id='n',family='E',label='Límite',definition='Euros por siniestro',kind='money',unit='EUR/siniestro',direction='higher',utility_min=0,utility_max=600)
    hit={'document_id':'A','page_pdf':1,'text':quote,'source_url':'https://example.org/fixture'}
    fact={'criterion_id':'n','status':'INCLUDED','value':300,'unit':c.unit,'conditions':[],'exclusions':[],
          'supports':[{'source_id':'E1','excerpt':quote}],'explanation':'Ejemplo'}
    with pytest.raises(ValueError):validate_fact(fact,comparison.products[0],c,[hit],'h','P')

def test_nights_are_not_days(comparison):
    c=Criterion(criterion_id='n',family='E',label='Duración',definition='Días de hotel',kind='duration',unit='dias',direction='higher',utility_min=0,utility_max=10)
    quote='Mi ejemplo prevé un máximo de 4 noches de hotel.'
    hit={'document_id':'A','page_pdf':1,'text':quote,'source_url':'https://example.org/fixture'}
    fact={'criterion_id':'n','status':'INCLUDED','value':4,'unit':'dias','conditions':[],'exclusions':[],
          'supports':[{'source_id':'E1','excerpt':quote}],'explanation':'Ejemplo'}
    with pytest.raises(ValueError):validate_fact(fact,comparison.products[0],c,[hit],'h','P')
    c=c.model_copy(update={'unit':'noches'})
    assert validate_fact(dict(fact,unit='noches'),comparison.products[0],c,[hit],'h','P')[0].value==4
