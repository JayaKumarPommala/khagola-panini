import hashlib
import itertools
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from sanskrit_engine import (RootRef, LexicalTinanta, BasicStem,NominalMember,Primary,Secondary,Samasa,
    compile_request,FullReferenceEngine,root_inventory,grammar_inventory,derive_prakriya,
    AutonomousSession,AutonomousPhase,Qualification,realize_pending_affix,VedicSequence,derive_vedic,
    CompoundRequest,KrtRequest,TaddhitaRequest)
from sanskrit_engine.inventory_042 import root,lookup
from sanskrit_engine.derivation_coordinator import State
from sanskrit_engine.phonology import parse
from sanskrit_engine.native_scope_plan import NativeScopePlan
from sanskrit_engine.reference_backend import witness_data

def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

class InventoryTests(unittest.TestCase):
    def test_source_hash_and_counts(self):
        p=Path(__file__).parent.parent/'sanskrit_engine/data'
        self.assertEqual(blob((p/'dhatupatha_042.tsv').read_bytes()),'ac74fcdde33e69f393859a38f571bccfb77234a5')
        self.assertEqual(blob((p/'extra_dhatus_042.tsv').read_bytes()),'ee8d3dcaf6481792c2cff2d72f2eecf4dbc2ab09')
        r=root_inventory();self.assertEqual(len(r),3228);self.assertEqual(sum(not e.gap for e in r.values()),3198)
        self.assertEqual(sum(not e.gap and e.source=='dhatupatha_042.tsv' for e in r.values()),2229)
        self.assertEqual(root('01.0001').upadesa,'BU')
        self.assertEqual(root('01.0924').antargana,'Ghatadi')
        self.assertEqual(root('10.0368').prescribed_prefixes,('AN',))
        self.assertGreaterEqual(len(lookup('BU')),2)
        with self.assertRaises(ValueError):root(next(e.code for e in r.values() if e.gap))
        with self.assertRaises(TypeError):r['01.0001']=None

    def test_every_suffix_and_compound_variant_compiles(self):
        inv=grammar_inventory()
        self.assertEqual((len(inv['BaseKrt']),len(inv['Taddhita']),len(inv['SamasaType']),len(inv['Lakara']),len(inv['Unadi'])),(123,181,10,11,312))
        ref=RootRef('01.0001');stem=BasicStem('rAma')
        for suffix in inv['BaseKrt']:
            self.assertEqual(compile_request(Primary(ref,suffix))['args']['krt'],{'Base':suffix})
        for suffix in inv['Unadi']:
            self.assertEqual(compile_request(Primary(ref,suffix,unadi=True))['args']['krt'],{'Unadi':suffix})
        for suffix in inv['Taddhita']:
            self.assertEqual(compile_request(Secondary(stem,suffix))['args']['taddhita'],suffix)
        members=(NominalMember(stem,'Pum','Prathama'),NominalMember(BasicStem('deva'),'Pum','Prathama'))
        for kind in inv['SamasaType']:
            self.assertEqual(compile_request(Samasa(members,kind))['args']['samasa_type'],kind)

    def test_pinned_nested_protocol_identity(self):
        cases,_=witness_data()
        eka=NominalMember(BasicStem('eka'),'Pum','Prathama')
        pums=NominalMember(BasicStem('pums'),'Pum','Prathama')
        self.assertEqual(compile_request(Samasa((eka,pums),'Bahuvrihi')),cases['Y0001'])
        members=(NominalMember(BasicStem('agni'),'Pum','Prathama'),NominalMember(BasicStem('marut'),'Pum','Prathama'))
        nested=Secondary(Samasa(members,'Dvandva'),'aR','SaAsyaDevata')
        self.assertEqual(compile_request(nested),cases['Y0002'])
        refs=lookup('YiBI\\')
        q=LexicalTinanta(RootRef(refs[0].code),'Lan','Prathama','Bahu','Parasmaipada')
        self.assertEqual(compile_request(q),cases['Y0009'])

    def test_all_tinanta_dimensions_for_one_identity(self):
        inv=grammar_inventory();seen=set()
        for la,pe,nu,pa,pr in itertools.product(*(inv[k] for k in ('Lakara','Purusha','Vacana','DhatuPada','Prayoga'))):
            obj=compile_request(LexicalTinanta(RootRef('01.0001'),la,pe,nu,pa,pr,chandasi=la=='Let',svaras=True))
            self.assertTrue(obj['options']['svaras'])
            seen.add((la,pe,nu,pa,pr))
        self.assertEqual(len(seen),594)

    def test_no_backend_no_fabrication(self):
        with patch.dict(os.environ,{'KHAGOLA_VIDYUT_CURRENT_REPLAY':''}):
            with FullReferenceEngine() as engine:
                q=LexicalTinanta(RootRef('01.0001'),'Lat','Prathama','Eka','Parasmaipada')
                result=engine.derive(q)
                self.assertEqual((result.status,result.branches),('backend_unavailable',()))
                self.assertEqual(engine.derive(Primary(RootRef('01.0001'),'not_a_suffix')).status,'invalid')
        with self.assertRaises(ValueError):compile_request(LexicalTinanta(RootRef('01.0001'),'Let','Prathama','Eka','Parasmaipada'))

class NativeTests(unittest.TestCase):
    def form(self,q,expected):
        d=derive_prakriya(q);self.assertEqual((d.status,d.output),('complete',expected),d.reason)
        self.assertTrue(d.steps)
    def test_middle_paradigm(self):
        rows={'Lat':'labhate labhete labhante labhase labhethe labhadhve labhe labhāvahe labhāmahe',
              'Lan':'alabhata alabhetām alabhanta alabhathāḥ alabhethām alabhadhvam alabhe alabhāvahi alabhāmahi',
              'Lot':'labhatām labhetām labhantām labhasva labhethām labhadhvam labhai labhāvahai labhāmahai',
              'VidhiLin':'labheta labheyātām labheran labhethāḥ labheyāthām labhedhvam labheya labhevahi labhemahi'}
        for la,words in rows.items():
            for i,expected in enumerate(words.split()):
                self.form(LexicalTinanta(RootRef('01.1130'),la,('Prathama','Madhyama','Uttama')[i//3],('Eka','Dvi','Bahu')[i%3],'Atmanepada'),expected)
    def test_thematic_root_paradigm(self):
        rows={'Lat':'gacchati gacchataḥ gacchanti gacchasi gacchathaḥ gacchatha gacchāmi gacchāvaḥ gacchāmaḥ',
              'Lan':'agacchat agacchatām agacchan agacchaḥ agacchatam agacchata agaccham agacchāva agacchāma',
              'Lot':'gacchatu gacchatām gacchantu gaccha gacchatam gacchata gacchāni gacchāva gacchāma',
              'VidhiLin':'gacchet gacchetām gaccheyuḥ gaccheḥ gacchetam gaccheta gaccheyam gaccheva gacchema'}
        for la,words in rows.items():
            for i,expected in enumerate(words.split()):
                self.form(LexicalTinanta(RootRef('01.1137'),la,('Prathama','Madhyama','Uttama')[i//3],('Eka','Dvi','Bahu')[i%3],'Parasmaipada'),expected)
    def test_other_roots_and_identity_boundary(self):
        for code,pada,expected in [('01.0002','Atmanepada','edhate'),('01.0574','Atmanepada','sevate'),
                                   ('01.0011','Atmanepada','vandate'),('01.1031','Parasmaipada','yacchati'),
                                   ('06.0078','Parasmaipada','icchati'),('06.0092','Parasmaipada','likhati'),
                                   ('01.1074','Parasmaipada','pibati')]:
            self.form(LexicalTinanta(RootRef(code),'Lat','Prathama','Eka',pada),expected)
        self.assertEqual(derive_prakriya(LexicalTinanta(RootRef('02.0051'),'Lat','Prathama','Eka','Parasmaipada')).status,'unsupported')
        self.assertEqual(derive_prakriya(LexicalTinanta(RootRef('01.1130'),'Lat','Prathama','Eka','Parasmaipada')).status,'unsupported')

    def test_added_nominal_formations(self):
        for x,y in [('bhū','bhavitum'),('kṛ','kartum'),('paṭh','paṭhitum'),('aj','ajitum')]:
            self.form(KrtRequest(x,'purpose','qualified','tumun'),y)
        for x,y in [('go','gomat'),('dhana','dhanavat'),('jñāna','jñānavat'),('uras','urasvat')]:
            self.form(TaddhitaRequest(x,'possession','qualified','matup'),y)
        f=frozenset({'regular_compound_no_special_operations','compatible_members'})
        for a,b,rel,case,y in [('dadhi','odana','mixing','instrumental','dadhyodana'),('deva','artha','purpose','dative','devārtha'),
            ('vṛka','bhaya','fear','ablative','vṛkabhaya'),('sāṅkāśya','siddha','location','locative','sāṅkāśyasiddha')]:
            self.form(CompoundRequest(a,b,'tatpurusa',rel,'qualified',case,f),y)
        _,rows=witness_data()
        for rid,expected in [('3.3.10','ajitum'),('5.2.94','urasvat'),('2.1.37','vfkaBaya'),('2.1.41','sANkASyasidDa')]:
            self.assertEqual(rows[rid]['output_slp1'],expected)

class AutonomousTests(unittest.TestCase):
    def test_single_history_tense_ending_marker(self):
        s=State(parse('bhū'));sess=AutonomousSession(s)
        q=Qualification('present root',(('root',s.stem),('time','present')),frozenset({'verbal_root'}),closed_tags=True,closed_scalars=True,
                        scope=NativeScopePlan(frozenset({'3.1.2','3.1.91'})),scope_facts=(('affix_position','after_base'),('base_kind','verbal_root')))
        p=AutonomousPhase('tense',('3.2.',),frozenset({'select'}),q)
        q2=Qualification('third singular',(('root',s.stem),('voice','parasmaipada'),('position','third'),('number','singular')),closed_tags=True,closed_scalars=True)
        p2=AutonomousPhase('ending',('3.4.',),frozenset({'replace_affix'}),q2)
        out=sess.run((p,p2),qualified_only=True)
        self.assertEqual(out.status,'qualified_complete',out.reason)
        self.assertEqual([r.reader.rule for r in out.receipts],['3.2.123','3.4.78'])
        self.assertEqual(out.state.affix.name,'तिप्')
        end=realize_pending_affix(sess,evidence='selected tip')
        self.assertEqual(end.affix.sounds,('t','i'))
        self.assertEqual(len(sess.history.patches),4)
        self.assertEqual(sess.history.view('1.3.9').state,end)
        self.assertEqual(sess.history.initial,s)
    def test_unknown_not_negative(self):
        s=State(parse('bhū'));session=AutonomousSession(s)
        p=AutonomousPhase('unknown',('3.2.',),frozenset({'select'}),Qualification('only spelling'))
        out=session.run((p,))
        self.assertEqual(out.status,'pending')
        self.assertEqual(out.state,s)
        self.assertFalse(session.history.patches)

    def test_vedic_scope(self):
        q=VedicSequence(('rāma','deva'),(('anudatta','udatta'),('anudatta','anudatta')),'explicit lexical tones',True)
        d=derive_vedic(q)
        self.assertEqual(d.tones,(('anudatta','udatta'),('svarita','anudatta')))
        self.assertEqual(d.devanagari,'रा॒म दे॑व॒')
        self.assertEqual(len(d.history),1)
        from dataclasses import replace
        self.assertEqual(derive_vedic(replace(q,samhita=False)).tones,q.tones)

if __name__=='__main__':unittest.main()
