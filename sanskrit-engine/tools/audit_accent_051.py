"""Score predicted accent with the gold *morphological* analysis fixed."""
import json
import sys
from pathlib import Path
from collections import Counter,defaultdict
from sanskrit_engine import LexicalTinanta,RootRef
from sanskrit_engine.gana_045 import P,A,gana_profile,stem,sounds,augment,PAST
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.phonology import VOWELS
from sanskrit_engine.rigveda_047 import candidates,index
from sanskrit_engine.accent_050 import ClauseContext,predict,environment,review_vedic_accent
from sanskrit_engine import derive_vedic_passage
import csv


from audit_accent_050 import analysis, match_word, syntax_for
from dependency_051 import dependencies, refine


def align(padas,verbs,annotations,ud):
    items = analysis(annotations)
    passages = {}
    finite = {}
    agents = set()
    compounds = set()
    with verbs.open(encoding='utf8') as stream:
        for line in stream:
            row = line.rstrip().split('#')
            if len(row)==20 and row[14]=='VERB' and row[18] in ('1','2','3'):
                finite[row[12]] = row[7]
                if row[9] and row[10]:
                    compounds.add(row[12])
                if row[19]=='periphrast. future':
                    agents.add(row[12])
    contexts = {}
    previous = None
    with padas.open(encoding='utf8') as stream:
        for line in stream:
            row = line.rstrip().split('\t')
            if len(row)!=8:
                continue
            prev,previous = previous,row
            words = row[4].split()
            ids = row[7].split()

            for i,t in enumerate(ids):
                if t in finite:
                    # A compound may be one surface word with several IDs.
                    # Anchor the finite word unambiguously, never by tone.
                    locations = [j for j,w in enumerate(words) if match_word(w,finite[t])]
                    if len(locations)==1:
                        position = locations[0]
                    elif len(words)==len(ids) and i in locations:
                        position = i
                    else:
                        continue
                    key = ('.'.join(row[:3]),t)
                    if key in contexts:
                        contexts[key] = None
                        continue
                    syntax = syntax_for(prev,row,ids,i,position,finite,items)
                    # The neighbouring tag may represent a nominal agent in
                    # -tā, an ADP, or a compound constituent. Require an
                    # actual finite surface in the immediately previous slot.
                    prior = ids[i-1] if i and position else None
                    adjacent = (prior in finite and prior not in agents
                                and words[position-1] not in ('ā','ava')
                                and (prior in compounds or match_word(words[position-1],finite[prior])))
                    syntax = refine(syntax,prev,row,i,position,finite,agents,ud)
                    contexts[key] = words[:position],words[position+1:],adjacent,syntax
                    back = prev[4].split() if prev and prev[:3]==row[:3] else []
                    passages[key] = (back,words[:position],words[position+1:])
    return contexts,passages


def audit(padas,verbs,annotations,baseline,out,corpus):
    ud = dependencies(corpus)
    contexts,passages = align(padas,verbs,annotations,ud)
    with baseline.open(encoding='utf8') as stream:
        before = {tuple(row[:6]):row[8] for row in list(csv.reader(stream,delimiter='\t'))[1:]}
    if len(before)!=347:
        raise ValueError('expected Run 20 disagreement list')
    delta = Counter()
    verified = Counter()
    transitions = []
    results = defaultdict(Counter)
    mistakes = []
    omitted = []
    for (c,v,la,i),rows in index(run48=True).items():
        p = gana_profile(c)
        for r in rows:
            q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,
                                chandasi=True,svaras=True,let_stem=r.system if la=='Let' else None)
            context = contexts.get((r.verse,r.token))
            if context is None:
                omitted.append([c,v,la,str(i),r.verse,r.token])
                for key in ('all',la):
                    results[key]['no_context'] += 1
                continue
            back,left,right = passages[r.verse,r.token]
            resolved = derive_vedic_passage(q,previous=back,before=left,after=right)
            hits = resolved.derivations if resolved.source=="padapatha" else ()
            if not hits:
                results['concordance']['ambiguous_or_absent'] += 1
            else:
                tones = {'L':'anudatta','U':'udatta','N':'pracaya','S':'svarita'}
                expected = tuple(enumerate(tones[m] for m in r.marks))
                if any(not h.completed or not h.history or h.steps[-1].after!=expected for h in hits):
                    raise ValueError(('witness mismatch',q,r))
                results['concordance']['matched'] += 1
                if (c,v,la,str(i),r.verse,r.token) in before:
                    results['concordance']['baseline_matched'] += 1
            _,pat,ops = dict(candidates(q,r.system))[r.branch]
            op,end = pat.split(ops,i)
            part = stem(p.base,p.gana,op)
            word = augment(part+end) if la in PAST else part+end
            n = sum(x in VOWELS for x in sounds(word))
            results['dependency']['present' if r.token in ud else 'missing'] += 1
            condition = environment(la,*context)
            marks,rule = predict(q,part,n,condition)
            if len(r.marks)!=n:
                raise ValueError((c,r))
            exact = marks==r.marks
            key = (c,v,la,str(i),r.verse,r.token)
            status = ('fixed' if exact else 'still_wrong') if key in before else ('stable' if exact else 'regression')
            if key in before or not exact:
                left,right,previous,syntax = context
                review = review_vedic_accent(q,r.verse,r.token,before=left,after=right,
                                             previous_finite=previous,syntax=syntax)
                tones = {'L':'anudatta','U':'udatta','N':'pracaya','S':'svarita'}
                for trace,seq in [(review.predicted,marks),(review.attested,r.marks)]:
                    expected = tuple(enumerate(tones[m] for m in seq))
                    if not trace.completed or not trace.history or trace.steps[-1].after!=expected:
                        raise ValueError(('native accent mismatch',key,seq))
                if review.agrees!=exact:
                    raise ValueError(('inconsistent comparison',key))
                verified['baseline' if key in before else 'new_disagreements']+=1
            delta[status] += 1
            if status!='stable':
                transitions.append([*key,status,before.get(key,r.marks),marks,r.marks])
            both = 'U' in r.marks and 'U' in marks
            for key in ('all',la):
                counts = results[key]
                counts['scored'] += 1
                counts['exact'] += exact
                counts['deaccented_gold'] += 'U' not in r.marks
                counts['deaccented_correct'] += exact and 'U' not in r.marks
                counts['accented_correct'] += exact and 'U' in r.marks
                counts['placement_errors'] += both and not exact
                counts['retention_errors'] += ('U' in marks)!=('U' in r.marks)
            if not exact:
                mistakes.append([c,v,la,str(i),r.verse,r.token,condition,rule,marks,r.marks])
    if delta['fixed']+delta['still_wrong']!=len(before):
        raise ValueError('missing baseline case')
    results['transitions'] = delta
    results['native_witness_comparisons'] = verified
    print(delta)
    out.mkdir(exist_ok=True,parents=True)
    with (out/'ACCENT_051_CHANGES.tsv').open('w',encoding='utf8',newline='') as f:
        w = csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['code','pada','lakara','cell','verse','token','status','old','new','observed'])
        w.writerows(transitions)
    (out/'ACCENT_051.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
    with (out/'ACCENT_051_ERRORS.tsv').open('w',encoding='utf8') as f:
        f.write('code\tpada\tlakara\tcell\tverse\ttoken\tcontext\tlexical_rule\tpredicted\tobserved\n')
        for row in mistakes:
            f.write('\t'.join(row)+'\n')
    with (out/'ACCENT_051_UNALIGNED.tsv').open('w',encoding='utf8') as f:
        f.write('code\tpada\tlakara\tcell\tverse\ttoken\n')
        for row in omitted:
            f.write('\t'.join(row)+'\n')
    if results['all']['scored']+len(omitted)!=sum(map(len,index(run48=True).values())):
        raise ValueError('token accounting')
    print(results['all'],results['Let'])


if __name__=='__main__':
    audit(*map(Path,sys.argv[1:]))
