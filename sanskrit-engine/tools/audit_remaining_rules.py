"""Classify outstanding IDs without claiming execution.

Pass the clean pinned upstream vidyut-prakriya directory and output TSV.
Exact quoted numeric IDs in Rust source are lexical search hints only;
an absent literal is not proof that the backend lacks the rule.
"""
import argparse
import csv
import hashlib
import json
from importlib.resources import files
from pathlib import Path
import re

from vidyut.lipi import Scheme, transliterate

from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import witness_data, _normalized
from sanskrit_engine.tripadi import rule_key
from sanskrit_engine.pvm_reference import witness_data as pvm_witnesses


def audit(upstream, destination):
    source = upstream / "data/sutrapatha.tsv"
    if hashlib.sha256(source.read_bytes()).hexdigest() != "f2ff798707e8b8ea20dd5cf20a7bbcc4b849f0ab4d726a0a4af890ef87b7e87c":
        raise ValueError("pinned sūtra source mismatch")
    with source.open(encoding="utf-8", newline="") as f:
        t = dict(csv.reader(f, delimiter="\t"))
    catalogue = {s.id: s.text for s in load()}
    aligned = {k for k,v in catalogue.items() if k in t and
               _normalized(transliterate(v, Scheme.Devanagari, Scheme.Slp1)) == _normalized(t[k])}
    refs = set()
    for p in (upstream / "src").rglob("*.rs"):
        refs.update(re.findall(r'"([1-8]\.[1-4]\.\d+)"', p.read_text(encoding="utf-8")))
    _, rules = witness_data()
    remaining = set(catalogue) - set(rules) - set(HANDLERS) - set(pvm_witnesses())
    metadata = json.loads(files("sanskrit_engine").joinpath("data/reference_witnesses.json").read_text(encoding="utf-8"))
    observed = set(metadata["unmatched_observed_ids"])
    for survey in metadata.get("rust_surveys", []):
        observed.update(survey["unmatched_observed_ids"])
    with destination.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["rule_id","source_alignment","observed_mismatch","upstream_quoted_id","next_work"])
        for rid in sorted(remaining,key=rule_key):
            align = rid in aligned
            literal = rid in refs
            lane = "text_collation" if not align else "targeted_witness_search" if literal else "source_research_or_native"
            w.writerow([rid,"exact" if align else "variant_or_missing",
                        "yes" if rid in observed else "no","yes" if literal else "no",lane])
    print(json.dumps({"remaining":len(remaining), "aligned":len(remaining & aligned),
                      "not_aligned":len(remaining - aligned), "quoted_id":len(remaining & refs),
                      "aligned_quoted_id":len(remaining & aligned & refs),
                      "unaligned_quoted_id":len((remaining - aligned) & refs),
                      "without_exact_quoted_id":len(remaining - refs),
                      "observed_mismatch":len(remaining & observed)}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    audit(a.upstream,a.output)
