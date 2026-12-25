import unittest
from sanskrit_engine.affix_licensing import Context, matches, propose, rules
from sanskrit_engine.catalogue import load
from sanskrit_engine.phonology import parse, render

def fixture(text, override=""):
    d=dict(part.split("=",1) for part in text.split(";") if part)
    d.update(dict(part.split("=",1) for part in override.split(";") if part))
    return Context(d["s"],d["rel"],d.get("case",""),d.get("kind",""),d.get("g",""),d.get("reg","classical"),
        d.get("first",""),d.get("last",""),d.get("a",""),d.get("next",""),d.get("root",""),
        frozenset(d.get("tag","").split(","))-{""},"typed lexical/semantic contrast")

class AffixLicensingTests(unittest.TestCase):
    def test_executable_positive_negative_fixture_for_every_rule(self):
        source={s.id:s.text for s in load()}
        for r in rules():
            with self.subTest(rule=r.id):
                self.assertEqual(r.text,source[r.id])
                c=fixture(r.positive)
                self.assertTrue(matches(r,c))
                got=[x for x in propose(c) if x.rule==r.id]
                self.assertTrue(got)
                optional=r.action.endswith("?")
                expected=r.action.rstrip("?").split(",")
                self.assertEqual(len(got),len(expected)+int(optional))
                for event,spec in zip(got,expected):
                    op,arg=spec.split(":",1)
                    names={"A":"select","X":"block","D":"elide","F":"fixed","S":"substitute_stem","R":"replace_final",
                           "G":"augment","AS":"select_and_substitute","AG":"select_and_augment","DG":"elide_and_select",
                           "Q":"substitute_affix","AP":"select_and_delete_penultimate"}
                    self.assertEqual(event.action,names[op])
                    if op in ("A","X","Q"):self.assertEqual(event.affix,arg)
                    if op in ("F","S"):self.assertEqual(event.stem,arg)
                    if op=="D":self.assertEqual((event.affix,event.elision),(c.affix,arg))
                    if op=="G":self.assertEqual(event.augment,arg)
                    if op in ("AS","AG","DG","AP"):
                        a,b=arg.split(">")
                        self.assertEqual(event.affix,a)
                        if op=="AS":self.assertEqual(event.stem,b)
                        if op=="AG":self.assertEqual(event.augment,b)
                        if op=="DG":self.assertEqual(event.elision,b)
                        if op=="AP":self.assertEqual(parse(event.stem,"devanagari"),c.phonemes[:-2]+c.phonemes[-1:])
                    if op=="R":
                        a,b=arg.split(">")
                        self.assertEqual(parse(event.stem,"devanagari"),c.phonemes[:-1]+((b,) if b else ()))
                if optional:self.assertEqual(got[-1].action,"defer")
                neg=fixture(r.positive,r.negative)
                self.assertFalse(matches(r,neg))
                self.assertNotIn(r.id,{x.rule for x in propose(neg)})

    def test_distinct_cases_and_semantic_relations(self):
        c=fixture("s=कलि;rel=saman_seen;case=instrumental")
        self.assertEqual(next(p for p in propose(c) if p.rule=="4.2.8").affix,"ढक्")
        c=fixture("s=कलि;rel=saman_seen;case=genitive")
        self.assertFalse(any(p.rule=="4.2.8" for p in propose(c)))
        c=fixture("s=पति;rel=wife_in_sacrifice;next=ङीप्")
        self.assertEqual(next(p for p in propose(c) if p.rule=="4.1.33").stem,"पत्न्")
        c=fixture("s=स्तेन;rel=nature_action;case=genitive")
        p=next(p for p in propose(c) if p.rule=="5.1.125")
        self.assertEqual(parse(p.stem,"devanagari"),("s","t","e","a"))
        self.assertEqual(p.affix,"यत्")
