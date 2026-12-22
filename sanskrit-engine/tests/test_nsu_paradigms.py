"""Compare engine outputs with the NSU PDF's supported present and rāma tables."""
import json
from pathlib import Path
import unittest
from sanskrit_engine import conjugate, inflect
from sanskrit_engine.phonology import parse, render

DATA = json.loads((Path(__file__).parent / "fixtures/nsu_paradigms.json").read_text())
NUMBERS = ("singular", "dual", "plural")


class NSUParadigmTests(unittest.TestCase):
    def test_present_tables(self):
        for root, table in DATA["verbs"].items():
            self.assertEqual(len(table["forms"]), 3)
            self.assertTrue(all(len(row.split()) == 3 for row in table["forms"]))
            for person, row in zip(("prathama", "madhyama", "uttama"), table["forms"]):
                for number, expected in zip(NUMBERS, row.split()):
                    with self.subTest(root=root, page=table["page"], person=person, number=number):
                        self.assertEqual(conjugate(root, person, number, script="iast").output,
                                         conjugate(root, person, number).output)
                        actual = conjugate(root, person, number).output
                        self.assertEqual(render(parse(actual), "devanagari"), expected)

    def test_rama_table(self):
        self.assertEqual(len(DATA["rāma"]["forms"]), 8)
        for case, row in DATA["rāma"]["forms"].items():
            self.assertEqual(len(row.split()), 3)
            for number, expected in zip(NUMBERS, row.split()):
                with self.subTest(case=case, number=number):
                    actual = inflect("राम", case, number, script="devanagari").output
                    # PDF prints रामं for citation-form accusative singular.
                    if (case, number) == ("accusative", "singular"):
                        self.assertEqual(actual, "रामम्")
                        self.assertEqual(expected, "रामं")
                    else:
                        self.assertEqual(actual, expected)
