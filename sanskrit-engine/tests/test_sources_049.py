"""Run 19. Source limits, cross-pāda inference, and native history replay."""
from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from sanskrit_engine import (
    ClauseContext, LetBase, LexicalTinanta, RootRef, derive_at_verse,
    derive_prakriya, derive_vedic_clause, let_paradigm, let_variants,
    plan_tense, review_vedic_accent,
)
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.families_049 import ACTIVE, records
from sanskrit_engine.gana_045 import P, A, LAS, profiles, sounds
from sanskrit_engine.history_041 import replay
from sanskrit_engine.lexical_native_042 import PE, NU
from sanskrit_engine.phonology import render
from sanskrit_engine.rigveda_047 import index


def req(code, la='Lat', i=0, voice=P, **options):
    return LexicalTinanta(RootRef(code),la,PE[i//3],NU[i%3],voice,**options)


class Run19(TestCase):
    def test_license_matrix(self):
        added = [p for p in profiles(run50=True).values() if 'review-049' in p.flags]
        self.assertEqual(len(added),len(records()))
        self.assertEqual(sum(all(p.padas(l) for l in LAS) for p in added),16)
        self.assertEqual(sum(bool(p.licenses) for p in added),35)
        for p in added:
            for (v,la),i in product(p.licenses,range(9)):
                self.assertIn(v,p.declared)
                q = req(p.code,la,i,P if v=='p' else A)
                d = derive_prakriya(q)
                self.assertTrue(d.completed,q)
                self.assertEqual(plan_tense(q).status,'planned',q)
                state = State(sounds(p.base))
                for change in d.history:
                    state = replay(state,change)
                self.assertEqual(render(state.base),d.output)
                self.assertIsNone(state.affix)

    def test_principal_parts_and_prefixes(self):
        for c,la,i,v,w in [('01.2270','Lit',0,A,'mamṛde'),('01.2316','Lan',0,P,'samavapat'),
                            ('01.2432','Lan',0,P,'anvaiṣat'),('05.2031','Lat',2,P,'takṣṇuvanti'),
                            ('05.2018','Lat',2,P,'dabhnuvanti'),('04.2022','Lat',0,P,'truṭyati')]:
            self.assertEqual(derive_prakriya(req(c,la,i,v)).output,w)
        for c in ACTIVE:
            self.assertFalse(derive_prakriya(req(c,voice=A)).completed)
        self.assertFalse(derive_prakriya(req('01.2316','Lit')).completed)

    def test_isolated_vedic(self):
        for la,i,w in [('Lat',3,'janiṣe'),('Lat',5,'janidhve'),('Lot',3,'janiṣva'),('Lot',5,'janidhvam')]:
            q = req('02.2038',la,i,A,chandasi=True)
            self.assertEqual(derive_prakriya(q).output,w)
            self.assertFalse(derive_prakriya(replace(q,chandasi=False)).completed)
        self.assertFalse(derive_prakriya(req('02.2038',voice=A,chandasi=True)).completed)
        for code,w in [('01.2300','hanati'),('02.2024','praiti'),('02.2040','ganti'),('03.2005','śiśāti')]:
            q = req(code,chandasi=True)
            self.assertEqual(derive_prakriya(q).output,w)
            self.assertFalse(derive_prakriya(replace(q,number=NU[1])).completed)
            self.assertFalse(derive_prakriya(replace(q,chandasi=False)).completed)

    def test_verse_branch(self):
        self.assertEqual(sum(map(len,index(run49=True).values())),9356)
        for c,la,i,verse,word in [('01.2299','Lat',3,'1.132.4','yotsi'),
                       ('03.2017','Lat',1,'8.12.24','viviktaḥ'),('03.2021','Lot',0,'7.40.2','dideṣṭu'),
                       ('03.2018','Let',0,'1.43.3','ciketati'),('03.2023','Let',0,'10.32.1','jujoṣati')]:
            q = req(c,la,i,chandasi=True)
            self.assertEqual(derive_at_verse(q,verse).output,word)
            self.assertFalse(derive_at_verse(q,verse,token='0').completed)
            if la=='Let':
                self.assertFalse(derive_at_verse(replace(q,let_stem='Lat'),verse).completed)

    def test_generated_let(self):
        q = req('01.0001','Let',voice=None,chandasi=True)
        with patch('sanskrit_engine.rigveda_047.index',side_effect=AssertionError):
            grid = let_paradigm(q)
            self.assertEqual(len(grid),54)
            for s in ('Lat','Lun','Lit'):
                for person,number in product(PE,NU):
                    forms = grid[P,s,person,number]
                    self.assertTrue(forms)
                    self.assertEqual(len(forms),len({d.output for d in forms}))
            q = replace(q,root=RootRef('06.0008'),pada=P,let_stem='Lun')
            self.assertIn('joṣiṣat',{d.output for d in let_variants(q)})
            base = LetBase('joziz',False,'3.1.34')
            explicit = let_paradigm(q,bases={(P,'Lun'):base})
            self.assertEqual(len(explicit),9)
            self.assertTrue(all(explicit.values()))
            with self.assertRaises(ValueError):
                let_paradigm(q,bases={(P,'Lit'):base})
            with self.assertRaises(ValueError):
                let_paradigm(replace(q,chandasi=False))

    def test_context_and_attestation_are_distinct(self):
        q = req('01.0001','Lan',chandasi=True,svaras=True)
        syntax = ClauseContext(continuation='bṛhaspatiḥ sa hi añjaḥ varāṃsi')
        with patch('sanskrit_engine.rigveda_047.index',side_effect=AssertionError):
            result = derive_vedic_clause(q,before='vibhvā',syntax=syntax)
            self.assertEqual(result[0].output,'अभ॑वत्')
        match = review_vedic_accent(q,'1.190.2','4537361',before='vibhvā',syntax=syntax)
        self.assertTrue(match.agrees)
        missed = review_vedic_accent(q,'1.190.2','4537361',before='vibhvā')
        self.assertFalse(missed.agrees)
        self.assertEqual(missed.attested.output,match.attested.output)
        for d in (missed.attested,missed.predicted):
            state = State(sounds('BU'))
            for event in d.history:
                state = replay(state,event)
            self.assertEqual(state.tones,d.steps[-1].after)
        with self.assertRaises(ValueError):
            review_vedic_accent(q,'1.190.2','0')
        with self.assertRaises(ValueError):
            derive_vedic_clause(q,before='vibhvā',syntax=ClauseContext(vocatives=2))
