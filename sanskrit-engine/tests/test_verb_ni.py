import unittest
from sanskrit_engine import conjugate


class NiTests(unittest.TestCase):
    def test_present(self):
        rows = {
            "prathama": ("nayati", "nayataḥ", "nayanti"),
            "madhyama": ("nayasi", "nayathaḥ", "nayatha"),
            "uttama": ("nayāmi", "nayāvaḥ", "nayāmaḥ"),
        }
        for person, forms in rows.items():
            for number, expected in zip(("singular", "dual", "plural"), forms):
                with self.subTest(person=person, number=number):
                    self.assertEqual(conjugate("nī", person, number).output, expected)

    def test_trace(self):
        result = conjugate("नी", "prathama", "singular", script="devanagari")
        self.assertEqual(result.output, "नयति")
        steps = {e.rule: e for e in result.trace}
        self.assertEqual(steps["7.3.84"].after, "ne + a + ti")
        self.assertEqual(steps["6.1.78"].after, "nay + a + ti")
        self.assertLess([e.rule for e in result.trace].index("7.3.84"),
                        [e.rule for e in result.trace].index("6.1.78"))

    def test_bhu_still_uses_av(self):
        trace = conjugate("bhū", "prathama", "singular").trace
        self.assertEqual(next(e.after for e in trace if e.rule == "6.1.78"),
                         "bhav + a + ti")
