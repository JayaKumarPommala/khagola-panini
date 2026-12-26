import unittest
from dataclasses import replace
from collections import Counter
from sanskrit_engine.derivation_coordinator import (
    AffixSlot, State, Stage, Coordinator, InstructionBook, Instruction, DEFAULT_BOOK,
    FactBinding, BlockBinding, IntegrationError, coverage, registry, inspect_rule)
from sanskrit_engine import native_031,native_032,native_033,native_034,context_proposals,context_proposals_028,context_proposals_029,context_proposals_030
from test_context_proposals_027 import fixture as oldfixture
from test_affix_licensing import fixture as affix_fixture
from test_compound_accent import fixture as accent_fixture
from sanskrit_engine import affix_licensing,compound_accent
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.it_rules import Upadesa
from sanskrit_engine.paribhasha import Ground
from sanskrit_engine.rule_scope import Scope,Binding,ScopeRegistry
from sanskrit_engine.context_proposals import Context
from test_native_031 import sample as sample31
from test_native_032 import sample as sample32
from test_native_033 import sample as sample33
from test_native_034 import fixture as sample34

def stage(r,required=True,**kw):return Stage(r,(r,), 'saved local qualification',required,**kw)
def ctx(**kw):return lambda state,r:state.context(evidence='explicit fixture',**kw)

class CoordinatorTests(unittest.TestCase):
    def test_registry_matches_catalogue(self):
        idx=registry();self.assertEqual(len(idx),3680);self.assertEqual(coverage()['definitions'],3804)
        self.assertLessEqual(set(idx),set(HANDLERS))
        self.assertEqual(len(set(HANDLERS)-set(idx)),303)
        for rid,defs in idx.items():
            self.assertTrue(all(d.rule.id==rid for d in defs))
        with self.assertRaises(TypeError):idx['1.1.1']=()

    def test_2039_promoted_dispatch_contracts(self):
        for mod,sample in ((native_031,sample31),(native_032,sample32),(native_033,sample33),(native_034,sample34)):
            for r in mod.rules():
                with self.subTest(rule=r.id):
                    c=sample(r);expected=mod.propose(c,rule_id=r.id);actual=inspect_rule(r.id,c)
                    self.assertTrue(actual);self.assertEqual({e.rule for e in actual},{r.id})
                    if r.action!='Z:preserve_boundary':self.assertEqual(expected,actual)
                    else:self.assertEqual(actual[0].action,'retain_junction')
                    self.assertTrue(all(e.evidence==c.evidence for e in actual))

    def test_1072_older_dispatch_contracts(self):
        for mod in (context_proposals,context_proposals_028,context_proposals_029,context_proposals_030):
            for r in mod.rules():
                with self.subTest(rule=r.id):
                    c=oldfixture(r.positive);expected=mod._execute(r,c)
                    actual=inspect_rule(r.id,c)
                    self.assertTrue(actual)
                    self.assertEqual(tuple(replace(e,action='rewrite_segments',members=()) if e.action=='boundary_rewrite' and r.action.startswith('JUNC:') else e for e in actual),expected)
                    self.assertFalse(inspect_rule(r.id,oldfixture(r.negative)))
    def test_569_dedicated_family_dispatch(self):
        for mod,fixture in ((affix_licensing,affix_fixture),(compound_accent,accent_fixture)):
            for r in mod.rules():
                with self.subTest(rule=r.id):
                    c=fixture(r.positive)
                    got=inspect_rule(r.id,c)
                    self.assertTrue(got);self.assertTrue(all(e.rule==r.id and e.evidence==c.evidence for e in got))
                    self.assertFalse(inspect_rule(r.id,fixture(r.positive,r.negative)))
                    if mod is affix_licensing:
                        original=mod._execute(r,c);self.assertEqual(len(got),len(original))
                        for e,o in zip(got,original):
                            self.assertEqual(e.stem,o.stem);self.assertEqual(e.affix,o.affix);self.assertEqual(e.optional,o.optional)
                    else:
                        original=mod._apply_action(r,c);self.assertEqual(len(got),len(original))
                        self.assertEqual([e.optional for e in got],[o.optional for o in original])
    def test_dedicated_affix_and_compound_stages(self):
        ar=next(r for r in affix_licensing.rules() if r.action.startswith('A:') and ',' not in r.action and not r.action.endswith('?'))
        c=affix_fixture(ar.positive);s=State.from_text(c.stem,affix=AffixSlot(c.affix) if c.affix else None)
        if s.affix is None:
            r=Coordinator((stage(ar.id),)).run(s,lambda s,_:c)
            self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.affix.name,ar.action[2:])
        cr=next(r for r in compound_accent.rules() if r.action=='LI')
        c=accent_fixture(cr.positive);s=State.from_text(c.left.stem,right=c.right.stem,affix=AffixSlot(c.suffix) if c.suffix else None)
        r=Coordinator((stage(cr.id),)).run(s,lambda s,_:c)
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.tones,((0,'udatta'),));self.assertEqual(r.state.right_tones,())
    def test_cross_family_designation_then_affix(self):
        s=State.from_text('सर्व',affix=AffixSlot('ङे',('e',)))
        plan=Coordinator((stage('1.1.27'),stage('7.1.14')),fact_bindings=(
            FactBinding('1.1.27','designate','sarvanāma','pronoun','same designation required by 7.1.14'),))
        r=plan.run(s,ctx(tag={'sarvadi_member','qualified_pronominal_use'}))
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.affix.name,'स्मै')
        self.assertIsNone(r.state.surface);self.assertEqual([t.rule for t in r.trace],['1.1.27','7.1.14'])
        self.assertNotIn('pronoun',r.state.facts) # changed affix invalidates carried facts conservatively
        bad=Coordinator((stage('1.1.27'),stage('7.1.14'))).run(s,ctx(tag={'sarvadi_member','qualified_pronominal_use'}))
        self.assertFalse(bad.completed);self.assertEqual(bad.state.affix.name,'ङे')

    def test_pragrihya_preserves_word_boundary(self):
        s=State.from_text('अग्नी',right='अत्र')
        plan=Coordinator((stage('1.1.11'),stage('6.1.125')),fact_bindings=(
            FactBinding('1.1.11','designate','pragṛhya','pragrihya','6.1.125 inherited pragrihya'),))
        r=plan.run(s,ctx(number='dual',tag={'triggering_vowel'}))
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.right_text,'अत्र')
        self.assertEqual(r.trace[-1].events[0].action,'retain_junction')

    def test_affix_selection_realization_and_augment(self):
        forms=tuple(DEFAULT_BOOK.forms.items())+(('अप्',Instruction(Upadesa(('a','p'),'pratyaya'),'3.3.58; it 1.3.3')),)
        s=State.from_text('ग्रह्')
        plan=Coordinator((stage('3.3.58'),stage('7.2.35',required=False,materialize_before=True)),book=InstructionBook(forms))
        # ap realizes as a; it is not a val-initial suffix and does not acquire iṭ here.
        def provider(state,r):
            tags={'nominal_derivation','ardhadhatuka'}
            if state.affix and state.affix.sounds and state.affix.sounds[0] in {'s','t','k'}:tags.add('val_initial_affix')
            return state.context(root='ग्रह्',tag=tags,evidence='analyzed affix onset')
        r=plan.run(s,provider)
        self.assertTrue(r.completed,r.pending)
        self.assertEqual(r.state.affix.sounds,('a',))
        self.assertEqual([x.rule for x in r.trace],['3.3.58','1.3.9'])
        # A separate qualifying consonant-initial ārdhadhātuka affix.
        t=State.from_text('ग्रह्',affix=AffixSlot('सिच्',('s',)))
        r=Coordinator((stage('7.2.35'),)).run(t,provider)
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.affix.sounds,('i','s'))
        r=Coordinator((stage('3.3.58'),stage('7.2.35',materialize_before=True))).run(s,provider)
        self.assertFalse(r.completed);self.assertEqual(r.state.affix.name,'अप्')
    def test_realized_jh_structure(self):
        s=State.from_text('भव',affix=AffixSlot('झि',('jh','i')))
        r=Coordinator((stage('7.1.3'),)).run(s,ctx(tag={'jh_affix'}))
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.affix.sounds,('a','n','t','a','i'))

    def test_guna_then_boundary(self):
        s=State.from_text('भू',right='अत्र')
        r=Coordinator((stage('7.3.84'),)).run(s,ctx(tag={'sarva_or_ardhadhatuka'}))
        self.assertTrue(r.completed);self.assertEqual(r.state.stem,'भो')
        t=State.from_text('देव',right='एव')
        r=Coordinator((stage('6.1.88'),)).run(t,ctx(tag={'samhita'}))
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.stem,'देवैव');self.assertEqual(r.state.right,())
        t=replace(t,affix=AffixSlot('क्त',('t','a')))
        r=Coordinator((stage('6.1.88'),)).run(t,ctx(tag={'samhita'}))
        self.assertFalse(r.completed);self.assertEqual(r.state,t)

    def test_tripadi_visibility(self):
        s=State.from_text('दुह्',right='स')
        r=Coordinator((stage('8.2.31'),stage('8.2.41'))).run(s,ctx(tag={'pada_final_or_jhal_next'}))
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.stem,'दुक्')
        self.assertEqual(r.visible_at('7.3.84').stem,'दुह्')
        self.assertEqual(r.visible_at('8.2.31').stem,'दुह्')
        self.assertEqual(r.visible_at('8.2.41').stem,'दुढ्')
        self.assertEqual(r.visible_at('8.3.1').stem,'दुक्')
        with self.assertRaises(IntegrationError):Coordinator((stage('8.2.41'),stage('8.2.31')))
        with self.assertRaises(IntegrationError):Coordinator((stage('8.2.31'),stage('7.3.84')))

    def test_scoped_prohibition_and_no_last_rule_assumption(self):
        s=State.from_text('वद्',affix=AffixSlot('सिच्',('i','s')))
        st=Stage('sic',('7.2.3','7.2.4'),'saved sic-vrddhi exception',True)
        provider=ctx(voice='parasmaipada',tag={'vad_vraj_or_consonant_final','consonant_final','it_augmented'})
        r=Coordinator((st,)).run(s,provider);self.assertFalse(r.completed);self.assertEqual(r.state,s)
        r=Coordinator((st,),blocks=(BlockBinding('7.2.4','sic_vrddhi',('7.2.3',),'7.2.4 explicitly inhibits 7.2.3'),)).run(s,provider)
        self.assertTrue(r.completed);self.assertEqual(r.state,s);self.assertEqual(r.trace[0].defeated,('7.2.3',))

    def test_explicit_exception_precedence(self):
        s=State.from_text('दा')
        st=Stage('shna',('6.4.112','6.4.113'),'explicit local exception',True)
        p=ctx(tag={'shna_or_abhyasta','kit_ngit_sarvadhatuka','consonant_initial_kit_ngit_sarvadhatuka','not_ghu'})
        self.assertFalse(Coordinator((st,)).run(s,p).completed)
        ground=Ground('6.4.113','6.4.112','exception','6.4.113','qualified consonant-initial exception to general ā deletion')
        r=Coordinator((st,),grounds=(ground,)).run(s,p)
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.stem,'दी')
        self.assertEqual(r.trace[0].grounds,(ground,))
    def test_options_and_rollback(self):
        s=State.from_text('भी')
        plan=Coordinator((stage('6.4.115',required=False),))
        p=ctx(root='भी',tag={'consonant_initial_kit_ngit_sarvadhatuka'})
        r=plan.run(s,p);self.assertFalse(r.completed);self.assertEqual(r.state,s)
        r=plan.run(s,p,choices={('6.4.115','6.4.115'):(0,)})
        self.assertTrue(r.completed);self.assertEqual(r.state.stem,'भि')
        r=plan.run(s,p,choices={('6.4.115','6.4.115'):()})
        self.assertTrue(r.completed);self.assertEqual(r.state,s)
        # Ambiguous multiple mandatory effects may not be guessed.
        s=State.from_text('बहु',affix=AffixSlot('इमनिच्'))
        r=Coordinator((stage('6.4.158'),)).run(s,ctx())
        self.assertFalse(r.completed);self.assertEqual(r.state,s)
    def test_unbound_structure_and_scope(self):
        s=State.from_text('दुह्')
        r=Coordinator((stage('7.3.53'),)).run(s,ctx(tag={'nyankvadi','qualified_kutva'}))
        self.assertFalse(r.completed);self.assertEqual(r.state,s)
        sc=ScopeRegistry((Scope('7.3.84',local=(Binding('domain','anga','7.3.84'),)),))
        plan=Coordinator((stage('7.3.84'),),scopes=sc,scope_keys=(('7.3.84','7.3.84'),))
        s=State.from_text('भू');p=ctx(tag={'sarva_or_ardhadhatuka'})
        self.assertFalse(plan.run(s,p).completed)
        self.assertFalse(plan.run(s,p,scope_facts=lambda s,r:{'domain':'pada'}).completed)
        self.assertTrue(plan.run(s,p,scope_facts=lambda s,r:{'domain':'anga'}).completed)

    def test_stale_context(self):
        r=Coordinator((stage('7.3.84'),)).run(State.from_text('भू'),lambda s,r:Context('कु',tag=frozenset({'sarva_or_ardhadhatuka'}),evidence='wrong stage'))
        self.assertFalse(r.completed);self.assertIn('stale',r.pending)

if __name__=='__main__':unittest.main()
