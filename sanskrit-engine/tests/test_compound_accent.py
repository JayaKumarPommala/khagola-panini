import unittest
from sanskrit_engine.compound_accent import Compound, Member, matches, propose, rules
from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.phonology import parse, VOWELS

def fixture(text, override=""):
    d=dict(part.split("=",1) for part in text.split(";") if part)
    d.update(dict(part.split("=",1) for part in override.split(";") if part))
    def member(side):
        stem=d[side]
        count=sum(p in VOWELS for p in parse(stem,"devanagari"))
        # Independent lexical accent fixture: second syllable when available,
        # not a computed outcome of the rule. Accent data is an input.
        accent=int(d.get(side+"a", min(1,count-1)))
        if accent >= count: accent=count-1
        return Member(stem,((accent,"udātta"),),d.get(side+"case",""),
            d.get(side+"gender",""),d.get(side+"affix",""),d.get(side+"root",""),
            frozenset(d.get(side+"tag","").split(",")) - {""})
    return Compound(member("l"),member("r"),d["kind"],d.get("rel",""),d.get("gender",""),
                    d.get("register","classical"),frozenset(d.get("tag","").split(","))-{""},
                    d.get("suffix",""),"typed contrast fixture")

class CompoundAccentTests(unittest.TestCase):
    def test_all_individual_positive_and_negative_guards(self):
        catalogue={s.id:s.text for s in load()}
        for r in rules():
            with self.subTest(rule=r.id):
                self.assertEqual(r.text,catalogue[r.id])
                c=fixture(r.positive)
                self.assertTrue(matches(r,c))
                events=[x for x in propose(c) if x.rule==r.id]
                self.assertTrue(events)
                exp=r.action
                if exp.startswith("!"):
                    self.assertEqual(events[0].blocks,tuple(exp[1:].split(",")))
                    self.assertIsNone(events[0].accents)
                else:
                    found=[]
                    for mode in exp.rstrip("?").split("+"):
                        side=mode[0]
                        m=c.left if side=="L" else c.right
                        n=len(m.vowels)
                        if len(mode)==1:
                            found.extend((side,i,tone) for i,tone in m.accents)
                        else:
                            index=0 if mode[1]=="I" else n-1 if mode[1]=="F" else n-2
                            found.append((side,index,"udātta"))
                    self.assertEqual(events[0].accents,tuple(found))
                    self.assertEqual(len(events),2 if exp.endswith("?") else 1)
                    if exp.endswith("?"):
                        self.assertIsNone(events[1].accents)
                neg=fixture(r.positive,r.negative)
                self.assertFalse(matches(r,neg))
                self.assertNotIn(r.id,{x.rule for x in propose(neg)})

    def test_concrete_accent_coordinates_and_missing_lexical_accents(self):
        x=Compound(Member("पीत",((1,"svarita"),)),Member("अम्बर",((0,"udātta"),)),"bahuvrihi",evidence="original tones")
        self.assertEqual(next(e for e in propose(x) if e.rule=="6.2.1").accents,(("L",1,"svarita"),))
        x=Compound(Member("पीत"),Member("अम्बर"),"bahuvrihi",evidence="unknown tones")
        self.assertNotIn("6.2.1",{e.rule for e in propose(x)})
        # Final accent is on the last actual vowel, not the last character.
        x=Compound(Member("सर्व"),Member("शुक्ल",tags=frozenset({"adjective"})),"karmadharaya",
                   relation="quality_totality",evidence="semantic quality")
        self.assertEqual(next(e for e in propose(x) if e.rule=="6.2.93").accents,(("L",1,"udātta"),))

    def test_optional_and_prohibition_kept_as_distinct_proposals(self):
        x=fixture("l=भुवन;r=पति;kind=tatpurusa;rel=lordship")
        self.assertEqual(len([e for e in propose(x) if e.rule=="6.2.20"]),2)
        x=fixture("l=भू;r=पति;kind=tatpurusa;rel=lordship")
        self.assertEqual(next(e for e in propose(x) if e.rule=="6.2.19").blocks,("6.2.18",))
