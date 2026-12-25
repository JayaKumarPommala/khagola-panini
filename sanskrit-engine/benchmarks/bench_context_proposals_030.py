"""Measure 59-rule proposal scans and bounded metarule calls independently."""
import argparse,csv,json,platform,statistics
from importlib.resources import files
from time import perf_counter_ns
from sanskrit_engine.context_proposals import Context,TAG_FIELDS
from sanskrit_engine.context_proposals_030 import propose,rules
from sanskrit_engine import meta_030 as m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--iterations",type=int,default=100)
    p.add_argument("--repeats",type=int,default=5)
    a=p.parse_args()
    if min(a.iterations,a.repeats)<1:p.error("positive counts required")
    def ctx(raw):
        d=json.loads(raw)
        for k in TAG_FIELDS:d[k]=frozenset(d.get(k,()))
        if "tones" in d:d["tones"]=tuple(d["tones"])
        return Context(**d,evidence="benchmark context")
    inputs=tuple(ctx(x) for r in rules() for x in (r.positive,r.negative))
    meta=(
        lambda:m.conventional_features("पञ्चालाः"),
        lambda:m.conventional_derivation("वरणाः",relationship_attested=False),
        lambda:m.evaluate_yoga_hypothesis(relationship_present=False,usage_attested=True),
        lambda:m.conventional_meaning("राजपुरुष"),
        lambda:m.usage_meaning("अद्य",domain="time"),
        lambda:m.mixed_gender_retention((m.NominalMember("शुक्ल","masculine","शुक्लः"),m.NominalMember("शुक्ल","neuter","शुक्लम्"))),
        lambda:m.neuter_domain("2.4.25",compound_kind="tatpurusha"),
        lambda:m.temporal_licence("present","past",relation="qualifier_to_qualified"),
        lambda:m.repeated_root("लू",governing_rule="3.4.2"),
        lambda:m.coordinated_root(("भुज्","पा","खाद्"),governing_rule="3.4.3"),
        lambda:m.unadi_role_eligible("karman",affix_family="unadi"),
        lambda:m.prokta_subject_use("कठ",text_type="chandas",derivation="prokta"),
        lambda:m.tadraja("अण्",introduced_by="5.3.117"),
    )
    def bench(fn,cases):
        expected=sum(bool(fn(c)) for c in cases)
        ns=[]
        for _ in range(a.repeats):
            n=0;start=perf_counter_ns()
            for _ in range(a.iterations):n+=sum(bool(fn(c)) for c in cases)
            ns.append((perf_counter_ns()-start)/(len(cases)*a.iterations))
            assert n==expected*a.iterations
        return dict(cases=len(cases),nonempty_per_round=expected,median_ns=round(statistics.median(ns),1),minimum_ns=round(min(ns),1),maximum_ns=round(max(ns),1))
    print(json.dumps(dict(python=platform.python_version(),platform=platform.platform(),iterations=a.iterations,repeats=a.repeats,proposal_rows=len(rules()),proposal=bench(propose,inputs),meta=bench(lambda f:f(),meta)),indent=2))
if __name__=="__main__":main()
