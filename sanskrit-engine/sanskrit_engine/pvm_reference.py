"""Replay typed PaniniVM reference witnesses separately from Vidyut/native rules."""
from __future__ import annotations

import argparse
import base64
from collections import defaultdict
import csv
from dataclasses import dataclass
from importlib.resources import files
import os
from pathlib import Path
import subprocess
import tempfile
import unicodedata

from .catalogue import load
from .tripadi import rule_key

REVISION = "deea87b6f3e58978203d44d0ddaacc8ec7bbf4c2"
SOURCE = f"https://github.com/kaushalbx/PaniniVM/tree/{REVISION}"
ARCHIVE_SHA256 = "41dc00544ca7ebb9f66301adbfa1755c6f7294fc19a784cc6d1e718b99ea2b96"
ENV = "KHAGOLA_PVM_REPLAY"
HEADER = "rule_id\ttext_b64\ttest_b64\tresult_type_b64\tinput_b64\toutput_b64"
TYPES = {
    "dev.panini.derivation.DerivationChange": "state_change",
    "dev.panini.analysis.SamasaRuleResult$Formed": "compound_formed",
    "dev.panini.analysis.KarakaRuleResult$Assigned": "karaka_assigned",
    "dev.panini.analysis.VibhaktiRuleResult$Assigned": "case_assigned",
}


def normalized(text):
    """Canonical Unicode and layout only; no phonological/spelling substitution."""
    return "".join(c for c in unicodedata.normalize("NFC", text)
                   if not c.isspace() and c not in "\u200c\u200d")


@dataclass(frozen=True)
class Witness:
    rule_id: str
    text: str
    test: str
    result_type: str
    before: str
    after: str
    raw: str

    @property
    def event_kind(self):
        return TYPES[self.result_type]


def parse_event(line):
    raw = line.rstrip("\n")
    rid, *encoded = raw.split("\t")
    rule_key(rid)
    if len(encoded) != 5:
        raise ValueError("invalid PaniniVM trace field count")
    text, test, typ, before, after = [
        base64.b64decode(value, validate=True).decode("utf-8") for value in encoded]
    if (not text or not test.startswith("dev.panini.") or "#" not in test
            or typ not in TYPES or not before or not after or before == after):
        raise ValueError("invalid/non-changing PaniniVM trace")
    if typ.endswith("$Formed") and "getPadas=" not in before:
        raise ValueError("missing compound input")
    return Witness(rid, text, test, typ, before, after, raw)


def witness_data():
    catalogue = {s.id: s.text for s in load()}
    lines = files("sanskrit_engine").joinpath("data/pvm_reference_rules.tsv").read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != HEADER:
        raise ValueError("invalid PaniniVM witness header")
    out = {}
    for line in lines[1:]:
        w = parse_event(line)
        if w.rule_id in out or normalized(w.text) != normalized(catalogue.get(w.rule_id, "")):
            raise ValueError(f"duplicate or source misaligned PaniniVM rule: {w.rule_id}")
        out[w.rule_id] = w
    return out


def successful_events(trace, statuses):
    """Require every observed invocation of the test identity to pass."""
    tests = defaultdict(set)
    with Path(statuses).open(encoding="utf-8") as f:
        for test, status in csv.reader(f, delimiter="\t"):
            tests[test].add(status)
    passed = {k for k, v in tests.items() if v == {"SUCCESSFUL"}}
    with Path(trace).open(encoding="utf-8") as f:
        events = set()
        for row in f:
            event = parse_event(row)
            if event.test in passed:
                events.add(event.raw)
    return events


def replay(command=None):
    """Run the pinned JVM tests through a configured launcher, not stored outputs."""
    cmd = command or os.environ.get(ENV)
    if not cmd:
        raise RuntimeError(f"Configure {ENV} with the pinned PaniniVM replay script")
    witnesses = witness_data()
    classes = sorted({w.test.split("#", 1)[0] for w in witnesses.values()})
    with tempfile.TemporaryDirectory(prefix="khagola-pvm-") as tmp:
        tmp = Path(tmp)
        paths = [tmp / name for name in ("targets.txt", "classes.txt", "trace.tsv", "tests.tsv")]
        paths[0].write_text("\n".join(sorted(witnesses, key=rule_key))+"\n", encoding="utf-8")
        paths[1].write_text("\n".join(classes)+"\n", encoding="utf-8")
        subprocess.run([str(cmd), *map(str, paths)], check=True, timeout=600)
        seen = successful_events(paths[2], paths[3])
        missing = [rid for rid,w in witnesses.items() if w.raw not in seen]
        if missing:
            raise ValueError(f"PaniniVM replay absent or changed: {missing}")
    return {"rules":len(witnesses), "test_classes":len(classes)}


if __name__=="__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command",help=f"Replay launcher (or {ENV})")
    args=parser.parse_args()
    print(json.dumps(replay(args.command)))
