"""Compruebo que mi demo distingue ejemplos, búsqueda real y generación de pago."""
import importlib.util
import logging
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
AVAILABLE=importlib.util.find_spec('streamlit') is not None
if AVAILABLE:
    from streamlit.testing.v1 import AppTest


@unittest.skipUnless(AVAILABLE,'Instalo requirements-demo.txt para comprobar mi interfaz')
class StreamlitDemoTests(unittest.TestCase):
    def app(self):
        return AppTest.from_file(str(ROOT/'demo_detallada.py'),default_timeout=20).run()

    def test_registered_examples_never_call_provider(self):
        with patch('generacion.generate',side_effect=AssertionError('No debo llamar API')):
            app=self.app()
            self.assertFalse(app.exception)
            self.assertTrue(any('REGISTRADAS' in x.value for x in app.info))
            app.selectbox(key='ejemplo').select('E17').run()
            self.assertTrue(any('Me abstengo:' in x.value for x in app.info))
            app.selectbox(key='ejemplo').select('E16').run()
            self.assertTrue(any('comparación plenamente correcta' in x.value for x in app.warning))
            self.assertFalse(app.exception)

    @unittest.skipUnless((ROOT/'data/processed/fragmentos.jsonl').exists(),'Necesito corpus local público')
    def test_new_search_without_checkbox_never_calls_provider(self):
        with patch('generacion.generate',side_effect=AssertionError('No debo llamar API')):
            app=self.app();app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any('no he llamado a una API' in x.value for x in app.info))
            self.assertTrue(app.session_state['consulta_resultado']['hits'])

    @unittest.skipUnless((ROOT/'data/processed/fragmentos.jsonl').exists(),'Necesito corpus local público')
    def test_paid_without_key_is_not_a_generation_or_a_call(self):
        with patch('generacion.settings',return_value={}),patch('generacion.generate',side_effect=AssertionError('No debo llamar API')):
            app=self.app();app.checkbox(key='generar_api').check();app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any('necesito configurar una clave' in x.value for x in app.warning))
            self.assertFalse(app.session_state['consulta_resultado']['generacion_nueva'])

    @unittest.skipUnless((ROOT/'data/processed/paginas.jsonl').exists(),'Necesito páginas locales públicas')
    def test_improved_comparison_search_retrieves_both_products_without_api(self):
        with patch('generacion.generate',side_effect=AssertionError('No debo llamar API')):
            app=self.app()
            app.selectbox(key='metodo_busqueda').select('Mejorada: productos y páginas equilibradas')
            app.text_area(key='pregunta').input('Compara el territorio de asistencia al vehículo de las complementarias de Línea Directa y Génesis Auto: ¿desde qué kilómetro y en qué países se describe?')
            app.button[0].click().run()
            self.assertFalse(app.exception)
            result=app.session_state['consulta_resultado']
            self.assertFalse(result['generacion_nueva'])
            docs={h['document_id'] for h in result['hits']}
            self.assertIn('linea_directa_complementarias',docs)
            self.assertIn('generali_genesis_auto_enero2026',docs)

    def test_without_corpus_keeps_registered_demo_available(self):
        original=Path.exists
        def exists(path):
            return False if str(path).endswith('data/processed/fragmentos.jsonl') else original(path)
        with patch.object(Path,'exists',exists):
            app=self.app()
            self.assertFalse(app.exception)
            self.assertTrue(app.button[0].disabled)
            self.assertTrue(any('REGISTRADAS' in x.value for x in app.info))


if __name__=='__main__':unittest.main()
