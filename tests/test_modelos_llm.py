"""Compruebo perfiles compatibles y cálculo de coste con tokens de ejemplo."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from generacion import model_options,ProviderFailure
from comparar_modelos_llm import estimated_cost


class ModelTests(unittest.TestCase):
    def test_sol_uses_reasoning_and_rejects_none(self):
        self.assertEqual(model_options({},'gpt-6.2-sol'),('low',1600))
        with self.assertRaises(ProviderFailure):model_options({'OPENAI_REASONING_EFFORT':'none'},'gpt-6.2-sol')

    def test_profiles_can_use_same_effort_and_limit(self):
        for model in ['gpt-5.4-mini-2026-03-17','gpt-6-luna','gpt-6.2-sol']:
            self.assertEqual(model_options({'OPENAI_REASONING_EFFORT':'low','OPENAI_MAX_OUTPUT_TOKENS':'3200'},model),('low',3200))
        with self.assertRaises(ProviderFailure):model_options({'OPENAI_MAX_OUTPUT_TOKENS':'x'},'gpt-6-luna')

    def test_cost_accounts_for_cache_and_unknown_usage(self):
        usage={'input_tokens':2000,'input_tokens_details':{'cached_tokens':500},'output_tokens':100}
        self.assertAlmostEqual(estimated_cost(usage,{'entrada':2,'entrada_cache':.1,'salida':10}),.00405)
        self.assertIsNone(estimated_cost(None,{}))


if __name__=='__main__':unittest.main()
