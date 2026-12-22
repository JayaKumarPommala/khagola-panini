"""Paradigm checked against Siddhāntakaumudī, tiṅantabhvādiprakaraṇam."""
import unittest
from sanskrit_engine import conjugate


class BhuTests(unittest.TestCase):
    def test_siddhantakaumudi_paradigm(self):
        rows = {
            "prathama": ("bhavati", "bhavataḥ", "bhavanti"),
            "madhyama": ("bhavasi", "bhavathaḥ", "bhavatha"),
            "uttama": ("bhavāmi", "bhavāvaḥ", "bhavāmaḥ"),
        }
        for person, forms in rows.items():
            for number, expected in zip(("singular", "dual", "plural"), forms):
                with self.subTest(person=person, number=number):
                    self.assertEqual(conjugate("bhū", person, number).output, expected)

    def test_guna_and_ec_trace(self):
        result = conjugate("भू", "prathama", "singular", script="devanagari")
        self.assertEqual(result.output, "भवति")
        steps = {e.rule: e for e in result.trace}
        self.assertEqual(steps["7.3.84"].after, "bho + a + ti")
        self.assertEqual(steps["6.1.78"].after, "bhav + a + ti")
        self.assertLess([e.rule for e in result.trace].index("7.3.84"),
                        [e.rule for e in result.trace].index("6.1.78"))

    def test_other_roots_do_not_gain_guna(self):
        self.assertNotIn("7.3.84", [e.rule for e in
                         conjugate("paṭh", "prathama", "singular").trace])
