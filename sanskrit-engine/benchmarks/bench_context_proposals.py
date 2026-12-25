"""Benchmark bounded-proposal scans, not complete Sanskrit generation."""
import argparse,json,platform,statistics
from time import perf_counter_ns
from sanskrit_engine.context_proposals import Context,propose,rules

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--iterations",type=int,default=250)
    p.add_argument("--repeats",type=int,default=5)
    a=p.parse_args()
    if min(a.iterations,a.repeats)<1:p.error("positive iterations and repeats required")
    tag=frozenset
    samples=(
        Context("गम्",root="गम्",time="present",tag=tag({"verbal_root"}),evidence="present"),
        Context("सह्",root="सह्",reg="vedic",tag=tag({"upapada"}),evidence="Vedic suffix"),
        Context("राम",left="राम",right="हरि",kind="dvandva",ltag=tag({"non_ghi"}),rtag=tag({"ghi"}),evidence="order"),
        Context("ग्राम",rel="each",evidence="repetition"),
        Context("राम",rel="address_distance",tag=tag({"sentence_final"}),evidence="pluta"),
        Context("सङ्ग",left="अङ्गुलि",kind="tatpurusa",evidence="retroflex"),
        Context("गच्छति",particle="यद्",tag=tag({"finite_verb"}),tones=("udatta","anudatta","anudatta"),evidence="retained tone"),
        Context("स्वतवान्",right="पायु",evidence="instructional RU"),
    )
    expected=sum(len(propose(s)) for s in samples)
    times=[]
    for _ in range(a.repeats):
        total=0;start=perf_counter_ns()
        for _ in range(a.iterations):
            total+=sum(len(propose(s)) for s in samples)
        times.append((perf_counter_ns()-start)/(len(samples)*a.iterations))
        assert total==expected*a.iterations
    print(json.dumps({"python":platform.python_version(),"platform":platform.platform(),"rules":len(rules()),
        "contexts":len(samples),"iterations":a.iterations,"repeats":a.repeats,"proposals_per_round":expected,
        "median_ns_per_context":round(statistics.median(times),1),"min_ns_per_context":round(min(times),1),"max_ns_per_context":round(max(times),1)},indent=2))

if __name__=="__main__":main()
