import unittest
from sanskrit_engine.stop_sandhi import join_stops

class StopTests(unittest.TestCase):
    def test_voicing_and_devoicing(self):
        for a,b,out in [("tat","api","tadapi"),("vāk","indra","vāgindra"),
                        ("tad","paṭhati","tatpaṭhati"),
                        ("tat","pibati","tatpibati"),
                        ("vāk","gacchati","vāggacchati")]:
            with self.subTest(a=a,b=b):
                r=join_stops(a,b,pada_boundary=True,samhita=True)
                self.assertEqual(r.output,out)
        self.assertEqual([e.rule for e in join_stops("tad","paṭhati",pada_boundary=True,samhita=True).trace],
                         ["8.4.55"])

    def test_compiled_jash_rule_across_supported_stops(self):
        from sanskrit_engine.stop_sandhi import ROWS
        for row in ROWS:
            for stop, voiced in zip(row[:2],row[2:]):
                with self.subTest(stop=stop):
                    result=join_stops("a"+stop,"a",pada_boundary=True,samhita=True)
                    self.assertEqual(result.output,"a"+voiced+"a")
                    self.assertIn("8.2.39",[event.rule for event in result.trace])
        for voiced in ("g","gh","ḍ","ḍh","d","dh","b","bh"):
            result=join_stops("a"+voiced,"a",pada_boundary=True,samhita=True)
            self.assertEqual(result.output,"a"+voiced+"a")
            self.assertNotIn("8.2.39",[event.rule for event in result.trace])

    def test_context_and_exclusions(self):
        self.assertEqual(join_stops("tat","api").status,"blocked")
        for a,b in [("vāk","ca"),("tat","ṭīkā"),("vāc","atra")]:
            self.assertEqual(join_stops(a,b,pada_boundary=True,samhita=True).status,"unsupported")
    def test_devanagari(self):
        self.assertEqual(join_stops("तत्","अपि",pada_boundary=True,samhita=True,
                                    script="devanagari").output,"तदपि")

    def test_palatalization(self):
        for left,right,out in [("tat","ca","tacca"),("tat","janaḥ","tajjanaḥ"),
                               ("tad","chāyā","tacchāyā")]:
            self.assertEqual(join_stops(left,right,pada_boundary=True,samhita=True).output,out)
        rules=[e.rule for e in join_stops("tat","ca",pada_boundary=True,samhita=True).trace]
        self.assertEqual(rules,["8.2.39","8.4.40","8.4.55"])
