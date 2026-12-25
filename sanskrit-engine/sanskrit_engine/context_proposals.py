"""Typed, bounded rule proposals for verbal, compound and phonological contexts.

Input facts are supplied, never inferred from a requested output. Proposals
are separate instruction candidates; they do not run a global derivation.
Segment changes use phonemes rather than string slicing. RU is retained
as an instructional symbol (no surface string is fabricated).
"""
from dataclasses import dataclass, field
from functools import lru_cache
from importlib.resources import files
import csv
from .phonology import parse, render, VOWELS, ALL

TAG_FIELDS = {"tag", "ltag", "rtag"}
SCALAR_FIELDS = frozenset("stem root prefix up left right rel case kind gender reg a next voice time particle position school number lg rg".split())
ENUM = {"gender":{"masculine","feminine","neuter"},"lg":{"masculine","feminine","neuter"},"rg":{"masculine","feminine","neuter"},
        "reg":{"classical","vedic","brahmana","mantra"},"number":{"singular","dual","plural"},
        "case":{"nominative","accusative","instrumental","dative","ablative","genitive","locative","vocative"},
        "voice":{"parasmaipada","atmanepada"}}
WORD_FIELDS={"stem","root","prefix","up","left","right"}
DERIVED_FIELDS={"start","end","pen","tail","n","firstv","lastv","rightstart","rightsecond","righttail","leftend","contains"}

@dataclass(frozen=True)
class Context:
    stem: str
    root: str = ""
    prefix: str = ""
    up: str = ""
    left: str = ""
    right: str = ""
    rel: str = ""
    case: str = ""
    kind: str = ""
    gender: str = ""
    reg: str = "classical"
    a: str = ""
    next: str = ""
    voice: str = ""
    time: str = ""
    particle: str = ""
    position: str = ""
    school: str = ""
    number: str = ""
    lg: str = ""
    rg: str = ""
    tag: frozenset[str] = field(default_factory=frozenset)
    ltag: frozenset[str] = field(default_factory=frozenset)
    rtag: frozenset[str] = field(default_factory=frozenset)
    # Tones by vowel coordinate, not by Devanagari codepoint.
    tones: tuple[str, ...] | None = None
    evidence: str = ""

    def __post_init__(self):
        if not self.evidence.strip():
            raise ValueError("explicit grammatical context required")
        if "verbal_root" in self.tag and not self.root:
            raise ValueError("verbal-root classification requires a root")
        if not self.stem:
            raise ValueError("stem required")
        for key in WORD_FIELDS:
            v=getattr(self,key)
            if v:
                parse(v,"devanagari")
        for key, vals in ENUM.items():
            v=getattr(self,key)
            if v and v not in vals: raise ValueError("invalid "+key)
        for key in TAG_FIELDS:
            if not isinstance(getattr(self,key),frozenset): raise ValueError("immutable tags required")
        if self.tones is not None:
            if len(self.tones)!=len(self.vowels) or not set(self.tones)<={"udatta","anudatta","svarita","independent_svarita","ekasruti","sannatara"}:
                raise ValueError("invalid lexical tones")

    @property
    def phonemes(self): return parse(self.stem,"devanagari")
    @property
    def vowels(self): return tuple(x for x in self.phonemes if x in VOWELS)

@dataclass(frozen=True)
class Rule:
    id: str
    text: str
    action: str
    guard: str
    positive: str
    negative: str
    vritti_sutra: str
    alignment: str
    collation: str

@dataclass(frozen=True)
class Event:
    rule: str
    action: str
    value: str
    stem: str | None
    members: tuple[str,...] = ()
    segments: tuple[str,...] = ()
    affix: str = ""
    target: str = ""
    tones: tuple[tuple[int,str],...] = ()
    moras: tuple[tuple[int,int],...] = ()
    optional: bool = False
    evidence: str = ""

@lru_cache(maxsize=1)
def rules():
    with files("sanskrit_engine").joinpath("data/context_proposals_027.tsv").open(encoding="utf-8",newline="") as f:
        rows=tuple(Rule(r["rule_id"],r["source_text"],r["action"],r["guard"],r["positive"],r["negative"],r["vritti_sutra"],r["alignment"],r["collation"]) for r in csv.DictReader(f,delimiter="\t"))
    if len(rows)!=len({r.id for r in rows}):raise ValueError("duplicate rule")
    return rows

def _values(c,key):
    if key in TAG_FIELDS:return getattr(c,key)
    if key=="reg":return {c.reg,"vedic"} if c.reg in {"mantra","brahmana"} else {c.reg}
    if key in SCALAR_FIELDS:return {getattr(c,key)}
    if key=="start":return {c.phonemes[0]}
    if key=="end":return {c.phonemes[-1]}
    if key=="pen":return {c.phonemes[-2]} if len(c.phonemes)>1 else set()
    if key=="tail":return {"".join(c.phonemes[i:]) for i in range(len(c.phonemes))}
    if key=="n":return {str(len(c.vowels))}
    if key=="firstv":return {c.vowels[0]} if c.vowels else set()
    if key=="lastv":return {c.vowels[-1]} if c.vowels else set()
    if key in {"rightstart","rightsecond","righttail","leftend"}:
        word=c.left if key=="leftend" else c.right
        if not word:return set()
        seg=parse(word,"devanagari")
        if key=="righttail":return {"".join(seg[i:]) for i in range(len(seg))}
        ix={"rightstart":0,"rightsecond":1,"leftend":-1}[key]
        return {seg[ix]} if ix<len(seg) else set()
    if key=="contains":return {"/".join(c.phonemes[i:j]) for i in range(len(c.phonemes)) for j in range(i+1,len(c.phonemes)+1)}
    raise ValueError("unknown guard key "+key)

@lru_cache(maxsize=None)
def _guard(text):
    clauses=[]
    for expr in text.split(";"):
        key,sep,val=expr.partition("!=")
        if not sep:key,sep,val=expr.partition("=")
        if not sep or key not in SCALAR_FIELDS | DERIVED_FIELDS | TAG_FIELDS or not val:
            raise ValueError("invalid guard "+expr)
        clauses.append((key,sep,frozenset(val.split(","))))
    return tuple(clauses)

def matches(r,c):
    for key,sep,target in _guard(r.guard):
        vals=_values(c,key); hit=bool(vals & target)
        if sep=="=" and not hit: return False
        if sep=="!=" and (hit or not vals or vals=={""}): return False
    return True

def _parts(c):
    return (c.left or c.stem,c.right or c.up) if (c.right or c.up) else ()

def _surface(segments):
    return render(segments,"devanagari") if all(x in ALL for x in segments) else None

def _execute(r,c):
    specs=r.action.split(",")
    # A trailing ? for an alternative list marks the alternatives optional;
    # in a composite operation, only the explicitly marked operation is optional.
    all_optional=(all(s.split(":")[0] in {"A","Q","F","G","R"} for s in specs)
                  and len({s.split(":")[0] for s in specs})==1 and specs[-1].endswith("?"))
    out=[]
    for spec in specs:
        optional=all_optional or spec.endswith("?")
        op,val=spec.rstrip("?").split(":",1)
        p=dict(rule=r.id,value=val,stem=c.stem,optional=optional,evidence=c.evidence)
        if op=="A":out.append(Event(action="select",affix=val,**p))
        elif op=="Q":
            if c.a:out.append(Event(action="replace_affix",target=c.a,affix=val,**p))
        elif op=="D":
            if c.a:out.append(Event(action="elide_affix",target=c.a,affix="",**p))
        elif op=="B":
            if c.a:out.append(Event(action="augment_affix",target=c.a,affix=val,**p))
        elif op=="N":out.append(Event(action="designate",**p))
        elif op=="M":out.append(Event(action="constraint",**p))
        elif op=="X":out.append(Event(action="block",**p))
        elif op=="V":out.append(Event(action="select_voice",**p))
        elif op in {"S","F"}:
            parse(val,"devanagari")
            out.append(Event(action="substitute_stem" if op=="S" else "fixed_form",**{**p,"stem":val}))
        elif op in {"I","R","H"}:
            old,new=val.split(">",1)
            seg=c.phonemes;idx={"I":0,"R":len(seg)-1,"H":len(seg)-2}[op]
            if idx<0 or seg[idx]!=old:continue
            replacement=() if new=="∅" else ("RU",) if new=="ru" else (new,)
            if not all(x in ALL or x=="RU" for x in replacement):raise ValueError("invalid phoneme substitution")
            changed=seg[:idx]+replacement+seg[idx+1:]
            out.append(Event(action="rewrite_segments",segments=changed,**{**p,"stem":_surface(changed)}))
        elif op=="C":
            pair=_parts(c)
            if c.stem and (c.tag & {"repeated_word"} or "W:repeat" in r.action):
                pair=(c.stem,c.stem)
            if pair:out.append(Event(action="classify_compound",members=pair,**p))
        elif op=="E":
            pair=_parts(c)
            if pair:out.append(Event(action="ekasesha",members=(pair[0 if val=="L" else 1],),**{**p,"stem":pair[0 if val=="L" else 1]}))
        elif op=="O":
            pair=_parts(c)
            if pair:out.append(Event(action="order_members",members=pair if val=="L" else tuple(reversed(pair)),**p))
        elif op=="G":
            resolved={"gender_right":f"gender_{c.rg}" if c.rg else "",
                      "gender_left":f"gender_{c.lg}" if c.lg else ""}.get(val,val)
            if resolved:out.append(Event(action="set_feature",**{**p,"value":resolved}))
        elif op=="W":out.append(Event(action="repeat_word",members=(c.stem,c.stem),**p))
        elif op=="J":
            pair=_parts(c)
            if pair:out.append(Event(action="delete_right_member",members=(pair[0],),**{**p,"stem":pair[0]}))
        elif op=="K":
            vs=[i for i,x in enumerate(c.phonemes) if x in VOWELS]
            if not vs:continue
            if val=="last_vowel_and_after_to_om":
                changed=c.phonemes[:vs[-1]]+("o","m")
                out.append(Event(action="rewrite_segments",segments=changed,moras=((len(vs)-1,3),),**{**p,"stem":_surface(changed)}))
            else:
                k=int(val)
                if len(vs)<k:continue
                changed=c.phonemes[:vs[k-1]+1]
                out.append(Event(action="truncate_after_vowel",segments=changed,**{**p,"stem":_surface(changed)}))
        elif op in {"T","P"}:
            tone_stem=next((x[2:].rstrip("?") for x in specs if x.startswith(("S:","F:"))),c.stem)
            tone_vowels=tuple(x for x in parse(tone_stem,"devanagari") if x in VOWELS)
            n=len(tone_vowels)
            p["stem"]=tone_stem
            if val.startswith("affix_") or val=="prefix_anudatta":
                target=c.prefix if val.startswith("prefix_") else next((x[2:].rstrip("?") for x in specs if x.startswith("A:")),c.a or c.next)
                if target:
                    # An instructional affix is not a surface phoneme string.
                    out.append(Event(action="target_tone",target=target,**p))
                continue
            if not n:continue
            if val=="retain":
                if c.tones is None:continue
                out.append(Event(action="accent",tones=tuple(enumerate(c.tones)),**p));continue
            if val=="svarita_to_udatta":
                if c.tones is None:continue
                tones=tuple((i,"udatta") for i,x in enumerate(c.tones) if x in {"svarita","independent_svarita"})
                if tones:out.append(Event(action="accent",tones=tones,**p))
                continue
            if val=="sannatara":positions=(n-1,);tone="sannatara"
            elif val=="nasalize_final_vowel":
                out.append(Event(action="nasalize_vowel",target=str(n-1),**p));continue
            elif val=="udatta_on_o":positions=tuple(i for i,x in enumerate(tone_vowels) if x=="o");tone="udatta"
            else:
                loc,tone=val.rsplit("_",1)
                positions=tuple(range(n)) if loc=="word" else (0,) if loc=="first" else tuple(range(min(n,2))) if loc=="first_two" else (n-1,) if loc=="final" else ()
            if positions:
                out.append(Event(action="pluta" if op=="P" else "accent",tones=tuple((i,tone) for i in positions),
                                 moras=tuple((i,3) for i in positions) if op=="P" else (),**p))
        else:raise ValueError("unknown action "+op)
    return tuple(out)

def propose(c):
    if not isinstance(c,Context):raise TypeError("Context required")
    return tuple(event for r in rules() if matches(r,c) for event in _execute(r,c))
