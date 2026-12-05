"""Evito que una regla general con km oculte la prestación concreta preguntada."""
from pathlib import Path
import sys,unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from recuperacion import BM25
from recuperacion_distancias import distance_pages
from consulta_companias import answer_job

class SpecificBenefitTests(unittest.TestCase):
    def test_distance_context_keeps_rule_without_numeric_unit(self):
        rows=[{'document_id':'doc','page_pdf':1,'chunk_id':'1','text':'Asistencia en viaje al vehículo desde km 0 del domicilio.'},
              {'document_id':'doc','page_pdf':4,'chunk_id':'4','text':'Conductor incapacitado por enfermedad: traslado al destino cuando esté más próximo que el domicilio. Conductor profesional.'}]
        with patch('recuperacion_distancias.column_overrides',return_value={}):
            hits,_=distance_pages(BM25(rows),{('doc',r['page_pdf']):r for r in rows},'¿Cómo influye la distancia del destino en asistencia al conductor incapacitado?', ['doc'])
        self.assertIn(4,[h['page_pdf'] for h in hits])
    def test_specific_review_does_not_replace_question_with_general_start(self):
        prompts=[]
        def caller(question,chunks,**kwargs):
            prompts.append(question)
            return {'answer':{'abstencion':False,'motivo':'','afirmaciones':[{'texto':'Traslado al lugar más próximo.','evidencias':['E1']}]}}
        job={'producto':'Producto','documentos':['doc'],'pregunta_acotada':'¿Cómo afecta la distancia al traslado del conductor incapacitado?',
             'hits':[{'text':'Traslado al lugar más próximo.'}], 'diagnostico':{'version_recuperacion':'v3_distancias_clausulas_relacionadas'}}
        answer_job(job,{},caller=caller)
        self.assertEqual(len(prompts),2)
        self.assertIn('No sustituyo esa prestación por otras garantías',prompts[1])
        self.assertNotIn('Explico los relevantes para iniciar la asistencia',prompts[1])

if __name__=='__main__':unittest.main()
