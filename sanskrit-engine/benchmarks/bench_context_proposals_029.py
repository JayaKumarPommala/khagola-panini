"""Measure local proposal scanning and explicit scope lookup, not full grammar."""
import argparse,json,platform,statistics
from time import perf_counter_ns
from sanskrit_engine.context_proposals import Context
from sanskrit_engine.context_proposals_029 import propose,rules
from sanskrit_engine.scope_bindings_029 import inherited,scopes

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations",type=int,default=250)
    parser.add_argument("--repeats",type=int,default=5)
    a=parser.parse_args()
    if min(a.iterations,a.repeats)<1:parser.error("positive counts required")
    def c(stem,**kw):
        return Context(stem,evidence="benchmark explicit context",**kw)
    inputs=(
        c("गोणी",tag=frozenset({"taddhita_luk","upasarjana"}),rel="purchased"),
        c("मा",right="छत्र",tag=frozenset({"pada_final","samhita"})),
        c("दधि",number="dual",reg="vedic"),
        c("ज्वर्",root="ज्वर्",tag=frozenset({"kvip_nasal_or_jhal_kit_ngit"})),
        c("रामः",right="करोति"),
        c("विस्तर",root="स्तृ",prefix="वि",rel="seat"),
        c("वप्",root="वप्",a="लुङ्",reg="vedic",particle="मा",tag=frozenset({"attested_augmented_mantra"})),
        c("आश्रावय",tag=frozenset({"agnidhra_priest_command"})),
    )
    scope_inputs=("1.4.25","2.2.38","2.3.6","3.2.85","4.3.168","5.1.79","5.4.69","8.1.17")
    def bench(fn,cases):
        expected=sum(len(fn(c)) for c in cases)
        ns=[]
        for _ in range(a.repeats):
            n=0;start=perf_counter_ns()
            for _ in range(a.iterations):n+=sum(len(fn(c)) for c in cases)
            ns.append((perf_counter_ns()-start)/(len(cases)*a.iterations))
            assert n==expected*a.iterations
        return dict(cases=len(cases),results_per_round=expected,median_ns=round(statistics.median(ns),1),minimum_ns=round(min(ns),1),maximum_ns=round(max(ns),1))
    print(json.dumps(dict(python=platform.python_version(),platform=platform.platform(),iterations=a.iterations,repeats=a.repeats,proposal_rows=len(rules()),scope_rows=len(scopes()),proposal=bench(propose,inputs),scope=bench(inherited,scope_inputs)),indent=2))
if __name__=="__main__":main()
