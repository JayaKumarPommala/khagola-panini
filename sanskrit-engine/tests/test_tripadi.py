import unittest
from sanskrit_engine.tripadi import TripadiHistory, pause_final_s, rule_key, is_tripadi


class TripadiTests(unittest.TestCase):
    def test_later_change_hidden_from_earlier_reader(self):
        h = TripadiHistory(("s",))
        a = h.substitute("8.2.66", 0, "s", "r")
        b = h.substitute("8.3.15", 0, "r", "ḥ")
        early = h.view("8.2.70")
        self.assertEqual(early.tokens, ("r",))
        self.assertEqual(early.visible, (a,))
        self.assertEqual(early.hidden, (b,))
        self.assertEqual(h.view("8.2.66").tokens, ("s",))
        self.assertEqual(h.view("6.1.77").tokens, ("s",))
        self.assertEqual(h.view("8.3.16").tokens, ("ḥ",))
        self.assertEqual(h.surface(), ("ḥ",))

    def test_fixed_slots_and_write_guards(self):
        h = TripadiHistory(("s", "a"))
        h.substitute("8.3.15", 0, "s", "ḥ")
        h.substitute("8.2.66", 1, "a", "ā")
        self.assertEqual(h.view("8.2.70").tokens, ("s", "ā"))
        with self.assertRaises(ValueError):
            h.substitute("8.2.66", 0, "s", "r")
        with self.assertRaises(ValueError):
            h.substitute("6.1.77", 1, "a", "i")
        with self.assertRaises(ValueError):
            h.substitute("8.4.1", 1, "a", "i")
        with self.assertRaises(IndexError):
            h.substitute("8.4.1", 2, "a", "i")

    def test_source_example_and_pause(self):
        self.assertEqual(pause_final_s("rāmas"), ("rāmar", "rāmaḥ"))
        with self.assertRaises(ValueError):
            pause_final_s("punar")

    def test_rule_numbers(self):
        self.assertLess(rule_key("8.2.9"), rule_key("8.2.66"))
        self.assertFalse(is_tripadi("8.1.16"))
        self.assertTrue(is_tripadi("8.2.1"))
        for bad in ("8.2", "9.1.1", "8.5.1", "8.2.0"):
            with self.assertRaises(ValueError):
                rule_key(bad)
