import unittest
from sanskrit_engine.derivation_coordinator import State,Stage,Coordinator,AffixSlot,specialized_context
from sanskrit_engine.coordinate_stages import RULES
from sanskrit_engine.phonology import parse, render

class CoordinateTests(unittest.TestCase):
    def test_each_coordinate_adapter(self):
        cases=[
          ('1.1.1','ā',dict(position=0),{},'spans',(('1.1.1',0,1,'vṛddhi'),)),
          ('1.1.2','e',dict(position=0),{},'spans',(('1.1.2',0,1,'guṇa'),)),
          ('1.1.3','vid',dict(position=1,operation='guna',licensed=True),{},'base',parse('ved')),
          ('1.1.7','aktra',{}, {},'spans',(('1.1.7',1,4,'saṃyoga'),)),
          ('1.1.8','a',dict(position=0,oral=True,nasal=True),{},'spans',(('1.1.8',0,1,'anunāsika'),)),
          ('1.1.21','a',{}, {},'spans',(('1.1.21',0,1,'initial_and_final'),)),
          ('1.1.45','ya',dict(position=0,licensed=True),{},'base',('i','a')),
          ('1.1.48','e',dict(position=0,licensed=True),{},'base',('i',)),
          ('1.1.64','rāman',{}, {},'spans',(('1.1.64',3,5,'ṭi'),)),
          ('1.1.65','rāman',{}, {},'spans',(('1.1.65',3,4,'upadhā'),)),
          ('1.2.27','a',dict(position=0,matras=1),{},'moras',((0,1),)),
          ('1.2.28','a',dict(position=0,matras=1),{},'spans',(('1.2.28',0,1,'ac'),)),
          ('1.2.29','a',dict(position=0,contour=('high',)),{},'tones',((0,'udatta'),)),
          ('1.2.30','a',dict(position=0,contour=('low',)),{},'tones',((0,'anudatta'),)),
          ('1.2.31','a',dict(position=0,contour=('high','low')),{},'tones',((0,'svarita'),)),
          ('1.2.39','rāma',dict(samhita=True),dict(tones=((0,'svarita'),(1,'anudatta'))),'tones',((0,'svarita'),(1,'ekasruti'))),
          ('1.2.40','rāma',{},dict(tones=((0,'anudatta'),(1,'udatta'))),'tones',((0,'sannatara'),(1,'udatta'))),
          ('1.3.9','rāma',{},dict(affix=AffixSlot('सु')),'affix',AffixSlot('सु',('s',))),
          ('1.4.10','rama',dict(position=1),{},'spans',(('1.4.10',1,2,'laghu'),)),
          ('1.4.11','aktra',dict(position=0),{},'spans',(('1.4.11',0,1,'guru'),)),
          ('1.4.12','rāma',dict(position=1),{},'spans',(('1.4.12',1,2,'guru'),)),
          ('8.4.67','rāma',dict(school='general'),dict(tones=((0,'udatta'),(1,'anudatta'))),'tones',((0,'udatta'),(1,'svarita'))),
        ]
        self.assertEqual({x[0] for x in cases},RULES)
        for rid,base,kw,state_kw,field,expected in cases:
            with self.subTest(rid=rid):
                state=State(parse(base),**state_kw)
                result=Coordinator((Stage('one',(rid,),'existing native guard',True),)).run(state,lambda s,r:specialized_context(s,evidence='fixture',**kw))
                self.assertTrue(result.completed,result.pending)
                self.assertEqual(getattr(result.state,field),expected)
    def test_span_invalidation_and_nonapply(self):
        s=State(parse('e'))
        plan=Coordinator((Stage('designation',('1.1.2',),'fixture',True),Stage('shorten',('1.1.48',),'fixture',True)))
        got=plan.run(s,lambda state,r:specialized_context(state,evidence='fixture',position=0,**({'licensed':True} if r=='1.1.48' else {})))
        self.assertTrue(got.completed,got.pending)
        self.assertEqual(got.trace[0].after.spans,(('1.1.2',0,1,'guṇa'),))
        self.assertEqual(got.state.spans,())
        self.assertEqual(got.state.base,('i',))
        bad=Coordinator((Stage('one',('1.1.1',),'fixture',True),)).run(s,lambda state,r:specialized_context(state,evidence='fixture',position=0))
        self.assertFalse(bad.completed)
        self.assertEqual(bad.state,s)
