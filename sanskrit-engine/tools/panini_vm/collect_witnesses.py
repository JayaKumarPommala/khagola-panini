"""Build source-aligned, independently repeated witnesses from successful JVM tests."""
import argparse
from pathlib import Path

from sanskrit_engine.catalogue import load
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import witness_data
from sanskrit_engine.pvm_reference import HEADER, normalized, parse_event, successful_events
from sanskrit_engine.tripadi import rule_key

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
p.add_argument("runs", nargs="+", help="Each group: trace1:status1:trace2:status2")
args=p.parse_args()
source={s.id:s.text for s in load()}
excluded=set(HANDLERS)|set(witness_data()[1])
matches=set()
for group in args.runs:
    a,b,c,d=group.split(":")
    matches |= successful_events(a,b)&successful_events(c,d)
best={}
for raw in sorted(matches,key=lambda s:(len(s),s)):
    w=parse_event(raw)
    if w.rule_id in excluded or normalized(w.text)!=normalized(source.get(w.rule_id,"")):
        continue
    best.setdefault(w.rule_id,raw)
args.output.write_text(HEADER+"\n"+"\n".join(best[r] for r in sorted(best,key=rule_key))+"\n",encoding="utf-8")
print(f"{len(best)} distinct new reference witnesses from {len(matches)} repeated events")
