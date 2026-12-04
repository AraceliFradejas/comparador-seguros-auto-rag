"""Compruebo que no confundo páginas parciales, fallos técnicos y respuestas evaluables."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from evaluar_e2e import retrieval_metrics, summarise


class EndToEndEvaluationTests(unittest.TestCase):
    def test_comparison_requires_both_documents_not_duplicate_chunks(self):
        case={'sources':[{'document_id':'A','page_pdf':1},{'document_id':'B','page_pdf':1}]}
        hit={'document_id':'A','page_pdf':1}
        result=retrieval_metrics(case,[hit,hit])
        self.assertEqual(result['cobertura_paginas'],.5)
        self.assertFalse(result['todas_paginas_en_top5'])

    def test_no_gold_is_not_a_perfect_retrieval_score(self):
        result=retrieval_metrics({'sources':[]},[])
        self.assertIsNone(result['cobertura_paginas'])
        self.assertIsNone(result['todas_paginas_en_top5'])

    def test_failure_is_not_an_abstention_or_a_free_call(self):
        base={'recuperacion':{'paginas_referencia':0},'segundos_recorrido':1,'coste_estimado_USD':None,
              'abstencion_esperada':True,'attempts':[{'status':'HTTP_503'}]}
        result=summarise([base])
        self.assertEqual(result['errores'],1)
        self.assertEqual(result['no_respondibles_con_abstencion'],0)
        self.assertEqual(result['casos_coste_desconocido'],1)
        self.assertIsNone(result['coste_estimado_conocido_USD'])
        self.assertEqual(result['llamadas_intentadas'],1)
        self.assertIsNone(result['latencia_media_generacion_segundos'])

    def test_unnecessary_abstention_does_not_count_as_answer(self):
        row={'recuperacion':{'paginas_referencia':1,'cobertura_paginas':1,'todas_paginas_en_top5':True},
             'segundos_recorrido':1,'seconds':1,'coste_estimado_USD':.001,'abstencion_esperada':False,
             'answer':{'abstencion':True},'attempts':[{'status':'ok'}]}
        result=summarise([row])
        self.assertEqual(result['respondibles_con_respuesta'],0)
        self.assertEqual(result['coincidencias_abstencion_esperada'],0)


if __name__=='__main__':unittest.main()
