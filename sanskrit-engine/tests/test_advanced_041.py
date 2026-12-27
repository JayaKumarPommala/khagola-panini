"""Additional automatic paths; stored reference witnesses are not live replay."""
import unittest
from dataclasses import replace
from sanskrit_engine import (derive_prakriya as derive, CompoundRequest,KrtRequest,TaddhitaRequest,
    LakaraRequest,AccentRequest,StateHistory,execute_state_reader,discover_rules,select_candidate,plan_lakara)
from sanskrit_engine.advanced_041 import LAKARA
from sanskrit_engine.derivation_coordinator import State,AffixSlot,registry
from sanskrit_engine.history_040 import Reader
from sanskrit_engine.visibility import VisibilityError
from sanskrit_engine.phonology import parse
from sanskrit_engine.reference_backend import witness_data
from sanskrit_engine.compound_accent import Member,Compound

class AutomaticAdvanced(unittest.TestCase):
    def form(self,q,expected):
        d=derive(q);self.assertEqual((d.status,d.output),('complete',expected),d.reason)
        self.assertTrue(d.steps)
        return d

    def test_compound_stems(self):
        base={'regular_compound_no_special_operations','compatible_members','no_specific_compound_ban'}
        rows=[('deva','ālaya','tatpurusa','possessive','genitive',set(),'devālaya'),
              ('nīla','utpala','karmadharaya','modifier_modified','nominative',{'coreferential_members','attested_compound_usage'},'nīlotpala'),
              ('pīta','ambara','bahuvrihi','external_referent','',set(),'pītāmbara'),
              ('rāma','lakṣmaṇa','dvandva','mutual_conjunction','',set(),'rāmalakṣmaṇa'),
              ('anu','vana','avyayibhava','landmark_proximity','',set(),'anuvanam'),
              ('yathā','vṛddha','avyayibhava','correspondence','',{'compatible_nominal','not_similarity'},'yathāvṛddham')]
        for l,r,k,rel,case,extra,expected in rows:
            with self.subTest(kind=k):
                self.form(CompoundRequest(l,r,k,rel,'qualified semantic relation',case,frozenset(base|extra)),expected)
        self.assertFalse(derive(CompoundRequest('deva','ālaya','tatpurusa','possessive','x','genitive')).completed)

    def test_krt(self):
        for root,rel,affix,expected in [('bhū','prior','','bhūtvā'),('kṛ','prior','','kṛtvā'),
            ('kṛ','agent','tṛc','kartṛ'),('kṛ','obligation','tavya','kartavya'),
            ('paṭh','obligation','anīyar','paṭhanīya'),('bhū','past_agent','','bhūtavat')]:
            with self.subTest(root=root,affix=affix):
                self.form(KrtRequest(root,rel,'qualified root and relation',affix),expected)
        self.assertEqual(derive(KrtRequest('kṛ','agent','x')).status,'ambiguous')
        self.assertEqual(derive(KrtRequest('gam','agent','x','tṛc')).status,'unsupported')

    def test_taddhita(self):
        self.form(TaddhitaRequest('rāma','abstract_property','x','tva'),'rāmatva')
        self.form(TaddhitaRequest('rāma','abstract_property','x','tal'),'rāmatā')
        d=self.form(TaddhitaRequest('nara','descendant','x'),'nāri')
        self.assertEqual(len(d.history),2)
        self.assertEqual(d.history[1].visible,d.history[0].after)
        self.form(TaddhitaRequest('dakṣa','descendant','x'),'dākṣi')
        self.assertEqual(derive(TaddhitaRequest('rāma','abstract_property','x')).status,'ambiguous')
        self.assertEqual(derive(TaddhitaRequest('rāma','descendant','x')).status,'unsupported')

    def test_all_lakara_licenses(self):
        for name in LAKARA:
            with self.subTest(name=name):
                q=LakaraRequest('bhū',name,'prathama','singular','declared time/mood',register='vedic' if name=='leṭ' else 'classical')
                self.assertTrue(plan_lakara(q).affix)
        self.assertEqual(len(LAKARA),11) # ten lakāras; liṅ has two meanings

    def test_bhu_lakara_cells(self):
        rows={
            'laṭ':'bhavati bhavataḥ bhavanti bhavasi bhavathaḥ bhavatha bhavāmi bhavāvaḥ bhavāmaḥ',
            'laṅ':'abhavat abhavatām abhavan abhavaḥ abhavatam abhavata abhavam abhavāva abhavāma',
            'loṭ':'bhavatu bhavatām bhavantu bhava bhavatam bhavata bhavāni bhavāva bhavāma',
            'vidhiliṅ':'bhavet bhavetām bhaveyuḥ bhaveḥ bhavetam bhaveta bhaveyam bhaveva bhavema',
            'lṛṭ':'bhaviṣyati bhaviṣyataḥ bhaviṣyanti bhaviṣyasi bhaviṣyathaḥ bhaviṣyatha bhaviṣyāmi bhaviṣyāvaḥ bhaviṣyāmaḥ',
            'lṛṅ':'abhaviṣyat abhaviṣyatām abhaviṣyan abhaviṣyaḥ abhaviṣyatam abhaviṣyata abhaviṣyam abhaviṣyāva abhaviṣyāma',
        }
        for name,forms in rows.items():
            for i,expected in enumerate(forms.split()):
                with self.subTest(name=name,i=i):
                    self.form(LakaraRequest('bhū',name,('prathama','madhyama','uttama')[i//3],('singular','dual','plural')[i%3],'declared features'),expected)
        for name,expected in [('liṭ','babhūva'),('luṭ','bhavitā'),('luṅ','abhūt'),('āśīrliṅ','bhūyāt')]:
            self.form(LakaraRequest('bhū',name,'prathama','singular','declared features'),expected)
        self.form(LakaraRequest('juṣ','leṭ','prathama','singular','attested X0003',register='vedic'),'joṣiṣat')

    def test_irregular_roots(self):
        for root,expected in [('pā','pibati'),('ghrā','jighrati'),('sthā','tiṣṭhati'),('dṛś','paśyati'),('sad','sīdati')]:
            d=self.form(LakaraRequest(root,'laṭ','prathama','singular','declared root identity',root_sense='drink' if root=='pā' else ''),expected)
            self.assertTrue(any(x.rule=='7.3.78' for x in d.steps))
            self.assertTrue(d.history)
        self.assertFalse(derive(LakaraRequest('pā','laṭ','prathama','singular','x')).completed)

    def test_bounds(self):
        for q in (LakaraRequest('bhū','leṭ','prathama','singular','x'),
                  LakaraRequest('bhū','leṭ','prathama','singular','x',register='vedic'),
                  LakaraRequest('bhū','liṭ','madhyama','plural','x'),
                  LakaraRequest('gam','laṭ','prathama','singular','x'),
                  LakaraRequest('bhū','laṭ','prathama','singular','x',pada='ātmanepada')):
            self.assertEqual(derive(q).status,'unsupported')

    def test_accent(self):
        a=derive(AccentRequest('rāma',('udatta','anudatta'),'explicit lexical accents'))
        self.assertEqual((a.status,a.tones),('complete',('udatta','svarita')))
        self.assertTrue(a.history)
        for school,expected in [('',('udatta','anudatta','udatta')),('गार्ग्य',('udatta','svarita','udatta'))]:
            got=derive(AccentRequest('rāmakṛ',('udatta','anudatta','udatta'),'declared sequence',school))
            self.assertEqual(got.tones,expected)
        self.assertEqual(derive(AccentRequest('rāma',('udatta',),'x')).status,'unsupported')

    def test_pinned_witness_surfaces(self):
        _,rows=witness_data()
        # Existing result snapshots; no claim of rerunning external backend.
        entries=[('3.4.7',LakaraRequest('juṣ','leṭ','prathama','singular','X0003',register='vedic'),'joṣiṣat','jozizat'),
                 ('3.2.135',KrtRequest('kṛ','agent','X0133','tṛc'),'kartṛ','kartf'),
                 ('5.1.119',TaddhitaRequest('rāma','abstract_property','R0300','tal'),'rāmatā','rAmatA'),
                 ('4.1.95',TaddhitaRequest('nara','descendant','source witness'),'nāri','nAri'),
                 ('2.1.15',CompoundRequest('anu','vana','avyayibhava','landmark_proximity','source witness',flags=frozenset({'regular_compound_no_special_operations'})),'anuvanam','anuvanam'),
                 ('2.1.7',CompoundRequest('yathā','vṛddha','avyayibhava','correspondence','source witness',flags=frozenset({'regular_compound_no_special_operations','compatible_nominal','not_similarity'})),'yathāvṛddham','yaTAvfdDam')]
        for rid,q,iast,slp in entries:
            self.assertEqual(rows[rid]['output_slp1'],slp)
            self.form(q,iast)

class HistoryAndSelection(unittest.TestCase):
    def test_disjoint_rebase_and_hidden_dependency(self):
        s=State(parse('rāma'),right=parse('deva'),affix=AffixSlot('तिप्',parse('ti')))
        h=StateHistory(s)
        h.commit(Reader('6.4.25'),replace(s,base=parse('rāme')),reads=('base',))
        self.assertEqual(h.view('6.4.26').state,s)
        h.commit(Reader('6.4.26'),replace(s,right=parse('devī'),right_tones=((1,'udatta'),)),reads=('right',))
        final=h.surface()
        self.assertEqual((final.base,final.right,final.right_tones),(parse('rāme'),parse('devī'),((1,'udatta'),)))
        self.assertEqual(h.view('6.4.130').state,final)
        before=h.patches
        with self.assertRaises(VisibilityError):
            h.commit(Reader('6.4.27'),replace(s,base=parse('rāmi'),affix=AffixSlot('तिप्',parse('t'))),reads=('base','affix'))
        self.assertEqual(h.patches,before);self.assertEqual(h.surface(),final)

    def test_multi_channel_actual_compound_reader(self):
        s=State(parse('pīta'),right=parse('ambara'),tones=((1,'svarita'),),right_tones=((0,'udatta'),))
        h=StateHistory(s)
        def provider(state,rule):
            return Compound(Member(state.stem,((1,'svarita'),)),Member(state.right_text,((0,'udātta'),)),'bahuvrihi',evidence='lexical accents')
        got=execute_state_reader(h,Reader('6.2.1'),provider)
        self.assertEqual(got.after.tones,((1,'svarita'),))
        self.assertEqual(got.after.right_tones,())
        self.assertTrue(got.patch)
        with self.assertRaises(VisibilityError):execute_state_reader(h,Reader('6.2.2'),provider)

    def test_atomic_two_member_accents(self):
        s=State(parse('sarva'),right=parse('śukla'),tones=((0,'udatta'),),right_tones=((0,'udatta'),))
        h=StateHistory(s)
        def provider(state,rule):
            return Compound(Member(state.stem,((0,'udātta'),)),Member(state.right_text,((0,'udātta'),),tags=frozenset({'adjective'})),'karmadharaya',relation='quality_totality',evidence='attested semantic relation')
        got=execute_state_reader(h,Reader('6.2.93'),provider)
        self.assertEqual(got.after.tones,((1,'udatta'),))
        self.assertEqual(got.after.right_tones,())
        self.assertEqual({x[0] for x in got.patch.changes},{'base','right'})

    def test_actual_affix_and_base_readers(self):
        s=State(parse('rāma'))
        h=StateHistory(s)
        e=execute_state_reader(h,Reader('5.1.119'),lambda s,r:s.context(evidence='abstract property',rel='abstract_property',case='genitive'),choices=(0,))
        self.assertEqual(e.after.affix.name,'त्व')
        self.assertEqual(h.view('5.1.120').state,e.after)
        s=State(parse('bhū'),affix=AffixSlot('शप्'))
        h=StateHistory(s)
        e=execute_state_reader(h,Reader('7.3.84'),lambda s,r:s.context(evidence='qualified',tag={'sarva_or_ardhadhatuka'}))
        self.assertEqual(e.after.base,parse('bho'))
        self.assertEqual(e.after.affix,s.affix)

    def test_coordinate_and_order_guards(self):
        s=State(parse('rāma'),tones=((0,'udatta'),))
        h=StateHistory(s)
        with self.assertRaises(VisibilityError):h.commit(Reader('6.4.25'),replace(s,base=parse('rama')),reads=('base',))
        h.commit(Reader('8.4.66'),replace(s,tones=((0,'anudatta'),)),reads=('base',))
        self.assertEqual(h.view('7.1.1').state,s)
        with self.assertRaises(VisibilityError):h.commit(Reader('7.1.1'),replace(s,tones=()),reads=('base',))

    def test_catalogue_scan_accounting(self):
        s=State(parse('bhū'))
        def provider(s,rid):
            if rid=='3.2.123':return s.context(evidence='present',root=s.stem,time='present',tag={'verbal_root'})
            if rid=='3.2.110':return s.context(evidence='present',root=s.stem,time='present',tag={'verbal_root'})
        out=discover_rules(s,provider)
        self.assertEqual(len(out.candidates)+len(out.nonmatches)+len(out.unassessed)+len(out.rejected),3983)
        self.assertEqual([c.rule for c in out.candidates],['3.2.123'])
        self.assertEqual(out.nonmatches,('3.2.110',))
        self.assertFalse(out.exhaustive)
        with self.assertRaises(ValueError):select_candidate(out)
        self.assertEqual(select_candidate(out,allowed_unassessed=True).rule,'3.2.123')

if __name__=='__main__':unittest.main()
