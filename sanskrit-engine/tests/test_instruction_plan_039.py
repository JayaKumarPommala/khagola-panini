import csv
import unittest
from fractions import Fraction
from pathlib import Path
from sanskrit_engine.instruction_plan_039 import RULES,InstructionPlan,use,Ref
from sanskrit_engine.derivation_coordinator import Coordinator,Stage,coverage,specialized_context
from sanskrit_engine import meta_030 as d, metarules as m
from sanskrit_engine.phonology import parse,render
from test_local_stages_038 import state,execute

E='explicit bounded fixture'
def stage(rid,required=True):
    return Stage(rid,(rid,),E,required)
def run(s,rid,**k):
    r=Coordinator((stage(rid),)).run(s,lambda s,r:specialized_context(s,evidence=E,**k))
    if not r.completed:raise AssertionError(r.pending)
    return r

class InstructionOperatorTests(unittest.TestCase):
    def test_all_exact_49_reader_contracts(self):
        # Positive fixtures are checked against exact typed values. For history
        # operations the source snapshots come from real committed rule steps.
        base=state('rāma')
        grade=run(state('i',right='a'), '1.1.3',position=0,operation='guna',licensed=True)
        from dataclasses import replace
        withfact=replace(state('i',right='a'),facts=frozenset(('source_feature',)))
        grade_features=run(withfact,'1.1.3',position=0,operation='guna',licensed=True)
        joint=run(state('a',right='i'),'6.1.87',boundary='external',samhita=True,protected=False)
        deleted=execute('1.1.60',state('rāma','am','am'),licensed=True,mode='ordinary')
        luk=execute('1.1.61',state('rāma','am','am'),licensed=True,mode='luk')
        lost=Coordinator((stage('8.2.7'),)).run(state('rājan'),lambda s,r:s.context(evidence=E,tag={'pada','pratipadika'}))
        self.assertTrue(lost.completed,lost.pending)
        tada=Coordinator((stage('5.3.112'),)).run(state('pūga'),lambda s,r:s.licensing_context(relation='unchanged_sense',evidence=E,tags={'horde','not_leader_derived'}))
        self.assertTrue(tada.completed,tada.pending)
        # id, reader, state, history, other planned ids, expected, facts
        C=[]
        def add(rid,expected,*,s=base,history=(),reader='1.1.64',planned=(),**facts):
            C.append((rid,reader,s,history,planned,expected,facts))
        add('1.1.44','vibhāṣā',expression=('na','vā'))
        add('1.1.49',(1,'B'),terms=('A','B','C'),index=1)
        add('1.1.66',(0,'A'),terms=('A','B','C'),index=1)
        add('1.1.67',(2,'C'),terms=('A','B','C'),index=1)
        add('1.1.56',('source_feature',),s=grade_features.state,history=grade_features.trace,writer='1.1.3',phoneme_dependent=False)
        add('1.1.57',('i',),s=grade.state,history=grade.trace,writer='1.1.3',caused_by_following=True,operation='grade',operates_before=True)
        add('1.1.58',('e',),s=grade.state,history=grade.trace,writer='1.1.3',caused_by_following=True,operation='accent',operates_before=True)
        add('1.1.59',('i',),s=grade.state,history=grade.trace,writer='1.1.3',caused_by_following=True,operation='reduplication')
        add('1.1.62',('a','m'),s=deleted.state,history=deleted.trace,anga_operation=True)
        add('1.1.63',(),s=luk.state,history=luk.trace,anga_operation=True)
        add('1.1.68',True,reference='राम')
        add('1.1.69',m.eligible_savarna(('a',),term_kind='reference',aṇ_or_udit=True).output,sounds=('a',),term_kind='reference',aṇ_or_udit=True)
        add('1.1.70',('a','i'),sound='a',candidates=('a','ā','i','ī'))
        add('1.1.71',m.pratyahara('i','K').output,start='i',marker='K')
        add('1.1.72',base.base,ending=('a',),licensed=True)
        add('1.2.32',(Fraction(1,2),Fraction(3,2)),s=replace(state('ā'),tones=((0,'svarita'),),moras=((0,2),)),vowel_index=0)
        add('1.2.41','apṛkta',s=state('rāma','śap'))
        add('1.2.43',(0,),s=state('nīla',right='utpala'),first_case_indices=(0,),compound_instruction=True)
        add('1.2.53',d.NominalFeatures('masculine','plural'),s=state('pañcālāḥ'))
        add('1.2.54',d.NameDerivation('वरणाः',()),s=state('varaṇāḥ'),relationship_attested=False)
        add('1.2.55',d.YogaHypothesis(True,True,True),relationship_present=False,usage_attested=True)
        add('1.2.56',('person','associated_with','king'),s=state('rājapuruṣa'))
        add('1.2.57','today',s=state('adya'),domain='time')
        members=(d.NominalMember('शुक्ल','masculine','शुक्लः'),d.NominalMember('शुक्ल','neuter','शुक्लम्'))
        add('1.2.69',(d.Retention('शुक्ल',d.NominalFeatures('neuter','singular')),d.Retention('शुक्ल',d.NominalFeatures('neuter','dual'))),s=state('śuklaḥ',right='śuklam'),members=members)
        add('1.3.10',(('i','y'),('u','v')),left=('i','u'),right=('y','v'))
        add('1.3.11',True,tone='svarita')
        from sanskrit_engine.paribhasha import equal_strength_pair
        add('1.4.2',equal_strength_pair('1.1.64','1.1.65',justification=E),planned=('1.1.65',),other='1.1.65',justification=E)
        for rid,expected in [('1.4.101','madhyama'),('1.4.102','dvivacana'),('1.4.104','vibhakti')]:
            add(rid,expected,s=state('paṭh','thas'),family='ting',pada='parasmaipada',index=4)
        add('1.4.103','bahuvacana',s=state('rāma','sup'),family='sup',case_index=6,number_index=2)
        for rid,p,expected in [('1.4.105','yuṣmad','madhyama'),('1.4.107','asmad','uttama'),('1.4.108',None,'prathama')]:
            add(rid,expected,aligned_pronoun=p)
        add('1.4.109','saṃhitā',s=state('a',right='i'))
        add('1.4.110','avasāna',pause=True)
        add('2.4.19','neuter',reader='2.4.20',compound_kind='tatpurusha')
        add('3.4.1',True,affix_time='present',main_time='future',relation='qualifier_to_qualified')
        add('3.4.4','पठ्',s=state('paṭh'),governing_rule='3.4.2')
        add('3.4.5','अभ्यवहृ',s=state('bhuj',right='pā'),roots=('भुज्','पा'),governing_rule='3.4.3')
        add('3.4.75',True,role='kartr',affix_family='unadi')
        add('4.2.66',('studies','knows'),s=state('kaṭha'),text_type='chandas',derivation='prokta')
        add('5.3.119','तद्राज',s=tada.state,history=tada.trace,introduced_by='5.3.112')
        add('6.1.85',(0,0),s=joint.state,history=joint.trace,writer='6.1.87')
        add('6.1.86',(('a',),('i',)),s=joint.state,history=joint.trace,writer='6.1.87',operation='satva')
        add('6.4.22',False,reader='6.4.26',planned=('6.4.25',),writer='6.4.25')
        add('8.2.1',True,reader='8.3.15',planned=('8.2.66',),writer='8.2.66')
        add('8.2.2',lost.initial.base,s=lost.state,history=lost.trace,reader='8.3.15',reader_kind='accent')
        add('8.2.3',True,reader='7.1.12',s=state('rāma','nā'),planned=('8.2.80',))
        self.assertEqual({r for r,*_ in C},RULES)
        for rid,reader,s,history,planned,expected,facts in C:
            with self.subTest(rule=rid):
                q=use('result',rid,reader,evidence=E,expected=expected,**facts)
                plan=InstructionPlan((q,))
                v=plan.evaluate(s,reader,history,frozenset((reader,*planned)))
                self.assertEqual(v.passed,rid!='1.1.63',v.receipts)
                self.assertEqual(v.values['result'],expected)
                # A wrong typed reader expectation must prevent candidacy.
                bad=InstructionPlan((use('result',rid,reader,evidence=E,expected=object(),**facts),))
                self.assertFalse(bad.evaluate(s,reader,history,frozenset((reader,*planned))).passed)
    def test_actual_reader_gating_and_consumed_values(self):
        s=state('i',right='a');reader='6.1.77'
        q=use('adjacency','1.4.109',reader,evidence=E,expected='saṃhitā')
        # The explicit reader context uses the computed receipt; it cannot
        # overwrite coordinates owned by State.
        plan=Coordinator((stage(reader),),instruction_plan=InstructionPlan((q,)))
        def context(s,r,v):
            return specialized_context(s,evidence=E,samhita=v['adjacency']=='saṃhitā',boundary='external',protected=False)
        result=plan.run(s,lambda *_:self.fail('typed reader context was not consumed'),instruction_context_for=context)
        self.assertTrue(result.completed,result.pending);self.assertEqual(render(result.state.base),'ya')
        self.assertEqual(result.trace[0].instruction_receipts[0].rule,'1.4.109')
        wrong=InstructionPlan((use('adjacency','1.4.109',reader,evidence=E,expected='avasāna'),))
        failed=Coordinator((stage(reader),),instruction_plan=wrong).run(s,lambda *_:self.fail('failed guard reached reader'))
        self.assertFalse(failed.completed);self.assertEqual(failed.state,s)
        self.assertFalse(failed.instruction_trace[0].accepted)
    def test_instruction_reference_pipeline(self):
        reader='6.1.77'; s=state('i',right='a')
        ik=m.pratyahara('i','K').output
        short=m.tapara('i',ik).output
        p=InstructionPlan((use('ik','1.1.71',reader,evidence=E,expected=ik,start='i',marker='K'),
                           use('short','1.1.70',reader,evidence=E,expected=short,sound='i',candidates=Ref('ik'))))
        result=Coordinator((stage(reader),),instruction_plan=p).run(s,lambda s,r:specialized_context(s,evidence=E,samhita=True,boundary='external',protected=False))
        self.assertTrue(result.completed,result.pending)
        self.assertEqual(len(result.trace[0].instruction_receipts),2)
    def test_instruction_option_and_conflict(self):
        s=state('i',right='a');reader='6.1.77'
        q=use('choice','1.1.44',reader,evidence=E,effect='optional',expression=('na','vā'))
        plan=Coordinator((stage(reader,False),),instruction_plan=InstructionPlan((q,)))
        ctx=lambda s,r:specialized_context(s,evidence=E,samhita=True,boundary='external',protected=False)
        self.assertFalse(plan.run(s,ctx).completed)
        skipped=plan.run(s,ctx,choices={(reader,reader):()})
        self.assertTrue(skipped.completed);self.assertEqual(skipped.state,s)
        applied=plan.run(s,ctx,choices={(reader,reader):(0,)})
        self.assertTrue(applied.completed);self.assertEqual(render(applied.state.base),'ya')
        # Actual conflicting candidates, synthetic equal-strength declaration
        # to exercise the mechanism, not a new linguistic precedence claim.
        reader='6.4.113';other='6.4.112'
        st=Stage('conflict',(other,reader),E,True)
        q=use('pair','1.4.2',reader,evidence=E,effect='precedence',other=other,justification=E)
        r=Coordinator((st,),instruction_plan=InstructionPlan((q,))).run(state('dā'),lambda s,r:s.context(evidence=E,tag={'shna_or_abhyasta','kit_ngit_sarvadhatuka','consonant_initial_kit_ngit_sarvadhatuka','not_ghu'}))
        self.assertTrue(r.completed,r.pending)
        self.assertEqual(r.trace[0].defeated,(other,))
        self.assertEqual(r.trace[0].grounds[0].source,'1.4.2')
    def test_deleted_affix_prohibition_gates_actual_reader(self):
        reader='1.1.64';s=state('rāma','am','am')
        q=use('lopa','1.1.63',reader,evidence=E,expected=(),anga_operation=True)
        plan=Coordinator((stage('1.1.61'),stage(reader)),instruction_plan=InstructionPlan((q,)))
        def ctx(s,r):
            if r==reader:self.fail('aṅga prohibition reached candidate')
            return specialized_context(s,evidence=E,licensed=True,mode='luk')
        result=plan.run(s,ctx)
        self.assertFalse(result.completed)
        self.assertTrue(result.state.affix.elided)
        self.assertEqual(result.instruction_trace[0].value,())
        self.assertTrue(result.instruction_trace[0].accepted)
    def test_stale_and_invalid_instruction(self):
        reader='1.1.64'
        p=InstructionPlan((use('hidden','1.1.57',reader,evidence=E,expected=('i',),writer='1.1.3',caused_by_following=True,operation='grade',operates_before=True),))
        result=Coordinator((stage(reader),),instruction_plan=p).run(state('i'),lambda *_:self.fail('missing writer reached reader'))
        self.assertFalse(result.completed);self.assertIn('committed writer',result.pending)
        with self.assertRaises(ValueError):use('bad','1.1.68',reader,evidence=E,reference='राम')
        with self.assertRaises(ValueError):Coordinator((stage('1.1.65'),),instruction_plan=p)
    def test_hidden_asiddhavat_writer_fails_closed(self):
        reader='6.4.26';writer='6.4.25';s=state('daṃś','śap')
        q=use('visibility','6.4.22',reader,evidence=E,expected=False,writer=writer)
        plan=Coordinator((stage(writer),stage(reader)),instruction_plan=InstructionPlan((q,)))
        def ctx(s,r):
            if r==reader:self.fail('hidden writer cannot be rebased onto current surface')
            return s.context(evidence=E,root='दंश्')
        r=plan.run(s,ctx)
        self.assertFalse(r.completed)
        self.assertEqual([x.rule for x in r.trace],[writer])
        self.assertEqual(r.instruction_trace[0].value,False)
    def test_exact_inventory(self):
        with (Path(__file__).resolve().parents[1]/'docs/RUN038_PENDING.tsv').open() as f:
            ids={r['rule_id'] for r in csv.DictReader(f,delimiter='\t')}
        self.assertEqual(ids,RULES)
        from sanskrit_engine.derivation_coordinator import registry,IntegrationError
        self.assertTrue(all(registry()[r][0].module.endswith('instruction_plan_039') for r in ids))
        with self.assertRaises(IntegrationError):stage('1.1.44')
        self.assertEqual(coverage()['instruction_operators'],49)
        self.assertEqual(coverage()['specialized_queries_only'],0)
