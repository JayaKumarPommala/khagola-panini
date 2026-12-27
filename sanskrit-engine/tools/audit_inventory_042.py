"""Compile the finite cross-product; optionally write an exact per-root ledger."""
import argparse,csv,itertools,json,time
from collections import Counter
from sanskrit_engine.inventory_042 import root_inventory,grammar_inventory
from sanskrit_engine.grammar_042 import RootRef,LexicalTinanta,compile_request
from sanskrit_engine.lexical_native_042 import ACTIVE,MIDDLE,THEMATIC,derive_lexical

def audit(ledger=None):
    roots=root_inventory();inv=grammar_inventory();compiled=Counter();native=Counter();start=time.monotonic();rows=[]
    known=set(ACTIVE)|set(MIDDLE)|set(THEMATIC)
    for entry in roots.values():
        if entry.gap:
            rows.append((entry.code,entry.source,'gap',0,0,0,0));continue
        ref=RootRef(entry.code);count=passed=unsupported=0
        for la,person,num,pada,prayoga in itertools.product(inv['Lakara'],inv['Purusha'],inv['Vacana'],inv['DhatuPada'],inv['Prayoga']):
            q=LexicalTinanta(ref,la,person,num,pada,prayoga,chandasi=la=='Let')
            req=compile_request(q)
            assert req['args']['dhatu']['Mula']['aupadeshika']==entry.upadesa
            compiled[entry.source]+=1;count+=1
            if entry.code in known and prayoga=='Kartari':
                result=derive_lexical(q)
                native[result.status]+=1
                if result.completed:passed+=1
                else:unsupported+=1
        rows.append((entry.code,entry.source,'root',count,passed,unsupported,count-passed))
    if ledger:
        with open(ledger,'w',encoding='utf8',newline='') as f:
            w=csv.writer(f,delimiter='\t',lineterminator='\n')
            w.writerow(('root_code','source','kind','compiled_requests','native_complete','native_attempted_unsupported','not_native_complete'))
            w.writerows(rows)
    return {'compiled':dict(compiled),'native_active_matrix':dict(native),
            'native_root_ids':len(known),'seconds':round(time.monotonic()-start,2)}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ledger');a=p.parse_args()
    print(json.dumps(audit(a.ledger),sort_keys=True))
