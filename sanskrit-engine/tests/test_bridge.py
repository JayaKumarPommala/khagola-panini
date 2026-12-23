import unittest
from sanskrit_engine import join, corpus, bridge, accent
from sanskrit_engine.phonology import parse

class BridgeTests(unittest.TestCase):
    def test_sandhi_persistence(self):
        db = corpus.connect()
        self.addCleanup(db.close)
        run = bridge.save_sandhi(db,join("deva","indra"))
        trace = corpus.read_trace(db,run,0)
        self.assertEqual(trace[0].rule,"6.1.87")
        self.assertEqual(trace[0].before,"a i")
        with self.assertRaises(ValueError):
            bridge.save_sandhi(db,join("deva","indra",protected=True))
    def test_accent_positions(self):
        db = corpus.connect()
        self.addCleanup(db.close)
        corpus.register_version(db,"v","test")
        run = corpus.create_run(db,"v","test")
        from sanskrit_engine.registry import FeatureBundle
        corpus.add_word(db,run,0,"deva","deva",FeatureBundle())
        accent.save(db,run,0,parse("deva"),(accent.Accent(1,"udātta","test"),))
        self.assertEqual(db.execute("SELECT kind FROM word_accent").fetchone()[0],"udātta")
        with self.assertRaises(ValueError):
            accent.validate(parse("deva"),(accent.Accent(0,"udātta","test"),))

    def test_stop_persistence(self):
        db=corpus.connect()
        self.addCleanup(db.close)
        run=bridge.save_stops(db,"tat","ca",pada_boundary=True,samhita=True)
        self.assertEqual([e.rule for e in corpus.read_trace(db,run,0)],
                         ["8.2.39","8.4.40","8.4.55"])
        self.assertEqual(db.execute("SELECT surface FROM word_analysis WHERE run_id=?",(run,)).fetchone()[0],"tacca")
