import unittest
from sanskrit_engine import join
from sanskrit_engine.rule_scope import Binding, Scope, ScopeError, ScopeRegistry, VOWEL_SCOPE


class ScopeTests(unittest.TestCase):
    def test_source_provenance(self):
        bindings = {b.name: (b.value, b.source) for b in VOWEL_SCOPE.resolve("6.1.78")}
        self.assertEqual(bindings, {"context": ("samhita", "6.1.72"),
                                    "following": ("ac", "6.1.77")})
        self.assertFalse(VOWEL_SCOPE.matches("6.1.78", {"following": "ac"}))

    def test_override_and_omission(self):
        r = ScopeRegistry((Scope("a", local=(Binding("x", "1", "a"),)),
                           Scope("b", ("a",), (Binding("x", "2", "b"),)),
                           Scope("c", ("b",), omit=("x",))))
        self.assertEqual(r.resolve("b"), (Binding("x", "2", "b"),))
        self.assertEqual(r.resolve("c"), ())

    def test_invalid_graphs(self):
        for scopes, key in [
            ((Scope("a", ("b",)), Scope("b", ("a",))), "a"),
            ((Scope("a", ("missing",)),), "a"),
            ((Scope("a", local=(Binding("x", "1", "a"),)),
              Scope("b", local=(Binding("x", "2", "b"),)),
              Scope("c", ("a", "b"))), "c"),
        ]:
            with self.subTest(key=key), self.assertRaises(ScopeError):
                ScopeRegistry(scopes).resolve(key)

    def test_sandhi_context(self):
        self.assertEqual(join("iti", "ādi").output, "ityādi")
        self.assertEqual(join("ne", "ana", boundary="internal").steps[0].rule, "6.1.78")
        self.assertEqual(join("iti", "ādi", samhita=False).status, "blocked")
        with self.assertRaises(ValueError):
            join("iti", "ādi", samhita="yes")
