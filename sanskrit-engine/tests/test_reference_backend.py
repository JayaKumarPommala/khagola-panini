"""Separate external witness/regression tests; native tests need no dependency."""
from collections import Counter
from importlib.util import find_spec
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from sanskrit_engine.catalogue import coverage, load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import (
    ReferenceEngine, Step, Derivation, validate_witnesses, witness_data,
)

from sanskrit_engine.rust_reference import RUST_ENV, is_rust_request, check_request

HAS_REFERENCE = find_spec("vidyut") is not None
HAS_RUST = bool(os.environ.get(RUST_ENV)) and HAS_REFERENCE

BHU = dict(kind="tinanta", root="BU", gana="Bhvadi", lakara="Lat",
           prayoga="Kartari", purusha="Prathama", vacana="Eka")
RAMA = dict(kind="subanta", stem="rAma", linga="Pum", vibhakti="Prathama",
            vacana="Eka")


class ReferenceLedgerTests(unittest.TestCase):
    def test_unique_coverage_and_native_distinction(self):
        cases, rules = witness_data()
        native = set(HANDLERS)
        reference = set(rules)
        self.assertEqual(len(native), 95)
        self.assertEqual(len(reference), 1711)
        self.assertEqual(len(reference - native), 1662)
        self.assertEqual(len(reference & native), 49)
        self.assertEqual(len(cases), 1174)
        self.assertLessEqual(reference, {s.id for s in load()})
        self.assertEqual(set(cases), {row["case_id"] for row in rules.values()})
        changed = {k for k, row in rules.items() if row["event_kind"] == "changed_terms"}
        self.assertEqual(len(changed - native), 1396)
        c = coverage()
        self.assertEqual(c["without_mapped_handler"], 3888)
        self.assertEqual(c["reference_rust_rules"], 834)
        self.assertEqual(c["reference_python_rules"], 877)
        self.assertEqual(c["combined_mapped_rules"], 1757)
        self.assertEqual(c["without_either_mapping"], 2226)
        self.assertEqual(sum(ch["combined_mapped"] for ch in c["chapters"].values()), 1757)
        self.assertEqual(sum(ch["without_either_mapping"] for ch in c["chapters"].values()), 2226)

    def test_snapshot_immutable_to_callers(self):
        cases, rules = witness_data()
        cases.clear()
        rules.clear()
        self.assertEqual(len(witness_data()[1]), 1711)

    def test_other_rule_sources_are_not_counted(self):
        d = Derivation("a", (Step("Varttika", "1.1.1", ("a",)),
                             Step("Ashtadhyayi", "1.1.2", ("a",))))
        self.assertEqual(d.ashtadhyayi_rules, {"1.1.2"})
        self.assertNotEqual(d.fingerprint, Derivation("a", tuple(reversed(d.steps))).fingerprint)

    def test_missing_or_incompatible_dependency(self):
        from importlib.metadata import PackageNotFoundError
        with patch("sanskrit_engine.reference_backend.version", side_effect=PackageNotFoundError):
            with self.assertRaisesRegex(RuntimeError, "not installed"):
                ReferenceEngine()
        with patch("sanskrit_engine.reference_backend.version", return_value="99.0"):
            with self.assertRaisesRegex(RuntimeError, "requires vidyut==0.4.0"):
                ReferenceEngine()


@unittest.skipUnless(HAS_REFERENCE, "install the reference extra to run Vidyut checks")
class ReferenceEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = ReferenceEngine()
        self.addCleanup(self.engine.close)

    def test_replay_all_mapped_witness_steps(self):
        self.assertEqual(validate_witnesses(self.engine, backend="python"), {
            "rules": 877, "cases": 461, "changed_terms": 729,
            "unchanged_or_initial_terms": 148,
        })

    def test_explicit_rule_dispatch_and_negative_query(self):
        self.assertEqual({x.text for x in self.engine.derive(BHU)}, {"Bavati"})
        self.assertEqual({x.text for x in self.engine.derive(RAMA)}, {"rAmaH"})
        self.assertEqual({x.text for x in self.engine.derive_for_rule("3.1.68", BHU)}, {"Bavati"})
        self.assertFalse(self.engine.derive_for_rule("3.1.68", RAMA))
        self.assertTrue(self.engine.derive_for_rule("3.1.68"))
        with self.assertRaises(KeyError):
            self.engine.derive_for_rule("99.99.99", BHU)

    def test_invalid_request_rejected(self):
        for req in [None, {}, {"kind": []}, dict(BHU, root="भू"),
                    dict(BHU, gana="bogus"), dict(BHU, case="nominative"),
                    dict(BHU, prefixes="pra"), dict(RAMA, nyap="yes")]:
            with self.subTest(request=req):
                with self.assertRaises(ValueError):
                    self.engine.derive(req)

    def test_existing_nsu_paradigms(self):
        # Reference root spellings and gaṇas from the pinned Dhātupāṭha.
        from vidyut.lipi import Scheme, transliterate
        data = json.loads((Path(__file__).parent / "fixtures/nsu_paradigms.json").read_text())
        roots = {"bhū": ("BU", "Bhvadi"), "paṭh": ("paWa~", "Bhvadi"),
                 "ji": ("ji\\", "Bhvadi"), "vad": ("vada~", "Bhvadi"),
                 "likh": ("liKa~", "Tudadi"), "nī": ("RI\\Y", "Bhvadi")}
        def surfaces(request):
            return {transliterate(d.text, Scheme.Slp1, Scheme.Devanagari)
                    for d in self.engine.derive(request)}
        matches = 0
        for root, table in data["verbs"].items():
            r, g = roots[root]
            for person, row in zip(("Prathama", "Madhyama", "Uttama"), table["forms"]):
                for number, expected in zip(("Eka", "Dvi", "Bahu"), row.split()):
                    with self.subTest(root=root, person=person, number=number):
                        self.assertIn(expected, surfaces(dict(BHU, root=r, gana=g,
                                                              purusha=person, vacana=number)))
                        matches += 1
        for case, v in zip(("nominative", "accusative", "instrumental", "dative",
                            "ablative", "genitive", "locative", "vocative"),
                           ("Prathama", "Dvitiya", "Trtiya", "Caturthi", "Panchami",
                            "Sasthi", "Saptami", "Sambodhana")):
            for number, expected in zip(("Eka", "Dvi", "Bahu"), data["rāma"]["forms"][case].split()):
                with self.subTest(case=case, number=number):
                    actual = surfaces(dict(RAMA, vibhakti=v, vacana=number))
                    if case == "accusative" and number == "Eka":
                        # Same documented citation-form difference as native tests.
                        self.assertEqual(actual, {"रामम्"})
                        self.assertEqual(expected, "रामं")
                    else:
                        self.assertIn(expected, actual)
                        matches += 1
        self.assertEqual(matches, 77)


class RustLedgerTests(unittest.TestCase):
    def test_rust_extension_is_separate_and_append_only(self):
        cases, rules = witness_data()
        rust = {rid for rid,row in rules.items() if is_rust_request(cases[row["case_id"]])}
        self.assertEqual(len(rust), 834)
        self.assertFalse(rust & set(HANDLERS))
        self.assertEqual(sum(rules[rid]["event_kind"] == "changed_terms" for rid in rust), 707)
        self.assertEqual(sum(is_rust_request(req) for req in cases.values()), 713)
        for req in cases.values():
            if is_rust_request(req):
                check_request(req)
        # Provenance is tied to the selected request, not inferred from a test name.
        path = Path(__file__).parents[1] / "sanskrit_engine/data/reference_witnesses.json"
        meta = json.loads(path.read_text())["rust_surveys"][-1]
        self.assertEqual(set(meta["case_tests"]), {key for key,req in cases.items() if is_rust_request(req)})
        self.assertEqual(meta["upstream_integration_tests_passed"], 3096)
        self.assertFalse(meta["observed_not_replayed_ids"])

    def test_invalid_rust_request_rejected(self):
        for req in ({}, {"kind":"rust_krdanta","args":{},"options":{}},
                    {"kind":"rust_vakya","args":[], "options":{"chandasi":True,"nlp":0,"svaras":False}}):
            with self.subTest(request=req), self.assertRaises(ValueError):
                check_request(req)


@unittest.skipUnless(HAS_RUST, "set KHAGOLA_VIDYUT_RUST_REPLAY to verify Rust witnesses")
class RustReferenceTests(unittest.TestCase):
    def setUp(self):
        self.engine = ReferenceEngine()
        self.addCleanup(self.engine.close)

    def test_replay_full_union(self):
        self.assertEqual(validate_witnesses(self.engine), {
            "rules":1711,"cases":1174,"changed_terms":1436,
            "unchanged_or_initial_terms":275,
        })

    def test_upapada_and_compound_rules_execute(self):
        self.assertIn("SatruGAta", {p.text for p in self.engine.derive_for_rule("3.2.1")})
        self.assertIn("dvipadA", {p.text for p in self.engine.derive_for_rule("2.2.24")})
        self.assertFalse(self.engine.derive_for_rule("3.2.1", RAMA))

    def test_missing_rust_backend_fails_closed(self):
        with patch.dict(os.environ, {RUST_ENV:""}):
            with ReferenceEngine() as engine:
                with self.assertRaisesRegex(RuntimeError,"not configured"):
                    engine.derive_for_rule("3.2.1")
