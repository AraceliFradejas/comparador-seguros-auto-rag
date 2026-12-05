"""Compruebo selección de producto, equilibrio y límites sin usar preguntas del test final."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from recuperacion import BM25
from recuperacion_mejorada import detect_documents,balanced_pages,content_query

class ImprovedRetrievalTests(unittest.TestCase):
    def fixture(self):
        chunks=[{'chunk_id':'a1','document_id':'allianz_auto','page_pdf':1,'text':'recambio recambio'},
                {'chunk_id':'a2','document_id':'allianz_auto','page_pdf':1,'text':'recambio'},
                {'chunk_id':'a3','document_id':'allianz_auto','page_pdf':2,'text':'recambio'},
                {'chunk_id':'b1','document_id':'mapfre_corporativo_0900ab44c391e066','page_pdf':1,'text':'recambio'}]
        pages={(c['document_id'],c['page_pdf']):dict(c,text='mi contexto completo de recambio') for c in chunks}
        return BM25(chunks),pages
    def test_brands_are_not_confused(self):
        self.assertEqual(detect_documents('Mi Coche Direct'),['axa_direct_mi_coche'])
        self.assertEqual(detect_documents('complementarias de Línea Directa'),['linea_directa_complementarias'])
        self.assertEqual(detect_documents('generales de Línea Directa'),['linea_directa_generales'])
        self.assertEqual(detect_documents('allianzalgo o una entidad desconocida'),[])
        self.assertEqual(detect_documents('Generali sin indicar producto'),[])
    def test_balances_documents_and_deduplicates_page(self):
        index,pages=self.fixture()
        hits,meta=balanced_pages(index,pages,'Allianz y MAPFRE recambio',3)
        self.assertEqual([x['document_id'] for x in hits[:2]],['allianz_auto','mapfre_corporativo_0900ab44c391e066'])
        self.assertEqual(len({(h['document_id'],h['page_pdf']) for h in hits}),3)
        self.assertEqual(hits[0]['text'],'mi contexto completo de recambio')
    def test_records_truncation(self):
        index,pages=self.fixture()
        hits,meta=balanced_pages(index,pages,'Allianz recambio',1,max_words=2)
        self.assertTrue(hits[0]['context_truncated']);self.assertEqual(len(hits[0]['text'].split()),2)
    def test_unknown_selection_and_impossible_quota_fail(self):
        index,pages=self.fixture()
        with self.assertRaises(ValueError):balanced_pages(index,pages,'recambio',1,document_ids=['inventado'])
        with self.assertRaises(ValueError):balanced_pages(index,pages,'Allianz y MAPFRE recambio',1)
    def test_no_alias_keeps_general_search(self):
        index,pages=self.fixture()
        hits,meta=balanced_pages(index,pages,'recambio',2)
        self.assertTrue(hits);self.assertTrue(meta['sin_producto_reconocido'])

    def test_company_names_do_not_promote_a_cover_page(self):
        chunks=[{'chunk_id':'cover','document_id':'allianz_auto','page_pdf':1,'text':'Allianz Allianz Auto Allianz'},
                {'chunk_id':'clause','document_id':'allianz_auto','page_pdf':8,'text':'reparacion piezas mano obra'}]
        pages={(c['document_id'],c['page_pdf']):c for c in chunks}
        hits,_=balanced_pages(BM25(chunks),pages,'En Allianz Auto, ¿qué piezas paga la reparación?',1)
        self.assertEqual(hits[0]['page_pdf'],8)

    def test_query_without_a_coverage_topic_does_not_invent_relevance(self):
        index,pages=self.fixture()
        hits,_=balanced_pages(index,pages,'Allianz y MAPFRE')
        self.assertEqual(hits,[])

    def test_meaningful_exclusion_terms_are_preserved(self):
        query=content_query('Allianz Auto: robo, franquicia, exclusión y kilómetro cero')
        self.assertIn('exclusion',query);self.assertIn('franquicia',query)

if __name__=='__main__':unittest.main()
