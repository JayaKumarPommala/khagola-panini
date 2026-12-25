"""Source-alignment, distinct-ID and rule-level execution contrasts."""
import csv
from collections import Counter
from importlib.resources import files
import json
import unicodedata
import unittest
from sanskrit_engine import context_proposals as base, context_proposals_028 as cp
from sanskrit_engine import scope_bindings_028 as scopes, meta_028 as meta
from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.phonology import parse,VOWELS
from sanskrit_engine.reference_backend import witness_data
from sanskrit_engine.pvm_reference import witness_data as pvm_witnesses
from sanskrit_engine.tripadi import rule_key

def context(d):
    if isinstance(d,str):d=json.loads(d)
    d=dict(d)
    for k in base.TAG_FIELDS:d[k]=frozenset(d.get(k,[]))
    if "tones" in d:d["tones"]=tuple(d["tones"])
    return base.Context(**d,evidence="explicit source contrast")

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFC",s)
                   if not c.isspace() and c not in "\u200c\u200d")

def event(rid,**d):
    return next(e for e in cp.propose(context(d)) if e.rule==rid)

class TestContext028(unittest.TestCase):
    def test_every_proposal_positive_negative(self):
        for r in cp.rules():
            with self.subTest(rule=r.id):
                c,n=context(r.positive),context(r.negative)
                self.assertTrue(base.matches(r,c))
                self.assertFalse(base.matches(r,n))
                got=[e for e in cp.propose(c) if e.rule==r.id]
                self.assertEqual(len(got),len(r.action.split(",")))
                self.assertFalse(any(e.rule==r.id for e in cp.propose(n)))
                for e,s in zip(got,r.action.split(",")):
                    op,v=s.rstrip("?").split(":",1)
                    self.assertEqual(e.optional,s.endswith("?"))
                    if op in {"A","Q","B"}:
                        self.assertEqual(e.affix,v)
                        self.assertEqual(e.action,{"A":"select","Q":"replace_affix","B":"augment_affix"}[op])
                        if op!="A":self.assertEqual(e.target,c.a)
                    elif op=="D":
                        self.assertEqual(e.action,"elide_affix");self.assertEqual(e.target,c.a)
                    elif op in {"S","F"}:
                        self.assertEqual(e.stem,v)
                    elif op in {"I","R","H","L","Z","PRE","APP","JUNC","RED"}:
                        if op=="JUNC" and v=="retain":
                            self.assertEqual(e.members,(c.stem,c.right))
                            self.assertEqual(e.segments,c.phonemes+parse(c.right,"devanagari"))
                        else:
                            self.assertEqual(e.action,"rewrite_segments")
                            self.assertNotEqual(e.segments,c.phonemes)
                            if e.stem is not None:self.assertEqual(parse(e.stem,"devanagari"),e.segments)
                            if op=="L":
                                a,b=v.split(">")
                                old=tuple(a.split("/"));new=() if b=="∅" else tuple(b.split("/"))
                                ix=[i for i in range(len(c.phonemes)) if c.phonemes[i:i+len(old)]==old]
                                self.assertEqual(len(ix),1);i=ix[0]
                                self.assertEqual(e.segments,c.phonemes[:i]+new+c.phonemes[i+len(old):])
                            if op=="PRE":self.assertEqual(e.segments,tuple(v.split("/"))+c.phonemes)
                            if op=="APP":self.assertEqual(e.segments,c.phonemes+tuple(v.split("/")))
                            if op=="Z":
                                self.assertEqual(len([x for x in e.segments if x in VOWELS]),len(c.vowels))
                            if op=="RED":self.assertEqual(e.segments,c.phonemes*2)
                    elif op in {"T","SVARITA"}:
                        self.assertIn(e.action,{"accent","target_tone","nasalize_vowel"})
                        if e.action=="accent":
                            self.assertTrue(e.tones)
                            self.assertTrue(all(0<=i<len(c.vowels) for i,_ in e.tones))
                        else:self.assertTrue(e.target)
                    elif op=="MORA":
                        self.assertEqual(e.moras,((len(c.vowels)-1,int(v)),))
                    elif op in {"C","W","E","O"}:self.assertTrue(e.members)
                    else:
                        self.assertEqual(e.action,{"G":"set_feature","X":"block","N":"designate","M":"constraint","V":"select_voice"}[op])

    def test_concrete_phoneme_and_tone_operations(self):
        self.assertEqual(event("6.1.7",stem="तु",root="तुज्",tag=["abhyasa"]).stem,"तू")
        self.assertEqual(event("6.1.74",stem="आ",right="छत्र",tag=["samhita"]).stem,"आत्")
        self.assertEqual(event("6.1.95",stem="राम",right="ओम्",tag=["samhita"]).stem,"रामोम्")
        self.assertEqual(event("6.1.115",stem="देवे",right="अग्नि",reg="vedic",tag=["within_half_verse"]).members,("देवे","अग्नि"))
        self.assertEqual(event("6.3.128",stem="विश्व",right="वसु").stem,"विश्वा")
        self.assertEqual(event("6.3.51",stem="हृदय",right="रोग").stem,"हृद्")
        self.assertEqual(event("6.4.25",stem="दंश्",root="दंश्",a="शप्").stem,"दश्")
        self.assertEqual(event("7.3.52",stem="पच्",root="पच्",tag=["verbal_root","ghit_or_nyat"]).stem,"पक्")
        self.assertEqual(event("7.3.12",stem="मगध",left="सु",tag=["second_member","country_name","taddhita_nit_nyit_kit"]).stem,"मागध")
        self.assertEqual(event("8.4.6",stem="वन",ltag=["plant_with_natva_trigger"]).stem,"वण")
        self.assertEqual(event("6.1.200",stem="कर्तवै",a="तवै",reg="vedic").tones,((0,"udatta"),(2,"udatta")))
        self.assertEqual(event("8.4.66",stem="राम",tones=["udatta","anudatta"],tag=["accent_sequence"]).tones,((1,"svarita"),))
        self.assertFalse(any(e.rule=="6.1.115" for e in cp.propose(context(dict(stem="देवे",right="अयम्",reg="vedic",tag=["within_half_verse"])))))

    def test_source_alignment_all_new_mappings(self):
        cat={r.id:r.text for r in load()}
        rows=[(r.id,r.text,r.vritti_sutra,r.alignment,r.collation) for r in cp.rules()]
        rows.extend((r.rule_id,r.source_text,r.vritti_sutra,r.alignment,r.collation) for r in scopes.ranges())
        with files("sanskrit_engine").joinpath("data/meta_028.tsv").open(encoding="utf8",newline="") as f:
            rows.extend((r["rule_id"],r["source_text"],r["vritti_sutra"],r["alignment"],r["collation"]) for r in csv.DictReader(f,delimiter="\t"))
        ids={r[0] for r in rows}
        self.assertEqual(len(ids),371)
        self.assertEqual(len(rows),371)
        self.assertFalse(ids & (set(witness_data()[1])|set(pvm_witnesses())|{r.id for r in base.rules()}))
        for i,t,v,a,c in rows:
            self.assertEqual(t,cat[i]);self.assertTrue(c)
            self.assertEqual(norm(t)==norm(v),a=="normalized_exact")
            self.assertIn(i,HANDLERS)

    def test_every_scope_at_both_boundaries(self):
        ids=sorted((r.id for r in load()),key=rule_key)
        for r in scopes.ranges():
            with self.subTest(rule=r.rule_id):
                start,end=ids.index(r.rule_id),ids.index(r.end)
                def has(i):return any(b.source==r.rule_id and b.name==r.name and b.value==r.value for b in scopes.inherited(ids[i]))
                self.assertFalse(has(start));self.assertTrue(has(start+1))
                self.assertEqual(has(end),r.endpoint=="inclusive")
                if end+1<len(ids):self.assertFalse(has(end+1))
                self.assertEqual(scopes.requires(ids[start+1],r.name,r.value).value,r.value)
        self.assertEqual({b.source for b in scopes.inherited("6.1.75")},{"6.1.72"})
        self.assertTrue(any(b.source=="6.1.84" for b in scopes.inherited("6.1.95")))
        self.assertFalse(any(b.source=="6.1.84" for b in scopes.inherited("6.1.112")))

    def test_metarule_operations(self):
        expected=("सु","औ","जस्","अम्","औट्","शस्","टा","भ्याम्","भिस्","ङे","भ्याम्","भ्यस्","ङसि","भ्याम्","भ्यस्","ङस्","ओस्","आम्","ङि","ओस्","सुप्")
        self.assertEqual(tuple(meta.sup(c,n,nominal_base=True) for c in meta.CASES for n in meta.NUMBERS),expected)
        self.assertIsNone(meta.sup("nominative","singular",nominal_base=False))
        self.assertEqual(meta.accent_run(("svarita","anudatta","anudatta","udatta"),samhita=True),("svarita","ekasruti","ekasruti","udatta"))
        self.assertEqual(meta.accent_run(("svarita","anudatta"),samhita=False),("svarita","anudatta"))
        self.assertEqual(meta.sannatara(("anudatta","udatta","anudatta","svarita")),("sannatara","udatta","sannatara","svarita"))
        self.assertFalse(meta.asiddhavat_visible("6.4.25","6.4.26"))
        self.assertTrue(meta.asiddhavat_visible("6.4.25","6.4.130"))
        self.assertFalse(meta.purvatrasiddha_visible("8.3.5","8.2.70"))
        self.assertTrue(meta.purvatrasiddha_visible("8.2.70","8.3.5"))
        self.assertTrue(meta.adhikara_marked("svarita"))
        self.assertFalse(meta.adhikara_marked("udatta"))
