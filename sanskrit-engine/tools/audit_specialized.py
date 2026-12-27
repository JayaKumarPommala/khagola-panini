"""Replay existing native regression inputs through every specialized dispatch.

No new linguistic evidence is inferred. The audit distinguishes exact native
rule citations, scope declarations and equivalent native results without a
rule-specific citation. One replay can be shared across IDs, not a positive
semantic test for every ID.
"""
import csv
import inspect
import sys
import unittest
from collections import defaultdict
from importlib import import_module
from pathlib import Path
from sanskrit_engine.specialized_adapters import adapters,invoke,STAGE_RULES,ScopeResult
from sanskrit_engine.instruction_plan_039 import RULES as INSTRUCTION_RULES
from sanskrit_engine.native_scope_plan import owners

def main():
    paths={m for a in adapters().values() for m in a.methods}
    codes={}
    for path in paths:
        module,name=path.split('.')
        fn=getattr(import_module('sanskrit_engine.'+module),name)
        codes[fn.__code__]=(path,inspect.signature(fn))
    samples=defaultdict(dict)
    suite=unittest.defaultTestLoader.discover('tests')
    def collect(frame,event,value):
        if event!='return' or frame.f_code not in codes or value is None:return
        path,sig=codes[frame.f_code]
        args=[];kwargs={}
        for name,p in sig.parameters.items():
            if name not in frame.f_locals:return
            val=frame.f_locals[name]
            if p.kind==p.VAR_KEYWORD:kwargs.update(val)
            elif p.kind==p.VAR_POSITIONAL:args.extend(val)
            elif p.kind==p.KEYWORD_ONLY:kwargs[name]=val
            else:args.append(val)
        key=repr((args,kwargs))
        if len(samples[path])<400:samples[path].setdefault(key,(args,kwargs,value))
    sys.setprofile(collect)
    try:result=unittest.TextTestRunner(stream=sys.stderr).run(suite)
    finally:sys.setprofile(None)
    if not result.wasSuccessful():raise SystemExit(1)
    rows=[]
    for rid,a in adapters().items():
        for method in a.methods:
            best='not_replayed'
            count=0
            if method.startswith('scope_bindings_'):
                got=invoke(rid,source_evidence='frozen scope ledger',method=method)
                assert isinstance(got.result,ScopeResult) and got.result.declared
                best='scope_declaration';count=1
            else:
                for args,kwargs,expected in samples[method].values():
                    try:got=invoke(rid,*args,source_evidence='existing regression input',method=method,**kwargs)
                    except (ValueError,TypeError):continue
                    if got.result!=expected:continue
                    count+=1
                    best='native_rule_cited' if got.rule_reported or best=='native_rule_cited' else 'native_result_equal'
            rows.append((rid,method,'state_projection' if rid in STAGE_RULES else 'reader_bound_instruction_operator' if rid in INSTRUCTION_RULES else 'scope_guard' if rid in owners() else 'typed_query',best,count))
    out=Path(sys.argv[1] if len(sys.argv)>1 else 'docs/SPECIALIZED_ADAPTER_AUDIT.tsv')
    with out.open('w',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(('rule_id','method','integration_mode','replay_status','matching_replays'));w.writerows(rows)
    from collections import Counter
    print(Counter(row[3] for row in rows))
    print('unique IDs',len({r[0] for r in rows}),'method rows',len(rows))
    if any(r[3]=='not_replayed' for r in rows):raise SystemExit(2)
if __name__=='__main__':main()
