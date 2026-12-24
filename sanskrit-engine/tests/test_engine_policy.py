import unittest
from sanskrit_engine.engine import (Proposal as P, Policy, RuleConflict,
    UnresolvedOption, RewriteLimit, derive)
from sanskrit_engine import expand, inflect

class PolicyTests(unittest.TestCase):
    def test_specific_overlap(self):
        a=P("general",0,2,("x",)); b=P("specific",0,2,("y",))
        self.assertEqual(Policy([("specific","general")]).resolve([a,b],2),b)
        with self.assertRaises(RuleConflict): Policy().resolve([a,b],2)
        with self.assertRaises(RuleConflict): Policy([("a","b"),("b","a")])

    def test_visibility_options(self):
        a=P("a",0,1,("x",),True)
        with self.assertRaises(UnresolvedOption): Policy().resolve([a],1)
        self.assertIsNone(Policy().resolve([a],1,options={"a":False}))
        self.assertEqual(Policy().resolve([a],1,options={"a":True}),a)
        self.assertIsNone(Policy().resolve([a],1,visible=lambda _:False))

    def test_derivation_and_limits(self):
        def propose(t):
            if t[0]=="a": yield P("a-b",0,1,("b",))
            if t[0]=="b": yield P("b-c",0,1,("c",))
        out,trace=derive(("a",),propose,Policy())
        self.assertEqual(out,("c",))
        self.assertEqual(len(trace),2)
        with self.assertRaises(RewriteLimit): derive(("a",),propose,Policy(),max_steps=1)
        def loop(t):
            yield P("flip",0,1,("b" if t[0]=="a" else "a",))
        with self.assertRaises(RewriteLimit): derive(("a",),loop,Policy())

    def test_invalid_spans(self):
        with self.assertRaises(ValueError): Policy().resolve([P("x",0,3,())],2)

class PratyaharaTests(unittest.TestCase):
    def test_expansion(self):
        self.assertEqual(expand("a","C").sounds,("a","i","u","ṛ","ḷ","e","o","ai","au"))
        self.assertEqual(expand("i","K").sounds,("i","u","ṛ","ḷ"))
        self.assertEqual(expand("y","Ṇ").sounds,("y","v","r","l"))
        self.assertEqual(expand("h","L",start_occurrence=1).sounds,("h",))
        with self.assertRaises(ValueError): expand("a","L",marker_occurrence=1)

class ExtendedNominals(unittest.TestCase):
    def test_deva(self):
        expected={
          "instrumental": ("devena","devābhyām","devaiḥ"),
          "dative": ("devāya","devābhyām","devebhyaḥ"),
          "ablative": ("devāt","devābhyām","devebhyaḥ"),
          "genitive": ("devasya","devayoḥ","devānām"),
          "locative": ("deve","devayoḥ","deveṣu"),
        }
        for case,forms in expected.items():
            for n,out in zip(("singular","dual","plural"),forms):
                self.assertEqual(inflect("deva",case,n).output,out)
        self.assertEqual(inflect("देव","locative","plural",script="devanagari").output,"देवेषु")
