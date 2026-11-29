"""Compruebo mi fusión por rangos sin descargar ni ejecutar un modelo."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from vectorial import rrf


class FusionTests(unittest.TestCase):
    def test_fusion_rewards_shared_candidate(self):
        a={'chunk_id':'a','score':1000};b={'chunk_id':'b','score':.1};c={'chunk_id':'c','score':.9}
        hits=rrf([[a,b],[c,b]])
        self.assertEqual(hits[0]['chunk_id'],'b')
        self.assertAlmostEqual(hits[0]['score'],2/62)

    def test_duplicate_in_one_list_not_counted_twice(self):
        hits=rrf([[{'chunk_id':'a'},{'chunk_id':'a'}]])
        self.assertEqual(len(hits),1)
        self.assertAlmostEqual(hits[0]['score'],1/61)

    def test_ties_and_empty_lists(self):
        self.assertEqual([r['chunk_id'] for r in rrf([[{'chunk_id':'z'}],[{'chunk_id':'a'}]])],['a','z'])
        self.assertEqual(rrf([[],[]]),[])
        with self.assertRaises(ValueError):rrf([],constant=0)


if __name__=='__main__':unittest.main()
