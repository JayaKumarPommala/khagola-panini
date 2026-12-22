import unittest
from sanskrit_engine import inflect
from sanskrit_engine.affixes import markers, strip_markers

class NominalDerivationTests(unittest.TestCase):
    def test_complete_supported_paradigm(self):
        forms={
          "nominative": ("devaḥ","devau","devāḥ"),
          "accusative": ("devam","devau","devān"),
          "instrumental": ("devena","devābhyām","devaiḥ"),
          "dative": ("devāya","devābhyām","devebhyaḥ"),
          "ablative": ("devāt","devābhyām","devebhyaḥ"),
          "genitive": ("devasya","devayoḥ","devānām"),
          "locative": ("deve","devayoḥ","deveṣu"),
          "vocative": ("deva","devau","devāḥ"),
        }
        for case,row in forms.items():
            for number,expected in zip(("singular","dual","plural"),row):
                with self.subTest(case=case,number=number):
                    result=inflect("deva",case,number)
                    self.assertEqual(result.output,expected)
                    self.assertEqual(result.method,"bounded suP derivation")
                    self.assertTrue(result.trace)
        for stem in ("gaja","loka","bāla","aśva","megha"):
            for case,row in forms.items():
                for number,expected in zip(("singular","dual","plural"),row):
                    self.assertEqual(inflect(stem,case,number).output,stem[:-1]+expected[3:])

    def test_marker_identity(self):
        self.assertEqual([(m.sound,m.rule) for m in markers("su")],[("u","1.3.2")])
        self.assertEqual([(m.sound,m.rule) for m in markers("jas")],[("j","1.3.7")])
        self.assertEqual([(m.sound,m.rule) for m in markers("auṭ")],[("ṭ","1.3.3")])
        self.assertEqual(strip_markers("śas"),("a","s"))
        self.assertEqual(strip_markers("nuṭ"),("n",))

    def test_rule_traces(self):
        def rules(case,n):return [e.rule for e in inflect("देव",case,n,script="devanagari").trace]
        self.assertIn("6.1.103",rules("accusative","plural"))
        self.assertIn("7.1.9",rules("instrumental","plural"))
        self.assertIn("7.1.54",rules("genitive","plural"))
        self.assertIn("7.3.104",rules("locative","dual"))
        self.assertIn("8.3.59",rules("locative","plural"))
        self.assertIn("6.1.69",rules("vocative","singular"))
        self.assertEqual(inflect("देव","locative","plural",script="devanagari").output,"देवेषु")
