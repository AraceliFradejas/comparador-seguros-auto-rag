import io,json
from urllib.error import HTTPError,URLError
from unittest.mock import patch
import pytest
from v4.llm_adapter import transport,Failure,extract

CFG={'OPENAI_API_KEY':'solo_sintetica','GEMINI_API_KEY':'solo_sintetica','OPENAI_MODEL':'fixture','GEMINI_MODEL':'fixture'}
FACT={'criterion_id':'x','status':'UNKNOWN','value':None,'unit':None,'conditions':[],'exclusions':[],'supports':[],'explanation':'No hay evidencia'}

@pytest.mark.parametrize('provider',['openai','gemini'])
def test_http_request_and_usage(provider):
    body={'status':'completed','model':'fixture','output':[{'content':[{'type':'output_text','text':json.dumps(FACT)}]}],'usage':{'input_tokens':2,'output_tokens':3}} if provider=='openai' else {'modelVersion':'fixture','candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(FACT)}]}}],'usageMetadata':{'promptTokenCount':2,'candidatesTokenCount':3}}
    def http(req,timeout):
        data=json.loads(req.data)
        assert timeout==3 and ('input' in data if provider=='openai' else 'contents' in data)
        return io.BytesIO(json.dumps(body).encode())
    with patch('v4.llm_adapter.urlopen',side_effect=http):
        fact,meta=transport(provider,{},[],CFG,3,200)
    assert fact==FACT and meta['tokens_in']==2 and meta['tokens_out']==3

@pytest.mark.parametrize('code',[400,401,403,404,429,500,503])
def test_http_errors_sanitized(code):
    error=HTTPError('https://example.org',code,'secret body',{'Retry-After':'2'},None)
    with patch('v4.llm_adapter.urlopen',side_effect=error):
        with pytest.raises(Failure) as e:transport('openai',{},[],CFG,1,200)
    assert str(e.value)=='HTTP_'+str(code) and 'secret' not in str(e.value)

@pytest.mark.parametrize('error',[TimeoutError(),URLError('detalle privado')])
def test_network_errors_sanitized(error):
    with patch('v4.llm_adapter.urlopen',side_effect=error):
        with pytest.raises(Failure,match='conexion_o_timeout'):transport('openai',{},[],CFG,1,200)

@pytest.mark.parametrize('provider',['openai','gemini'])
def test_incomplete_or_invalid_json(provider):
    for data in ([{'status':'incomplete'},{'status':'completed','output':[{'content':[{'type':'output_text','text':'invalid'}]}]}] if provider=='openai' else [{'candidates':[]},{'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'invalid'}]}}]}]):
        with patch('v4.llm_adapter.urlopen',return_value=io.BytesIO(json.dumps(data).encode())):
            with pytest.raises(Failure):transport(provider,{},[],CFG,1,200)

@pytest.mark.parametrize('config',[{},dict(CFG,OPENAI_MODEL='https://invalid')])
def test_configuration_rejected_without_network(config):
    with patch('v4.llm_adapter.urlopen',side_effect=AssertionError('No llamo')):
        with pytest.raises(Failure):transport('openai',{},[],config,1,200)
