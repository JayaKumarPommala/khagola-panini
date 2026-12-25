"""Each included rule executes a typed operation and rejects a contrast."""
import json
import unicodedata
from collections import Counter
import unittest
from sanskrit_engine import context_proposals as cp
from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import witness_data
from sanskrit_engine.pvm_reference import witness_data as pvm_witnesses
from sanskrit_engine.phonology import parse, VOWELS

def fixture(text):
    d=json.loads(text)
    for k in cp.TAG_FIELDS:d[k]=frozenset(d.get(k,[]))
    if "tones" in d:d["tones"]=tuple(d["tones"])
    return cp.Context(**d,evidence="typed source contrast")

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFC",s)
                   if not c.isspace() and c not in "\u200c\u200d")

class ContextProposalTests(unittest.TestCase):
    def test_all_rules_have_positive_negative_executions(self):
        for r in cp.rules():
            with self.subTest(rule=r.id):
                c=fixture(r.positive);n=fixture(r.negative)
                self.assertTrue(cp.matches(r,c))
                self.assertFalse(cp.matches(r,n))
                got=[e for e in cp.propose(c) if e.rule==r.id]
                specs=r.action.split(",")
                self.assertEqual(len(got),len(specs))
                for event,spec in zip(got,specs):
                    op,val=spec.rstrip("?").split(":",1)
                    if op in {"A","Q","B"}:
                        self.assertEqual(event.affix,val)
                        self.assertEqual(event.action,{"A":"select","Q":"replace_affix","B":"augment_affix"}[op])
                        if op!="A": self.assertEqual(event.target,c.a)
                    elif op=="D":
                        self.assertEqual(event.action,"elide_affix")
                        self.assertEqual(event.target,c.a)
                    elif op in {"F","S"}:
                        self.assertEqual(event.stem,val)
                        self.assertEqual(event.action,{"F":"fixed_form","S":"substitute_stem"}[op])
                    elif op in {"I","R","H"}:
                        old,new=val.split(">")
                        v=c.phonemes; i={"I":0,"R":len(v)-1,"H":len(v)-2}[op]
                        self.assertEqual(v[i],old)
                        expected=v[:i]+(() if new=="∅" else ("RU",) if new=="ru" else (new,))+v[i+1:]
                        self.assertEqual(event.segments,expected)
                        if "RU" in expected:self.assertIsNone(event.stem)
                        else:self.assertEqual(parse(event.stem,"devanagari"),expected)
                    elif op=="P":
                        self.assertEqual(event.action,"pluta")
                        self.assertTrue(event.moras)
                        self.assertTrue(all(count==3 and 0<=ix<len(c.vowels) for ix,count in event.moras))
                    elif op=="T":
                        self.assertIn(event.action,{"accent","target_tone","nasalize_vowel"})
                        if event.action=="accent":
                            count=sum(p in VOWELS for p in parse(event.stem,"devanagari"))
                            self.assertTrue(event.tones)
                            self.assertTrue(all(0<=ix<count for ix,_ in event.tones))
                        elif event.action=="target_tone":self.assertTrue(event.target)
                    elif op in {"C","O","E","J","W"}:
                        self.assertTrue(event.members)
                        pair=(c.left or c.stem,c.right or c.up)
                        if op=="O":self.assertEqual(event.members,pair if val=="L" else tuple(reversed(pair)))
                        if op=="E":self.assertEqual(event.members,(pair[0 if val=="L" else 1],))
                        if op=="W":self.assertEqual(event.members,(c.stem,c.stem))
                    elif op=="K":
                        self.assertTrue(event.segments)
                        self.assertNotEqual(event.segments,c.phonemes)
                    elif op=="G":
                        self.assertEqual(event.action,"set_feature")
                        self.assertEqual(event.value,{"gender_right":"gender_"+c.rg,"gender_left":"gender_"+c.lg}.get(val,val))
                    else:
                        self.assertEqual(event.action,{"X":"block","M":"constraint","N":"designate","V":"select_voice"}[op])
                        self.assertEqual(event.value,val)
                self.assertFalse(any(e.rule==r.id for e in cp.propose(n)))

    def test_source_and_unique_native_coverage(self):
        rs=cp.rules();ids={r.id for r in rs};src={r.id:r.text for r in load()}
        self.assertEqual(len(rs),525)
        self.assertEqual(len(ids),525)
        self.assertEqual(Counter(r.alignment for r in rs),{"normalized_exact":433,"reviewed_variant":92})
        self.assertFalse(ids & (set(witness_data()[1])|set(pvm_witnesses())))
        for r in rs:
            self.assertEqual(r.text,src[r.id])
            self.assertEqual(norm(r.text)==norm(r.vritti_sutra),r.alignment=="normalized_exact")
            self.assertTrue(r.collation)
            self.assertTrue(HANDLERS[r.id].startswith("context_proposals.propose:"))

    def test_concrete_verbal_compound_and_phonological_examples(self):
        def one(rule,**kw):
            return next(v for v in cp.propose(cp.Context(**kw,evidence="explicit example")) if v.rule==rule)
        x=one("3.2.123",stem="गम्",root="गम्",time="present",tag=frozenset({"verbal_root"}))
        self.assertEqual(x.affix,"लट्")
        x=one("3.2.63",stem="सह्",root="सह्",reg="vedic",tag=frozenset({"upapada"}))
        self.assertEqual(x.affix,"ण्वि")
        x=one("2.2.32",stem="राम",left="राम",right="हरि",kind="dvandva",
              ltag=frozenset({"non_ghi"}),rtag=frozenset({"ghi"}))
        self.assertEqual(x.members,("हरि","राम"))
        x=one("8.1.4",stem="ग्राम",rel="each")
        self.assertEqual(x.members,("ग्राम","ग्राम"))
        x=one("8.2.84",stem="राम",rel="address_distance",tag=frozenset({"sentence_final"}))
        self.assertEqual(x.moras,((1,3),))
        x=one("8.3.80",stem="सङ्ग",left="अङ्गुलि",kind="tatpurusa")
        self.assertEqual(x.stem,"षङ्ग")
        x=one("8.3.11",stem="स्वतवान्",right="पायु")
        self.assertEqual(x.segments[-1],"RU")
        self.assertIsNone(x.stem)

    def test_lexical_tones_are_not_invented(self):
        x=cp.Context("गच्छति",particle="यद्",tag=frozenset({"finite_verb"}),evidence="unknown lexical tones")
        self.assertNotIn("8.1.30",{e.rule for e in cp.propose(x)})
        y=cp.Context("गच्छति",particle="यद्",tag=frozenset({"finite_verb"}),tones=("udatta","anudatta","anudatta"),evidence="given tones")
        self.assertEqual(next(e.tones for e in cp.propose(y) if e.rule=="8.1.30"),((0,"udatta"),(1,"anudatta"),(2,"anudatta")))
