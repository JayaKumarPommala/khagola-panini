"""Regression checks for the Sanskrit source overlay and Vedic selection."""
from dataclasses import replace
from itertools import product
import unittest
from unittest.mock import patch

from sanskrit_engine import (LexicalTinanta, RootRef, derive_prakriya, derive_tense,
                             gana_profile, plan_tense)
from sanskrit_engine.gana_045 import A, P, LAS, profiles, sounds
from sanskrit_engine.vedic_046 import witnesses
from sanskrit_engine.lexical_native_042 import PE, NU
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.history_041 import replay
from sanskrit_engine.phonology import render


def request(code, la='Lat', pada=P, i=0, system=None):
    return LexicalTinanta(RootRef(code), la, PE[i//3], NU[i%3], pada,
                          chandasi=la=='Let', let_stem=system)


class SourceTests(unittest.TestCase):
    def check(self, q, expected):
        d = derive_prakriya(q)
        self.assertEqual(d.output, expected, q)
        self.assertEqual(plan_tense(q).status, 'planned', q)
        self.assertTrue(d.history, q)
        state = State(sounds(gana_profile(q.root.code).base))
        for event in d.history:
            state = replay(state, event)
        self.assertEqual(render(state.base), expected)
        self.assertIsNone(state.affix)
        return d

    def test_partition(self):
        primary = [p for p in profiles(run50=True).values() if not p.supplemental]
        self.assertEqual(len(primary), 2229)
        for p in primary:
            for la in LAS:
                self.assertTrue(p.padas(la), (p.code,la))
        added = [p for p in profiles(run50=True).values() if p.supplemental and p.licenses and not p.cited and 'review-047' not in p.flags and 'review-048' not in p.flags and 'review-049' not in p.flags and 'review-050' not in p.flags]
        self.assertEqual(len(added), 232)
        for p in added:
            self.assertTrue(any(f.startswith(('DP:', 'SKD:', 'VCP:')) for f in p.flags))
            self.assertFalse(any(v=='k' for v,la in p.licenses))

    def test_strong_and_weak(self):
        for code, la, i, word in [
            ('02.0002','Lot',3,'jahi'), ('02.0060','Lot',3,'edhi'),
            ('03.0010','Lot',3,'dehi'), ('03.0011','Lot',3,'dhehi'),
            ('02.0001','Lan',0,'ādat'), ('02.0070','Lan',1,'aśiṣṭām'),
            ('09.0071','Lot',3,'gṛhāṇa'), ('07.0002','Lot',0,'bhinattu')]:
            self.check(request(code,la,P,i),word)

    def test_pada_scoped_to_system(self):
        for code, la, voice, word, rule in [
            ('01.0991','Lat',A,'śīyate','1.3.60'), ('06.0164','Lat',A,'śīyate','1.3.60'),
            ('06.0139','Lrt',P,'mariṣyati','1.3.61'), ('06.0139','Lat',A,'mriyate','1.3.61')]:
            q = request(code,la,voice)
            self.assertIn(rule,[s.rule for s in self.check(q,word).steps])
            self.assertEqual(derive_prakriya(replace(q,pada=None)).output,word)
            self.assertIsNone(derive_prakriya(replace(q,pada=P if voice==A else A)).output)

    def test_middle_lexical_readings(self):
        for code, word in [('01.0150','jambhate'),('01.0248','rebate'),('01.0946','khuṇḍate')]:
            self.check(request(code,pada=A),word)
            self.assertIsNone(derive_prakriya(request(code)).output)
            self.assertIn('middle-set-inference',gana_profile(code).flags)

    def test_source_identity(self):
        for code, la, pada, word in [
            ('02.2035','Lat',A,'śiṅkte'),('01.2001','Lit',P,'dadhrau'),
            ('01.2035','Lun',P,'acīkīt'), ('01.2412','Lun',A,'arīviṣṭa'),
            ('01.2416','Lun',P,'aṣṭhīvīt'),('01.2253','Lrn',P,'acchadiṣyat'),
            ('04.2026','Lat',A,'patyate'),('05.2014','Lat',P,'caghnoti'),
            ('08.2003','Lat',A,'vṛṇute'),('09.2013','Lat',P,'kūnāti'),
            ('10.2005','Lun',A,'acīkarata')]:
            self.check(request(code,la,pada),word)
        for code in ['01.2024','01.2000','02.2045','06.2067','06.2000']:
            self.assertIsNone(derive_prakriya(request(code)).output)
        self.assertIsNone(derive_prakriya(request('01.2054',pada=A)).output)

    def test_vedic_present_only(self):
        q = replace(request('02.2018'),chandasi=True)
        self.check(q,'bharti')
        for other in [replace(q,chandasi=False),replace(q,number='Bahu'),
                      replace(q,pada=A),replace(q,svaras=True),replace(q,lakara='Lan')]:
            self.assertIsNone(derive_prakriya(other).output)

    def test_let_paths(self):
        for c,v,i,system,word in [
            ('01.0001',P,0,None,'bhavāti'), ('01.0001',P,0,'Lun','bhuvat'),
            ('01.1137',P,0,'Lun','gamat'), ('06.0008',P,0,'Lit','jujoṣati'),
            ('06.0008',P,0,'Lun','joṣat'), ('01.0979',P,0,None,'patāti'),
            ('08.0010',A,1,None,'karavaite'), ('08.0010',A,4,None,'karavaithe'),
            ('08.0010',P,8,None,'karavāma'), ('02.0010',A,6,None,'īśai')]:
            self.check(request(c,'Let',v,i,system),word)
        self.assertEqual(derive_prakriya(request('06.0008','Let')).output,'joṣiṣat')

    def test_explicit_model_does_not_expand_attestation(self):
        forms = 'bhavāti bhavātaḥ bhavān bhavāsi bhavāthaḥ bhavātha bhavāni bhavāva bhavāma'.split()
        q = request('01.0001','Let',P,1,'Lat')
        for i,word in enumerate(forms):
            self.check(request('01.0001','Let',P,i,'Lat'),word)
        for other in [replace(q,let_stem=None), replace(q,let_stem='Lit'),
                      replace(q,chandasi=False),replace(q,svaras=True),replace(q,pada=A),
                      replace(q,prayoga='Karmani'),replace(q,root=RootRef('01.0001',prefixes=('pra',))),
                      replace(q,root=RootRef('01.2001'))]:
            self.assertIsNone(derive_prakriya(other).output,other)

    def test_native_only_and_qualified_it(self):
        with patch('sanskrit_engine.FullReferenceEngine.derive',side_effect=AssertionError('external call')):
            for code,v,i,system in witnesses():
                q = request(code,'Let',P if v=='p' else A,i,system)
                self.assertTrue(derive_prakriya(q).completed,q)
            for i,flag in product(range(9),(True,False)):
                q = request('06.0078','Lut',P,i)
                self.assertIsNone(derive_prakriya(q).output)
                self.assertTrue(derive_tense(q,it_variant=flag).completed)
