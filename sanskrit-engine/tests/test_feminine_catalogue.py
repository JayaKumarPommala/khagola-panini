import sqlite3
import unittest
from sanskrit_engine import catalogue, corpus
from sanskrit_engine.feminine import inflect_ap

class CatalogueTests(unittest.TestCase):
    def test_catalogue(self):
        self.assertEqual(len(catalogue.load()),3983)
        self.assertEqual(catalogue.lookup("1.1.1").text,"वृद्धिरादैच्")
        self.assertGreater(catalogue.coverage()["bounded_handler_rules"],8)
    def test_install_idempotent(self):
        db=corpus.connect()
        self.addCleanup(db.close)
        self.assertEqual(catalogue.install(db),3983)
        self.assertEqual(catalogue.install(db),3983)
        corpus.create_run(db,catalogue.VERSION,"fixture")
        self.assertEqual(catalogue.install(db),3983)

class FeminineTests(unittest.TestCase):
    def test_lata(self):
        forms={
          "nominative":("latā","late","latāḥ"),
          "accusative":("latām","late","latāḥ"),
          "instrumental":("latayā","latābhyām","latābhiḥ"),
          "dative":("latāyai","latābhyām","latābhyaḥ"),
          "ablative":("latāyāḥ","latābhyām","latābhyaḥ"),
          "genitive":("latāyāḥ","latayoḥ","latānām"),
          "locative":("latāyām","latayoḥ","latāsu"),
          "vocative":("late","late","latāḥ"),
        }
        for case, values in forms.items():
            for number,expected in zip(("singular","dual","plural"),values):
                with self.subTest(case=case,number=number):
                    self.assertEqual(inflect_ap("latā",case,number).output,expected)
    def test_devanagari_and_invalid(self):
        self.assertEqual(inflect_ap("लता","dative","singular",script="devanagari").output,"लतायै")
        with self.assertRaises(ValueError):
            inflect_ap("deva","nominative","singular")
