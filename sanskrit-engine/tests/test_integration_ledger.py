import sqlite3
import unittest
from sanskrit_engine.registry import Rule, FeatureBundle
from sanskrit_engine import corpus
from sanskrit_engine.trace import Event
from sanskrit_engine.visibility import EditHistory, VisibilityError
from sanskrit_engine.sentence import Word, Role, Frame, analyze, agree
from sanskrit_engine.scheduler import Scheduler, Operation
from sanskrit_engine.rule_scope import Scope, ScopeRegistry, Binding
from sanskrit_engine.paribhasha import Ground
from sanskrit_engine.engine import RuleConflict, UnresolvedOption, RewriteLimit

class CorpusTests(unittest.TestCase):
    def setUp(self):
        self.db = corpus.connect()
        corpus.register_version(self.db,"edition-1","Test fixtures")
        for rid in ("6.1.77","6.1.78"):
            corpus.register_rule(self.db,Rule("edition-1",rid,"fixture","test","test:"+rid))
        self.run = corpus.create_run(self.db,"edition-1","hypothesis")
        corpus.add_word(self.db,self.run,0,"a","a",FeatureBundle(),(1<<63)|1)
        corpus.add_word(self.db,self.run,1,"i","i",FeatureBundle())
    def tearDown(self):
        self.db.close()
    def test_trace_roundtrip_and_rollback(self):
        events = (Event("6.1.77","sub","a","i"),Event("6.1.78","sub","i","y"))
        corpus.save_trace(self.db,self.run,0,events)
        self.assertEqual(corpus.read_trace(self.db,self.run,0),events)
        with self.assertRaises(sqlite3.IntegrityError):
            corpus.save_trace(self.db,self.run,0,(events[0],Event("8.4.1","x","","")))
        self.assertEqual(corpus.read_trace(self.db,self.run,0),events)
    def test_versions_and_scope(self):
        with self.assertRaises(ValueError):
            corpus.register_rule(self.db,Rule("edition-1","6.1.77","changed","test","loc"))
        corpus.register_version(self.db,"edition-2","Unpublished policy")
        for rid in ("6.1.77","6.1.78"):
            corpus.register_rule(self.db,Rule("edition-2",rid,"fixture","test","test:"+rid))
        corpus.add_scope(self.db,"edition-2","6.1.78","6.1.77")
        with self.assertRaises(ValueError):
            corpus.add_scope(self.db,"edition-2","6.1.77","6.1.78")
        with self.assertRaises(sqlite3.IntegrityError):
            corpus.add_scope(self.db,"edition-2","6.1.78","8.4.1")
    def test_mask_and_edges(self):
        self.assertEqual(self.db.execute("SELECT phoneme_mask_u64_hex FROM word_analysis WHERE token=0").fetchone()[0],"8000000000000001")
        with self.assertRaises(ValueError):
            corpus.add_word(self.db,self.run,2,"x","x",FeatureBundle(),1<<64)
        corpus.add_relation(self.db,self.run,0,1,"kartṛ","fixture")
        with self.assertRaises(ValueError):
            corpus.add_relation(self.db,self.run,1,0,"kartṛ","fixture")
        with self.assertRaises(sqlite3.IntegrityError):
            corpus.add_relation(self.db,self.run,0,8,"kartṛ","fixture")

class VisibilityTests(unittest.TestCase):
    def test_insert_delete_and_hidden(self):
        h = EditHistory(("a","b","c"))
        h.edit("8.2.1",1,2,("x","y"))
        self.assertEqual(tuple(t.sound for t in h.view("8.2.1").tokens),("a","b","c"))
        self.assertEqual(tuple(t.sound for t in h.view("8.2.2").tokens),("a","x","y","c"))
        h.edit("8.2.2",2,3,())
        self.assertEqual(tuple(t.sound for t in h.surface()),("a","x","c"))
        self.assertEqual(len(h.view("6.1.1").hidden),2)
    def test_same_rule_disjoint(self):
        h = EditHistory(("a","b","c"))
        h.edit("8.2.1",0,1,("x",))
        h.edit("8.2.1",2,3,("z",))
        self.assertEqual(tuple(t.sound for t in h.surface()),("x","b","z"))
        with self.assertRaises(VisibilityError):
            h.edit("8.2.1",0,1,("q",))

class SentenceTests(unittest.TestCase):
    def test_ambiguity_and_agreement(self):
        f = FeatureBundle(case="nominative",number="singular",gender="masculine")
        words = (Word("a","a",f),Word("b","b",f),Word("gacchati","gam",FeatureBundle()))
        frame = Frame(2,(Role("kartṛ",("nominative",)),),"explicit test frame")
        self.assertEqual(len(analyze(words,frame)),2)
        self.assertTrue(agree(f,f))
        self.assertIsNone(agree(f,FeatureBundle()))
        self.assertFalse(agree(f,FeatureBundle(number="plural")))
        with self.assertRaises(OverflowError):
            analyze(words,frame,limit=1)

class SchedulerTests(unittest.TestCase):
    def test_scope_optional_and_conflict(self):
        scopes = ScopeRegistry((Scope("6.1.1",local=(Binding("context","samhita","6.1.1"),)),))
        op = Operation("6.1.2",lambda s,c: [(0,1,("b",))] if s==("a",) else [],"6.1.1",True)
        engine = Scheduler((op,),scopes=scopes)
        self.assertEqual(engine.run(("a",))[0],("a",))
        with self.assertRaises(UnresolvedOption):
            engine.run(("a",),context={"context":"samhita"})
        out,trace = engine.run(("a",),context={"context":"samhita"},options={"6.1.2":True})
        self.assertEqual(out,("b",))
        self.assertEqual(len(trace),1)
    def test_conflict_and_precedence(self):
        p = lambda s,c: [(0,1,("b",))] if s==("a",) else []
        ops = (Operation("6.1.1",p),Operation("6.1.2",p))
        with self.assertRaises(RuleConflict):
            Scheduler(ops).run(("a",))
        g = Ground("6.1.1","6.1.2","exception","test","fixture")
        self.assertEqual(Scheduler(ops,grounds=(g,)).run(("a",))[0],("b",))
