import unittest
from sanskrit_engine.native_scope_plan import NativeScopePlan,owners
from sanskrit_engine.scope_bindings_028 import ranges
from sanskrit_engine.scope_bindings_029 import scopes
from sanskrit_engine.derivation_coordinator import Coordinator,Stage,State,specialized_context,registry

class NativeScopeTests(unittest.TestCase):
    def test_every_owner_enforces_its_existing_reader_membership(self):
        seen=set()
        for row in (*ranges(),*scopes()):
            p=NativeScopePlan(frozenset((row.rule_id,)))
            readers=[rid for rid in registry() if p.bindings(rid)]
            self.assertTrue(readers,row.rule_id)
            for rid in readers:
                for b in p.bindings(rid):
                    self.assertEqual((b.name,b.value,b.source),(row.name,row.value,row.rule_id))
                self.assertTrue(p.matches(rid,{row.name:row.value}))
                self.assertFalse(p.matches(rid,{}))
            seen.add(row.rule_id)
        self.assertEqual(seen,owners())
        self.assertEqual(len(seen),53)
    def test_actual_stage_scope_gate_and_trace(self):
        p=NativeScopePlan(frozenset(('6.1.72',)))
        self.assertTrue(p.bindings('6.1.77'))
        binding=p.bindings('6.1.77')[0]
        plan=Coordinator((Stage('sandhi',('6.1.77',),'explicit junction',True),),native_scopes=p)
        state=State.from_text('इ',right='अ')
        fn=lambda s,r:specialized_context(s,evidence='junction',samhita=True,boundary='external',protected=False)
        self.assertFalse(plan.run(state,fn).completed)
        self.assertFalse(plan.run(state,fn,scope_facts=lambda *_:{}).completed)
        got=plan.run(state,fn,scope_facts=lambda *_:{binding.name:binding.value})
        self.assertTrue(got.completed,got.pending)
        self.assertEqual(got.trace[0].scope_sources,('6.1.72',))
