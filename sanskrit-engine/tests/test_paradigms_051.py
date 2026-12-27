from dataclasses import replace
from unittest import TestCase

from sanskrit_engine import (
    ClauseContext, LexicalTinanta, RootRef, LetBase, derive_prakriya,
    derive_vedic_passage, derive_vedic_clause, lakara_paradigm,
    let_variants, let_paradigm, derive_at_verse, plan_tense)
from sanskrit_engine.gana_045 import P, A, LAS, slp
from sanskrit_engine.accent_050 import environment
from sanskrit_engine.families_051 import links


def req(code, la='Lat', pada=P, **options):
    return LexicalTinanta(RootRef(code),la,'Prathama',options.pop('number','Eka'),pada,**options)


class Run21(TestCase):
    def test_explicit_nonpresent_only(self):
        for c,base,target,voices,sense in links():
            if c in ('01.2029','04.2051'):
                continue
            for v in voices:
                q = req(c,pada=P if v=='p' else A)
                for la in LAS[:4]:
                    self.assertFalse(derive_prakriya(replace(q,lakara=la)).completed)
                self.assertTrue(derive_prakriya(replace(q,lakara='Lit')).completed)
        self.assertFalse(derive_prakriya(req('05.2020','Lun')).completed)
        self.assertFalse(derive_prakriya(req('04.2004','Lrt')).completed)
        self.assertFalse(derive_prakriya(req('06.2057','Lit')).completed)
        self.assertFalse(derive_prakriya(req('01.2449',pada=A)).completed)

    def test_distinguished_sources(self):
        for c,la,v,expected in (
                ('04.2051','Lat',A,'BlASyate'), ('01.0959','Lat',A,'BlASate'),
                ('01.2029','Lat',A,'saMSyAyate'), ('01.2029','Lun',A,'samaSyAsta'),
                ('01.2095','Lun',P,'ajarcIt'), ('01.2113','Lun',P,'aJarCIt'),
                ('08.2001','Lun',P,'OlaRqIt'), ('04.2060','Lun',P,'aplusat'),
                ('01.2002','Lit',P,'jahO'), ('06.2057','Lit',A,'jujUre')):
            q = req(c,la,v)
            self.assertEqual(slp(derive_prakriya(q).output),expected)
            self.assertEqual(plan_tense(q).status,'planned')

    def test_grid_and_isolated_perfect(self):
        for c in ('01.2029','04.2051'):
            grid = lakara_paradigm(req(c,pada=A))
            self.assertEqual(len(grid),90)
            self.assertTrue(all(x.derivations for x in grid.values()))
        grid = lakara_paradigm(req('01.2009',pada=None),model_thematic=True)
        self.assertEqual(len(grid),180)
        self.assertEqual(sum(x.source=='thematic-model' for x in grid.values()),35)
        self.assertEqual(sum(x.source=='native' for x in grid.values()),1)
        self.assertFalse(grid[P,'Lit','Prathama','Eka'].derivations)
        self.assertFalse(derive_prakriya(req('02.2036','Lit',A)).completed)
        q = req('02.2036','Lit',A,chandasi=True)
        self.assertEqual(slp(derive_at_verse(q,'1.51.7').output),'cikite')
        self.assertFalse(derive_at_verse(replace(q,number='Dvi'),'1.51.7').completed)

    def test_nonagentive(self):
        for c,mode,word,n in [('01.0001','Bhave','bhūyāte',1),
                              ('08.0010','Karmani','kriyāte',9)]:
            q = req(c,'Let',A,prayoga=mode,chandasi=True,let_stem='Lat')
            self.assertEqual(len(let_paradigm(replace(q,pada=None))),n)
            self.assertEqual(derive_prakriya(q).output,word)
            self.assertEqual(let_variants(q)[0].output,word)
            self.assertTrue(derive_vedic_clause(replace(q,svaras=True)))
            self.assertFalse(let_variants(replace(q,let_stem='Lit')))
            with self.assertRaises(ValueError):
                let_variants(replace(q,pada=P))
            with self.assertRaises(ValueError):
                let_variants(replace(q,prayoga='Karmani' if mode=='Bhave' else 'Bhave'))
        with self.assertRaises(ValueError):
            let_variants(req('01.0001','Let',A,chandasi=True,prayoga='Bhave',number='Dvi'))

    def test_sanadi_requires_derived_part(self):
        q = replace(req('01.0001','Let',chandasi=True,let_stem='Lat'),
                    root=RootRef('01.0001',sanadi=('Ric',)))
        with self.assertRaises(ValueError):
            let_variants(q)
        d = let_variants(q,base=LetBase('BAvay',True,'test hypothesis'))[0]
        self.assertEqual(d.output,'bhāvayāti')

    def test_accent_sources_and_boundaries(self):
        q = req('01.1159',chandasi=True,svaras=True)
        x = derive_vedic_passage(q,previous='yat eṣām pṛṣatīḥ rathe',
                                 before='praṣTiḥ',after='rohitaḥ')
        self.assertEqual(x.source,'padapatha')
        self.assertEqual(x.derivations[0].output,'वह॑ति')
        y = derive_vedic_passage(q,previous='',before='praṣTiḥ',after='anyaḥ')
        self.assertEqual(y.source,'inferred')
        self.assertEqual(environment('Lat','anyat','anyat',
                                     syntax=ClauseContext(paired_indefinites=True)),'8.1.65')
        with self.assertRaises(ValueError):
            ClauseContext(subordinate='yes')
