import pytest
from hypothesis import given,strategies as st
from pydantic import ValidationError
from v4.scoring import recommend,sensitivity,utility
from v4.schemas import Preference,Status
from v4.fixtures import example

def test_hand_calculated_oracle(comparison,prefs):
    result=recommend(comparison,prefs);rows={r.product_id:r for r in result.ranking}
    assert rows['A'].lower_score==pytest.approx(58.3333333333)
    assert rows['B'].lower_score==75
    assert rows['B'].upper_score==100
    assert rows['C'].lower_score==pytest.approx(66.6666666667)
    assert result.winner=='B'

@pytest.mark.parametrize('weight',range(6))
@pytest.mark.parametrize('cid',['movilidad','asistencia','comodidad'])
def test_each_weight_and_order_invariance(comparison,prefs,weight,cid):
    prefs=[p.model_copy(update={'weight':weight}) if p.criterion_id==cid else p for p in prefs]
    a=recommend(comparison,prefs);b=recommend(comparison,list(reversed(prefs)))
    assert a.ranking==b.ranking
    assert all(0<=r.lower_score<=r.upper_score<=100 for r in a.ranking)

@pytest.mark.parametrize('weight',[-10,-1,6,100,1.5,True,'3'])
def test_invalid_weight(weight):
    with pytest.raises(ValidationError):Preference(criterion_id='x',weight=weight)

def test_mandatory_independent_of_weight(comparison,prefs):
    prefs=[p.model_copy(update={'mandatory':True,'weight':0}) if p.criterion_id=='movilidad' else p for p in prefs]
    assert next(r for r in recommend(comparison,prefs).ranking if r.product_id=='A').eligibility=='INELIGIBLE'

def test_pending_never_wins(comparison,prefs):
    prefs=[p.model_copy(update={'mandatory':True}) if p.criterion_id=='comodidad' else p for p in prefs]
    r=recommend(comparison,prefs)
    assert r.winner is None
    assert next(x for x in r.ranking if x.product_id=='B').eligibility=='PENDING'

def test_zero_weights_abstains(comparison,prefs):
    assert not recommend(comparison,[p.model_copy(update={'weight':0}) for p in prefs]).ranking

@pytest.mark.parametrize('status',list(Status))
@pytest.mark.parametrize('confirmed',[None,True,False])
@pytest.mark.parametrize('accept',[False,True])
def test_status_context_and_optional_never_defaults_half(comparison,status,confirmed,accept):
    cell=comparison.cells[1].model_copy(update={'status':status,'conditions':('Condición sintética',)})
    pref=Preference(criterion_id=cell.criterion_id,context_confirmed=confirmed,accept_optional=accept)
    low,high,_=utility(cell,comparison.criteria[1],pref)
    assert (low,high) in {(0,0),(0,1),(1,1)}
    if status==Status.CONDITIONAL and confirmed is None:assert (low,high)==(0,1)

@given(st.lists(st.integers(0,5),min_size=3,max_size=3))
def test_bounds_and_product_permutation(weights):
    result=example();prefs=[Preference(criterion_id=c.criterion_id,weight=w) for c,w in zip(result.criteria,weights)]
    a=recommend(result,prefs);b=recommend(result.model_copy(update={'products':tuple(reversed(result.products))}),prefs)
    assert a.ranking==b.ranking
    assert all(0<=r.lower_score<=r.upper_score<=100 for r in a.ranking)

def test_sensitivity_does_not_mutate_snapshot(comparison,prefs):
    before=comparison.model_dump_json();data=sensitivity(comparison,prefs,'movilidad')
    assert len(data)==18 and comparison.model_dump_json()==before

def test_unknown_is_not_renormalized(comparison,prefs):
    r=next(r for r in recommend(comparison,prefs).ranking if r.product_id=='B')
    assert r.lower_score==75 and r.evidence_coverage==75

def test_non_comparable_blocks_active_ranking(comparison,prefs):
    cells=list(comparison.cells);cells[0]=cells[0].model_copy(update={'status':Status.NOT_COMPARABLE})
    assert not recommend(comparison.model_copy(update={'cells':tuple(cells)}),prefs).ranking

def test_contributions_sum_to_bounds(comparison,prefs):
    for row in recommend(comparison,prefs).ranking:
        assert sum(c.lower for c in row.contributions)==pytest.approx(row.lower_score)
        assert sum(c.upper for c in row.contributions)==pytest.approx(row.upper_score)
