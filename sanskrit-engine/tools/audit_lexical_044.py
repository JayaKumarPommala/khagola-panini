"""Native-only finite execution matrix, including explicit unsupported cells."""
import argparse, csv, itertools, json, time
from collections import Counter, defaultdict
from sanskrit_engine import root_inventory,grammar_inventory,RootRef,LexicalTinanta,derive_prakriya,qualify_root
from sanskrit_engine.lexical_044 import qualify_lexeme
from sanskrit_engine.tense_043 import KNOWN

def audit(path):
    inv=grammar_inventory();las=inv['Lakara'];stats=Counter();gana=Counter();source=Counter();coverage=defaultdict(set);rows=[];start=time.monotonic()
    for e in root_inventory().values():
        if e.gap:
            rows.append([e.code,e.gana,'gap','','','','','','','','',*[0]*len(las),0,0]);continue
        x=qualify_lexeme(e.code);q=qualify_root(e.code);source[x.source_kind]+=1;counts=Counter();ref=RootRef(e.code)
        for la,p,n,pada,prayoga in itertools.product(las,inv['Purusha'],inv['Vacana'],inv['DhatuPada'],inv['Prayoga']):
            d=derive_prakriya(LexicalTinanta(ref,la,p,n,pada,prayoga,chandasi=la=='Let'))
            stats[la,prayoga,d.status]+=1
            if d.completed:
                assert d.output and d.steps
                counts[la]+=1;gana[e.gana,la]+=1;coverage[la].add(e.code)
            else:assert d.output is None
        done=sum(counts.values())
        rows.append([e.code,e.gana,x.source_kind,e.upadesa,x.canonical_root or '',','.join(x.source_padas),x.general_settva,x.transitivity,
                     q.status,','.join(x.possible_same_instruction),'; '.join(x.blockers),*[counts[l] for l in las],done,len(las)*54-done])
    if path:
        with open(path,'w',encoding='utf8',newline='') as f:
            w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['code','gana','source','upadesa','canonical','source_padas','general_settva','karma','native_profile','same_instruction_ids','lexical_blockers',*las,'complete','not_complete']);w.writerows(rows)
    result={'cells':sum(stats.values()),'complete':sum(n for (l,p,s),n in stats.items() if s=='complete'),
            'source':dict(source),'distinct_roots':len(set().union(*coverage.values())),
            'lakara':{l:{'complete':sum(n for (ll,p,s),n in stats.items() if ll==l and s=='complete'),'roots':len(coverage[l]),
                         'prayoga':{p:stats[l,p,'complete'] for p in inv['Prayoga']}} for l in las},
            'gana':{g:{l:gana[g,l] for l in las} for g in sorted({e.gana for e in root_inventory().values()})},
            'seconds':round(time.monotonic()-start,2)}
    assert result['cells']==3198*11*54
    assert result['distinct_roots']==len(KNOWN)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ledger');a=p.parse_args();print(json.dumps(audit(a.ledger),indent=2))
