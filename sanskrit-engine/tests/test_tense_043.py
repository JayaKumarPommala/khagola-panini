"""Independent source paradigms: Whitney IX–XII, LSK, and root references."""
import unittest
from itertools import product
from sanskrit_engine import (RootRef,LexicalTinanta,TemporalContext,TemporalRequest,
                             derive_prakriya,qualify_root,select_tense,root_inventory,plan_tense)
from sanskrit_engine.tense_043 import CORE,PE,NU,P,A
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.history_041 import replay
from sanskrit_engine.phonology import parse,render

# One source-qualified identity per gaṇa; order present, imperfect, perfect,
# aorist, simple and periphrastic future. These are test oracles, not engine data.
GANA_CASES={
 '01.0001':'bhavati abhavat babhūva abhūt bhaviṣyati bhavitā',
 '02.0002':'hanti ahan jaghāna avadhīt haniṣyati hantā',
 '03.0010':'dadāti adadāt dadau adāt dāsyati dātā',
 '04.0001':'dīvyati adīvyat dideva adevīt deviṣyati devitā',
 '05.0001':'sunoti asunot suṣāva asāvīt soṣyati sotā',
 '06.0001':'tudati atudat tutoda atautsīt totsyati tottā',
 '07.0007':'yunakti ayunak yuyoja ayaukṣīt yokṣyati yoktā',
 '08.0010':'karoti akarot cakāra akārṣīt kariṣyati kartā',
 '09.0001':'krīṇāti akrīṇāt cikrāya akraiṣīt kreṣyati kretā',
 '10.0001':'corayati acorayat corayāmāsa acūcurat corayiṣyati corayitā',
}
# Whitney IX §636, 647, 657, 684, 692, 698, 706, 714, 718, 725.
ROWS={
 ('02.0060','Lat',P):'asti staḥ santi asi sthaḥ stha asmi svaḥ smaḥ',
 ('02.0060','Lan',P):'āsīt āstām āsan āsīḥ āstam āsta āsam āsva āsma',
 ('03.0001','Lat',P):'juhoti juhutaḥ juhvati juhoṣi juhuthaḥ juhutha juhomi juhuvaḥ juhumaḥ',
 ('03.0001','Lan',P):'ajuhot ajuhutām ajuhavuḥ ajuhoḥ ajuhutam ajuhuta ajuhavam ajuhuva ajuhuma',
 ('05.0001','Lat',P):'sunoti sunutaḥ sunvanti sunoṣi sunuthaḥ sunutha sunomi sunuvaḥ sunumaḥ',
 ('05.0001','Lan',P):'asunot asunutām asunvan asunoḥ asunutam asunuta asunavam asunuva asunuma',
 ('05.0001','Lat',A):'sunute sunvāte sunvate sunuṣe sunvāthe sunudhve sunve sunuvahe sunumahe',
 ('05.0001','Lan',A):'asunuta asunvātām asunvata asunuthāḥ asunvāthām asunudhvam asunvi asunuvahi asunumahi',
 ('07.0007','Lat',P):'yunakti yuṅktaḥ yuñjanti yunakṣi yuṅkthaḥ yuṅktha yunajmi yuñjvaḥ yuñjmaḥ',
 ('07.0007','Lan',P):'ayunak ayuṅktām ayuñjan ayunak ayuṅktam ayuṅkta ayunajam ayuñjva ayuñjma',
 ('08.0010','Lat',P):'karoti kurutaḥ kurvanti karoṣi kuruthaḥ kurutha karomi kurvaḥ kurmaḥ',
 ('08.0010','Lan',P):'akarot akurutām akurvan akaroḥ akurutam akuruta akaravam akurva akurma',
 ('08.0010','Lat',A):'kurute kurvāte kurvate kuruṣe kurvāthe kurudhve kurve kurvahe kurmahe',
 ('08.0010','Lan',A):'akuruta akurvātām akurvata akuruthāḥ akurvāthām akurudhvam akurvi akurvahi akurmahi',
 ('09.0001','Lat',P):'krīṇāti krīṇītaḥ krīṇanti krīṇāsi krīṇīthaḥ krīṇītha krīṇāmi krīṇīvaḥ krīṇīmaḥ',
 ('09.0001','Lan',P):'akrīṇāt akrīṇītām akrīṇan akrīṇāḥ akrīṇītam akrīṇīta akrīṇām akrīṇīva akrīṇīma',
 ('09.0001','Lat',A):'krīṇīte krīṇāte krīṇate krīṇīṣe krīṇāthe krīṇīdhve krīṇe krīṇīvahe krīṇīmahe',
 ('09.0001','Lan',A):'akrīṇīta akrīṇātām akrīṇata akrīṇīthāḥ akrīṇāthām akrīṇīdhvam akrīṇi akrīṇīvahi akrīṇīmahi',
 # Whitney X §800, XI §829, XII §944 – separable perfect/aorist/future.
 ('01.0001','Lit',P):'babhūva babhūvatuḥ babhūvuḥ babhūvitha babhūvathuḥ babhūva babhūva babhūviva babhūvima',
 ('01.0001','Lun',P):'abhūt abhūtām abhūvan abhūḥ abhūtam abhūta abhūvam abhūva abhūma',
 ('03.0010','Lut',P):'dātā dātārau dātāraḥ dātāsi dātāsthaḥ dātāstha dātāsmi dātāsvaḥ dātāsmaḥ',
 ('03.0010','Lut',A):'dātā dātārau dātāraḥ dātāse dātāsāthe dātādhve dātāhe dātāsvahe dātāsmahe',
 ('08.0010','Lit',P):'cakāra cakratuḥ cakruḥ cakartha cakrathuḥ cakra cakāra cakṛva cakṛma',
 ('08.0010','Lit',A):'cakre cakrāte cakrire cakṛṣe cakrāthe cakṛḍhve cakre cakṛvahe cakṛmahe',
 ('02.0060','Lit',P):'āsa āsatuḥ āsuḥ āsitha āsathuḥ āsa āsa āsiva āsima',
 ('02.0002','Lat',P):'hanti hataḥ ghnanti haṃsi hathaḥ hatha hanmi hanvaḥ hanmaḥ',
 ('02.0002','Lun',P):'avadhīt avadhiṣṭām avadhiṣuḥ avadhīḥ avadhiṣṭam avadhiṣṭa avadhiṣam avadhiṣva avadhiṣma',
 ('08.0010','Lun',P):'akārṣīt akārṣṭām akārṣuḥ akārṣīḥ akārṣṭam akārṣṭa akārṣam akārṣva akārṣma',
 ('08.0010','Lun',A):'akṛta akṛṣātām akṛṣata akṛthāḥ akṛṣāthām akṛḍhvam akṛṣi akṛṣvahi akṛṣmahi',
 ('09.0001','Lun',P):'akraiṣīt akraiṣṭām akraiṣuḥ akraiṣīḥ akraiṣṭam akraiṣṭa akraiṣam akraiṣva akraiṣma',
}
class TestTense043(unittest.TestCase):
    def check(self,code,la,pada,expected,p='Prathama',n='Eka',prayoga='Kartari'):
        d=derive_prakriya(LexicalTinanta(RootRef(code),la,p,n,pada,prayoga))
        self.assertEqual((d.status,d.output),('complete',expected),d.reason)
        self.assertTrue(d.steps)
        return d
    def test_all_ten_ganas_six_tenses(self):
        for code,forms in GANA_CASES.items():
            for la,w in zip(CORE,forms.split()):
                with self.subTest(code=code,la=la):self.check(code,la,P,w)
    def test_independent_full_rows(self):
        for (code,la,pada),forms in ROWS.items():
            self.assertEqual(len(forms.split()),9)
            for (p,n),w in zip(product(PE,NU),forms.split()):
                with self.subTest(code=code,la=la,pada=pada,p=p,n=n):self.check(code,la,pada,w,p,n)
    def test_aat_regression_all_nine(self):
        for (p,n),w in zip(product(PE,NU),'aicchat aicchatām aicchan aicchaḥ aicchatam aicchata aiccham aicchāva aicchāma'.split()):
            d=self.check('06.0078','Lan',P,w,p,n)
            self.assertIn('6.4.72',[s.rule for s in d.steps]);self.assertIn('6.1.90',[s.rule for s in d.steps])
            self.assertNotIn('6.1.87',[s.rule for s in d.steps])
        self.check('01.0002','Lan',A,'aidhata')
        self.check('01.0002','Lrn',A,'aidhiṣyata')
    def test_temporal_selection_and_unknown(self):
        cases=[(TemporalContext('present'),'Lat','3.2.123','bhavati'),
               (TemporalContext('past',True,True),'Lan','3.2.111','abhavat'),
               (TemporalContext('past',True,False),'Lit','3.2.115','babhūva'),
               (TemporalContext('past',general_intent=True),'Lun','3.2.110','abhūt'),
               (TemporalContext('future',False),'Lrt','3.3.13','bhaviṣyati'),
               (TemporalContext('future',True),'Lut','3.3.15','bhavitā'),
               (TemporalContext('past',unrealized_conditional=True),'Lrn','3.3.140','abhaviṣyat'),
               (TemporalContext('future',unrealized_conditional=True),'Lrn','3.3.139','abhaviṣyat')]
        for c,la,r,w in cases:
            d=select_tense(c);self.assertEqual((d.lakara,d.rule),(la,r))
            out=derive_prakriya(TemporalRequest(RootRef('01.0001'),c,'Prathama','Eka'))
            self.assertEqual(out.output,w,out.reason)
            self.assertIn(r,[s.rule for s in out.steps])
        for c in (TemporalContext('past'),TemporalContext('past',True),TemporalContext('future')):
            self.assertEqual(select_tense(c).status,'pending')
    def test_affix_specific_it_and_vet(self):
        a=qualify_root('08.0010');self.assertEqual((a.simple_future_it,a.periphrastic_future_it),('seṭ','aniṭ'))
        a=qualify_root('06.0078');self.assertEqual(a.periphrastic_future_it,'veṭ')
        q=TemporalRequest(RootRef('06.0078'),TemporalContext('future',True),'Prathama','Eka',P)
        self.assertIsNone(derive_prakriya(q).output)
        from dataclasses import replace
        self.assertEqual(derive_prakriya(replace(q,it_variant=True)).output,'eṣitā')
        self.assertEqual(derive_prakriya(replace(q,it_variant=False)).output,'eṣṭā')
        self.assertEqual(qualify_root('01.0004').simple_future_it,'seṭ')
    def test_prayoga_and_pada(self):
        for code,w in [('08.0010','kriyate'),('03.0010','dīyate'),('01.0381','paṭhyate'),('01.1151','pacyate')]:
            self.check(code,'Lat',A,w,prayoga='Karmani')
        self.check('01.0001','Lat',A,'bhūyate',prayoga='Bhave')
        self.check('01.1137','Lan',A,'agamyata',prayoga='Bhave')
        q=LexicalTinanta(RootRef('01.0001'),'Lat','Prathama','Bahu',A,'Bhave')
        self.assertIsNone(derive_prakriya(q).output)
        q=LexicalTinanta(RootRef('08.0010'),'Lat','Prathama','Eka',None)
        self.assertIsNone(derive_prakriya(q).output)
        q=LexicalTinanta(RootRef('01.0004'),'Lat','Prathama','Eka',A)
        self.assertEqual(derive_prakriya(q).output,'gādhate')
    def test_persistent_history(self):
        d=self.check('02.0060','Lan',P,'āsīt')
        s=State(parse('as'))
        for patch in d.history:s=replay(s,patch)
        self.assertEqual(render(s.base),d.output)
        self.assertIsNone(s.affix)
        self.assertEqual(s.right,())
        self.assertIn('gana:Adadi',s.facts)
        self.assertTrue(any({owner for owner,_,_ in p.changes}=={'base','right','affix','grammar'} for p in d.history))
    def test_all_root_classifications(self):
        data=[qualify_root(e.code) for e in root_inventory().values() if not e.gap]
        self.assertEqual(len(data),3198)
        self.assertEqual(len({x.gana for x in data}),10)
        self.assertTrue(any(x.status=='unqualified' for x in data))
        for x in data:
            q=LexicalTinanta(RootRef(x.code),'Lat','Prathama','Eka',P)
            plan=plan_tense(q)
            self.assertEqual(plan.gana,x.gana)
            self.assertIn('gana-vikarana',[stage for stage,_ in plan.candidate_stages])
            if x.status=='unqualified':self.assertEqual(plan.status,'pending')
if __name__=='__main__':unittest.main()
