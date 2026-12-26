import os
from pathlib import Path
import tempfile
import unittest
from sanskrit_engine.catalogue import coverage, load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.pvm_reference import ENV, normalized, parse_event, replay, successful_events, witness_data
from sanskrit_engine.reference_backend import witness_data as vidyut_witnesses

class PVMReferenceTests(unittest.TestCase):
    def test_exact_source_alignment_and_distinct_reference(self):
        w=witness_data()
        catalogue={s.id:s.text for s in load()}
        self.assertEqual(len(w),104)
        self.assertEqual(len(set(w)&set(HANDLERS)),104)
        self.assertTrue(all(HANDLERS[r].startswith(("native_031.","native_032.","native_033.","native_034.")) for r in set(w)&set(HANDLERS)))
        self.assertFalse(set(w)&set(vidyut_witnesses()[1]))
        self.assertEqual(coverage()["reference_pvm_rules"],len(w))
        for rid,row in w.items():
            with self.subTest(rid=rid):
                self.assertEqual(normalized(catalogue[rid]),normalized(row.text))
                self.assertNotEqual(row.before,row.after)
                self.assertEqual(parse_event(row.raw),row)

    def test_failed_invocation_excluded(self):
        event=next(iter(witness_data().values()))
        with tempfile.TemporaryDirectory() as d:
            trace=Path(d)/"trace.tsv"
            statuses=Path(d)/"tests.tsv"
            trace.write_text(event.raw+"\n",encoding="utf-8")
            statuses.write_text(event.test+"\tSUCCESSFUL\n"+event.test+"\tFAILED\n",encoding="utf-8")
            self.assertEqual(successful_events(trace,statuses),set())
            statuses.write_text(event.test+"\tSUCCESSFUL\n",encoding="utf-8")
            self.assertEqual(successful_events(trace,statuses),{event.raw})

    @unittest.skipUnless(os.environ.get(ENV), "configure pinned JVM reference to replay")
    def test_live_replay(self):
        self.assertEqual(replay()["rules"],len(witness_data()))
