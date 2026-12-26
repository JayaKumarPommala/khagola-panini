"""Second 500 bounded local rule proposals from the saved E3 backlog.
Explicit lexical, grammatical and semantic facts are inputs; no reference
trace or desired output is required. Proposals are not global derivations.
"""
import csv
from functools import lru_cache
from dataclasses import replace
from importlib.resources import files
from .context_proposals import Context, Rule, Event
from .native_031 import matches, execute, guard_clauses

@lru_cache(maxsize=1)
def rules():
    with files('sanskrit_engine').joinpath('data/native_032.tsv').open(encoding='utf8',newline='') as f:
        rows=tuple(Rule(r['id'],r['text'],r['action'],r['guard'],'','','','saved_E3',r['conditions']) for r in csv.DictReader(f,delimiter='\t'))
    if len({r.id for r in rows})!=len(rows):
        raise ValueError('duplicate native rule')
    return rows

@lru_cache(maxsize=1)
def by_id():
    return {r.id:r for r in rules()}

@lru_cache(maxsize=1)
def variants():
    with files("sanskrit_engine").joinpath("data/native_032_variants.tsv").open(encoding="utf8",newline="") as f:
        return tuple(replace(by_id()[r["id"]],guard=r["guard"],action=r["action"]) for r in csv.DictReader(f,delimiter="\t"))

def propose(context, *, rule_id=None):
    if not isinstance(context,Context):raise TypeError('Context required')
    candidates=rules() if rule_id is None else (by_id()[rule_id],) if rule_id in by_id() else ()
    candidates += tuple(r for r in variants() if rule_id is None or r.id==rule_id)
    return tuple(dict.fromkeys(e for r in candidates if matches(r,context) for e in execute(r,context)))
