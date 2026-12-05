"""Compruebo que separo productos y no llamo al modelo antes de consultar."""
from pathlib import Path
import sys,unittest,importlib.util
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from consulta_companias import select_products,answer_job,product_question

class CompanyQueryTests(unittest.TestCase):
    def test_generic_question_selects_six_products(self):
        self.assertEqual(len(select_products('¿Quién paga las piezas de recambio?')),6)
    def test_explicit_companies_select_only_their_products(self):
        products=select_products('Compara MAPFRE y Allianz: ¿qué cubre la asistencia?')
        self.assertEqual(len(products),2)
        self.assertEqual({d for _,docs in products for d in docs},{'mapfre_corporativo_0900ab44c391e066','allianz_auto'})
    def test_direct_is_not_linea_directa(self):
        self.assertEqual(select_products('AXA: ¿qué cubre?')[0][1],['axa_direct_mi_coche'])
        self.assertEqual(select_products('Complementarias de Línea Directa')[0][1],['linea_directa_complementarias'])
    def test_backend_passes_only_one_products_evidence(self):
        def caller(question,chunks,**kwargs):
            self.assertEqual(question,'mi pregunta acotada');self.assertEqual(chunks,[{'document_id':'A'}])
            self.assertEqual(kwargs['config']['RAG_PRODUCT_SCOPE'],'Mi producto')
            return {'answer':{'abstencion':True,'motivo':'Sin datos','afirmaciones':[]}}
        result=answer_job({'producto':'Mi producto','documentos':['A'],'pregunta_acotada':'mi pregunta acotada','hits':[{'document_id':'A'}]}, {},caller=caller)
        self.assertEqual(result['producto'],'Mi producto')

    def test_scoped_question_removes_other_products_and_keeps_limits(self):
        q=product_question('Compara Allianz Auto y MAPFRE ME000Q: ¿se excluye el coste de 1.500 euros en ambos documentos?', 'Allianz Auto')
        self.assertNotIn('MAPFRE',q);self.assertNotIn('ME000Q',q)
        self.assertIn('excluye',q);self.assertIn('1.500',q)

@unittest.skipUnless(importlib.util.find_spec('streamlit'),'Necesito requirements-demo.txt')
class SimpleInterfaceTests(unittest.TestCase):
    def app(self):
        from streamlit.testing.v1 import AppTest
        return AppTest.from_file(str(ROOT/'streamlit_app.py'),default_timeout=20).run()
    def test_open_does_not_call_api(self):
        with patch('consulta_companias.answer_job',side_effect=AssertionError('No debo consultar al abrir')):
            app=self.app();self.assertFalse(app.exception)
            self.assertEqual(len(app.text_area),1)
    @unittest.skipUnless((ROOT/'data/processed/paginas.jsonl').exists(),'Necesito corpus público')
    def test_no_key_does_not_call_api(self):
        with patch('generacion.settings',return_value={}),patch('consulta_companias.answer_job',side_effect=AssertionError('No debo consultar sin clave')):
            app=self.app();app.text_area(key='pregunta_simple').input('¿Quién paga recambios?');app.button[0].click().run()
            self.assertFalse(app.exception);self.assertTrue(any('configurar mi clave' in e.value for e in app.error))
    @unittest.skipUnless((ROOT/'data/processed/paginas.jsonl').exists(),'Necesito corpus público')
    def test_new_question_shows_separate_products(self):
        def answer(job,config):
            return {'producto':job['producto'],'answer':{'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Explico este producto con sus condiciones.','evidencias':['E1']}]},'sources':[]}
        with patch('generacion.settings',return_value={'OPENAI_API_KEY':'clave_sintetica_solo_prueba'}),patch('consulta_companias.answer_job',side_effect=answer) as caller:
            app=self.app();app.text_area(key='pregunta_simple').input('Compara Allianz y MAPFRE: ¿quién paga las piezas?');app.button[0].click().run()
            self.assertFalse(app.exception);self.assertEqual(caller.call_count,2)
            self.assertEqual(len(app.session_state['comparacion_simple']['resultados']),2)

if __name__=='__main__':unittest.main()
