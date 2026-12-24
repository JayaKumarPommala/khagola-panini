import unittest
from sanskrit_engine import conjugate
from sanskrit_engine.affixes import markers, strip_markers

class AffixDerivationTests(unittest.TestCase):
    def test_instructional_markers(self):
        expected={"śap":("a",), "tip":("t","i"), "tas":("t","a","s"),
                  "jhi":("jh","i"), "sip":("s","i"), "thas":("th","a","s"),
                  "tha":("th","a"), "mip":("m","i"),
                  "vas":("v","a","s"), "mas":("m","a","s")}
        for affix,plain in expected.items():
            with self.subTest(affix=affix):
                self.assertEqual(strip_markers(affix),plain)
        self.assertEqual([(m.sound,m.rule) for m in markers("śap")],
                         [("ś","1.3.8"),("p","1.3.3")])
        self.assertEqual(markers("jhi"),())
        with self.assertRaises(ValueError): markers("unlisted")

    def test_all_supported_present_forms(self):
        tails=("ati","ataḥ","anti","asi","athaḥ","atha","āmi","āvaḥ","āmaḥ")
        persons=("prathama","madhyama","uttama")
        numbers=("singular","dual","plural")
        for root in ("paṭh","likh","vad","cal"):
            for j,person in enumerate(persons):
                for k,number in enumerate(numbers):
                    with self.subTest(root=root,person=person,number=number):
                        result=conjugate(root,person,number)
                        self.assertEqual(result.output,root+tails[j*3+k])
                        self.assertEqual(result.trace[0].rule,"3.4.78")
                        self.assertEqual(result.trace[1].rule,"3.1.68")

    def test_special_steps(self):
        plural=conjugate("paṭh","prathama","plural")
        self.assertIn("7.1.3",[e.rule for e in plural.trace])
        self.assertIn("6.1.97",[e.rule for e in plural.trace])
        first=conjugate("paṭh","uttama","singular")
        self.assertIn("7.3.101",[e.rule for e in first.trace])
        dual=conjugate("paṭh","prathama","dual")
        self.assertEqual(dual.trace[-1].rule,"8.3.15")
        self.assertEqual(dual.trace[-1].after,"paṭhataḥ")
