"""Execute every unprefixed, non-derived root cell for six tenses + conditional."""
import argparse,csv,itertools,json,time
from collections import Counter, defaultdict
from sanskrit_engine import root_inventory,grammar_inventory,RootRef,LexicalTinanta,derive_prakriya,qualify_root
from sanskrit_engine.tense_043 import CORE
LA=CORE+('Lrn',)

def audit(ledger=None):
    roots=root_inventory();inv=grammar_inventory();summary=Counter();gana=Counter();coverage=defaultdict(set);rows=[];start=time.monotonic()
    for e in roots.values():
        counts=Counter()
        if e.gap:
            rows.append([e.code,e.gana,'gap','','','','',*[0]*len(LA),0,0]);continue
        q=qualify_root(e.code);ref=RootRef(e.code)
        for la,p,n,pada,prayoga in itertools.product(LA,inv['Purusha'],inv['Vacana'],inv['DhatuPada'],inv['Prayoga']):
            d=derive_prakriya(LexicalTinanta(ref,la,p,n,pada,prayoga))
            summary[la,prayoga,d.status]+=1
            if d.completed:
                assert d.output and d.steps
                counts[la]+=1;gana[e.gana,la]+=1;coverage[la].add(e.code)
            else:assert d.output is None
        done=sum(counts.values())
        rows.append([e.code,e.gana,'root',q.status,','.join(q.native_padas),q.simple_future_it,q.periphrastic_future_it,
                    *[counts[l] for l in LA],done,len(LA)*54-done])
    if ledger:
        with open(ledger,'w',encoding='utf8',newline='') as f:
            w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['code','gana','kind','profile','padas','simple_it','periphrastic_it',*LA,'complete','not_complete']);w.writerows(rows)
    return {'cells':sum(summary.values()),'complete':sum(n for (l,p,s),n in summary.items() if s=='complete'),
            'lakara':{l:{'complete':sum(n for (ll,p,s),n in summary.items() if ll==l and s=='complete'),'roots':len(coverage[l]),
                         'prayoga':{p:summary[l,p,'complete'] for p in inv['Prayoga']}} for l in LA},
            'gana':{g:{l:gana[g,l] for l in LA} for g in sorted({e.gana for e in roots.values()})},
            'distinct_roots':len(set.union(*coverage.values())),'seconds':round(time.monotonic()-start,2)}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ledger');a=p.parse_args();print(json.dumps(audit(a.ledger),indent=2))
