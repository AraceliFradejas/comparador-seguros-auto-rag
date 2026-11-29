"""Compruebo limpieza HTML y procedencias sin contar dos veces el catálogo."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from ingesta_multiformato import deduplicate, metadata_record, visible_html


class IngestionTests(unittest.TestCase):
    def test_html_hides_scripts_styles_and_navigation(self):
        self.assertEqual(visible_html('<nav>menú</nav><style>.x{}</style><script>secreto()</script><p>Coche &amp; seguro</p>'), 'Coche & seguro')

    def test_csv_json_merge_and_keep_both_provenances(self):
        row = {'id':'A', 'producto':'Auto', 'referencia':'2026'}
        result = deduplicate([metadata_record(row,'CSV','a.csv'), metadata_record(row,'JSON','a.json')])
        self.assertEqual(len(result), 1)
        self.assertEqual({p['format'] for p in result[0]['provenance']}, {'CSV','JSON'})
        self.assertFalse(result[0]['coverage_evidence'])

    def test_different_document_or_page_not_merged(self):
        a = {'kind':'clausula_pdf','document_id':'A','page_pdf':1,'text':'igual','provenance':[]}
        b = dict(a,page_pdf=2)
        c = dict(a,document_id='B')
        self.assertEqual(len(deduplicate([a,b,c])),3)

    def test_changed_metadata_not_silently_merged(self):
        a = metadata_record({'id':'A','referencia':'2025'},'CSV','a.csv')
        b = metadata_record({'id':'A','referencia':'2026'},'JSON','a.json')
        self.assertEqual(len(deduplicate([a,b])),2)


if __name__ == '__main__':
    unittest.main()
