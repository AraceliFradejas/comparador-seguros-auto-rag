from pathlib import Path
from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[2]

def app():return AppTest.from_file(str(ROOT/'streamlit_app_v4.py'),default_timeout=30).run()

@pytest.mark.parametrize('view',['Inicio','Consulta inteligente','Comparador','Mi recomendación','Laboratorio Data Science','Sobre el proyecto'])
def test_empty_views_no_api_and_footer(view):
    with patch('v4.llm_adapter.transport',side_effect=AssertionError('No consumo API al navegar')):
        a=app();a.radio(key='v4_view').set_value(view).run()
        assert not a.exception
        assert any('v4-footer' in m.value for m in a.markdown)

def test_fixture_preferences_no_api():
    with patch('v4.llm_adapter.transport',side_effect=AssertionError('No consumo API al cambiar pesos')):
        a=app();a.button(key='v4_fixture').click().run();a.radio(key='v4_view').set_value('Mi recomendación').run()
        assert not a.exception
        a.slider(key='weight_movilidad').set_value(5).run()
        assert not a.exception and a.session_state['v4_snapshot'].mode.startswith('SINT')

def test_query_requires_confirmation():
    a=app();a.radio(key='v4_view').set_value('Consulta inteligente').run()
    assert a.button(key='v4_submit').disabled

def test_fixture_comparison_exports():
    a=app();a.button(key='v4_fixture').click().run();a.radio(key='v4_view').set_value('Comparador').run()
    assert not a.exception and len(a.dataframe)>=1
