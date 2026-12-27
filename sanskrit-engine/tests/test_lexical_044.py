"""Lexical source collation and native morphology regressions.

Root identity/pada: pinned ashtadhyayi.com source. Paradigm patterns:
Whitney Sanskrit Grammar, chapter IX (present system) and XII (future).
The explicit surface expectations below are hand-authored grammar fixtures;
they are not a complete externally attested paradigm corpus.
"""
import unittest
from collections import Counter
from sanskrit_engine import (RootRef,LexicalTinanta,derive_prakriya,root_inventory,
                             qualify_lexeme,qualify_root,plan_tense)
from sanskrit_engine.lexical_044 import REVIEWED_THEMES,REVIEWED_FUTURES,source_rows
from sanskrit_engine.tense_043 import P,A,ISOLATED_ATHEMATIC
from sanskrit_engine.history_041 import replay
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.phonology import parse,render

# Deliberately separate from native stem data.
PRESENT={
 '01.0014':'spandate','01.0051':'khādati','01.0069':'nindati',
 '01.0091':'śaṅkate','01.0405':'krīḍati','01.0435':'kampate',
 '01.0553':'dayate','01.0617':'khelati','01.0643':'jīvati',
 '01.0685':'dhāvati','01.0689':'śikṣate','01.0690':'bhikṣate',
 '01.0694':'īkṣate','01.0696':'bhāṣate','01.0853':'śobhate',
 '01.0863':'vardhate','01.0916':'jvalati','01.0919':'smarati',
 '01.0985':'bhramati','01.0995':'rohati','01.1046':'harati',
 '01.1141':'tyajati','01.1145':'karṣati','01.1153':'bhajati','01.1160':'vasati',
 '02.0001':'atti','02.0044':'yāti','02.0046':'bhāti','03.0006':'bibharti',
 '03.0009':'jahāti','03.0011':'dadhāti',
 '04.0010':'nṛtyati','04.0044':'jāyate','04.0079':'puṣyati',
 '04.0080':'śuṣyati','04.0081':'tuṣyati','04.0087':'kṣudhyati',
 '04.0088':'śudhyati','04.0089':'sidhyati','04.0098':'śāmyati',
 '04.0100':'dāmyati','04.0101':'śrāmyati','04.0104':'klāmyati',
 '04.0142':'hṛṣyati','04.0154':'kṣubhyati',
 '05.0005':'cinoti','05.0016':'āpnoti','05.0017':'śaknoti',
 '06.0006':'kṛṣati','06.0008':'juṣate','06.0011':'lajjate','06.0165':'milati',
 '06.0166':'muñcati','06.0167':'lumpati','06.0169':'limpati',
 '06.0170':'siñcati','06.0171':'kṛntati','07.0002':'bhinatti',
 '07.0003':'chinatti','07.0015':'pinaṣṭi','08.0009':'manute',
 '09.0014':'punāti','09.0016':'lunāti','09.0043':'jānāti',
 '09.0044':'badhnāti','09.0071':'gṛhṇāti',
 '10.0144':'pūjayati','10.0259':'bhājayati','10.0272':'mocayati','10.0274':'cārayati',
}
class TestLexical044(unittest.TestCase):
    def test_inventory_and_conflicts(self):
        data=[qualify_lexeme(e.code) for e in root_inventory().values() if not e.gap]
        self.assertEqual(Counter(x.source_kind for x in data),
            {'primary-aligned':2225,'primary-conflict':4,'supplemental-unmatched':969})
        self.assertEqual({x.code for x in data if x.source_kind=='primary-conflict'},
                         {'01.0648','01.1048','10.0037','10.0397'})
        self.assertTrue(all(x.source_padas and x.general_settva!='unknown' for x in data if x.source_kind=='primary-aligned'))
        self.assertTrue(all(not x.source_padas and x.general_settva=='unknown' for x in data if x.source_kind!='primary-aligned'))
        self.assertEqual(len(source_rows()),2259)
        self.assertEqual(qualify_lexeme('01.0002').general_settva,'seṭ')
        self.assertEqual(qualify_lexeme('01.0002').marker_deleted,'edh')
        self.assertEqual(qualify_lexeme('01.0002').pada_candidate,(A,))
        self.assertEqual(qualify_root('01.0004').simple_future_it,'unknown')
    def check(self,c,la,p,w,person='Prathama',number='Eka'):
        d=derive_prakriya(LexicalTinanta(RootRef(c),la,person,number,p))
        self.assertEqual((d.status,d.output),('complete',w),d.reason)
        self.assertTrue(d.steps)
        return d
    def test_all_new_root_present_witnesses(self):
        self.assertEqual(set(PRESENT),set(REVIEWED_THEMES)|set(ISOLATED_ATHEMATIC))
        for c,w in PRESENT.items():
            with self.subTest(root=c):
                self.check(c,'Lat',A if w.endswith('te') else P,w)
    def test_past_future_and_mood(self):
        for c,la,p,w,*cell in (
            ('01.0643','Lan',P,'ajīvat'),('01.0694','Lan',A,'aikṣata'),
            ('04.0044','Lan',A,'ajāyata'),('06.0166','Lan',P,'amuñcat'),
            ('10.0144','Lan',P,'apūjayat'),('07.0002','Lan',P,'abhinat'),
            ('09.0043','Lan',P,'ajānāt'),('05.0017','Lan',P,'aśaknot'),
            ('01.0643','Lrt',P,'jīviṣyati'),('01.0643','Lut',P,'jīvitā'),
            ('01.1046','Lrt',P,'hariṣyati'), # separate iṭ exception checked below
            ('01.1141','Lrt',P,'tyakṣyati'),('01.1153','Lut',P,'bhaktā'),
            ('10.0144','Lrt',P,'pūjayiṣyati'),('10.0144','Lrn',P,'apūjayiṣyat'),
            ('04.0010','Lot',P,'nṛtyatu'),('04.0010','VidhiLin',P,'nṛtyet'),
            ('06.0166','Lat',P,'muñcanti','Prathama','Bahu'),
            ('01.0696','Lat',A,'bhāṣāvahe','Uttama','Dvi'),
        ):
            with self.subTest(root=c,la=la):self.check(c,la,p,w,*cell)
    def test_affix_exception_and_history(self):
        q=qualify_root('01.1046')
        self.assertEqual(q.evidence.general_settva,'aniṭ')
        self.assertEqual((q.simple_future_it,q.periphrastic_future_it),('seṭ','aniṭ'))
        d=self.check('01.1046','Lut',P,'hartā')
        s=State(parse('hṛ'))
        for patch in d.history:s=replay(s,patch)
        self.assertEqual(render(s.base),'hartā')
    def test_vedic_identity_exception(self):
        q=LexicalTinanta(RootRef('06.0008'),'Let','Prathama','Eka',P,chandasi=True)
        self.assertEqual(derive_prakriya(q).output,'joṣiṣat')
        self.assertEqual(plan_tense(q).status,'planned')
        from dataclasses import replace
        self.assertIsNone(derive_prakriya(replace(q,chandasi=False)).output)
        self.assertIsNone(derive_prakriya(replace(q,svaras=True)).output)
        self.assertIsNone(derive_prakriya(replace(q,pada=A)).output)
    def test_fail_closed(self):
        for code,la,person,number,pada in (
            ('01.0648','Lat','Prathama','Eka',P),('01.2000','Lat','Prathama','Eka',P),
            ('07.0002','Lat','Uttama','Bahu',P),('01.0696','Lat','Prathama','Eka',P),
            ('01.0643','Lit','Prathama','Eka',P)):
            q=LexicalTinanta(RootRef(code),la,person,number,pada)
            self.assertIsNone(derive_prakriya(q).output)
            self.assertEqual(plan_tense(q).status,'pending')
