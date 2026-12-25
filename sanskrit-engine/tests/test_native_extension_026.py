"""Coverage and source checks for the native rule extension."""
import csv
from collections import Counter
from importlib.resources import files
import unicodedata
import unittest

from sanskrit_engine import affix_licensing, compound_accent
from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import witness_data
from sanskrit_engine.pvm_reference import witness_data as pvm_witnesses

def normalized(text):
    return ''.join(c for c in unicodedata.normalize('NFC', text)
                   if not c.isspace() and c not in '\u200c\u200d')

class NativeExtension026Tests(unittest.TestCase):
    def test_source_and_unique_nonoverlapping_native_maps(self):
        with files("sanskrit_engine").joinpath("data/native_extension_026.tsv").open(
                encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        by_id = {r["rule_id"]: r for r in rows}
        self.assertEqual(len(rows), 569)
        self.assertEqual(len(by_id), 569)
        self.assertEqual(Counter(r["source_alignment"] for r in rows),
                         {"normalized_exact":499,"reviewed_variant":70})
        self.assertEqual(Counter(r["handler"] for r in rows),
                         {"compound_accent.propose":179,"affix_licensing.propose":390})
        source = {r.id:r.text for r in load()}
        self.assertFalse(set(by_id) & (set(witness_data()[1]) | set(pvm_witnesses())))
        for name, rules in (("compound_accent",compound_accent.rules()),
                            ("affix_licensing",affix_licensing.rules())):
            self.assertEqual({r.id for r in rules},
                             {r["rule_id"] for r in rows if r["handler"]==name+".propose"})
            for rule in rules:
                with self.subTest(rule=rule.id):
                    r=by_id[rule.id]
                    self.assertEqual(r["source_text"],source[rule.id])
                    self.assertEqual(r["source_text"],rule.text)
                    self.assertEqual(r["vritti_sutra"],
                        rule.source_text if name=="compound_accent" else rule.vritti_sutra)
                    exact=normalized(r["source_text"])==normalized(r["vritti_sutra"])
                    self.assertEqual(exact,r["source_alignment"]=="normalized_exact")
                    self.assertTrue(r["collation_note"])
                    self.assertEqual(r["commentary_path"],
                        "vAsu-summary/pada-"+rule.id.rsplit(".",1)[0]+"/"+rule.id+".md")
                    self.assertTrue(HANDLERS[rule.id].startswith(r["handler"]+":"))
