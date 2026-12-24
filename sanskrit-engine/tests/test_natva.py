import unittest
from sanskrit_engine.natva import apply_natva
from sanskrit_engine.phonology import parse, render
from sanskrit_engine import inflect


class NatvaTests(unittest.TestCase):
    def test_intervening_sounds_and_blockers(self):
        for before, after in (("rāmena", "rāmeṇa"), ("rāmānām", "rāmāṇām"),
                              ("uṣna", "uṣṇa"), ("rnak", "rṇak"),
                              ("ranata", "raṇata"), ("ratana", "ratana"),
                              ("rāman", "rāman")):
            with self.subTest(before=before):
                out, _ = apply_natva(parse(before), same_pada=True)
                self.assertEqual(render(out), after)

    def test_pada_and_final_exclusion(self):
        original = parse("rāmān")
        out, steps = apply_natva(original, same_pada=True)
        self.assertEqual(out, original)
        self.assertEqual(steps[0].rule, "8.4.37")
        self.assertTrue(steps[0].blocked)
        self.assertEqual(apply_natva(parse("rāmena"), same_pada=False),
                         (parse("rāmena"), ()))

    def test_num_must_be_explicit(self):
        tokens = parse("raṃna")
        self.assertEqual(render(apply_natva(tokens, same_pada=True)[0]), "raṃna")
        self.assertEqual(render(apply_natva(tokens, same_pada=True, num_positions=(2,))[0]), "raṃṇa")
        with self.assertRaises(ValueError):
            apply_natva(tokens, same_pada=True, num_positions=(0,))

    def test_nominal_regression(self):
        self.assertEqual(inflect("rāma", "instrumental", "singular").output, "rāmeṇa")
        self.assertEqual(inflect("rāma", "accusative", "plural").output, "rāmān")
