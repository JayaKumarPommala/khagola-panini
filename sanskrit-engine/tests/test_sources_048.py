"""Run 18 boundaries, including history replay and blind accent inference."""
from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from sanskrit_engine import (LexicalTinanta,RootRef,derive_prakriya,plan_tense,derive_at_verse,
                             derive_vedic_clause,let_variants,LetBase)
from sanskrit_engine.gana_045 import P,A,LAS,profiles,sounds,slp
from sanskrit_engine.phonology import render,parse
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.history_041 import replay
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.rigveda_047 import index


def req(c,la='Lat',i=0,voice=P,**kw):
    return LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],voice,**kw)


class Run18(TestCase):
    def test_all_new_licenses(self):
        new = [p for p in profiles().values() if 'review-048' in p.flags]
        self.assertEqual(len(new),97)
        self.assertEqual([p.code for p in new if not all(p.padas(l) for l in LAS)],['10.2042'])
        for p in new:
            for (v,la),i in product(p.licenses,range(9)):
                self.assertIn(v,p.declared)
                q = req(p.code,la,i,P if v=='p' else A)
                d = derive_prakriya(q)
                self.assertTrue(d.completed,q)
                state = State(sounds(p.base))
                for event in d.history:
                    state = replay(state,event)
                self.assertEqual(render(state.base),d.output)
                self.assertIsNone(state.affix)
                if i==0:
                    self.assertEqual(plan_tense(q).status,'planned')

    def test_alternations(self):
        for c,la,i,w in [
                ('01.2020','Lit',7,'duDuviva'),('01.2306','Lit',0,'cacCarpa'),
                ('01.2476','Lan',0,'samayasat'),('04.2010','Lan',0,'aDyavAsyat'),
                ('07.2000','Lat',0,'tvanakti'),('07.2000','Lat',2,'tvaYcanti'),
                ('05.2000','Lat',0,'Dinoti'),('05.2004','Lat',0,'SfRoti'),
                ('01.2163','Lat',0,'GaRwati'),('10.0298','Lat',0,'GaRwayati'),
                ('01.2105','Lrt',0,'recizyati'),('08.2005','Lun',0,'EnIt')]:
            self.assertEqual(slp(derive_prakriya(req(c,la,i)).output),w,c)
        self.assertFalse(derive_prakriya(req('10.2042','Lun')).completed)
        self.assertFalse(derive_prakriya(req('01.2105',voice=A)).completed)
        for c in ('06.2033','09.2000','01.2000'):
            self.assertFalse(derive_prakriya(req(c)).completed)

    def test_lateral(self):
        self.assertEqual(parse('हेळ्','devanagari'),sounds('heL'))
        self.assertNotEqual(sounds('L'),sounds('x'))
        self.assertEqual(derive_prakriya(req('01.2495',voice=A)).output,'heḍate')

    def test_vedic_guards(self):
        for c,w in [('02.2041','kṣamiti'),('02.2042','kṣariti')]:
            q = req(c,chandasi=True)
            self.assertEqual(derive_prakriya(q).output,w)
            self.assertIn('7.2.34',[s.rule for s in derive_prakriya(q).steps])
            for other in (replace(q,chandasi=False),replace(q,number=NU[1]),replace(q,pada=A)):
                self.assertFalse(derive_prakriya(other).completed)
        self.assertEqual(sum(map(len,index(legacy=True).values())),9110)
        self.assertEqual(sum(map(len,index(run48=True).values())),9345)
        q = req('07.2004','Let',chandasi=True,svaras=True,let_stem='Lat')
        self.assertEqual(derive_at_verse(q,'1.84.16').output,'ऋ॒णध॑त्')
        self.assertFalse(derive_at_verse(q,'1.84.17').completed)

    def test_blind_predictions(self):
        q = req('01.0001','Let',chandasi=True,svaras=True,let_stem='Lat')
        with patch('sanskrit_engine.rigveda_047.index',side_effect=AssertionError):
            for left,right,prev,w in [('', '',False,'भवा॑ति'),
                    ('bhadram','naḥ puraḥ',False,'भ॒वा॒ति॒'),
                    ('kiyāti ā yat samayā','',False,'भवा॑ति'),
                    ('deva','hi',False,'भवा॑ति'),('asti','',True,'भवा॑ति')]:
                d = derive_vedic_clause(q,before=left,after=right,previous_finite=prev)[0]
                self.assertEqual(d.output,w)
                s = State(sounds('BU'))
                for change in d.history:
                    s = replay(s,change)
                self.assertEqual(len(s.tones),3)
            self.assertEqual(derive_vedic_clause(replace(q,lakara='Lan',let_stem=None))[0].output,'अभ॑वत्')
            for system in ('Lat','Lun','Lit'):
                out = derive_vedic_clause(replace(q,let_stem=system,root=RootRef('01.2470')))
                self.assertTrue(out and all(d.completed for d in out))
            self.assertTrue(derive_vedic_clause(replace(q,let_stem=None)))
        with self.assertRaises(ValueError):
            derive_vedic_clause(replace(q,svaras=False))
        with self.assertRaises(ValueError):
            derive_vedic_clause(q,previous_finite=True)
        with self.assertRaises(ValueError):
            let_variants(q,context='inferred',accent=0)
        with self.assertRaises(ValueError):
            derive_vedic_clause(replace(q,let_stem=None),base=LetBase('Bav',True,'test'))
