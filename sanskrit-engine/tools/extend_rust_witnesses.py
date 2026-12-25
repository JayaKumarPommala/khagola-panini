"""Append new source-matched Rust witness IDs from a passing upstream test run.

Run from sanskrit-engine with PYTHONPATH=. and the reference extra installed.
The replay executable must be set through KHAGOLA_VIDYUT_RUST_REPLAY.
The old witness rows and requests are preserved verbatim. New rows require
a live replay producing the exact captured branch, rule ID and step.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re

from vidyut.lipi import Scheme, transliterate

from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import Derivation, ReferenceEngine, Step, _normalized
from sanskrit_engine.rust_reference import is_rust_request, check_request
from sanskrit_engine.tripadi import rule_key

SOURCE_SHA = "f2ff798707e8b8ea20dd5cf20a7bbcc4b849f0ab4d726a0a4af890ef87b7e87c"
ARCHIVE_SHA = "730bf3814ce0ffb1f223ff3952950dd3fcd03a9c84b0542b3fb47295fcd000f8"


def _hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"))


def _derivations(record):
    return tuple(Derivation(text, tuple(Step(source, rule, tuple(terms))
                                        for source, rule, terms in steps))
                 for text, steps in record["branches"])


def _events(derivations, allowed):
    """A best observed event per ID, preferring visible term changes."""
    events = {}
    for branch in derivations:
        for index, step in enumerate(branch.steps):
            rid = step.rule
            if step.source != "Ashtadhyayi" or rid not in allowed:
                continue
            changed = index > 0 and step.terms != branch.steps[index-1].terms
            if rid not in events or (changed and not events[rid][0]):
                events[rid] = (changed, branch, index)
    return events


def extend(source, capture, test_log, old_dir, dest):
    if _hash(source) != SOURCE_SHA:
        raise ValueError("pinned source checksum mismatch")
    log = test_log.read_text(encoding="utf-8")
    summary = re.search(r"test result: ok\. (\d+) passed; 0 failed; (\d+) ignored", log)
    if not summary:
        raise ValueError("the upstream test run did not pass")
    passing = set(re.findall(r"^test (.*?) \.\.\. ok$", log, re.M))
    if len(passing) != int(summary[1]):
        raise ValueError("upstream successful-test count mismatch")

    doc = json.loads((old_dir / "reference_witnesses.json").read_text(encoding="utf-8"))
    cases = doc["cases"]
    with (old_dir / "reference_rules.tsv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        fields = reader.fieldnames
        rules = {r["rule_id"]: r for r in reader}
    before = set(rules) | set(HANDLERS)
    old_rows = len(rules)
    with source.open(encoding="utf-8", newline="") as f:
        source_text = dict((k,z) for k,z in csv.reader(f, delimiter="\t") if k != "code")
    catalogue = {s.id: s.text for s in load()}
    same = {k for k,v in catalogue.items() if k in source_text and
            _normalized(transliterate(v, Scheme.Devanagari, Scheme.Slp1)) == _normalized(source_text[k])}
    allowed = same - before
    bits = {rid: 1 << i for i,rid in enumerate(sorted(allowed, key=rule_key))}

    candidates = {}
    seen = set()
    seen_changed = set()
    unmatched = set()
    captured = 0
    admitted = 0
    types = Counter()
    for line in capture.open(encoding="utf-8"):
        record = json.loads(line)
        captured += 1
        if record["test"] not in passing:
            continue
        req = record["request"]
        check_request(req)
        admitted += 1
        types[req["kind"]] += 1
        branches = _derivations(record)
        unmatched.update(s.rule for b in branches for s in b.steps
                         if s.source == "Ashtadhyayi" and s.rule not in same)
        ev = _events(branches, allowed)
        if not ev:
            continue
        seen.update(ev)
        changed = {rid for rid,v in ev.items() if v[0]}
        seen_changed.update(changed)
        key = (sum(bits[x] for x in ev), sum(bits[x] for x in changed))
        candidates.setdefault(key, (req, record["test"], ev))

    # Greedy cover of every new ID and every available term-changing event.
    # Deduplication is by observed coverage, not by claimed source test label.
    pending = sum(bits[x] for x in seen)
    changed_pending = sum(bits[x] for x in seen_changed)
    selected = []
    while pending or changed_pending:
        key = max(candidates, key=lambda k: (
            (k[0] & pending).bit_count() + 2 * (k[1] & changed_pending).bit_count(),
            (k[1] & changed_pending).bit_count(),
        ))
        assert key[0] & pending or key[1] & changed_pending
        selected.append(candidates.pop(key))
        pending &= ~key[0]
        changed_pending &= ~key[1]

    # Preserve old rows; the selected witness must replay exactly through the
    # public adapter. Do not trust the captured trace alone.
    new_rows = {}
    new_cases = {}
    case_tests = {}
    replay_failures = set()
    next_id = max((int(k[1:]) for k in cases if k.startswith("X") and k[1:].isdigit()), default=0)
    with ReferenceEngine() as engine:
        for req, test, captured_events in selected:
            next_id += 1
            case = f"X{next_id:04}"
            actual = {b.fingerprint: b for b in engine.derive(req)}
            new_cases[case] = req
            case_tests[case] = test
            for rid, (changed, branch, index) in captured_events.items():
                b = actual.get(branch.fingerprint)
                if b is None or index >= len(b.steps) or b.steps[index].rule != rid or b.steps[index].source != "Ashtadhyayi":
                    replay_failures.add(rid)
                    continue
                if rid not in new_rows or (changed and new_rows[rid]["event_kind"] != "changed_terms"):
                    new_rows[rid] = {"rule_id": rid, "case_id": case,
                                     "branch_sha256": branch.fingerprint, "step_index": str(index),
                                     "output_slp1": branch.text,
                                     "event_kind": "changed_terms" if changed else "unchanged_or_initial_terms",
                                     "source_slp1": source_text[rid]}
    used = {r["case_id"] for r in new_rows.values()}
    new_cases = {k: v for k,v in new_cases.items() if k in used}
    case_tests = {k: v for k,v in case_tests.items() if k in used}
    if not new_rows.keys() <= allowed or rules.keys() & new_rows.keys():
        raise ValueError("duplicate or invalid new IDs")
    assert set(new_cases) & set(cases) == set()
    changed = sum(r["event_kind"] == "changed_terms" for r in new_rows.values())
    meta = {
        "source_tag": "py-0.4.0",
        "archive_sha256": ARCHIVE_SHA,
        "sutrapatha_sha256": SOURCE_SHA,
        "upstream_integration_tests_passed": int(summary[1]),
        "upstream_integration_tests_ignored": int(summary[2]),
        "captured_records": captured,
        "passing_test_records": admitted,
        "request_kinds": dict(sorted(types.items())),
        "new_ids_observed": len(seen),
        "new_ids_replayed": len(new_rows),
        "new_term_change_ids": changed,
        "new_cases": len(new_cases),
        "unmatched_observed_ids": sorted(unmatched),
        "text_mismatch_ids": sorted(unmatched & set(catalogue),key=rule_key),
        "unknown_or_subrule_ids": sorted(unmatched - set(catalogue)),
        "observed_not_replayed_ids": sorted(seen - new_rows.keys(),key=rule_key),
        "replay_failures": sorted(replay_failures,key=rule_key),
        "prior_combined_mapped": len(before),
        "case_tests": case_tests,
    }
    cases.update(new_cases)
    rules.update(new_rows)
    doc.setdefault("rust_surveys", []).append(meta)
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "reference_rules.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rules[k] for k in sorted(rules,key=rule_key))
    (dest / "reference_witnesses.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in meta.items() if k not in {"case_tests","unmatched_observed_ids"}},
                     ensure_ascii=False, indent=2))
    print(f"Reference mappings {old_rows} -> {len(rules)}; combined {len(before)} -> {len(set(rules)|set(HANDLERS))}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("capture", type=Path)
    p.add_argument("test_log", type=Path)
    p.add_argument("old_dir", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    extend(a.source,a.capture,a.test_log,a.old_dir,a.destination)
