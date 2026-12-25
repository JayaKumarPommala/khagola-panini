"""Inherited instructions restricted to explicit source-listed memberships.

The pinned adhikara witness is not treated as exhaustive. A missing edge
is not proof that an instruction is inapplicable under another tradition.
"""
import csv
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
from .rule_scope import Binding

@dataclass(frozen=True)
class Scope:
    rule_id:str
    source_text:str
    vritti_sutra:str
    alignment:str
    collation:str
    name:str
    value:str
    members:tuple[str,...]

@lru_cache(maxsize=1)
def scopes():
    with files("sanskrit_engine").joinpath("data/scope_bindings_029.tsv").open(encoding="utf8",newline="") as f:
        return tuple(Scope(**{**r,"members":tuple(r["members"].split(","))}) for r in csv.DictReader(f,delimiter="\t"))

@lru_cache(maxsize=1)
def _index():
    result={}
    for scope in scopes():
        for rid in scope.members:
            result.setdefault(rid,[]).append(Binding(scope.name,scope.value,scope.rule_id))
    return {rid:tuple(bindings) for rid,bindings in result.items()}

def inherited(rule):
    return _index().get(rule,())

def requires(rule,name,value):
    return next((b for b in inherited(rule) if b.name==name and b.value==value),None)
