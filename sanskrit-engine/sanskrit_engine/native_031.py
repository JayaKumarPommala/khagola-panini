"""Native local rule proposals derived from the frozen E3 research ledger.

No reference traces are read during execution. Inputs use the existing Context
(Devanagari lexical identities, phonemes, explicit semantic/morphological facts).
A proposal is local, not a decision that a rule wins a global conflict.
"""
import csv
from functools import lru_cache
from importlib.resources import files
from dataclasses import replace
from .context_proposals import Context, Rule, Event, _values, _execute, _surface
from .phonology import VOWELS, CONSONANTS, parse

@lru_cache(maxsize=1)
def rules():
    p=files('sanskrit_engine').joinpath('data/native_031.tsv')
    with p.open(encoding='utf8',newline='') as f:
        rows=tuple(Rule(r['id'],r['text'],r['action'],r['guard'],'','','','saved_E3',r['conditions']) for r in csv.DictReader(f,delimiter='\t'))
    if len({r.id for r in rows})!=len(rows):raise ValueError('duplicate native rule')
    return rows

@lru_cache(maxsize=None)
def guard_clauses(guard):
    result=[]
    for clause in guard.split(';'):
        field, sep, target=clause.partition('=')
        if not sep or not field or not target:raise ValueError('invalid guard '+clause)
        result.append((field,frozenset(target.split(','))))
    return tuple(result)

def values(c,key):
    if key=='phoneme_count':return {str(len(c.phonemes))}
    if key=='root_end':return {parse(c.root,'devanagari')[-1]} if c.root else set()
    if key=='root_start':return {parse(c.root,'devanagari')[0]} if c.root else set()
    if key=='root_pen':
        s=parse(c.root,'devanagari') if c.root else ()
        return {s[-2]} if len(s)>=2 else set()
    if key=='root_vowels':return {str(sum(x in VOWELS for x in parse(c.root,'devanagari')))} if c.root else set()
    if key=='root_final_cluster':
        s=parse(c.root,'devanagari') if c.root else ()
        return {'yes' if len(s)>1 and s[-1] in CONSONANTS and s[-2] in CONSONANTS else 'no'} if s else set()
    return {v or '~' for v in _values(c,key)}

def matches(rule,c):
    return all(values(c,key)&target for key,target in guard_clauses(rule.guard))

def execute(rule,c):
    # These three operations calculate the result from supplied segments.
    if rule.action=='L:shorten_final':
        s=c.phonemes; mapping={'ā':'a','ī':'i','ū':'u','ṝ':'ṛ','e':'i','ai':'i','o':'u','au':'u'}
        if s[-1] not in mapping:return ()
        new=s[:-1]+(mapping[s[-1]],)
        return (Event(rule.id,'rewrite_segments','shorten_final',_surface(new),segments=new,evidence=c.evidence),)
    if rule.action=='O:fewer_vowels':
        if not c.left or not c.right:return ()
        p=(c.left,c.right);counts=tuple(sum(x in VOWELS for x in parse(w,'devanagari')) for w in p)
        if counts[0]==counts[1]:return ()
        return (Event(rule.id,'order_members','fewer_vowels',c.stem,members=p if counts[0]<counts[1] else p[::-1],evidence=c.evidence),)
    if rule.action=='U:lut_endings':
        a={'singular':'डा','dual':'रौ','plural':'रस्'}.get(c.number)
        return (Event(rule.id,'replace_affix',a,c.stem,affix=a,target=c.a,evidence=c.evidence),) if a else ()
    if rule.action=='JX:nasal_ū_pragṛhya':
        return (Event(rule.id,'nasalized_substitution_and_designation','pragṛhya',None,segments=('ū',),target='0',optional=True,evidence=c.evidence),)
    # Delegate to the established typed proposal instruction set.
    return _execute(rule,c)

def propose(context, *, rule_id=None):
    if not isinstance(context,Context):raise TypeError('Context required')
    return tuple(e for r in rules() if (rule_id is None or r.id==rule_id) and matches(r,context) for e in execute(r,context))
