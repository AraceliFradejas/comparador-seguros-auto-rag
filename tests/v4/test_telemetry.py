import json
from unittest.mock import patch
import pytest
from v4.telemetry import PaidBudget
from v4.llm_adapter import Failure

CFG={'OPENAI_MODEL':'gpt-6-luna'}

def test_conservative_budget_persists(tmp_path):
    path=tmp_path/'budget.json';budget=PaidBudget(path,.10)
    with patch('v4.telemetry.transport',return_value=({},dict(tokens_in=100,tokens_out=10))):
        _,meta=budget.call('openai',{},[],CFG,1,100)
    assert 0<meta['cost_estimated_usd']<.10
    assert PaidBudget(path,.10).data['calls']==1
    assert json.loads(path.read_text())['reserved_usd']>=meta['cost_estimated_usd']

def test_unknown_usage_not_free(tmp_path):
    b=PaidBudget(tmp_path/'budget.json',.10)
    with patch('v4.telemetry.transport',side_effect=Failure('HTTP_503',True)):
        with pytest.raises(Failure):b.call('openai',{},[],CFG,1,100)
    assert b.data['reserved_usd']>0 and b.data['unknown_usage_calls']==1

def test_limit_prevents_network(tmp_path):
    b=PaidBudget(tmp_path/'budget.json',.0000001)
    with patch('v4.telemetry.transport',side_effect=AssertionError('No llamo')):
        with pytest.raises(Failure,match='presupuesto_usd_agotado'):b.call('openai',{},[],CFG,1,100)

def test_unknown_model_prevents_network(tmp_path):
    b=PaidBudget(tmp_path/'budget.json',10)
    with pytest.raises(Failure,match='tarifa_no_verificada'):b.call('openai',{},[],{'OPENAI_MODEL':'desconocido'},1,100)
