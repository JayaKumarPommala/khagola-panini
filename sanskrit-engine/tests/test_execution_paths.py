import unittest
from sanskrit_engine.engine import (Proposal, Policy, derive, alternatives,
                                    RuleConflict, RewriteLimit, apply)
from sanskrit_engine.paribhasha import ScopedPrecedence
from sanskrit_engine.scheduler import Scheduler, Operation

class ExecutionPaths(unittest.TestCase):
    def test_insert_delete(self):
        def propose(t):
            if t == ("a",): yield Proposal("insert",1,1,("b",))
            if t == ("a","b"): yield Proposal("delete",0,1,())
        out, trace = derive(("a",),propose,Policy())
        self.assertEqual(out,("b",))
        self.assertEqual(len(trace),2)
        self.assertEqual(apply((),Proposal("insert",0,0,("a",))).after,("a",))
        with self.assertRaises(ValueError):
            apply((),Proposal("empty",0,0,()))
    def test_boundary_conflict(self):
        a,b=Proposal("a",1,1,("x",)),Proposal("b",0,1,("y",))
        with self.assertRaises(RuleConflict):
            Policy().resolve((a,b),1)
        self.assertEqual(Policy((("b","a"),)).resolve((a,b),1),b)
        self.assertEqual(ScopedPrecedence().resolve((a,),1)[0],a)
    def test_optional_paths_and_limit(self):
        p=lambda t: [Proposal("6.1.1",0,1,("b",),True)] if t==("a",) else []
        paths=alternatives(("a",),p,Policy())
        self.assertEqual({r.output for r in paths},{("a",),("b",)})
        with self.assertRaises(RewriteLimit):
            alternatives(("a",),p,Policy(),max_branches=1)
        s=Scheduler((Operation("6.1.1",lambda t,c: [(0,1,("b",))] if t==("a",) else [],optional=True),))
        self.assertEqual(len(s.alternatives(("a",))),2)

class PolicyPersistence(unittest.TestCase):
    def test_curated_policy_roundtrip(self):
        from sanskrit_engine import corpus, seed
        from sanskrit_engine.rule_scope import Scope, Binding, ScopeError
        from sanskrit_engine.paribhasha import Ground
        db = corpus.connect()
        self.addCleanup(db.close)
        seed.install_vowel_policy(db)
        seed.install_vowel_policy(db)
        scopes = corpus.load_scopes(db,seed.VERSION)
        self.assertTrue(scopes.matches("6.1.78",{"context":"samhita","following":"ac"}))
        self.assertFalse(scopes.matches("6.1.78",{"context":"samhita"}))
        self.assertEqual(corpus.load_grounds(db,seed.VERSION)[0].winner,"6.1.101")
        with self.assertRaises(ScopeError):
            corpus.set_scope(db,seed.VERSION,Scope("6.1.72",("6.1.78",)))
        self.assertTrue(corpus.load_scopes(db,seed.VERSION).matches(
            "6.1.78",{"context":"samhita","following":"ac"}))
        with self.assertRaises(RuleConflict):
            corpus.add_ground(db,seed.VERSION,Ground("6.1.77","6.1.101","test","6.1.77","cycle"))

class VersionFreeze(unittest.TestCase):
    def test_policy_frozen_after_use(self):
        from sanskrit_engine import corpus, seed
        from sanskrit_engine.registry import Rule
        from sanskrit_engine.rule_scope import Scope
        db=corpus.connect()
        self.addCleanup(db.close)
        seed.install_vowel_policy(db)
        corpus.create_run(db,seed.VERSION,"test")
        seed.install_vowel_policy(db)
        with self.assertRaises(ValueError):
            corpus.register_rule(db,Rule(seed.VERSION,"1.1.1","fixture","test","test"))
        with self.assertRaises(ValueError):
            corpus.set_scope(db,seed.VERSION,Scope("6.1.77"))
