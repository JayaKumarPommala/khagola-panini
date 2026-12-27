import unittest
from unittest.mock import patch
from dataclasses import replace
from sanskrit_engine.derivation_coordinator import State,Stage,Coordinator,specialized_context,inspect_rule
from sanskrit_engine.semantic_stages import Syntax
from sanskrit_engine.specialized_adapters import SEMANTIC_STAGE_RULES
from sanskrit_engine import karaka, contextual_rules as cr
import test_contextual_native as old

class SemanticIntegrationTests(unittest.TestCase):
    def execute(self,rid,expected,action,**kw):
        s=State.from_text('राम')
        st=Stage('one',(rid,),'existing regression fixture',True)
        context=lambda state,r:specialized_context(state,evidence='existing regression fixture',**kw)
        ev=inspect_rule(rid,context(s,rid))
        self.assertEqual([(e.action,e.value if action!='set_particle' else e.members) for e in ev],[(action,x) for x in expected])
        for i in range(len(ev)):
            choices={('one',rid):(i,)} if len(ev)>1 else {}
            result=Coordinator((st,)).run(s,context,choices=choices)
            self.assertTrue(result.completed,(rid,result.pending))
            self.assertEqual(result.trace[0].rule,rid)
            value=expected[i]
            actual={'set_roles':lambda: '|'.join(result.state.syntax.roles),
                    'set_case':lambda:result.state.syntax.case,
                    'set_particle':lambda:result.state.syntax.particle,
                    'set_number':lambda:result.state.syntax.number,
                    'set_nominal':lambda:'prātipadika' if result.state.syntax.nominal else ''}[action]()
            self.assertEqual(actual,value)
        if len(ev)>1:
            res=Coordinator((st,)).run(s,context)
            self.assertFalse(res.completed);self.assertEqual(res.state,s)
        self.seen.add(rid)

    def test_every_semantic_adapter_against_saved_fixtures(self):
        self.seen=set()
        # Reuse the original rule fixtures, including all alternatives, not a second research corpus.
        def roles(ctx):
            out=cr.contextual_roles(ctx)
            for d in out:
                self.execute(d.rule,['|'.join(x) for x in d.alternatives],'set_roles',context=ctx)
            return out
        def particle(form,relation):
            out=cr.particle_designation(form,relation)
            if out:self.execute(out.rule,[(form,relation)],'set_particle',form=form,relation=relation)
            return out
        def cases(fn,ctx):
            out=fn(ctx)
            ds=(out,) if isinstance(out,karaka.CaseDecision) else (out or ())
            for d in ds:
                ids={o.rules[-1] for o in d.options}
                for rid in ids:self.execute(rid,[o.case for o in d.options if rid in o.rules],'set_case',context=ctx)
            return out
        def prohibition(ctx,*,proposed_rule):
            got=cr.genitive_prohibition(ctx,proposed_rule=proposed_rule)
            if got:
                st=Stage('block',(got.rule,proposed_rule),'qualified genitive exclusion',True)
                s=State.from_text('राम')
                result=Coordinator((st,)).run(s,lambda state,r:specialized_context(state,evidence='fixture',context=ctx,
                    **({'proposed_rule':proposed_rule} if r==got.rule else {})))
                self.assertTrue(result.completed,result.pending)
                self.assertEqual(result.trace[0].defeated,(proposed_rule,))
                self.assertEqual(result.state,s)
                self.seen.add(got.rule)
            return got
        original=old.ContextualNativeTests()
        with patch.multiple(old,contextual_roles=roles,particle_designation=particle,
                            specific_cases=lambda ctx:cases(cr.specific_cases,ctx),
                            particle_case=lambda ctx:cases(cr.particle_case,ctx),genitive_prohibition=prohibition):
            original.test_karaka_positive_and_near_miss()
            original.test_particle_conditions()
            original.test_particle_case()
            original.test_special_cases()
            original.test_prohibitions()
        for kind,(role,rid) in karaka.FACT_RULES.items():
            self.execute(rid,[role],'set_roles',facts=(karaka.Fact(kind,'saved judgment'),))
        for role,(case,rid) in karaka.ORDINARY_CASE.items():
            self.execute(rid,[case],'set_case',role=role,expressed=False,construction='ordinary')
        self.execute('2.3.12',['accusative','dative'],'set_case',role='karman',expressed=False,construction='motion_destination')
        self.execute('2.3.46',['nominative'],'set_case',role='kartṛ',expressed=True,construction='ordinary',stem_only=True)
        for construction,(case,rules) in karaka.SPECIAL.items():
            self.execute(rules[-1],[case],'set_case',construction=construction)
        self.execute('2.3.16',['dative'],'set_case',governor='namaḥ',licensed=True)
        self.execute('2.3.23',['instrumental'],'set_case',explicit_hetu_word=False,pronoun=False)
        self.execute('2.3.26',['genitive','instrumental'],'set_case',explicit_hetu_word=True,pronoun=True)
        self.execute('2.3.27',['instrumental'],'set_case',explicit_hetu_word=True,pronoun=True)
        self.execute('1.4.52',['karman'],'set_roles',participant='original_agent',root_class='motion')
        self.execute('1.4.55',['hetu|kartṛ'],'set_roles',participant='instigator',root_class='motion')
        self.execute('1.2.45',['prātipadika'],'set_nominal',meaningful=True,is_dhatu=False,is_affix=False)
        self.execute('1.2.46',['prātipadika'],'set_nominal',meaningful=True,is_dhatu=False,is_affix=False,derived_as='kṛt')
        self.execute('1.4.21',['plural'],'set_number',count=3,literal_number=True)
        self.execute('1.4.22',['dual'],'set_number',count=2,literal_number=True)
        self.execute('1.4.22',['singular'],'set_number',count=1,literal_number=True)
        self.seen.add('4.1.2') # all seven case / three number slots asserted below
        self.assertEqual(self.seen,SEMANTIC_STAGE_RULES)

    def test_role_case_number_sup_composition(self):
        from sanskrit_engine.meta_028 import SUP,CASES,NUMBERS
        for i,case in enumerate(CASES):
            for j,num in enumerate(NUMBERS):
                s=State.from_text('राम',syntax=Syntax(case=case,number=num,nominal=True))
                r=Coordinator((Stage('sup',('4.1.2',),'saved inventory',True),)).run(s,
                    lambda state,r:specialized_context(state,evidence='fixture'))
                self.assertTrue(r.completed,r.pending)
                self.assertEqual(r.state.affix.name,SUP[i][j])
        plan=Coordinator(tuple(Stage(r,(r,),'explicit participant',True) for r in
            ('1.2.45','1.4.49','1.4.22','2.3.2','4.1.2')))
        contexts={'1.2.45':dict(meaningful=True,is_dhatu=False,is_affix=False),
                  '1.4.49':dict(facts=(karaka.Fact('most_desired_object','object of action'),)),
                  '1.4.22':dict(count=1,literal_number=True),
                  '2.3.2':dict(expressed=False,construction='ordinary'),'4.1.2':{}}
        res=plan.run(State.from_text('राम'),lambda s,r:specialized_context(s,evidence='fixture',**contexts[r]))
        self.assertTrue(res.completed,res.pending)
        self.assertEqual(res.state.affix.name,'अम्')
        self.assertEqual(res.state.syntax, Syntax(('karman',),'accusative',(),'singular',True))
        # Committed role cannot be overridden by an unrelated case request.
        bad=Coordinator((Stage('bad',('2.3.18',),'fixture',True),)).run(res.state,
            lambda s,r:specialized_context(s,evidence='fixture',role='kartṛ',expressed=False,construction='ordinary'))
        self.assertFalse(bad.completed)
        self.assertEqual(bad.state,res.state)
