"""Compruebo citas, abstención y fallback sin llamadas ni gasto de API."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from generacion import generate,validate_answer,ProviderFailure


class GenerationTests(unittest.TestCase):
    chunk={'document_id':'A','page_pdf':1,'text':'Ejemplo sintético de cobertura'}
    good={'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Consulto el ejemplo.','evidencias':['E1']}]}

    def test_invalid_or_missing_citation_rejected(self):
        for ids in [[],['E99']]:
            with self.assertRaises(ProviderFailure):validate_answer({'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Algo','evidencias':ids}]},{'E1'})

    def test_empty_context_does_not_call(self):
        def no_call(*args):raise AssertionError('No debo llamar a ninguna API')
        result=generate('precio',[],config={},caller=no_call)
        self.assertTrue(result['answer']['abstencion']);self.assertEqual(result['attempts'],[])

    def test_transient_failure_uses_fallback(self):
        calls=[]
        def caller(provider,*args):
            calls.append(provider)
            if provider=='openai':raise ProviderFailure('HTTP_503',True)
            return {'provider':provider,'answer':self.good}
        result=generate('ejemplo',[self.chunk],config={},caller=caller)
        self.assertEqual(calls,['openai','gemini']);self.assertEqual(result['provider'],'gemini')

    def test_authentication_or_bad_answer_does_not_fallback(self):
        for code in ['HTTP_401','JSON_invalido','cita_inexistente_o_ausente']:
            calls=[]
            def caller(provider,*args):calls.append(provider);raise ProviderFailure(code)
            result=generate('ejemplo',[self.chunk],config={},caller=caller)
            self.assertEqual(calls,['openai']);self.assertIn('error',result)

    def test_valid_abstention_does_not_call_second_provider(self):
        calls=[]
        def caller(provider,*args):
            calls.append(provider)
            return {'provider':provider,'answer':{'abstencion':True,'motivo':'No encuentro evidencia.','afirmaciones':[]}}
        generate('precio',[self.chunk],config={},caller=caller)
        self.assertEqual(calls,['openai'])


if __name__=='__main__':unittest.main()
