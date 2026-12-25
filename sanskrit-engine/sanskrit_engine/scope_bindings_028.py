"""Explicit source-located scope ranges; no claim of general anuvṛtti resolution.

Each binding is an instruction inherited by a later sūtra in a range stated
in the pinned commentary. Local exceptions and overrides remain the caller's
responsibility. The API returns all bindings rather than silently choosing
among conflicting defaults.
"""
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
import csv
from .tripadi import rule_key
from .rule_scope import Binding

@dataclass(frozen=True)
class Range:
    rule_id: str
    source_text: str
    vritti_sutra: str
    alignment: str
    collation: str
    end: str
    endpoint: str
    name: str
    value: str

@lru_cache(maxsize=1)
def ranges():
    with files("sanskrit_engine").joinpath("data/scope_bindings_028.tsv").open(encoding="utf8",newline="") as f:
        return tuple(Range(**r) for r in csv.DictReader(f,delimiter="\t"))

def inherited(rule):
    key=rule_key(rule)
    return tuple(Binding(r.name,r.value,r.rule_id) for r in ranges()
                 if rule_key(r.rule_id)<key and
                 (key<=rule_key(r.end) if r.endpoint=="inclusive" else key<rule_key(r.end)))

def requires(rule,name,value):
    """Return evidence of a particular inherited instruction, or None."""
    return next((b for b in inherited(rule) if b.name==name and b.value==value),None)
