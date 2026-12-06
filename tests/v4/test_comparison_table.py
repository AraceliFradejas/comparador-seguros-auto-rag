import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from ui_v4.comparison_table import indicator,traffic_table,logo_html
from v4.fixtures import example
from v4.schemas import Status

def test_traffic_never_turns_missing_into_excluded():
    cell=example().cells[0]
    for state in [Status.UNKNOWN,Status.CONFLICTING,Status.TECHNICAL_ERROR,Status.NOT_COMPARABLE]:
        assert indicator(cell.model_copy(update={'status':state}))[0]=='neutral'
    assert indicator(cell.model_copy(update={'status':Status.EXCLUDED}))[0]=='no'
    assert indicator(cell.model_copy(update={'status':Status.INCLUDED,'conditions':('Condición',)}))[0]=='conditional'
    assert indicator(cell.model_copy(update={'status':Status.INCLUDED,'validation_status':'unverified'}))[0]=='neutral'

def test_table_escapes_external_text_and_has_accessible_labels():
    result=example();p=result.products[0].model_copy(update={'label':'<script>alert(1)</script>'})
    result=result.model_copy(update={'products':(p,*result.products[1:])})
    html=traffic_table(result)
    assert '<script>' not in html and '&lt;script&gt;' in html
    assert 'Por confirmar' in html and 'Sí, incluido' in html and 'No incluido' in html

def test_official_logos_are_local_and_identified():
    assert 'data:image/' in logo_html('linea_directa_generales')
    assert 'alt="Línea Directa"' in logo_html('linea_directa_generales')
    assert logo_html('A')==''
