"""Bounded phonological operations on explicit grammatical contexts.

These operations preserve the distinction between an underlying instruction
and a complete Sanskrit derivation. No missing contextual facts are inferred.
"""
import csv
from dataclasses import replace
from functools import lru_cache
from importlib.resources import files
from .context_proposals import Context, Rule, Event, matches, _execute as execute_base
from .phonology import ALL, VOWELS, parse, render

LONG = dict(zip(("a","i","u","ṛ","ḷ"),("ā","ī","ū","ṝ","ḷ")))
SHORT = {v:k for k,v in LONG.items()}

@lru_cache(maxsize=1)
def rules():
    with files("sanskrit_engine").joinpath("data/context_proposals_028.tsv").open(encoding="utf-8",newline="") as f:
        rs=tuple(Rule(r["rule_id"],r["source_text"],r["action"],r["guard"],r["positive"],r["negative"],r["vritti_sutra"],r["alignment"],r["collation"]) for r in csv.DictReader(f,delimiter="\t"))
    if len(rs)!=len({r.id for r in rs}):raise ValueError("duplicate rule")
    return rs

def tokens(s):
    if s=="∅":return ()
    result=tuple(s.split("/"))
    if not set(result)<=ALL:raise ValueError("unknown segment")
    return result

def _execute(r,c):
    out=[]
    seg=c.phonemes
    vi=[i for i,x in enumerate(seg) if x in VOWELS]
    for spec in r.action.split(","):
        op,val=spec.rstrip("?").split(":",1)
        p=dict(rule=r.id,value=val,stem=c.stem,optional=spec.endswith("?"),evidence=c.evidence)
        changed=None
        if op=="L":
            old,new=map(tokens,val.split(">"))
            ix=[i for i in range(len(seg)) if seg[i:i+len(old)]==old]
            if len(ix)!=1:continue
            i=ix[0];changed=seg[:i]+new+seg[i+len(old):]
        elif op=="Z":
            loc,grade=val.split("_")
            if not vi:continue
            i=vi[0 if loc=="first" else -1]
            if loc=="final" and i!=len(seg)-1:continue
            table={"lengthen":LONG,"shorten":SHORT,"vrddhi":{"a":"ā","i":"ai","ī":"ai","e":"ai","u":"au","ū":"au","o":"au","ṛ":"ā/r","ṝ":"ā/r"}}[grade]
            if seg[i] not in table:continue
            changed=seg[:i]+tokens(table[seg[i]])+seg[i+1:]
        elif op=="APP":
            changed=seg+tokens(val)
        elif op=="PRE":
            changed=tokens(val)+seg
        elif op=="JUNC":
            if not c.right:continue
            rhs=parse(c.right,"devanagari")
            if val=="retain":
                out.append(Event(action="retain_junction",members=(c.stem,c.right),segments=seg+rhs,**p));continue
            if seg[-1] not in VOWELS or rhs[0] not in VOWELS:continue
            if val=="second":rep=(rhs[0],)
            elif val=="long":rep=(LONG.get(rhs[0],rhs[0]),)
            else:rep=tokens(val)
            changed=seg[:-1]+rep+rhs[1:]
        elif op=="RED":
            # Only the explicitly supplied single-vowel root/syllable is copied.
            if val=="first" and len(vi)==1:changed=seg+seg
            elif val=="second" and len(vi)==2 and vi[0]==0:
                # Bounded vowel-initial pattern VCV(C); no complex cluster.
                if vi[1]!=2:continue
                changed=seg[:1]+seg[1:]+seg[1:]
        elif op=="T" and val in {"penultimate_udatta","first_last_udatta"}:
            n=len(vi)
            if n<2:continue
            indexes=(n-2,) if val.startswith("penultimate") else (0,n-1)
            out.append(Event(action="accent",tones=tuple((i,"udatta") for i in indexes),**p));continue
        elif op=="SVARITA":
            if c.tones is None:continue
            ix=tuple((i,"svarita") for i in range(1,len(c.tones)) if c.tones[i-1]=="udatta" and c.tones[i]=="anudatta"
                     and (i+1==len(c.tones) or c.tones[i+1] not in {"udatta","svarita","independent_svarita"}))
            if ix:out.append(Event(action="accent",tones=ix,**p))
            continue
        elif op=="MORA":
            if not vi:continue
            out.append(Event(action="set_mora",moras=((len(vi)-1,int(val)),),**p));continue
        else:
            # Keep old operation semantics, including compound lexical context.
            out.extend(execute_base(replace(r,action=spec),c));continue
        if changed is not None and changed!=seg:
            out.append(Event(action="rewrite_segments",segments=changed,**{**p,"stem":render(changed,"devanagari")}))
    return tuple(out)

def propose(c):
    if not isinstance(c,Context):raise TypeError("Context required")
    return tuple(e for r in rules() if matches(r,c) for e in _execute(r,c))
