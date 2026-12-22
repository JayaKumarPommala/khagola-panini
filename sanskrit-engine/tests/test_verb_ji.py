import unittest
from sanskrit_engine import conjugate


class JiTests(unittest.TestCase):
    def test_sanskrit_university_paradigm(self):
        rows = {
            "prathama": ("जयति", "जयतः", "जयन्ति"),
            "madhyama": ("जयसि", "जयथः", "जयथ"),
            "uttama": ("जयामि", "जयावः", "जयामः"),
        }
        for person, forms in rows.items():
            for number, expected in zip(("singular", "dual", "plural"), forms):
                with self.subTest(person=person, number=number):
                    self.assertEqual(conjugate("जि", person, number,
                                               script="devanagari").output, expected)

    def test_trace(self):
        result = conjugate("ji", "prathama", "singular")
        steps = {e.rule: e for e in result.trace}
        self.assertEqual(steps["7.3.84"].after, "je + a + ti")
        self.assertEqual(steps["6.1.78"].after, "jay + a + ti")
