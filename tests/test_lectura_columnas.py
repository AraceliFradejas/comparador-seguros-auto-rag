"""Compruebo el orden visual con posiciones sintéticas, sin nombres ni páginas de una aseguradora."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from preparar_lectura_columnas import ordered_columns

class ColumnOrderTests(unittest.TestCase):
    def xml(self,extra=''):
        lines=[]
        for i in range(8):
            lines.append(f'<line xMin="110" xMax="190" yMin="{30+i*20}"><word>Derecha{i}</word></line>')
            lines.append(f'<line xMin="10" xMax="90" yMin="{30+i*20}"><word>Izquierda{i}</word></line>')
        return ('<doc><page width="200" height="300">'+''.join(lines)+extra+'</page></doc>').encode()
    def test_left_precedes_right_despite_interleaved_pdf_objects(self):
        text=ordered_columns(self.xml())
        self.assertLess(text.index('Izquierda7'),text.index('Derecha0'))
    def test_crossing_body_line_prevents_unsafe_column_split(self):
        cross='<line xMin="10" xMax="190" yMin="140"><word>TablaAncha</word></line>'
        self.assertIsNone(ordered_columns(self.xml(cross)))
    def test_wide_header_remains_before_columns(self):
        header='<line xMin="10" xMax="190" yMin="10"><word>Encabezado</word></line>'
        self.assertTrue(ordered_columns(self.xml(header)).startswith('Encabezado Izquierda0'))
    def test_footer_page_number_does_not_interrupt_clause(self):
        footer='<line xMin="15" xMax="25" yMin="290"><word>34</word></line>'
        self.assertNotIn('34',ordered_columns(self.xml(footer)))
