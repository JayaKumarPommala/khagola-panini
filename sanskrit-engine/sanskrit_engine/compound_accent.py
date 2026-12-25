"""Bounded Aṣṭādhyāyī 6.2 compound-accent proposals (before sandhi).

Inputs are segmented and semantically classified; no lexical accent is invented.
Each proposal operates on the actual pre-sandhi syllable coordinates. Multiple
applicable rules are retained, not silently resolved by source order.
"""
from dataclasses import dataclass, field
import csv
from functools import lru_cache
from importlib.resources import files
from .phonology import parse, VOWELS

KINDS = {"tatpurusa", "karmadharaya", "dvigu", "bahuvrihi", "dvandva", "avyayibhava"}
LONG = {"ā","ī","ū","ṝ","e","ai","o","au"}
SHORT = {"a","i","u","ṛ","ḷ"}
TONE = {"udātta","svarita","independent-svarita"}

@dataclass(frozen=True)
class Member:
    stem: str
    accents: tuple[tuple[int,str], ...] | None = None
    case: str = ""
    gender: str = ""
    affix: str = ""
    root: str = ""
    tags: frozenset = field(default_factory=frozenset)

    def __post_init__(self):
        n = len(self.vowels)
        if not n:
            raise ValueError("member must contain a vowel")
        if self.accents is not None:
            if any(type(i) is not int or not 0<=i<n or tone not in TONE for i,tone in self.accents):
                raise ValueError("invalid member accent coordinate or tone")
            if len({i for i,t in self.accents})!=len(self.accents):
                raise ValueError("repeated vowel accent")
        if not isinstance(self.tags,frozenset):
            raise ValueError("semantic classes must be a frozenset")
    @property
    def phonemes(self): return parse(self.stem,"devanagari")
    @property
    def vowels(self): return tuple(p for p in self.phonemes if p in VOWELS)

@dataclass(frozen=True)
class Compound:
    left: Member
    right: Member
    kind: str
    relation: str = ""
    gender: str = ""
    register: str = "classical"
    tags: frozenset = field(default_factory=frozenset)
    suffix: str = ""
    evidence: str = ""

    def __post_init__(self):
        if self.kind not in KINDS or self.register not in {"classical","vedic","brahmana"}:
            raise ValueError("unknown compound kind or register")
        if not self.evidence.strip() or not isinstance(self.tags,frozenset):
            raise ValueError("explicit grammatical context/evidence required")

@dataclass(frozen=True)
class Proposal:
    rule: str
    # (member, 0-based vowel index, tone); None is the unaccented-operation
    # alternative, not a fabricated compound with every syllable anudātta.
    accents: tuple[tuple[str,int,str], ...] | None
    blocks: tuple[str, ...] = ()
    optional: bool = False
    evidence: str = ""

@dataclass(frozen=True)
class Rule:
    id:str
    text:str
    action:str
    guard:str
    positive:str
    negative:str
    source_text:str

def _values(c, key):
    if key in {"l","r"}: return {getattr(c,{"l":"left","r":"right"}[key]).stem}
    if key=="kind":
        return {c.kind,"tatpurusa"} if c.kind in {"karmadharaya","dvigu"} else {c.kind}
    if key in {"rel","gender","register","suffix"}:
        return {getattr(c,{"rel":"relation"}.get(key,key))}
    if key=="tag": return c.tags
    side=key[0];m=getattr(c,{"l":"left","r":"right"}[side]);k=key[1:]
    if k in {"case","gender","affix","root"}: return {getattr(m,k)}
    if k=="tag":return m.tags
    if k=="n":return {str(len(m.vowels))}
    if k=="poly":return {"yes" if len(m.vowels)>2 else "no"}
    if k=="end":return {m.phonemes[-1]}
    if k=="v0":return {m.vowels[0]}
    if k=="endlong":return {"yes" if m.phonemes[-1] in LONG else "no"}
    if k=="endshort":return {"yes" if m.phonemes[-1] in SHORT else "no"}
    if k=="v0vrddhi":return {"yes" if m.vowels[0] in {"ā","ai","au"} else "no"}
    if k=="firsttone":
        if m.accents is None:return set()
        return {dict(m.accents).get(0,"anudātta")}
    if k=="tail":
        return {"".join(m.phonemes[i:]) for i in range(len(m.phonemes))}
    raise ValueError("invalid guard field "+key)

def matches(rule,c):
    for branch in rule.guard.split("|"):
        ok=True
        for test in branch.split(";"):
            if not test: continue
            key,sep,val=test.partition("!=")
            if not sep:key,sep,val=test.partition("=")
            if not sep:raise ValueError("malformed guard")
            values=_values(c,key)
            target=set(val.split(","))
            hit=bool(values&target)
            # Empty explicit classifications are permitted for a negative test
            # over a declared tag set, but an unset scalar is not evidence.
            if (sep=="=" and not hit) or (sep=="!=" and (hit or values=={""})):
                ok=False;break
        if ok:return True
    return False

@lru_cache(maxsize=1)
def rules():
    path=files("sanskrit_engine").joinpath("data/compound_accent_026.tsv")
    with path.open(encoding="utf-8",newline="") as f:
        rows=tuple(Rule(r["rule_id"],r["source_text"],r["action"],r["guard"],r["positive"],r["negative"],r["vritti_sutra"]) for r in csv.DictReader(f,delimiter="\t"))
    if len({r.id for r in rows})!=len(rows):raise ValueError("duplicate accent rule")
    return rows

def _apply_action(rule, c):
    a=rule.action
    if a.startswith("!"):
        return (Proposal(rule.id,None,tuple(a[1:].split(",")),False,c.evidence),)
    optional=a.endswith("?")
    if optional:a=a[:-1]
    out=[]
    for op in a.split("+"):
        side=op[0]
        member=c.left if side=="L" else c.right
        n=len(member.vowels)
        if op in ("L","R"):
            if member.accents is None:return ()
            out.extend((side,i,t) for i,t in member.accents)
        else:
            ix={"I":0,"F":n-1,"P":n-2}[op[1]]
            if ix<0:return ()
            out.append((side,ix,"udātta"))
    p=Proposal(rule.id,tuple(out),(),optional,c.evidence)
    return (p,Proposal(rule.id,None,(),True,c.evidence)) if optional else (p,)

def propose(c):
    if not isinstance(c,Compound):raise ValueError("typed Compound required")
    return tuple(p for r in rules() if matches(r,c) for p in _apply_action(r,c))
