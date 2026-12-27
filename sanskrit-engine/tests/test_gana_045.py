"""Source-bound operation, native routing and historical replay tests."""
import unittest
from collections import Counter
from dataclasses import replace
from unittest.mock import patch
from sanskrit_engine import (gana_profile, root_inventory, derive_prakriya,
    LexicalTinanta, RootRef, TemporalContext, TemporalRequest, plan_tense)
from sanskrit_engine.gana_045 import (P,A,LAS,profiles,sounds,stem,operations,
    augment,resolve,grade,nasal)
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.history_041 import replay
from sanskrit_engine.phonology import render

def request(c,la='Lat',p=P,person='Prathama',number='Eka',prayoga='Kartari'):
    return LexicalTinanta(RootRef(c),la,person,number,p,prayoga)

class GanaTests(unittest.TestCase):
    def test_lexical_partition(self):
        data=profiles()
        self.assertEqual(set(data),{c for c,e in root_inventory().items() if not e.gap})
        self.assertEqual(Counter(x.source.split(':')[0] for x in data.values()),
                         {'primary':2225,'pinned-variant':4,'mw':969})
        for c,x in data.items():
            if not x.supplemental:
                self.assertEqual({l for _,l in x.licenses},set(LAS),c)
            for (v,l),(pattern,ops) in x.licenses.items():
                self.assertEqual(len(pattern.endings),9)
                for op in ops:self.assertTrue(stem(x.base,x.gana,op))
    def test_reusable_operations(self):
        self.assertEqual(grade('BU'),'Bav')
        self.assertEqual(grade('kf'),'kar')
        self.assertEqual(nasal('muc'),'muYc')
        self.assertEqual(operations('cur',10)['Cur'],'coray')
        self.assertEqual(operations('tud',6)['Tud'],'tud')
        self.assertEqual(augment('Ikzata'),'Ekzata')
        self.assertEqual(gana_profile('01.0004').licenses['a','Lat'][1],('Bhu',))
    def test_ten_classes(self):
        cases=[('01.0004',A,'gādhate'),('02.0051',P,'pāti'),('03.0002',P,'bibheti'),
               ('04.0002',P,'sīvyati'),('05.0002',P,'sinoti'),('06.0002',P,'nudati'),
               ('07.0004',P,'riṇakti'),('08.0002',P,'sanoti'),('09.0002',P,'prīṇāti'),
               ('10.0002',P,'cintayati')]
        with patch('sanskrit_engine.FullReferenceEngine.derive',side_effect=AssertionError('external call')):
            for code,pada,expected in cases:
                q=request(code,p=pada)
                d=derive_prakriya(q)
                self.assertEqual((d.plan.domain,d.output),('gana-lakara',expected))
                self.assertEqual(plan_tense(q).status,'planned')
                state=State(sounds(gana_profile(code).base))
                for event in d.history:state=replay(state,event)
                self.assertEqual(render(state.base),expected)
                self.assertIsNone(state.affix)
    def test_complete_shared_present(self):
        forms='gādhate gādhete gādhante gādhase gādhethe gādhadhve gādhe gādhāvahe gādhāmahe'.split()
        for i,word in enumerate(forms):
            q=request('01.0004','Lat',A,('Prathama','Madhyama','Uttama')[i//3],('Eka','Dvi','Bahu')[i%3])
            self.assertEqual(derive_prakriya(q).output,word)
    def test_temporal_and_irregular(self):
        for code,la,pada,expected in [('01.0004','Lrt',A,'gādhiṣyate'),('01.0004','Lut',A,'gādhitā'),
             ('01.0004','Lan',A,'agādhata'),('01.0004','Lit',A,'jagādhe'),
             ('01.0004','Lun',A,'agādhiṣṭa'),('01.0643','Lit',P,'jijīva'),
             ('07.0003','Lan',P,'acchinat'),('06.0078','Lrt',P,'eṣiṣyati'),
             ('06.0078','Lrn',P,'aiṣiṣyat'),('01.1151','Lun',P,'apākṣīt')]:
            self.assertEqual(derive_prakriya(request(code,la,pada)).output,expected)
        self.assertEqual(derive_prakriya(request('07.0002','Lat',P,'Uttama','Bahu')).output,'bhindmaḥ')
        for c,w in [('01.0640','carāṇi'),('10.0001','corayāṇi'),('01.0051','khādāni')]:
            self.assertEqual(derive_prakriya(request(c,'Lot',P,'Uttama')).output,w)
        q=TemporalRequest(RootRef('01.0004'),TemporalContext('past',unrealized_conditional=True),'Prathama','Eka',A)
        d=derive_prakriya(q)
        self.assertEqual(d.output,'agādhiṣyata')
        self.assertIn('3.3.140',[x.rule for x in d.steps])
    def test_disputed_readings(self):
        for c,w in [('01.0648','kṣevati'),('01.1048','sūkṣyati'),('10.0037','aṭṭayati'),('10.0397','raṅgayati')]:
            self.assertEqual(gana_profile(c).source,'pinned-variant')
            self.assertEqual(derive_prakriya(request(c)).output,w)
            self.assertIsNone(derive_prakriya(request(c,p=A,prayoga='Karmani')).output)
    def test_mw_identity_and_uncertainty(self):
        for c in ('01.2149','01.2150'):
            self.assertEqual(gana_profile(c).source,'mw:237906,237907')
            self.assertEqual(derive_prakriya(request(c)).output,'sarjati')
            self.assertIsNone(derive_prakriya(request(c,number='Bahu')).output)
            self.assertIsNone(derive_prakriya(request(c,'Lun')).output)
        self.assertEqual(derive_prakriya(request('01.2042')).output,'stakati')
        self.assertIsNone(derive_prakriya(request('01.2000')).output)
        self.assertIsNone(derive_prakriya(request('01.2495')).output)
    def test_no_leakage(self):
        q=request('01.0004',p=A)
        for bad in (replace(q,pada=P),replace(q,root=RootRef('01.0004',prefixes=('pra',))),
                    replace(q,root=RootRef('01.0004',sanadi=('Ric',))),replace(q,svaras=True),
                    replace(q,chandasi=True),replace(q,skip_at_agama=True),replace(q,prayoga='Bhave'),
                    request('10.0037',p=None),request('01.0004','Let',A)):
            self.assertIsNone(derive_prakriya(bad).output,bad)
        self.assertEqual(derive_prakriya(replace(q,prayoga='Karmani')).output,'gādhyate')
        self.assertEqual(derive_prakriya(request('01.0150',p=A,prayoga='Bhave')).output,'jabhyate')
        self.assertIsNone(derive_prakriya(request('01.0150',p=A,number='Bahu',prayoga='Bhave')).output)

    def test_active_profiles_do_not_leak_to_middle(self):
        for code,present,imperfect in [
                ('03.0006','bibhṛte','abibhṛta'),('03.0011','dhatte','adhatta'),
                ('05.0005','cinute','acinuta'),('07.0002','bhinte','abhintta'),
                ('07.0003','chinte','acchintta'),('09.0014','punīte','apunīta'),
                ('09.0016','lunīte','alunīta'),('09.0071','gṛhṇīte','agṛhṇīta')]:
            for la,expected in [('Lat',present),('Lan',imperfect)]:
                self.assertEqual(derive_prakriya(request(code,la,A)).output,expected)
    def test_citation_scope(self):
        self.assertEqual(derive_prakriya(request('01.2036','Lut',A)).output,'kaṅkitā')
        self.assertIsNone(derive_prakriya(request('01.2036','Lut',A,number='Dvi')).output)
        self.assertEqual(derive_prakriya(request('01.2038','Lit',A,number='Bahu')).output,'mamaṅkire')
        self.assertIsNone(derive_prakriya(request('01.2038','Lit',A)).output)
        self.assertIsNone(derive_prakriya(request('01.2053','Lrn',P)).output)
        self.assertEqual(derive_prakriya(request('01.2053','Lrt',P)).output,'iṅkhiṣyati')
    def test_planner_rejects_unsupported_contexts(self):
        for q in [request('01.2042','Lun'),request('01.0004',p=P),
                  request('01.2038','Lit',A),request('01.0150',p=A),
                  replace(request('01.0004',p=A),svaras=True)]:
            self.assertEqual(plan_tense(q).status,'pending')
            self.assertIsNone(derive_prakriya(q).output)
