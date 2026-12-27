import unittest
from sanskrit_engine.specialized_adapters import adapters,invoke,stage_context,ORIGINAL_STAGE_RULES
from sanskrit_engine.derivation_coordinator import State,Stage,Coordinator,inspect_rule
from sanskrit_engine.affixes import instruction
from sanskrit_engine.phonology import render

def call(r,*a,**kw):return invoke(r,*a,source_evidence='saved fixture',**kw)
def stage(r):return Stage(r,(r,),'saved local scope',True)

class SpecializedTests(unittest.TestCase):
    def test_registered_queries_and_scope_lookups(self):
        self.assertEqual(len(adapters()),303)
        for rid,a in adapters().items():
            if a.methods[0].startswith('scope_bindings_'):
                with self.subTest(rid=rid):
                    self.assertTrue(call(rid).result.declared)
                    with self.assertRaises(ValueError):call(rid,'1.1.1')
        self.assertTrue(call('1.1.1','ā').rule_reported)
        self.assertFalse(call('1.1.1','e').rule_reported)
        self.assertTrue(call('1.1.2','e').rule_reported)
        self.assertTrue(call('1.1.64',('a','t')).rule_reported)
        with self.assertRaises(ValueError):call('1.1.64',('a','t'),method='positions.upadha')
        with self.assertRaises(ValueError):call('7.1.54')
        with self.assertRaises(ValueError):invoke('1.1.1','ā',source_evidence=' ')
    def test_stage_projections(self):
        cases=[
            ('1.1.46','आम्','',dict(augment=instruction('nuṭ'),license_rule='7.1.54'),'nām'),
            ('1.1.47','पयस्','',dict(augment=instruction('num'),license_rule='7.1.72'),'payans'),
            ('6.1.77','इ','अ',dict(boundary='external',samhita=True,protected=False),'ya'),
            ('6.1.78','ए','अ',dict(boundary='internal',samhita=True,protected=False),'aya'),
            ('6.1.87','अ','इ',dict(boundary='external',samhita=True,protected=False),'e'),
            ('6.1.101','अ','अ',dict(boundary='external',samhita=True,protected=False),'ā'),
            ('8.2.39','तत्','अ',dict(pada_boundary=True,samhita=True),'tada'),
            ('8.2.66','रामस्','',dict(pada_boundary=True,pause=True),'rāmar'),
            ('8.3.15','रामर्','',dict(pada_boundary=True,pause=True,ru_from_final_s=True),'rāmaḥ'),
            ('8.4.1','अर्न','',dict(same_pada=True),'arṇa'),
            ('8.4.2','रान','',dict(same_pada=True),'rāṇa'),
            ('8.4.37','रान्','',dict(same_pada=True),'rān'),
            ('8.4.40','तद्','च',dict(pada_boundary=True,samhita=True),'tajca'),
            ('8.4.55','तद्','क',dict(pada_boundary=True,samhita=True),'tatka'),
        ]
        self.assertEqual({x[0] for x in cases},ORIGINAL_STAGE_RULES)
        for rid,left,right,facts,expected in cases:
            with self.subTest(rule=rid):
                initial=State.from_text(left,right=right)
                r=Coordinator((stage(rid),)).run(initial,lambda s,_:stage_context(s,evidence='source fixture',**facts))
                self.assertTrue(r.completed,r.pending)
                self.assertEqual(render(r.state.base+r.state.right),expected)
                self.assertEqual(r.trace[0].rule,rid)
    def test_stop_sequence_is_not_collapsed(self):
        s=State.from_text('तत्',right='क')
        plan=Coordinator((stage('8.2.39'),stage('8.4.55')))
        r=plan.run(s,lambda s,_:stage_context(s,evidence='explicit word boundary',pada_boundary=True,samhita=True))
        self.assertTrue(r.completed,r.pending)
        self.assertEqual([render(t.after.base) for t in r.trace],['tad','tat'])
        bad=Coordinator((stage('8.4.55'),)).run(s,lambda s,_:stage_context(s,evidence='explicit',pada_boundary=True,samhita=True))
        self.assertFalse(bad.completed)
        self.assertEqual(bad.state,s)
    def test_query_never_silently_marks_stage_complete(self):
        s=State.from_text('राम')
        r=Coordinator((stage('1.1.9'),)).run(s,lambda s,_:stage_context(s,evidence='fixture'))
        self.assertFalse(r.completed)
        self.assertEqual(r.state,s)
        self.assertFalse(r.trace)
        stale=stage_context(State.from_text('अ'),evidence='fixture',same_pada=True)
        r=Coordinator((stage('8.4.1'),)).run(s,lambda *_:stale)
        self.assertFalse(r.completed)
