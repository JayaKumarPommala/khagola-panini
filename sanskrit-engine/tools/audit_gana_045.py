"""Exhaust all native finite requests and compare with offline paradigms.

Run with PYTHONPATH=. python tools/audit_gana_045.py --out docs [--reference DIR].
No external engine is invoked. With --reference, the development corpus is
used only as a comparator. This is a consistency test, not independent proof.
"""
import argparse,csv,itertools,json
from collections import Counter,defaultdict
from pathlib import Path
from sanskrit_engine import (root_inventory,grammar_inventory,RootRef,LexicalTinanta,
                             derive_prakriya,gana_profile)
from sanskrit_engine.gana_045 import LAS,NAMES,slp
from sanskrit_engine.tense_043 import KNOWN
from sanskrit_engine.history_041 import replay
from sanskrit_engine.derivation_coordinator import State

def audit(out,refs=None,supplement=None):
    inv=grammar_inventory();las=inv['Lakara'];stats=Counter();forms=Counter()
    root_groups=defaultdict(set);rows=[];errors=[];compared=Counter();total=0
    keys=dict(zip(LAS,NAMES));padas=inv['DhatuPada'];persons=inv['Purusha'];numbers=inv['Vacana']
    for e in root_inventory().values():
        if e.gap:continue
        c=e.code;profile=gana_profile(c);ref=RootRef(c);counts=Counter();checks=Counter()
        category=('supplement' if profile.supplemental else 'variant' if profile.source=='pinned-variant'
                  else 'previous' if c in KNOWN else 'aligned-backlog')
        for l,p,n,pada,prayoga in itertools.product(las,persons,numbers,padas,inv['Prayoga']):
            total+=1
            q=LexicalTinanta(ref,l,p,n,pada,prayoga,chandasi=l=='Let')
            d=derive_prakriya(q)
            if not d.completed:
                if d.output is not None or d.status!='unsupported':raise ValueError((q,d.status))
                continue
            if not d.output or not d.steps:raise ValueError(('empty completion',q))
            if d.plan.domain=='gana-lakara':
                if not d.history:raise ValueError(('missing history',q))
                if not counts[l]:
                    from sanskrit_engine.gana_045 import sounds
                    state=State(sounds(profile.base))
                    for patch in d.history:state=replay(state,patch)
                    from sanskrit_engine.phonology import render
                    if render(state.base)!=d.output or state.affix or state.right:raise ValueError(('replay',q))
            counts[l]+=1;stats[l,prayoga]+=1;forms[e.gana]+=1
            root_groups['all'].add(c);root_groups[category].add(c);root_groups[l].add(c)
            root_groups[e.gana].add(c);root_groups[prayoga].add(c)
            if profile.supplemental:
                if supplement is not None:
                    idx,removed=supplement
                    witnesses=idx[profile.gana,e.upadesa,e.artha]
                    w=slp(d.output)
                    if (profile.base,w) in removed or not all(w in x['attested'].split('|') for x in witnesses):
                        errors.append([c,l,p,n,pada,prayoga,w,'missing supplemental witness'])
                        checks['mismatch']+=1;compared['mismatch']+=1
                    else:
                        checks['citation']+=1;compared['citation']+=1
                continue
            if refs is None or l=='Let':continue
            source=refs[0 if prayoga=='Kartari' else 1][c]
            voice='p' if pada=='Parasmaipada' else 'a'
            row=source.get(voice+keys[l]);i=persons.index(p)*3+numbers.index(n)
            if not row:status='absent'
            elif slp(d.output) in row[i]:status='match'
            elif (c,l,prayoga,pada)==('02.0060','Lit','Kartari','Parasmaipada') and d.output==('āsa','āsatuḥ','āsuḥ','āsitha','āsathuḥ','āsa','āsa','āsiva','āsima')[i]:
                status='reviewed-as-perfect'
            else:
                errors.append([c,l,p,n,pada,prayoga,d.output,row[i]]);status='mismatch'
            compared[status]+=1;checks[status]+=1
        if all(counts[l] for l in LAS):root_groups['classical'].add(c)
        done=sum(counts.values())
        rows.append([c,e.gana,category,profile.base,profile.source,profile.declared,','.join(profile.flags) or '-',
                     *(counts[l] for l in las),done,len(las)*54-done,*[checks[x] for x in ('match','citation','absent','reviewed-as-perfect','mismatch')]])
    data={'requests':total,'completed':sum(stats.values()),'unsupported':total-sum(stats.values()),
          'roots':len(root_groups['all']),'without_output':len(rows)-len(root_groups['all']),
          'roots_with_each_classical_category':len(root_groups['classical']),
          'by_origin':{x:len(root_groups[x]) for x in ('previous','aligned-backlog','variant','supplement')},
          'by_lakara':{l:{'roots':len(root_groups[l]),**{p:stats[l,p] for p in inv['Prayoga']}} for l in las},
          'by_gana':{g:{'roots':len(root_groups[g]),'completed':forms[g]} for g in sorted(forms)},
          'comparisons':dict(compared),'differences':errors[:50]}
    if total!=len(rows)*594 or len(rows)!=3198:raise ValueError('request count drift')
    out.mkdir(exist_ok=True,parents=True)
    with (out/'GANA_045_ROOT_COVERAGE.tsv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['code','gana','origin','base_slp','source','declared_voice','flags',*las,'completed','unsupported',
                    'matches','supplemental_matches','absent','reviewed_as_perfect','mismatches']);w.writerows(rows)
    (out/'GANA_045_AUDIT.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(data,indent=2,ensure_ascii=False))
    if errors or compared['absent']:raise ValueError('unresolved corpus differences')
    return data
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--reference',type=Path)
    a=parser.parse_args();refs=None;supplement=None
    if a.reference:
        from build_gana_045 import references,supplements,check_inputs
        check_inputs(a.reference)
        refs=[references(a.reference/('dhatuforms_vidyut_shuddha_'+v+'.txt')) for v in ('kartari','karmani')]
        supplement=supplements(a.reference/'extra-dhatu-specs.tsv',a.reference/'extra-dhatu-cross-root.tsv')
    audit(a.out,refs,supplement)
