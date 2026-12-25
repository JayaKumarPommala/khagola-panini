"""Measure complete proposal scans, including typed guards and outputs.

Not a comparison with full Sanskrit derivation. Run from repository subdir:
PYTHONPATH=. python benchmarks/bench_native_proposals.py
"""
import argparse
import json
import platform
import statistics
from time import perf_counter_ns

from sanskrit_engine import affix_licensing as affix, compound_accent as accent

def measure(fn, inputs, iterations, repeats):
    # Initialize rule data and exercise each path before measuring.
    expected = sum(len(fn(c)) for c in inputs)
    times = []
    for _ in range(repeats):
        count = 0
        start = perf_counter_ns()
        for _ in range(iterations):
            for c in inputs:
                count += len(fn(c))
        times.append((perf_counter_ns() - start) / (iterations * len(inputs)))
        assert count == iterations * expected
    return {"contexts":len(inputs),"iterations":iterations,"repeats":repeats,
            "proposals_per_round":expected,"median_ns_per_context":round(statistics.median(times),1),
            "min_ns_per_context":round(min(times),1),"max_ns_per_context":round(max(times),1)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--iterations",type=int,default=250)
    p.add_argument("--repeats",type=int,default=5)
    args=p.parse_args()
    if min(args.iterations,args.repeats)<1:
        p.error("positive iterations and repeats required")
    a = (
        affix.Context("कलि","saman_seen",case="instrumental",evidence="4.2.8"),
        affix.Context("पति","wife_in_sacrifice",next_affix="ङीप्",evidence="4.1.33"),
        affix.Context("स्तेन","nature_action",case="genitive",evidence="5.1.125"),
        affix.Context("कलि","saman_seen",case="genitive",evidence="negative 4.2.8"),
    )
    b = (
        accent.Compound(accent.Member("पीत",((1,"svarita"),)),
                        accent.Member("अम्बर",((0,"udātta"),)),
                        "bahuvrihi",evidence="6.2.1"),
        accent.Compound(accent.Member("भुवन",((1,"udātta"),)),
                        accent.Member("पति",((0,"udātta"),)),
                        "tatpurusa",relation="lordship",evidence="6.2.20"),
        accent.Compound(accent.Member("सर्व"),
                        accent.Member("शुक्ल",tags=frozenset({"adjective"})),
                        "karmadharaya",relation="quality_totality",evidence="6.2.93"),
        accent.Compound(accent.Member("पीत"),accent.Member("अम्बर"),
                        "bahuvrihi",evidence="unknown lexical accents"),
    )
    result={"python":platform.python_version(),"platform":platform.platform(),
            "affix_rules":len(affix.rules()),"accent_rules":len(accent.rules()),
            "affix":measure(affix.propose,a,args.iterations,args.repeats),
            "accent":measure(accent.propose,b,args.iterations,args.repeats)}
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
