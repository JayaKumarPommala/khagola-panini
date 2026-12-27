from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from sanskrit_engine import (LexicalTinanta, RootRef, derive_at_verse, derive_prakriya,
                             vedic_readings, plan_tense, LetBase, let_variants)
from sanskrit_engine.gana_045 import P, A, LAS, profiles, sounds
from sanskrit_engine.rigveda_047 import index
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.history_041 import replay
from sanskrit_engine.lexical_native_042 import PE, NU
from sanskrit_engine.phonology import render


def request(code, la='Lat', v=P, i=0, **kw):
    return LexicalTinanta(RootRef(code),la,PE[i//3],NU[i%3],v,**kw)


class Sources47(TestCase):
    def test_profiles(self):
        additions = [p for p in profiles(run50=True).values() if 'review-047' in p.flags]
        self.assertEqual(len(additions),69)
        self.assertEqual(sum(all(p.padas(l) for l in LAS) for p in additions),62)
        for p in additions:
            self.assertTrue(p.supplemental and not p.cited)
            self.assertTrue(all(v in p.declared for v,l in p.licenses))
        self.assertEqual(len({c for c,_,_,_ in index(run48=True) if not profiles(run50=True)[c].licenses}),57)

    def test_source_principal_parts(self):
        for c,la,v,x in [
            ('01.2018','Lrt',P,'śoṣyati'), ('01.2021','Lit',P,'jujāva'),
            ('01.2175','Lat',P,'sphuṇṭati'), ('01.2420','Lat',P,'bhraśati'),
            ('01.2484','Lat',A,'behate'), ('04.2023','Lun',P,'akṣvidat'),
            ('09.2019','Lat',P,'spṛṇāti'), ('10.2014','Lat',P,'juñcayati'),
            ('01.2059','Lat',P,'riṅkhati'), ('01.2059','Lun',P,'ariṅkhīt'),
            ('01.2061','Lit',P,'tatraṅkha'), ('01.2089','Lit',P,'dadaṅgha'),
            ('01.2107','Lun',A,'aśañciṣṭa'), ('01.2208','Lat',P,'muṇḍati'),
            ('04.2050','Lat',P,'ṣṭhīvyati'), ('05.2027','Lat',P,'dhinoti'),
            ('08.2002','Lat',A,'ghaṇute'), ('08.2002','Lit',P,'jaghāṇa'),
            ('08.2002','Lit',A,'jaghaṇe'), ('08.2002','Lun',A,'aghaṇiṣṭa'),
            ('09.2007','Lat',P,'lpināti'), ('09.2009','Lat',P,'lyināti'),
            ('09.2022','Lat',P,'grathnāti'), ('09.2023','Lat',P,'mathnāti'),
            ('10.2058','Lun',P,'acucuṇḍat'), ('10.2168','Lun',P,'adadaṃhat')]:
            q=request(c,la,v)
            self.assertEqual(derive_prakriya(q).output,x,q)
            self.assertEqual(plan_tense(q).status,'planned',q)
        for c in ('01.2208','01.2490','10.2058'):
            self.assertFalse(derive_prakriya(request(c,v=A)).completed)

    def test_two_markers(self):
        for c1,c2,stem in [('05.2021','09.2026','skabh'),('05.2023','09.2028','skubh'),
                           ('05.2025','09.2029','stabh'),('05.2026','09.2031','stubh')]:
            for c,marker in [(c1,'no'),(c2,'nā')]:
                for la,end in [('Lat','ti'),('Lot','tu')]:
                    d = derive_prakriya(request(c,la))
                    self.assertEqual(d.output,stem+marker+end)
                    self.assertIn('3.1.82',[x.rule for x in d.steps])
            for la in LAS[4:]:
                self.assertEqual(derive_prakriya(request(c1,la)).output,
                                 derive_prakriya(request(c2,la)).output)

    def test_varied_accent(self):
        q = request('02.2018',chandasi=True,svaras=True)
        self.assertFalse(derive_prakriya(q).completed)
        for verse,expected in [('1.173.6','भर्ति॑'),('6.13.3','भ॒र्ति॒')]:
            self.assertEqual(derive_at_verse(q,verse).output,expected)
        q = request('01.0001','Let',chandasi=True,svaras=True,let_stem='Lat')
        self.assertEqual(derive_at_verse(q,'1.113.10').output,'भवा॑ति')
        self.assertEqual(derive_at_verse(q,'2.41.11').output,'भ॒वा॒ति॒')
        self.assertFalse(derive_at_verse(replace(q,let_stem='Lit'),'1.113.10').completed)
        self.assertFalse(derive_at_verse(q,'1.113.10',token='0').completed)

    def test_verse_and_history(self):
        q=request('06.0008','Let',chandasi=True,svaras=True)
        d=derive_at_verse(q,'2.35.1')
        self.assertEqual(d.output,'जोषि॑षत्')
        self.assertIn('3.1.34',[x.rule for x in d.steps])
        state=State(sounds('juz'))
        for event in d.history:
            state=replay(state,event)
        self.assertEqual(render(state.base),'joṣiṣat')
        self.assertEqual(dict(state.tones),{0:'udatta',1:'svarita',2:'pracaya'})
        for other in [replace(q,chandasi=False),replace(q,number='Dvi'),replace(q,pada=A),
                      replace(q,root=RootRef('06.0008',prefixes=('pra',)))]:
            self.assertFalse(derive_at_verse(other,'2.35.1').completed)

    def test_vedic_only(self):
        with patch('sanskrit_engine.FullReferenceEngine.derive',side_effect=AssertionError):
            for c,verse,v,i,word in [
                ('03.2016','1.167.7',P,6,'vivakmi'), ('01.2008','1.166.5',A,0,'bhayate'),
                ('06.2017','9.64.21',P,2,'majjanti'), ('02.2043','1.127.4',P,0,'dāṣṭi'),
                ('05.2030','10.23.4',A,0,'pruṣṇute'), ('09.2012','7.86.7',P,0,'junāti')]:
                q=request(c,'Lat',v,i,chandasi=True)
                self.assertEqual(derive_at_verse(q,verse).output,word)
                self.assertEqual(derive_prakriya(q).output,word)
                self.assertEqual(plan_tense(q).status,'planned')
                self.assertFalse(derive_prakriya(replace(q,chandasi=False)).completed)
            self.assertEqual(len(vedic_readings(request('02.2043',chandasi=True))),2)

    def test_productive_options(self):
        q=request('01.0001','Let',chandasi=True,let_stem='Lat')
        self.assertEqual([d.output for d in let_variants(q)],['bhavāti','bhavāt'])
        for system,part in [('Lat','Bav'),('Lun','Buv'),('Lit','jujoz')]:
            for v,i in product([P,A],range(9)):
                x=request('06.0008' if system=='Lit' else '01.0001','Let',v,i,
                          chandasi=True,let_stem=system)
                ds=let_variants(x,base=LetBase(part,system=='Lat','test input'))
                self.assertTrue(ds and all(d.completed and 'modeled' in d.steps[0].evidence for d in ds))
        x=replace(q,svaras=True)
        self.assertEqual(let_variants(x,accent=0,context='pada-initial')[0].output,'भवा॑ति')
        self.assertEqual(let_variants(x,context='after-nonting')[0].output,'भ॒वा॒ति॒')
        with self.assertRaises(ValueError):let_variants(x)
        with self.assertRaises(ValueError):let_variants(x,context='after-ting',accent=3)
        with self.assertRaises(ValueError):let_variants(q,base=LetBase('Bav',True,''))
        with self.assertRaises(ValueError):let_variants(replace(q,chandasi=False))

    def test_all_verse_requests_and_guards(self):
        counts = [0,0]
        for (c,v,la,i),rows in index(run48=True).items():
            systems = {None}|{r.system for r in rows if r.system!='-'}
            for system,svaras in product(systems,(True,False)):
                q=request(c,la,P if v=='p' else A,i,chandasi=True,svaras=svaras,let_stem=system)
                result=derive_prakriya(q)
                self.assertEqual(result.completed,plan_tense(q).status=='planned',q)
                counts[result.completed]+=1
                if result.completed:
                    self.assertTrue(result.history)
                    if svaras:
                        self.assertTrue(any(result.output==derive_at_verse(q,r.verse,token=r.token).output
                                            for r in rows),q)
                stray=replace(q,root=RootRef(c,prefixes=('pra',)))
                self.assertFalse(derive_prakriya(stray).completed,stray)
        self.assertEqual(counts,[624,3274])
