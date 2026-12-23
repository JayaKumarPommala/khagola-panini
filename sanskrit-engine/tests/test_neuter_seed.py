import unittest
from sanskrit_engine.neuter import inflect_neuter
from sanskrit_engine import corpus, seed

class NeuterTests(unittest.TestCase):
    def test_paradigm(self):
        expected = {
            "nominative": ("phalam","phale","phalāni"),
            "accusative": ("phalam","phale","phalāni"),
            "vocative": ("phala","phale","phalāni"),
            "instrumental": ("phalena","phalābhyām","phalaiḥ"),
            "dative": ("phalāya","phalābhyām","phalebhyaḥ"),
            "ablative": ("phalāt","phalābhyām","phalebhyaḥ"),
            "genitive": ("phalasya","phalayoḥ","phalānām"),
            "locative": ("phale","phalayoḥ","phaleṣu"),
        }
        for case, forms in expected.items():
            for num, form in zip(("singular","dual","plural"),forms):
                with self.subTest(case=case,num=num):
                    self.assertEqual(inflect_neuter("phala",case,num).output,form)
    def test_seed_idempotent(self):
        db = corpus.connect()
        try:
            seed.install(db)
            seed.install(db)
            self.assertEqual(db.execute("SELECT count(*) FROM panini_rules").fetchone()[0],14)
        finally:
            db.close()
