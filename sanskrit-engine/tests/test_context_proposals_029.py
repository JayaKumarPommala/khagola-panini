"""Per-rule execution contrasts and source-aligned coverage audit."""
import csv
from collections import Counter
from importlib.resources import files
import json
import unicodedata
import unittest

from sanskrit_engine import context_proposals as base, context_proposals_029 as cp
from sanskrit_engine import scope_bindings_029 as scopes, meta_029 as meta
from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.phonology import parse,VOWELS
from sanskrit_engine.reference_backend import witness_data
from sanskrit_engine.pvm_reference import witness_data as pvm_witnesses
from sanskrit_engine.tripadi import rule_key

def context(d):
    if isinstance(d,str):d=json.loads(d)
    d=dict(d)
    for key in base.TAG_FIELDS:d[key]=frozenset(d.get(key,[]))
    if "tones" in d:d["tones"]=tuple(d["tones"])
    return base.Context(**d,evidence="explicit contrast fixture")

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFC",s)
                   if not c.isspace() and c not in "\u200c\u200d")

def events(rid,**d):
    return tuple(e for e in cp.propose(context(d)) if e.rule==rid)

def one(rid,**d):
    e=events(rid,**d)
    if len(e)!=1:raise AssertionError((rid,e))
    return e[0]

class TestContext029(unittest.TestCase):
    def test_every_rule_contrast(self):
        for r in cp.rules():
            with self.subTest(rule=r.id):
                c,n=context(r.positive),context(r.negative)
                self.assertTrue(base.matches(r,c))
                self.assertFalse(base.matches(r,n))
                got=tuple(e for e in cp.propose(c) if e.rule==r.id)
                self.assertFalse(any(e.rule==r.id for e in cp.propose(n)))
                self.assertEqual(len(got),len(r.action.split(","))+int(r.action.startswith("G_AGREE:")))
                if r.action.startswith("G_AGREE:"):
                    self.assertEqual(tuple((e.action,e.value) for e in got),
                                     (("set_feature","gender_"+c.lg),("set_feature","number_"+c.number)))
                    continue
                for e,s in zip(got,r.action.split(",")):
                    op,v=s.rstrip("?").split(":",1)
                    self.assertEqual(e.optional,s.endswith("?"))
                    if op in {"A","Q","B","REUSE_AFFIX"}:
                        self.assertEqual(e.affix,c.a if op=="REUSE_AFFIX" else v)
                        self.assertEqual(e.action,{"A":"select","Q":"replace_affix","B":"augment_affix","REUSE_AFFIX":"select"}[op])
                        if op in {"Q","B"}:self.assertEqual(e.target,c.a)
                    elif op=="D":
                        self.assertEqual((e.action,e.target),("elide_affix",c.a))
                    elif op in {"S","F"}:
                        self.assertEqual(e.stem,v)
                        self.assertEqual(e.action,"fixed_form" if op=="F" else "substitute_stem")
                    elif op in {"R","L","H","PRE","APP","Z","RED2","TI","JUNC","NOMINAL_MASC","VOW"}:
                        self.assertEqual(e.action,"rewrite_segments")
                        self.assertNotEqual(e.segments,c.phonemes)
                        if e.stem is not None:self.assertEqual(parse(e.stem,"devanagari"),e.segments)
                        if op in {"PRE","APP"}:
                            add=tuple(v.split("/"))
                            self.assertEqual(e.segments,add+c.phonemes if op=="PRE" else c.phonemes+add)
                        elif op=="L":
                            old,new=v.split(">")
                            old=tuple(old.split("/"));new=() if new=="∅" else tuple(new.split("/"))
                            ix=[i for i in range(len(c.phonemes)) if c.phonemes[i:i+len(old)]==old]
                            self.assertEqual(len(ix),1);i=ix[0]
                            self.assertEqual(e.segments,c.phonemes[:i]+new+c.phonemes[i+len(old):])
                        elif op=="NOMINAL_MASC":
                            self.assertEqual(e.stem,c.left)
                        elif op=="TI":
                            index=max(i for i,x in enumerate(c.phonemes) if x in VOWELS)
                            self.assertEqual(e.segments,c.phonemes[:index]+tuple(v.split("/")))
                        elif op=="RED2":
                            self.assertEqual(e.segments,c.phonemes[:1]+c.phonemes[1:]*2)
                    elif op in {"T","TRANSFER_UDATTA"}:
                        self.assertIn(e.action,{"accent","target_tone","nasalize_vowel"})
                        if e.action=="accent":
                            self.assertTrue(e.tones)
                            self.assertTrue(all(0<=i<len([x for x in parse(e.stem,"devanagari") if x in VOWELS]) for i,_ in e.tones))
                        else:self.assertTrue(e.target)
                    elif op=="PLUTA_AT":
                        self.assertEqual(e.action,"pluta")
                        self.assertEqual(e.moras,tuple((i,3) for i,_ in e.tones))
                    elif op=="MORA_NORMAL":
                        self.assertEqual(e.action,"mora_view")
                        self.assertEqual(e.moras[0][0],len(c.vowels)-1)
                        self.assertIn(e.moras[0][1],(1,2))
                    elif op=="DIPHTHONG":
                        self.assertEqual(e.action,"diphthong_pluta")
                        self.assertIn(e.target,e.members)
                        self.assertEqual(e.moras,((len(c.vowels)-1,3),))
                    elif op=="PHONETIC":
                        self.assertEqual(e.action,"phonetic_substitution");self.assertTrue(e.target)
                    elif op=="C":
                        self.assertEqual(e.action,"classify_compound");self.assertEqual(e.members,(c.left,c.right))
                    else:
                        self.assertEqual(e.action,{"G":"set_feature","X":"block","N":"designate","M":"constraint","V":"select_voice"}[op])
                        self.assertEqual(e.value,v)

    def test_concrete_source_operations(self):
        self.assertEqual(one("1.2.50",stem="गोणी",tag=["taddhita_luk","upasarjana"],rel="purchased").stem,"गोणि")
        self.assertEqual(one("6.1.76",stem="मा",right="छत्र",tag=["pada_final","samhita"]).stem,"मात्")
        self.assertEqual(one("6.1.129",stem="देवी",right="इति",tag=["pluta","padapatha"]).moras,((1,2),))
        self.assertEqual(one("6.3.34",stem="शुक्ला",left="शुक्ल",right="गौः",gender="feminine",tag=["masculine_correspondent","not_ung_feminine","co_referential_feminine"],rtag=["not_ordinal_or_priya"]).stem,"शुक्ल")
        self.assertEqual(one("6.4.20",stem="ज्वर्",root="ज्वर्",tag=["kvip_nasal_or_jhal_kit_ngit"]).stem,"जूर्")
        e=events("7.1.77",stem="दधि",number="dual",reg="vedic")
        self.assertEqual(e[0].stem,"दधी");self.assertEqual(e[1].tones,((1,"udatta"),))
        self.assertEqual(one("8.3.37",stem="रामः",right="करोति").value,"jihvamuliya")
        self.assertEqual(one("8.3.37",stem="रामः",right="पठति").value,"upadhmaniya")
        self.assertFalse(events("8.3.37",stem="रामः",right="गच्छति"))
        self.assertEqual(one("6.4.75",stem="वप्",root="वप्",a="लुङ्",reg="vedic",particle="मा",tag=["attested_augmented_mantra"]).stem,"अवप्")
        self.assertEqual(one("8.2.92",stem="आश्रावय",tag=["agnidhra_priest_command"]).moras,((0,3),(1,3)))
        self.assertEqual(one("8.2.106",stem="ऐ",tag=["pluta"]).target,"i")
        self.assertEqual(one("8.2.107",stem="ए",tag=["pluta","not_pragrhya","not_distance_call"]).target,"ā")
        self.assertEqual(one("8.3.93",stem="विस्तर",prefix="वि",root="स्तृ",rel="seat").stem,"विष्टर")
        self.assertFalse(events("8.3.93",stem="विस्तर",prefix="वि",root="स्तृ",rel="expansion"))
        self.assertEqual(one("7.4.91",stem="व",root="वृत्",tag=["abhyasa","yang_luk"]).segments,("v","a","r"))

    def test_scope_membership(self):
        cat={r.id for r in load()}
        for r in scopes.scopes():
            with self.subTest(rule=r.rule_id):
                self.assertTrue(r.members)
                self.assertEqual(len(r.members),len(set(r.members)))
                self.assertLessEqual(set(r.members),cat)
                self.assertNotIn(r.rule_id,r.members)
                for member in r.members:
                    self.assertTrue(any(b.source==r.rule_id for b in scopes.inherited(member)))
                self.assertFalse(any(b.source==r.rule_id for b in scopes.inherited(r.rule_id)))
                outside=next(x for x in cat if x not in r.members and x!=r.rule_id)
                self.assertFalse(any(b.source==r.rule_id for b in scopes.inherited(outside)))
        self.assertTrue(scopes.requires("1.4.25","relation_domain","karaka"))
        self.assertIsNone(scopes.requires("1.4.56","relation_domain","karaka"))
        self.assertTrue(scopes.requires("2.2.38","option","vibhasa"))
        self.assertTrue(scopes.requires("4.3.168","default_affix","अण्"))
        self.assertIsNone(scopes.requires("4.4.2","default_affix","अण्"))

    def test_meta_rules(self):
        self.assertEqual(meta.single_edges(("a",)),(0,0))
        self.assertEqual(meta.single_edges(("a","k")),(0,1))
        view=meta.previous_vowel_view
        self.assertEqual(view("i",("y",),caused_by_following=True,operates_before=True,operation="grade"),("i",))
        self.assertEqual(view("i",("y",),caused_by_following=False,operates_before=True,operation="grade"),("y",))
        for op in meta.EXCEPTIONS:
            self.assertEqual(view("i",("y",),caused_by_following=True,operates_before=True,operation=op),("y",))
        self.assertEqual(view("i",("y",),caused_by_following=True,operation="reduplication",trigger=("a",)),("i",))
        self.assertEqual(view("i",("y",),caused_by_following=True,operation="reduplication",trigger=("k",)),("y",))
        self.assertEqual(meta.joint_edges(("e",)),(0,0))
        self.assertEqual(meta.joint_view(("a",),("i",),("e",),operation="satva"),(("a",),("i",)))
        self.assertEqual(meta.joint_view(("a",),("i",),("e",),operation="tuk"),(("a",),("i",)))
        self.assertEqual(meta.joint_view(("a",),("i",),("e",),operation="grade"),(("e",),))
        for op in ("sup","accent","designation"):
            self.assertEqual(meta.final_n_view(("r","ā","j","a","n"),reader=op),("r","ā","j","a","n"))
        self.assertEqual(meta.final_n_view(("r","ā","j","a","n"),reader="tuk",following_krt=True),("r","ā","j","a","n"))
        self.assertEqual(meta.final_n_view(("r","ā","j","a","n"),reader="tuk"),("r","ā","j","a"))
        self.assertFalse(meta.mu_visible("7.1.12",following_affix="भिस्"))
        self.assertTrue(meta.mu_visible("7.1.12",following_affix="ना"))
        self.assertTrue(meta.mu_visible("8.3.1",following_affix="भिस्"))
        tone=("udatta","anudatta","udatta")
        self.assertEqual(meta.svarita_after_udatta(tone,school="अन्य"),tone)
        for teacher in ("गार्ग्य","काश्यप","गालव"):
            self.assertEqual(meta.svarita_after_udatta(tone,school=teacher),("udatta","svarita","udatta"))

    def test_catalogue_alignment_and_non_overlap(self):
        cat={r.id:r.text for r in load()}
        rows=[(r.id,r.text,r.vritti_sutra,r.alignment,r.collation) for r in cp.rules()]
        rows.extend((r.rule_id,r.source_text,r.vritti_sutra,r.alignment,r.collation) for r in scopes.scopes())
        with files("sanskrit_engine").joinpath("data/meta_029.tsv").open(encoding="utf8",newline="") as f:
            rows.extend((r["rule_id"],r["source_text"],r["vritti_sutra"],r["alignment"],r["collation"]) for r in csv.DictReader(f,delimiter="\t"))
        ids={r[0] for r in rows}
        self.assertEqual(len(ids),185)
        self.assertEqual(len(rows),185)
        self.assertFalse(ids & (set(witness_data()[1])|set(pvm_witnesses())|{r.id for r in base.rules()}))
        for i,t,v,a,c in rows:
            self.assertEqual(t,cat[i]);self.assertTrue(c)
            self.assertEqual(norm(t)==norm(v),a=="normalized_exact")
            self.assertIn(i,HANDLERS)
