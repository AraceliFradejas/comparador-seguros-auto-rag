from pathlib import Path
from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[2]

def app():return AppTest.from_file(str(ROOT/'streamlit_app_v4.py'),default_timeout=30).run()

def test_two_tabs_no_api_and_footer():
    with patch('v4.llm_adapter.transport',side_effect=AssertionError('No consumo API al navegar')):
        a=app()
        assert not a.exception
        assert [t.label for t in a.tabs]==['1 · Mi consulta','2 · Comparativa visual']
        assert any('v4-footer' in m.value for m in a.markdown)
        assert len(a.text_area)==1
        assert not a.slider


def test_fixture_visuals_no_api_or_recommendation():
    with patch('v4.llm_adapter.transport',side_effect=AssertionError('No consumo API al dibujar')):
        a=app();a.button(key='v4_fixture').click().run()
        assert not a.exception and not a.slider
        assert len(a.get('plotly_chart'))==2
        assert 'product_id' not in a.dataframe[0].value.columns


def test_empty_selection_prevents_comparison():
    a=app();a.multiselect(key='v4_products').set_value([]).run()
    assert a.button(key='v4_submit').disabled


def test_topic_updates_default_criteria_without_api():
    a=app();a.selectbox(key='v4_topic').set_value('Robo').run()
    assert not a.exception
    assert a.multiselect(key='criteria_Robo').value==['robo_total','robo_parcial','accesorios']
