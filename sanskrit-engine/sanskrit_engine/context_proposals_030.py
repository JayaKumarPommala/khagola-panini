"""Final catalogue group: source-bounded exception proposals.

The input Context contains explicit grammatical facts. This module returns
local proposed edits, not a global vṛtti or arbitrary derivation engine.
"""
from dataclasses import replace
import csv
from functools import lru_cache
from importlib.resources import files
from .context_proposals import Context, Rule, Event, matches
from .context_proposals_029 import _execute as execute_029
from .phonology import parse, render, VOWELS, ALL

@lru_cache(maxsize=1)
def rules():
    with files("sanskrit_engine").joinpath("data/context_proposals_030.tsv").open(encoding="utf8",newline="") as f:
        rows=tuple(Rule(r["rule_id"],r["source_text"],r["action"],r["guard"],r["positive"],r["negative"],r["vritti_sutra"],r["alignment"],r["collation"]) for r in csv.DictReader(f,delimiter="\t"))
    if len({r.id for r in rows})!=len(rows):raise ValueError("duplicate rule")
    return rows

def _execute(r,c):
    seg=c.phonemes;vowels=[i for i,p in enumerate(seg) if p in VOWELS]
    p=dict(rule=r.id,stem=c.stem,value=r.action.split(":",1)[1].rstrip("?"),optional=r.action.endswith("?"),evidence=c.evidence)
    def rewrite(s,**kw):
        return Event(action="rewrite_segments",segments=s,**{**p,"stem":render(s,"devanagari") if set(s)<=ALL else None,**kw})
    if r.action=="COLOR_NIP:penultimate_t?":
        # Optional ṅīP and t→n travel as one candidate, not independent choices.
        if c.tones is None or c.tones[-1]!="anudatta" or seg[-2:]!=("t","a"):return ()
        return (Event(action="select_and_substitute",affix="ङीप्",segments=seg[:-2]+("n","a"),**{**p,"stem":render(seg[:-2]+("n","a"),"devanagari")}),)
    if r.action=="THAL_ACCENT:three_positions?":
        # For lulavitha the actual iṭ vowel is the penultimate vowel. The
        # guard restricts to this attested segment pattern and affix.
        if len(vowels)!=4 or c.vowels[-2]!="i":return ()
        return tuple(Event(action="accent",tones=((i,"udatta"),),**p) for i in (0,2,3))
    if r.action=="NASAL_ALT:three_forms?":
        if seg!=("s","a","n"):return ()
        # santi is the unmodified alternative; sā/sa feed ktic.
        return (rewrite(("s","ā")),rewrite(("s","a")),Event(action="retain",segments=seg,**p))
    if r.action=="VRDDHI_ALTS:initial_two?":
        if len(vowels)<2 or tuple(seg[i] for i in vowels[:2])!=("a","a"):return ()
        return tuple(rewrite(seg[:i]+("ā",)+seg[i+1:]) for i in vowels[:2])
    if r.action=="RU_ALT:rigveda?":
        if seg[-1]!="n":return ()
        return (rewrite(seg[:-1]+("RU",)),Event(action="retain",segments=seg,**p))
    if r.action=="DOUBLE_S:root_and_abhyasa":
        indexes=tuple(i for i,x in enumerate(seg) if x=="s")
        if len(indexes)!=2:return ()
        changed=tuple("ṣ" if i in indexes else x for i,x in enumerate(seg))
        return (rewrite(changed),)
    # Delegate already implemented instruction machinery (phoneme edits,
    # affix selection, fixed exceptions, retention, accents).
    return execute_029(r,c)

def propose(c):
    if not isinstance(c,Context):raise TypeError("Context required")
    return tuple(e for r in rules() if matches(r,c) for e in _execute(r,c))
