import copy
import unittest
from sanskrit_engine.grammar_vm import compile_grammar, core_grammar, MissingContext
from sanskrit_engine.engine import RuleConflict, UnresolvedOption
from sanskrit_engine.affixes import AFFIXES, markers, strip_markers
from sanskrit_engine.phonology import parse, VOWELS
from sanskrit_engine.designations import designation


def document(*rules, grounds=()):
    return {"classes": {"sound": ["a", "i"]},
            "transforms": {"long": {"a": "ā", "i": "ī"}},
            "rules": list(rules), "grounds": list(grounds)}


class GrammarVMTests(unittest.TestCase):
    def compile(self, doc):
        return compile_grammar(doc, source_ids={"1.1.1", "1.1.2", "1.3.9"})

    def test_focus_insertion_and_deletion(self):
        rule = {"id": "1.1.1", "pattern": ["a", "i"],
                "focus": [1, 1], "emit": ["y"], "when": {"licensed": True}}
        out, trace = self.compile(document(rule)).run(("a", "i"), context={"licensed": True})
        self.assertEqual(out, ("a", "y", "i"))
        self.assertEqual(trace[0].proposal.start, trace[0].proposal.stop)
        delete = {"id": "1.3.9", "pattern": ["@sound"], "emit": []}
        self.assertEqual(self.compile(document(delete)).run(("a", "x", "i"))[0], ("x",))

    def test_transform_and_context(self):
        rule = {"id": "1.1.1", "pattern": ["@sound"],
                "emit": [{"ref": 0, "transform": "long"}],
                "when": {"licensed": True}}
        vm = self.compile(document(rule))
        with self.assertRaises(MissingContext):
            vm.run(("a",))
        self.assertEqual(vm.run(("a",), context={"licensed": False})[0], ("a",))
        self.assertEqual(vm.run(("a",), context={"licensed": 1})[0], ("a",))
        self.assertEqual(vm.run(("a",), context={"licensed": True})[0], ("ā",))
        self.assertEqual(vm.run(("x",))[0], ("x",))

    def test_conflict_and_optional_are_explicit(self):
        a = {"id": "1.1.1", "pattern": ["a"], "emit": ["x"]}
        b = {"id": "1.1.2", "pattern": ["a"], "emit": ["y"]}
        with self.assertRaises(RuleConflict):
            self.compile(document(a, b)).run(("a",))
        b["optional"] = True
        vm = self.compile(document(a, b))
        with self.assertRaises(UnresolvedOption):
            vm.run(("a",))
        self.assertEqual(vm.run(("a",), options={"1.1.2": False})[0], ("x",))

    def test_reject_invalid_definitions(self):
        base = {"id": "1.1.1", "pattern": ["@sound"], "emit": [{"ref": 0}]}
        for change in ({"id": "9.9.9"}, {"pattern": ["@missing"]},
                       {"focus": [1, 0]}, {"emit": [{"ref": 2}]},
                       {"emit": [{"ref": 0, "transform": "missing"}]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.compile(document(dict(base, **change)))
        with self.assertRaises(ValueError):
            self.compile(document(base, copy.deepcopy(base)))

    def test_declared_phases_run_in_documented_order(self):
        first = {"id":"1.1.1","pattern":["a"],"emit":["b"],"phase":"first"}
        second = {"id":"1.1.2","pattern":["b"],"emit":["c"],"phase":"second"}
        doc = document(first, second)
        doc["phase_order"] = ["first","second"]
        output, trace = self.compile(doc).run(("a",))
        self.assertEqual(output, ("c",))
        self.assertEqual([event.proposal.rule for event in trace], ["1.1.1","1.1.2"])
        doc["phase_order"] = ["second","first"]
        output, trace = self.compile(doc).run(("a",))
        self.assertEqual(output, ("b",))
        self.assertEqual([event.proposal.rule for event in trace], ["1.1.1"])

    def test_affix_marker_deletion(self):
        for name in AFFIXES:
            removed = {m.index for m in markers(name)}
            expected = tuple(s for i, s in enumerate(parse(name)) if i not in removed)
            self.assertEqual(strip_markers(name), expected, name)
        out, trace = core_grammar().run(("it:k", "a", "it:p"), context={"domain": "affix"})
        self.assertEqual(out, ("a",))
        self.assertEqual([e.proposal.rule for e in trace], ["1.3.9", "1.3.9"])

    def test_designations(self):
        for sound in VOWELS:
            expected = (("vṛddhi",) if sound in ("ā", "ai", "au") else
                        ("guṇa",) if sound in ("a", "e", "o") else ())
            self.assertEqual(designation(sound), expected, sound)
