import unittest
from sanskrit_engine import join
from sanskrit_engine.engine import Proposal as P, RuleConflict, UnresolvedOption
from sanskrit_engine.paribhasha import (Ground, ScopedPrecedence, VOWEL_PRECEDENCE,
                                       equal_strength_pair)


class PrecedenceTests(unittest.TestCase):
    def test_actual_sandhi_exception_trace(self):
        result = join("dadhi", "iti")
        self.assertEqual(result.output, "dadhīti")
        d = result.steps[0].precedence[0]
        self.assertEqual((d.winner, d.defeated), ("6.1.101", "6.1.77"))
        self.assertEqual(d.grounds[0].basis, "exception")
        self.assertEqual(join("iti", "ādi").steps[0].precedence, ())

    def test_equal_strength_requires_declaration(self):
        a, b = P("6.1.9", 0, 1, ("x",)), P("6.1.10", 0, 1, ("y",))
        with self.assertRaises(RuleConflict):
            ScopedPrecedence().resolve((a, b), 1)
        with self.assertRaises(ValueError):
            equal_strength_pair(a.rule, b.rule, justification="")
        policy = ScopedPrecedence((equal_strength_pair(a.rule, b.rule,
                                   justification="Synthetic equal-strength fixture"),))
        winner, decisions = policy.resolve((a, b), 1)
        self.assertEqual(winner, b)
        self.assertEqual(decisions[0].grounds[0].basis, "1.4.2")

    def test_no_global_later_rule_wins(self):
        with self.assertRaises(RuleConflict):
            VOWEL_PRECEDENCE.resolve((P("6.1.77", 0, 1, ("x",)),
                                      P("6.1.88", 0, 1, ("y",))), 1)

    def test_transitive_evidence_and_cycles(self):
        def g(a, b):
            return Ground(a, b, "fixture", "test", "test")
        p = ScopedPrecedence((g("a", "b"), g("b", "c")))
        winner, ds = p.resolve([P(x, 0, 1, (x,)) for x in ("a", "b", "c")], 1)
        self.assertEqual(winner.rule, "a")
        self.assertEqual(len(ds[1].grounds), 2)
        with self.assertRaises(RuleConflict):
            ScopedPrecedence((g("a", "b"), g("b", "a")))

    def test_options_and_visibility(self):
        a = P("6.1.77", 0, 1, ("x",), optional=True)
        b = P("6.1.101", 0, 1, ("y",))
        with self.assertRaises(UnresolvedOption):
            VOWEL_PRECEDENCE.resolve((a, b), 1)
        winner, ds = VOWEL_PRECEDENCE.resolve((a, b), 1, options={a.rule: False})
        self.assertEqual((winner, ds), (b, ()))
        winner, ds = VOWEL_PRECEDENCE.resolve((a, b), 1, visible=lambda p: p == b)
        self.assertEqual((winner, ds), (b, ()))
