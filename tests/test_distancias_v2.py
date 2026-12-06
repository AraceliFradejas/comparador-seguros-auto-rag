"""Compruebo recuperación por contenido y rechazos de anclas sin páginas fijas."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from recuperacion import BM25
from recuperacion_distancias import distance_question,distance_pages
from validacion_citas import validate_quoted,distances
from generacion import ProviderFailure,generate
from consulta_companias import answer_job

class DistanceRetrievalTests(unittest.TestCase):
    def setUp(self):
        # Estas pruebas utilizan un corpus sintético: no dependen del overlay real del equipo.
        overlay=patch('recuperacion_distancias.column_overrides',return_value={})
        overlay.start()
        self.addCleanup(overlay.stop)
    def fixture(self):
        data=[('producto_sintetico',40,'Asistencia en viaje al vehículo desde el kilómetro cero.'),
              ('producto_sintetico',41,'Asistencia a las personas desde 25 km del domicilio del'),
              ('producto_sintetico',42,'tomador, y desde 10 km cuando resida en las islas.'),
              ('producto_sintetico',7,'Portada y datos de carácter comercial.'),
              ('otro_producto',99,'Asistencia viaje personas km cero domicilio.')]
        chunks=[dict(document_id=d,page_pdf=n,chunk_id=f'{d}:{n}',text=t) for d,n,t in data]
        return BM25(chunks),{(c['document_id'],c['page_pdf']):c for c in chunks}
    def test_detects_units_without_changing_other_topics(self):
        self.assertTrue(distance_question('Asistencia en viaje: ¿desde qué km?'))
        self.assertTrue(distance_question('¿Cuántos kilómetros de remolque?'))
        self.assertFalse(distance_question('¿Quién paga las piezas de recambio?'))
    def test_finds_rules_and_continuation_without_other_company(self):
        ix,pages=self.fixture();hits,meta=distance_pages(ix,pages,'Asistencia: ¿desde qué km?', ['producto_sintetico'])
        self.assertEqual({h['page_pdf'] for h in hits},{40,41,42})
        self.assertTrue(all(h['document_id']=='producto_sintetico' for h in hits))
    def test_no_rules_does_not_invent_zero(self):
        chunks=[dict(document_id='X',page_pdf=3,chunk_id='X3',text='Asistencia solo si se contrata expresamente.')]
        hits,_=distance_pages(BM25(chunks),{('X',3):chunks[0]},'Asistencia km', ['X'])
        self.assertNotIn('cero',hits[0]['text'])
    def test_limits_are_explicit(self):
        ix,pages=self.fixture();hits,meta=distance_pages(ix,pages,'Asistencia km',['producto_sintetico'],max_pages=1,max_words=3)
        self.assertEqual(len(hits),1);self.assertTrue(hits[0]['context_truncated']);self.assertTrue(meta['limite_alcanzado'])
    def test_invalid_product(self):
        ix,pages=self.fixture()
        with self.assertRaises(ValueError):distance_pages(ix,pages,'Asistencia km',['inexistente'])

class QuoteValidationTests(unittest.TestCase):
    source='El derecho a las prestaciones del artículo 55 se devengará a partir del KILÓMETRO QUINCE del domicilio habitual.'
    def answer(self,text='Describo la prestación del artículo 55 a partir de 15 km.',quote=None):
        return {'abstencion':False,'motivo':'','afirmaciones':[{'texto':text,'evidencias':['E1'],
                'apoyos':[{'evidencia':'E1','cita_literal':quote or self.source}]}]}
    def test_valid_literal_and_word_number(self):
        self.assertEqual(distances(self.source),{'15'})
        validate_quoted(self.answer(),{'E1':self.source})
    def test_wrong_distance_is_rejected(self):
        with self.assertRaisesRegex(ProviderFailure,'distancia_sin_ancla'):
            validate_quoted(self.answer('Describo la prestación del artículo 55 desde km 0.'),{'E1':self.source})
    def test_invented_quote_is_rejected(self):
        with self.assertRaisesRegex(ProviderFailure,'ancla_no_literal'):
            validate_quoted(self.answer(quote='Todas las personas están cubiertas desde el km 0.'),{'E1':self.source})
    def test_citation_without_matching_anchor_is_rejected(self):
        a=self.answer();a['afirmaciones'][0]['evidencias']=['E2']
        with self.assertRaisesRegex(ProviderFailure,'cita_sin_ancla'):
            validate_quoted(a,{'E1':self.source,'E2':'Otro contexto independiente'})
    def test_valid_abstention_and_invalid_object(self):
        validate_quoted({'abstencion':True,'motivo':'Carezco de la prima individual','afirmaciones':[]},{'E1':self.source})
        with self.assertRaises(ProviderFailure):validate_quoted([],{'E1':self.source})
    def test_extended_evidence_does_not_silently_truncate_to_five(self):
        chunks=[dict(document_id='A',page_pdf=i,text=self.source) for i in range(1,10)]
        def caller(provider,question,evidence,config):
            self.assertEqual(len(evidence),9)
            return {'answer':self.answer()}
        result=generate('asistencia km',chunks,config={'RAG_POLICY_VERSION':'v2_distancias'},primary='openai',fallback='',caller=caller)
        self.assertNotIn('error',result);self.assertEqual(len(result['sources']),9)

class ReviewWorkflowTests(unittest.TestCase):
    def test_review_error_never_displays_unreviewed_draft(self):
        calls=[]
        draft={'answer':{'abstencion':False,'motivo':'','afirmaciones':[{'texto':'mi borrador','evidencias':['E1']} ]}}
        def caller(question,chunks,**kwargs):
            calls.append(question)
            return draft if len(calls)==1 else {'error':'Fallo de revisión','attempts':[],'sources':[]}
        job={'producto':'X','documentos':['X'],'pregunta_acotada':'Mi consulta de distancias','hits':[],
             'diagnostico':{'version_recuperacion':'v3_distancias_clausulas_relacionadas'}}
        result=answer_job(job,{},caller=caller)
        self.assertEqual(len(calls),2);self.assertIn('error',result);self.assertNotIn('answer',result)
        self.assertIn('borrador',result)

class BoundedRepairTests(unittest.TestCase):
    def job(self):
        return {'producto':'X','documentos':['X'],'pregunta_acotada':'Mi consulta de distancias','hits':[],
                'diagnostico':{'version_recuperacion':'v3_distancias_clausulas_relacionadas'}}
    def test_auth_failure_does_not_trigger_content_repair(self):
        calls=[]
        def caller(*args,**kwargs):
            calls.append(1)
            return {'error':'Fallo técnico','attempts':[{'status':'HTTP_401'}]}
        result=answer_job(self.job(),{},caller=caller)
        self.assertEqual(len(calls),1);self.assertNotIn('answer',result)
    def test_bad_anchor_is_repaired_only_once(self):
        calls=[]
        def caller(*args,**kwargs):
            calls.append(1)
            return {'error':'Ancla no válida','attempts':[{'status':'ancla_no_literal'}]}
        result=answer_job(self.job(),{},caller=caller)
        self.assertEqual(len(calls),2);self.assertIn('reparacion_local',result);self.assertNotIn('answer',result)
    def test_repair_then_review_preserves_history(self):
        calls=[]
        answer={'abstencion':False,'motivo':'','afirmaciones':[{'texto':'mi regla respaldada','evidencias':['E1']}]}
        def caller(*args,**kwargs):
            calls.append(1)
            if len(calls)==1:return {'error':'Ancla','attempts':[{'status':'distancia_sin_ancla'}]}
            return {'answer':answer}
        result=answer_job(self.job(),{},caller=caller)
        self.assertEqual(len(calls),3);self.assertIn('reparacion_local',result['borrador']);self.assertIn('revision',result)

class TypographyAndEllipsisTests(unittest.TestCase):
    def test_distance_unit_can_be_inherited_in_parentheses(self):
        self.assertEqual(distances('Asistencia a más de 25 km. (15 en las Islas).'),{'25','15'})
        self.assertEqual(distances('Prestaciones del artículo 55 a partir de 15 km.'),{'15'})
    def test_general_spanish_numbers_not_only_observed_thresholds(self):
        self.assertEqual(distances('Desde cincuenta y dos kilómetros, hasta el kilómetro setenta.'),{'52','70'})
    def test_ordered_literal_fragments_can_mark_omission(self):
        source='La asistencia se presta a todos los ocupantes. Hay una condición intermedia. El acceso comienza a partir de 15 km.'
        quote='La asistencia se presta a todos los ocupantes. [...] El acceso comienza a partir de 15 km.'
        answer={'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Describo acceso desde 15 km.','evidencias':['E1'],
                'apoyos':[{'evidencia':'E1','cita_literal':quote}]}]}
        validate_quoted(answer,{'E1':source})
        answer['afirmaciones'][0]['apoyos'][0]['cita_literal']='El acceso comienza a partir de 15 km. [...] La asistencia se presta a todos los ocupantes.'
        with self.assertRaises(ProviderFailure):validate_quoted(answer,{'E1':source})

class ClauseBoundaryTests(unittest.TestCase):
    def test_minimums_and_island_ellipsis_not_negated_maximum(self):
        from validacion_citas import minimum_distances
        self.assertEqual(minimum_distances(['Desde el km 0. Para personas a más de 25 km. (15 en las Islas).']),{'0','25','15'})
        self.assertEqual(minimum_distances(['Taller elegido siempre que no esté a una distancia superior a 100 km.']),set())
    def test_threshold_split_across_adjacent_pages_gets_both_sources(self):
        from validacion_citas import resolve_anchors
        a='La cobertura se presta a partir de una distancia de 25 km del domicilio habitual del'
        b='tomador cuando resida en la Península, y de 10 km en el caso de las islas.'
        answer={'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Para personas indico 25 km y 10 km en islas.',
            'evidencias':['E2'],'apoyos':[{'evidencia':'E2','cita_literal':a+' '+b}]}]}
        evidence=[dict(id='E1',document_id='A',page_pdf=14,text=a+' Pie de página'),
                  dict(id='E2',document_id='A',page_pdf=15,text='Encabezado '+b)]
        answer,changes=resolve_anchors(answer,evidence)
        self.assertTrue(changes);self.assertEqual(set(answer['afirmaciones'][0]['evidencias']),{'E1','E2'})
        validate_quoted(answer,{e['id']:e['text'] for e in evidence})
    def test_no_splicing_non_adjacent_pages(self):
        from validacion_citas import resolve_anchors
        a='La cobertura se presta a partir de una distancia de 25 km del domicilio habitual del'
        b='tomador cuando resida en la Península, y de 10 km en el caso de las islas.'
        answer={'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Indico 25 km y 10 km.',
            'evidencias':['E2'],'apoyos':[{'evidencia':'E2','cita_literal':a+' '+b}]}]}
        evidence=[dict(id='E1',document_id='A',page_pdf=14,text=a),dict(id='E2',document_id='A',page_pdf=18,text=b)]
        answer,changes=resolve_anchors(answer,evidence)
        self.assertFalse(changes)
        with self.assertRaises(ProviderFailure):validate_quoted(answer,{e['id']:e['text'] for e in evidence})
    def test_incomplete_response_records_context_warning(self):
        calls=[]
        evidence=[dict(document_id='X',page_pdf=7,text='La asistencia parte desde el km 0. Para personas se presta a más de 37 km.')]
        job={'producto':'X','documentos':['X'],'pregunta_acotada':'Mi consulta de distancias','hits':evidence,
             'diagnostico':{'version_recuperacion':'v3_distancias_clausulas_relacionadas'}}
        def caller(*args,**kwargs):
            calls.append(1)
            return {'answer':{'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Desde km 0.','evidencias':['E1']}]}}
        result=answer_job(job,{},caller=caller)
        self.assertEqual(len(calls),2);self.assertIn('answer',result)
        self.assertIn('37',result['umbrales_no_resumidos'])
