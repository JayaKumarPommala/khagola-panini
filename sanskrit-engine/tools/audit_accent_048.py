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
from sanskrit_engine.accent_048 import predict,environment


def match_word(a,b):
    # The two DCS exports differ in retroflex notation, anusvāra, and
    # metrical lengthening. These equivalences align positions only.
    table = str.maketrans('TDLṁ','ṭḍḻṃ')
    a,b = a.translate(table),b.translate(table)
    return a==b or (a.endswith(('ā','ī','ū')) and a[:-1]+{'ā':'a','ī':'i','ū':'u'}[a[-1]]==b)


def audit(padas,verbs,out):
    finite = {}
    with verbs.open(encoding='utf8') as stream:
        for line in stream:
            row = line.rstrip().split('#')
            if len(row)==20 and row[14]=='VERB' and row[18] in ('1','2','3'):
                finite[row[12]] = row[7]
    contexts = {}
    with padas.open(encoding='utf8') as stream:
        for line in stream:
            row = line.rstrip().split('\t')
            if len(row)!=8:
                continue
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
                    contexts[key] = words[:position],words[position+1:],bool(position and i and ids[i-1] in finite)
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
            _,pat,ops = dict(candidates(q,r.system))[r.branch]
            op,end = pat.split(ops,i)
            part = stem(p.base,p.gana,op)
            word = augment(part+end) if la in PAST else part+end
            n = sum(x in VOWELS for x in sounds(word))
            condition = environment(la,*context)
            marks,rule = predict(q,part,n,condition)
            if len(r.marks)!=n:
                raise ValueError((c,r))
            exact = marks==r.marks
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
    out.mkdir(exist_ok=True,parents=True)
    (out/'ACCENT_048.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
    with (out/'ACCENT_048_ERRORS.tsv').open('w',encoding='utf8') as f:
        f.write('code\tpada\tlakara\tcell\tverse\ttoken\tcontext\tlexical_rule\tpredicted\tobserved\n')
        for row in mistakes:
            f.write('\t'.join(row)+'\n')
    with (out/'ACCENT_048_UNALIGNED.tsv').open('w',encoding='utf8') as f:
        f.write('code\tpada\tlakara\tcell\tverse\ttoken\n')
        for row in omitted:
            f.write('\t'.join(row)+'\n')
    if results['all']['scored']+len(omitted)!=sum(map(len,index(run48=True).values())):
        raise ValueError('token accounting')
    print(results['all'],results['Let'])


if __name__=='__main__':
    audit(*map(Path,sys.argv[1:]))
