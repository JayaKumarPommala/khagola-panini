"""Separate external witness/regression tests; native tests need no dependency."""
from collections import Counter
from importlib.util import find_spec
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from sanskrit_engine.catalogue import coverage, load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import (
    ReferenceEngine, Step, Derivation, validate_witnesses, witness_data,
)

HAS_REFERENCE = find_spec("vidyut") is not None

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
        self.assertEqual(len(reference), 877)
        self.assertEqual(len(reference - native), 828)
        self.assertEqual(len(reference & native), 49)
        self.assertEqual(len(cases), 461)
        self.assertLessEqual(reference, {s.id for s in load()})
        self.assertEqual(set(cases), {row["case_id"] for row in rules.values()})
        changed = {k for k, row in rules.items() if row["event_kind"] == "changed_terms"}
        self.assertEqual(len(changed - native), 689)
        c = coverage()
        self.assertEqual(c["without_mapped_handler"], 3888)
        self.assertEqual(c["combined_mapped_rules"], 923)
        self.assertEqual(c["without_either_mapping"], 3060)
        self.assertEqual(sum(ch["combined_mapped"] for ch in c["chapters"].values()), 923)
        self.assertEqual(sum(ch["without_either_mapping"] for ch in c["chapters"].values()), 3060)

    def test_snapshot_immutable_to_callers(self):
        cases, rules = witness_data()
        cases.clear()
        rules.clear()
        self.assertEqual(len(witness_data()[1]), 877)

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

    def test_replay_all_mapped_witness_steps(self):
        self.assertEqual(validate_witnesses(self.engine), {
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
