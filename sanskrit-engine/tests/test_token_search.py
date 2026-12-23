import unittest
import sqlite3
from sanskrit_engine import token_search as s

class SearchTests(unittest.TestCase):
    def test_exact_rebuild_and_limit(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        s.install(db)
        s.put(db,"w","1",0,"rama")
        s.put(db,"w","1",1,"rAma")
        self.assertEqual(s.find(db,"rama"),[("w","1",0,"rama")])
        s.rebuild(db)
        self.assertEqual(s.find(db,"rAma"),[("w","1",1,"rAma")])
        self.assertEqual(len(s.encode("a"*16384)),32768)
        with self.assertRaises(ValueError):
            s.put(db,"w","1",2,"a"*16385)
        with self.assertRaises(ValueError):
            s.find(db,"a"*16385)
