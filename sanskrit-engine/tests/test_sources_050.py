"""Native regression tests for Run 20."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch
from sanskrit_engine import (
    LexicalTinanta,RootRef,derive_prakriya,derive_vedic_clause,derive_at_verse,
    match_vedic_context,gana_profile,alternatives,derive_alternative,let_variants,
)
from sanskrit_engine.gana_045 import P,A,LAS,slp,sounds
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.history_041 import replay,StateRead
from sanskrit_engine.families_050 import records
from sanskrit_engine.phonology import render


def req(c,la='Lat',i=0,v=P,**kw):
    return LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],v,**kw)


class Run20(TestCase):
    def trace(self,c,d):
        state = State(sounds(gana_profile(c).base))
        for event in d.history:
            state = replay(state,event)
        self.assertTrue(d.completed and d.history)
        if state.tones:
            self.assertEqual(state.tones,d.steps[-1].after)
        else:
            self.assertEqual(render(state.base),d.output)

    def test_licenses(self):
        self.assertEqual(len(records()),26)
        with patch('sanskrit_engine.FullReferenceEngine.derive',side_effect=AssertionError):
            for c,_,voices,*_ in records():
                for v in voices:
                    for la in LAS:
                        for i in range(9):
                            d = derive_prakriya(req(c,la,i,P if v=='p' else A))
                            if c in ('01.2204','01.2258') and la not in LAS[:4]:
                                self.assertFalse(d.completed)
                            else:
                                self.trace(c,d)

    def test_boundaries(self):
        for c,la,w in [('01.2007','Lat','anUnnayati'),('01.2007','Lan','anUdanayat'),
                       ('01.2492','Lat','saMvahati'),('01.2492','Lan','samavahat'),
                       ('02.2022','Lat','anvavEti'),('02.2023','Lat','anvEti'),
                       ('02.2008','Lun','atyagAt'),('10.2108','Lrt','cIvayizyati'),
                       ('10.2108','AshirLin','cIvyAt'),('01.2204','VidhiLin','kzveqet')]:
            self.assertEqual(slp(derive_prakriya(req(c,la)).output),w)

    def test_alternatives(self):
        self.assertEqual(len(alternatives()),30)
        for c,(target,ref,w) in alternatives().items():
            q = req(c,v=A if w.endswith('te') else P)
            if c=='04.2051':
                self.assertEqual(slp(derive_prakriya(q).output),'BlASyate')
            else:
                self.assertFalse(derive_prakriya(q).completed)
            d = derive_alternative(q,target=target)
            self.assertEqual(slp(d.output),w)
            if isinstance(d.history[0],StateRead):
                for step in d.history:
                    self.assertEqual(replay(step.before,step.patch),step.after)
                self.assertEqual(render(d.steps[-1].after[0]),d.output)
            else:
                self.trace(target,d)
            with self.assertRaises(ValueError):
                derive_alternative(q,target=c)
            with self.assertRaises(ValueError):
                derive_alternative(replace(q,root=RootRef(c,prefixes=('pra',))),target=target)

    def test_augments_and_lateral(self):
        for c,la,i,v,verse,w in [('09.2036','Lan',2,P,'9.97.39','uṣṇan'),
                                ('10.2097','Lan',0,A,'10.123.7','janata'),
                                ('01.2301','Lan',2,A,'10.7.5','ajananta'),
                                ('10.2065','Let',1,P,'8.26.10','kūḻayātaḥ'),
                                ('03.2011','VidhiLin',3,P,'8.45.18','cakriyāḥ')]:
            q = req(c,la,i,v,chandasi=True)
            d = derive_at_verse(q,verse)
            self.trace(c,d)
            self.assertEqual(d.output,w)
            self.assertFalse(derive_at_verse(replace(q,chandasi=False),verse).completed)
        x = req('10.2065','Let',1,chandasi=True,svaras=True)
        self.assertEqual(derive_at_verse(x,'8.26.10').output,'कू॒ळ॒या॒तः॒')

    def test_let_prefix_and_systems(self):
        q = req('01.0001','Let',chandasi=True)
        self.assertEqual([d.output for d in let_variants(q)],
                         [d.output for s in ('Lat','Lun','Lit') for d in let_variants(replace(q,let_stem=s))])
        x = replace(q,root=RootRef('01.0001',prefixes=('pra',)),svaras=True,let_stem='Lat')
        d = derive_vedic_clause(x)[0]
        self.trace('01.0001',d)
        self.assertEqual(d.output,'प्र॒भवा॑ति')
        self.assertFalse(derive_at_verse(x,'3.62.9').completed)
        for c,prefix in [('01.0001','foo'),('01.2007','pra')]:
            with self.assertRaises(ValueError):
                derive_vedic_clause(replace(x,root=RootRef(c,prefixes=(prefix,))))

    def test_textual_disambiguation(self):
        q = req('01.1159',chandasi=True,svaras=True)
        for previous,w in [('upa u ratheṣu pṛṣatīḥ ayugdhvam','व॒ह॒ति॒'),
                           ('yat eṣām pṛṣatīḥ rathe','वह॑ति')]:
            d, = match_vedic_context(q,previous=previous,before='praṣTiḥ',after='rohitaḥ')
            self.assertEqual(d.output,w)
            self.trace('01.1159',d)
        self.assertFalse(match_vedic_context(q,previous='',before='praṣTiḥ',after='rohitaḥ'))

    def test_relative_without_lookup(self):
        q = req('05.0007',chandasi=True,svaras=True,v=A)
        with patch('sanskrit_engine.rigveda_047.index',side_effect=AssertionError):
            d = derive_vedic_clause(q,before='yaṁyam yujam')[0]
            self.assertEqual(d.steps[-1].after[-1][1],'udatta')

    def test_shared_middle_and_derived_stem(self):
        for c in ('01.2254','01.2257'):
            x = req(c,v=A,chandasi=True)
            self.assertEqual(derive_prakriya(x).output,'chandate')
            self.assertFalse(derive_prakriya(replace(x,chandasi=False)).completed)
            d = derive_at_verse(replace(x,lakara='Let'),'10.27.8')
            self.assertEqual(d.output,'chandayāte')
            self.trace(c,d)
        self.assertEqual(derive_at_verse(req('03.2012','Let',chandasi=True),
                                         '5.15.3').output,'tuturyāt')
