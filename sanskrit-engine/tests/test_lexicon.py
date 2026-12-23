import unittest
from sanskrit_engine.lexicon import Lexeme, Lexicon
from sanskrit_engine import corpus, bridge

class LexiconTests(unittest.TestCase):
    def test_inverse_and_ambiguity(self):
        lex=Lexicon((Lexeme("latā","feminine-ap","fixture"),
                     Lexeme("phala","neuter-a","fixture"),
                     Lexeme("paṭh","class1-parasmaipada-lat","fixture")))
        analyses=lex.analyze("लते",script="devanagari")
        self.assertEqual({(a.features.case,a.features.number) for a in analyses},
                         {("nominative","dual"),("accusative","dual"),("vocative","singular"),("vocative","dual")})
        self.assertEqual(lex.analyze("paṭhati")[0].features.tense,"laṭ")
        self.assertEqual(lex.analyze("deva"),())
    def test_persist(self):
        lex=Lexicon((Lexeme("latā","feminine-ap","fixture"),))
        analysis=lex.analyze("latāyai")[0]
        db=corpus.connect()
        self.addCleanup(db.close)
        run=bridge.save_analysis(db,analysis)
        self.assertEqual(corpus.read_trace(db,run,0),analysis.trace)
        self.assertEqual(db.execute("SELECT surface FROM word_analysis WHERE run_id=?",(run,)).fetchone()[0],"latāyai")
