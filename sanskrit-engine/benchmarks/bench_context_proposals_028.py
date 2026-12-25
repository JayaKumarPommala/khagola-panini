"""Measure local proposal scanning and explicit scope lookup, not full grammar."""
import argparse,json,platform,statistics
from time import perf_counter_ns
from sanskrit_engine.context_proposals import Context
from sanskrit_engine.context_proposals_028 import propose,rules
from sanskrit_engine.scope_bindings_028 import inherited,ranges

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations",type=int,default=250)
    parser.add_argument("--repeats",type=int,default=5)
    a=parser.parse_args()
    if min(a.iterations,a.repeats)<1:parser.error("positive counts required")
    def c(stem,**kw):
        return Context(stem,evidence="benchmark explicit context",**kw)
    inputs=(
        c("तु",root="तुज्",tag=frozenset({"abhyasa"})),
        c("राम",right="ओम्",tag=frozenset({"samhita"})),
        c("विश्व",right="वसु"),
        c("दंश्",root="दंश्",a="शप्"),
        c("पच्",root="पच्",tag=frozenset({"verbal_root","ghit_or_nyat"})),
        c("वन",ltag=frozenset({"plant_with_natva_trigger"})),
        c("राम",tones=("udatta","anudatta"),tag=frozenset({"accent_sequence"})),
        c("देवे",right="अग्नि",reg="vedic",tag=frozenset({"within_half_verse"})),
    )
    scope_inputs=("1.4.90","2.1.64","3.2.150","4.4.50","6.1.95","6.3.17","7.3.12","8.3.65")
    def bench(fn,cases):
        expected=sum(len(fn(c)) for c in cases)
        ns=[]
        for _ in range(a.repeats):
            n=0;start=perf_counter_ns()
            for _ in range(a.iterations):n+=sum(len(fn(c)) for c in cases)
            ns.append((perf_counter_ns()-start)/(len(cases)*a.iterations))
            assert n==expected*a.iterations
        return dict(cases=len(cases),results_per_round=expected,median_ns=round(statistics.median(ns),1),minimum_ns=round(min(ns),1),maximum_ns=round(max(ns),1))
    print(json.dumps(dict(python=platform.python_version(),platform=platform.platform(),iterations=a.iterations,repeats=a.repeats,proposal_rows=len(rules()),scope_rows=len(ranges()),proposal=bench(propose,inputs),scope=bench(inherited,scope_inputs)),indent=2))
if __name__=="__main__":main()
