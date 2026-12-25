"""Native bounded affix selection, elision, and exceptional forms.

Context provides stem/segmentation and semantic facts. Rules prescribe
morphemes or explicit substitutions; they never take the requested output
affix as a predicate except to inspect an already present affix. Results
are instructional forms, not fully derived surface words.
"""
from dataclasses import dataclass, field
from functools import lru_cache
from importlib.resources import files
import csv
from .phonology import parse, VOWELS, render

@dataclass(frozen=True)
class Context:
    stem: str
    relation: str
    case: str = ""
    kind: str = ""
    gender: str = ""
    register: str = "classical"
    first: str = ""
    last: str = ""
    affix: str = ""
    # The affix already introduced, or the next affix for substitution.
    next_affix: str = ""
    root: str = ""
    tags: frozenset = field(default_factory=frozenset)
    evidence: str = ""

    def __post_init__(self):
        if not self.relation or not self.evidence.strip() or not isinstance(self.tags,frozenset):
            raise ValueError("explicit grammatical and semantic context required")
        if self.register not in {"classical","vedic","brahmana"}:
            raise ValueError("invalid register")
        for word in (self.stem,self.first,self.last,self.root):
            if word: parse(word,"devanagari")
        if not self.stem:raise ValueError("empty stem")
    @property
    def phonemes(self):return parse(self.stem,"devanagari")
    @property
    def vowels(self):return tuple(p for p in self.phonemes if p in VOWELS)

@dataclass(frozen=True)
class Prescription:
    rule: str
    action: str
    stem: str
    affix: str = ""
    augment: str = ""
    elision: str = ""
    optional: bool = False
    evidence: str = ""

@dataclass(frozen=True)
class Rule:
    id: str
    text: str
    action: str
    guard: str
    positive: str
    negative: str
    vritti_sutra: str

@lru_cache(maxsize=1)
def rules():
    path=files("sanskrit_engine").joinpath("data/affix_licensing_026.tsv")
    with path.open(encoding="utf8",newline="") as f:
        out=tuple(Rule(r["rule_id"],r["source_text"],r["action"],r["guard"],r["positive"],r["negative"],r["vritti_sutra"]) for r in csv.DictReader(f,delimiter="\t"))
    if len(out)!=len({r.id for r in out}):raise ValueError("duplicate affix rule")
    return out

def _values(c,key):
    aliases={"s":"stem","rel":"relation","g":"gender","reg":"register","a":"affix","next":"next_affix"}
    if key in aliases:return {getattr(c,aliases[key])}
    if key in {"case","first","last","root"}:return {getattr(c,key)}
    if key=="kind":return {c.kind,"tatpurusa"} if c.kind in {"dvigu","karmadharaya"} else {c.kind}
    if key=="tag":return c.tags
    if key=="end":return {c.phonemes[-1]}
    if key=="pen":return {c.phonemes[-2]} if len(c.phonemes)>1 else set()
    if key=="tail":return {"".join(c.phonemes[i:]) for i in range(len(c.phonemes))}
    if key=="n":return {str(len(c.vowels))}
    if key=="poly":return {"yes" if len(c.vowels)>2 else "no"}
    if key=="v0":return {c.vowels[0]} if c.vowels else set()
    if key=="v0vrddhi":return {"yes" if c.vowels and c.vowels[0] in {"ā","ai","au"} else "no"}
    if key=="has_u":return {"yes" if "u" in c.vowels else "no"}
    if key=="lasttone":
        return c.tags & {"final_udatta","final_anudatta","final_svarita"}
    raise ValueError("unsupported field "+key)

def matches(rule,c):
    for branch in rule.guard.split("|"):
        ok=True
        for test in branch.split(";"):
            key,sep,val=test.partition("!=")
            if not sep:key,sep,val=test.partition("=")
            if not sep:raise ValueError("malformed guard")
            values=_values(c,key);hit=bool(values&set(val.split(",")))
            if (sep=="=" and not hit) or (sep=="!=" and (hit or values=={""})):
                ok=False;break
        if ok:return True
    return False

def _execute(rule,c):
    spec=rule.action
    optional=spec.endswith("?")
    if optional: spec=spec[:-1]
    out=[]
    for act in spec.split(","):
        op,_,arg=act.partition(":")
        if op=="A":
            p=Prescription(rule.id,"select",c.stem,arg,optional=optional,evidence=c.evidence)
        elif op=="Q":
            if not c.affix:return ()
            p=Prescription(rule.id,"substitute_affix",c.stem,arg,elision=c.affix,optional=optional,evidence=c.evidence)
        elif op=="AP":
            affix,segment=arg.split(">",1)
            if len(c.phonemes)<2 or c.phonemes[-2]!=segment:return ()
            stem=render(c.phonemes[:-2]+c.phonemes[-1:],"devanagari")
            p=Prescription(rule.id,"select_and_delete_penultimate",stem,affix,optional=optional,evidence=c.evidence)
        elif op=="X":
            p=Prescription(rule.id,"block",c.stem,arg,optional=optional,evidence=c.evidence)
        elif op=="D":
            if not c.affix:return ()
            p=Prescription(rule.id,"elide",c.stem,c.affix,elision=arg,optional=optional,evidence=c.evidence)
        elif op=="F":
            p=Prescription(rule.id,"fixed",arg,optional=optional,evidence=c.evidence)
        elif op=="S":
            p=Prescription(rule.id,"substitute_stem",arg,c.next_affix,optional=optional,evidence=c.evidence)
        elif op=="R":
            old,new=arg.split(">",1)
            if not c.phonemes or c.phonemes[-1]!=old:return ()
            stem=render(c.phonemes[:-1]+((new,) if new else ()),"devanagari")
            p=Prescription(rule.id,"replace_final",stem,c.next_affix,optional=optional,evidence=c.evidence)
        elif op=="G":
            p=Prescription(rule.id,"augment",c.stem,c.next_affix,augment=arg,optional=optional,evidence=c.evidence)
        elif op=="AS":
            affix,stem=arg.split(">",1)
            p=Prescription(rule.id,"select_and_substitute",stem,affix,optional=optional,evidence=c.evidence)
        elif op=="AG":
            affix,aug=arg.split(">",1)
            p=Prescription(rule.id,"select_and_augment",c.stem,affix,augment=aug,optional=optional,evidence=c.evidence)
        elif op=="DG":
            affix,elision=arg.split(">",1)
            if not c.affix:return ()
            p=Prescription(rule.id,"elide_and_select",c.stem,affix,elision=elision,optional=optional,evidence=c.evidence)
        else:
            raise ValueError("unknown affix action "+op)
        out.append(p)
    if optional:out.append(Prescription(rule.id,"defer",c.stem,optional=True,evidence=c.evidence))
    return tuple(out)

def propose(c):
    if not isinstance(c,Context):raise ValueError("typed affix Context required")
    return tuple(p for rule in rules() if matches(rule,c) for p in _execute(rule,c))
