import pytest
from v4.llm_adapter import extract,Policy,Failure,Budget

CONFIG={'OPENAI_API_KEY':'sintetica','GEMINI_API_KEY':'sintetica','OPENAI_MODEL':'fixture','GEMINI_MODEL':'fixture'}
FACT={'criterion_id':'x','status':'UNKNOWN','value':None,'unit':None,'conditions':[],'exclusions':[],'supports':[],'explanation':'Sin evidencia'}

@pytest.mark.parametrize('code',['HTTP_429','HTTP_503','conexion_o_timeout'])
def test_retries_then_fallback(code):
    calls=[]
    def caller(provider,*a):
        calls.append(provider)
        if provider=='openai':raise Failure(code,True)
        return FACT,{'model':'fixture','tokens_in':1,'tokens_out':1}
    result,logs=extract({},[],CONFIG,caller=caller,sleep=lambda _:None)
    assert result==FACT and calls==['openai','openai','gemini']

@pytest.mark.parametrize('code',['HTTP_401','HTTP_403','HTTP_400','HTTP_404','modelo_invalido'])
@pytest.mark.parametrize('allow',[True,False])
def test_auth_fallback_is_explicit(code,allow):
    calls=[]
    def caller(provider,*a):
        calls.append(provider)
        if provider=='openai':raise Failure(code)
        return FACT,{}
    result,_=extract({},[],CONFIG,policy=Policy(allow_auth_fallback=allow),caller=caller)
    assert calls==(['openai','gemini'] if allow else ['openai'])

def test_valid_unknown_does_not_fallback():
    calls=[]
    def caller(provider,*a):calls.append(provider);return FACT,{}
    assert extract({},[],CONFIG,caller=caller)[0]==FACT
    assert calls==['openai']

def test_primary_missing_uses_alternative():
    calls=[]
    def caller(provider,*a):calls.append(provider);return FACT,{}
    extract({},[],dict(CONFIG,OPENAI_API_KEY=''),caller=caller)
    assert calls==['gemini']

@pytest.mark.parametrize('mode',['openai','gemini'])
def test_single_provider_mode(mode):
    calls=[]
    def caller(provider,*a):calls.append(provider);return FACT,{}
    extract({},[],CONFIG,mode=mode,caller=caller)
    assert calls==[mode]

def test_global_budget_limits_calls():
    budget=Budget(1)
    def caller(*a):raise Failure('HTTP_503',True)
    result,logs=extract({},[],CONFIG,budget=budget,caller=caller,sleep=lambda _:None)
    assert result is None and budget.calls==1 and logs[-1]['status']=='presupuesto_llamadas_agotado'

def test_no_keys_is_not_documentary_abstention():
    result,logs=extract({},[],{})
    assert result is None and len(logs)==2

def test_retry_after_deadline():
    def caller(*a):raise Failure('HTTP_429',True,120)
    result,logs=extract({},[],CONFIG,caller=caller,sleep=lambda _:pytest.fail('No espero fuera del deadline'))
    assert result is None and logs[-1]['status']=='deadline_retry_after'

@pytest.mark.parametrize('kwargs',[{'attempts':0},{'deadline':0},{'timeout':100},{'max_calls':1000},{'output_tokens':99999}])
def test_policy_bounds(kwargs):
    with pytest.raises(ValueError):Policy(**kwargs)
