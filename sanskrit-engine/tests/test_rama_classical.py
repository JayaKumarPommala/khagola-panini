"""Rāma paradigm; source locators and attestation limits in SOURCES.md."""
import unittest
from sanskrit_engine import inflect


class RamaTests(unittest.TestCase):
    def test_paradigm(self):
        rows = {
            "nominative": ("rāmaḥ", "rāmau", "rāmāḥ"),
            "accusative": ("rāmam", "rāmau", "rāmān"),
            "instrumental": ("rāmeṇa", "rāmābhyām", "rāmaiḥ"),
            "dative": ("rāmāya", "rāmābhyām", "rāmebhyaḥ"),
            "ablative": ("rāmāt", "rāmābhyām", "rāmebhyaḥ"),
            "genitive": ("rāmasya", "rāmayoḥ", "rāmāṇām"),
            "locative": ("rāme", "rāmayoḥ", "rāmeṣu"),
            "vocative": ("rāma", "rāmau", "rāmāḥ"),
        }
        for case, forms in rows.items():
            for number, expected in zip(("singular", "dual", "plural"), forms):
                with self.subTest(case=case, number=number):
                    self.assertEqual(inflect("rāma", case, number).output, expected)

    def test_retroflexion_is_scoped(self):
        for case, number in (("instrumental", "singular"), ("genitive", "plural")):
            trace = inflect("rāma", case, number).trace
            self.assertIn("8.4.2", [e.rule for e in trace])
        self.assertNotIn("8.4.2", [e.rule for e in inflect("deva", "instrumental", "singular").trace])
        self.assertNotIn("8.4.2", [e.rule for e in inflect("rāma", "accusative", "plural").trace])
        self.assertEqual(inflect("राम", "genitive", "plural", script="devanagari").output, "रामाणाम्")
