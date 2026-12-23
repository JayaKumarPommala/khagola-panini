import unittest
from sanskrit_engine.lexicon import Lexeme, Lexicon
from sanskrit_engine.segmenter import segment

class SegmenterTests(unittest.TestCase):
    def test_inverse_sandhi(self):
        lex=Lexicon((Lexeme("deva","masculine-a","fixture"),
                     Lexeme("aśva","masculine-a","fixture")))
        results=segment("devāśva",lex,max_words=2)
        self.assertTrue(any(tuple(w[0].lexeme.lemma for w in s.words)==("deva","aśva")
                            and s.rules[-1]==("6.1.101",) for s in results))
        with self.assertRaises(OverflowError):
            segment("devāśva",lex,max_states=1)
