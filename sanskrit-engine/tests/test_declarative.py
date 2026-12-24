import unittest
from sanskrit_engine import join
from sanskrit_engine.declarative import vowel_junction

class DeclarativeTests(unittest.TestCase):
    def test_grid_matches_existing_engine(self):
        vowels=("a","ā","i","ī","u","ū","ṛ","ṝ","e","o","ai","au","ḷ")
        for boundary in ("internal","external","unspecified"):
            for a in vowels:
                for b in vowels:
                    with self.subTest(boundary=boundary,a=a,b=b):
                        old=join(a,b,boundary=boundary)
                        out,trace=vowel_junction(a,b,boundary=boundary)
                        self.assertEqual(out,old.output)
                        if trace:
                            self.assertEqual(trace[0].proposal.rule,old.steps[0].rule)
    def test_context(self):
        self.assertIsNone(vowel_junction("a","i",protected=True)[0])
        self.assertIsNone(vowel_junction("a","i",samhita=False)[0])
        self.assertEqual(vowel_junction("देव","इन्द्र",script="devanagari")[0],"देवेन्द्र")
