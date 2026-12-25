"""Additional source-aligned bounded instructions from the remaining catalogue.

A proposal is not an arbitrary derivation. A caller supplies explicit
grammatical context and, where needed, independently licensed applicants.
"""
from dataclasses import replace
import csv
from functools import lru_cache
from importlib.resources import files
from .context_proposals import Context, Rule, Event, matches
from .context_proposals_028 import _execute as execute_028, tokens, LONG
from .phonology import parse, render, VOWELS, ALL

@lru_cache(maxsize=1)
def rules():
    with files("sanskrit_engine").joinpath("data/context_proposals_029.tsv").open(encoding="utf8",newline="") as f:
        rows=tuple(Rule(r["rule_id"],r["source_text"],r["action"],r["guard"],r["positive"],r["negative"],r["vritti_sutra"],r["alignment"],r["collation"]) for r in csv.DictReader(f,delimiter="\t"))
    if len(rows)!=len({r.id for r in rows}):raise ValueError("duplicate rule")
    return rows

def _execute(r,c):
    out=[]
    seg=c.phonemes
    vs=[i for i,x in enumerate(seg) if x in VOWELS]
    for spec in r.action.split(","):
        op,val=spec.rstrip("?").split(":",1)
        p=dict(rule=r.id,stem=c.stem,value=val,optional=spec.endswith("?"),evidence=c.evidence)
        changed=None
        if op=="RED2":
            # Bounded VCV(C) pattern, excluding cluster cases of 6.1.3.
            if len(vs)!=2 or vs[0]!=0 or vs[1]!=2:continue
            changed=seg[:1]+seg[1:]+seg[1:]
        elif op=="VOW":
            # Vowel-coordinate substitution, independent of consonant spacing.
            where,rule=val.split(":")
            if not vs:continue
            i=vs[0 if where=="first" else -1]
            old,new=map(tokens,rule.split(">"))
            if seg[i:i+len(old)]!=old:continue
            changed=seg[:i]+new+seg[i+len(old):]
        elif op=="TI":
            # Final vowel and all following segments.
            if not vs:continue
            changed=seg[:vs[-1]]+tokens(val)
        elif op=="NOMINAL_MASC":
            # c.left is the separately known corresponding masculine stem.
            if not c.left or c.stem==c.left:continue
            changed=parse(c.left,"devanagari")
        elif op=="JUNC":
            if not c.right:continue
            rhs=parse(c.right,"devanagari")
            if val=="imitative_at":
                if seg[-1]!="a" or rhs[:1]!=("i",):continue
                changed=seg[:-1]+rhs
            elif val=="retain":
                out.append(Event(action="retain_junction",members=(c.stem,c.right),segments=seg+rhs,**p));continue
            elif val=="vrddhi_r":
                if seg[-1] not in {"a","ā"} or rhs[0]!="ṛ":continue
                changed=seg[:-1]+("ā","r")+rhs[1:]
            else:
                out.extend(execute_028(replace(r,action=spec),c));continue
        elif op=="TRANSFER_UDATTA":
            if c.tones==("anudatta",):
                out.append(Event(action="accent",tones=((0,"udatta"),),**p))
            continue
        elif op=="MORA_NORMAL":
            if not vs:continue
            vowel=seg[vs[-1]]
            mora=1 if vowel in {"a","i","u","ṛ","ḷ"} else 2
            out.append(Event(action="mora_view",moras=((len(vs)-1,mora),),**p));continue
        elif op=="PLUTA_AT":
            if not vs:continue
            if val=="first_two":
                if len(vs)<2:continue
                ix=(0,1)
            elif val=="each_guru":
                for i,j in enumerate(vs):
                    if seg[j] not in {"ṛ","ṝ"} and (seg[j] in LONG.values() or seg[j] in {"e","ai","o","au"} or (j+2<len(seg) and seg[j+1] not in VOWELS and seg[j+2] not in VOWELS)):
                        out.append(Event(action="pluta",moras=((i,3),),tones=((i,"udatta"),),**p))
                continue
            else:raise ValueError("unknown pluta target")
            out.append(Event(action="pluta",moras=tuple((i,3) for i in ix),tones=tuple((i,"udatta") for i in ix),**p));continue
        elif op=="DIPHTHONG":
            if not vs:continue
            i=vs[-1]
            # Store the two articulated components and the component carrying
            # pluta separately; do not present them as a new surface spelling.
            components=(("a","i") if val=="pluta_i" else ("ā","i"))
            out.append(Event(action="diphthong_pluta",members=components,
                             target=components[1 if val=="pluta_i" else 0],
                             moras=((len(vs)-1,3),),**p));continue
        elif op=="PHONETIC":
            # Articulatory distinction represented without unsupported
            # Unicode glyphs in the strict ordinary phoneme inventory.
            if val=="visarga_place_variant":
                if seg[-1]!="ḥ" or not c.right:continue
                following=parse(c.right,"devanagari")[0]
                if following not in {"k","kh","p","ph"}:continue
                val="jihvamuliya" if following in {"k","kh"} else "upadhmaniya"
            target=c.stem if val in {"raised_pitch","monotone"} else seg[-1]
            out.append(Event(action="phonetic_substitution",target=target,**{**p,"value":val}));continue
        elif op=="REUSE_AFFIX":
            # c.a carries the already licensed instructional affix in the
            # source construction; target relation is separately guarded.
            if c.a:out.append(Event(action="select",affix=c.a,**p))
            continue
        elif op=="G_AGREE":
            if c.lg and c.number:
                out.append(Event(action="set_feature",**{**p,"value":"gender_"+c.lg}))
                out.append(Event(action="set_feature",**{**p,"value":"number_"+c.number}))
            continue
        else:
            target=c
            if op=="T" and out and out[-1].stem and out[-1].action in {"fixed_form","substitute_stem","rewrite_segments"}:
                target=replace(c,stem=out[-1].stem,tones=None)
            out.extend(execute_028(replace(r,action=spec),target));continue
        if changed is not None and changed!=seg:
            out.append(Event(action="rewrite_segments",segments=changed,**{**p,"stem":render(changed,"devanagari")}))
    return tuple(out)

def propose(c):
    if not isinstance(c,Context):raise TypeError("Context required")
    return tuple(e for r in rules() if matches(r,c) for e in _execute(r,c))
