import unittest

from template_relations import TEMPLATE_RELATIONS_PATH, relations_ofn, some


class TemplateRelationsTestCase(unittest.TestCase):

    def test_some_class(self):
        self.assertEqual("SC 'has part' some %", some("BFO:0000051"))

    def test_some_individual_split(self):
        self.assertEqual("TI 'in taxon' some % SPLIT=|", some("RO:0002162", kind="TI", split="|"))

    def test_unknown_relation(self):
        with self.assertRaises(ValueError):
            some("RO:9999999")

    def test_relations_file_up_to_date(self):
        # Regenerate with: python src/scripts/template_relations.py
        with open(TEMPLATE_RELATIONS_PATH, encoding="utf-8") as f:
            self.assertEqual(relations_ofn(), f.read())


if __name__ == '__main__':
    unittest.main()
