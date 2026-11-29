"""Compruebo límites de página, filtros y recuperación con ejemplos sintéticos."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from recuperacion import BM25, fragment_page, tokens


class RetrievalTests(unittest.TestCase):
    def test_accents(self):
        self.assertEqual(tokens('PÓLIZA vehículo'), ['poliza', 'vehiculo'])

    def test_fragments_keep_last_words(self):
        result = fragment_page('uno dos tres cuatro cinco seis siete', 4, 1)
        self.assertEqual(result, ['uno dos tres cuatro', 'cuatro cinco seis siete'])
        with self.assertRaises(ValueError):
            fragment_page('texto', 4, 4)

    def test_document_filter_and_citations(self):
        index = BM25([{'chunk_id':'a', 'document_id':'A', 'page_pdf':2, 'text':'recarga batería eléctrica'},
                      {'chunk_id':'b', 'document_id':'B', 'page_pdf':8, 'text':'recarga batería eléctrica'}])
        hits = index.search('eléctrica', document_id='B')
        self.assertEqual([(r['document_id'], r['page_pdf']) for r in hits], [('B', 8)])
        self.assertEqual(index.search('eléctrica', document_id='NO_EXISTE'), [])

    def test_empty_and_no_overlap(self):
        self.assertEqual(BM25([]).search('asistencia'), [])
        index = BM25([{'chunk_id':'a','document_id':'A','text':'vehículo asegurado'}])
        self.assertEqual(index.search('medicamento'), [])
        with self.assertRaises(ValueError):
            index.search('vehículo', top_k=0)

    def test_query_term_does_not_duplicate_score(self):
        index = BM25([{'chunk_id':'a','document_id':'A','text':'batería recarga'}])
        self.assertEqual(index.search('batería')[0]['score'], index.search('batería batería')[0]['score'])

    def test_score_against_hand_calculated_example(self):
        index = BM25([{'chunk_id':'a', 'document_id':'A', 'text':'bateria bateria coche'},
                      {'chunk_id':'b', 'document_id':'B', 'text':'coche'}])
        # N=2, df=1, tf=2, longitud=3, media=2, k1=1.5 y b=.75.
        self.assertAlmostEqual(index.search('bateria')[0]['score'], 0.8531042222276249, places=12)


if __name__ == '__main__':
    unittest.main()
