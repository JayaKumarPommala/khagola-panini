"""Compile lexical operations from pinned development data, offline.

Usage: PYTHONPATH=. python tools/build_gana_045.py INPUT_DIRECTORY
Input names and checksums are in docs/DERIVATION_COORDINATOR_045.md.
Reference forms are discarded. An operation must regenerate all nine
cells of its row. Unsupported families stay empty.
"""
from collections import defaultdict,Counter
from pathlib import Path
import argparse,csv,hashlib,json
from sanskrit_engine.gana_045 import (LAS,NAMES,PATTERNS,PAST,VOWELS,REVERSE,
    operations,slp,stem,augment,parse,SLP,VRDDHI)
from sanskrit_engine.lexical_044 import qualify_lexeme,source_rows
from sanskrit_engine.inventory_042 import root_inventory

ROOT=Path(__file__).resolve().parents[1]
CONFLICT={'01.0648':'kziv','01.1048':'sUkzy','10.0037':'adw','10.0397':'raNg'}
KEYS=dict(zip(LAS,NAMES))
DIGESTS={
    'dhatuforms_vidyut_shuddha_kartari.txt':'8c96b0fc902f896e7cb7fc997a4f9b5646c10d492ce848e4e0247682b3556896',
    'dhatuforms_vidyut_shuddha_karmani.txt':'a5ad019d97a7633ec9f6d16adc28d0d34bba701286c44afea50f730a97afcfd3',
    'extra-dhatu-specs.tsv':'a141352dfcc6209ac6d3b8f713fd366139c31b1895b1e1b4a709a8d8361bbaaa',
    'extra-dhatu-cross-root.tsv':'13cc537a9444199a712920f248c92ba88cc12b3e037b25f2323ad423b9dafff5',
}
def check_inputs(directory):
    for name,expected in DIGESTS.items():
        raw=(directory/name).read_bytes()
        if name.endswith('.txt'):
            raw=json.dumps(json.loads(raw),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('input revision mismatch: '+name)

def references(path):
    data=json.loads(path.read_text(encoding='utf8'))
    def word(w):
        return ''.join(REVERSE[c] for c in parse(w,'devanagari'))
    def row(s):
        cells=[tuple(word(w) for w in cell.split(',') if w) for cell in s.split(';')]
        if len(cells)!=9:raise ValueError('wrong person-number count')
        return cells
    return {code:{key:row(s) for key,s in rows.items()} for code,rows in data.items()}

def possible_parts(w,la,r,code):
    if la not in PAST:return (w,)
    if w.startswith('a') and len(w)>1 and w[1] not in VOWELS:return (w[1:],)
    # āṭ coalescence is not invertible in general. Require a known
    # input vowel, or a productive operation verified against the row.
    if code in ('02.0012','10.0368') and w.startswith('A'):return (w,)
    if code=='02.0075' and w.startswith('O'):return ('u'+w[1:],)
    if r[0] in VRDDHI and w.startswith(VRDDHI[r[0]]):
        return (r[0]+w[len(VRDDHI[r[0]]):],)
    return ()

def family_allowed(la,name,g):
    if la not in LAS[:4]:return True
    if name in ('T','TR'):return True
    if name.startswith('Nu'):return g in (1,5,8)
    if name.startswith('Na'):return g==9
    if name in ('Rd','Rk'):return g==7
    if name in ('AA','LongA'):return g in (1,2)
    return g in (2,3,5,7,8,9)

def infer(r,g,la,v,cells,code):
    """Unify principal parts across the complete row, including optional forms."""
    if not cells:return ''
    passive=v=='k'
    if passive:v='a'
    ops=operations(r,g)
    recipes={}
    for op,x in ops.items():recipes.setdefault(x,op)
    matches=[]
    for (l,p,name),pattern in PATTERNS.items():
        if (la,v)!=(l,p) or not family_allowed(la,name,g):continue
        if la=='Lun' and name.startswith('Cin')!=passive:continue
        groups={}
        for endings,group,words in zip(pattern.endings,pattern.groups,cells):
            choices={part for w in words if w.endswith(endings) and len(w)>len(endings)
                     for part in possible_parts(w[:-len(endings)],la,r,code) if part}
            if group in groups:choices&=groups[group]
            if not choices:break
            groups[group]=choices
        else:
            parts=[]
            for group in sorted(groups):
                part=min(groups[group],key=lambda x:(x not in recipes, g==10 and not x.endswith('ay'),len(x),x))
                parts.append(part)
            if any(not SLP.fullmatch(x) for x in parts):continue
            encoded=[recipes.get(x,'!'+x) for x in parts]
            # Prefer a lexical operation to a stored principal part, and a
            # single consistent allomorph over multiple fitted parts.
            score=(sum(x.startswith('!') for x in set(encoded)),len(set(parts)),sum(map(len,parts)))
            matches.append((score,':'.join([name,*encoded])))
    return min(matches,key=lambda t:t[0])[1] if matches else ''

def supplements(spec,cross):
    with spec.open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    with cross.open(encoding='utf8') as f:
        removed={(x['root'],x['form']) for x in csv.DictReader((l for l in f if not l.startswith('#')),delimiter='\t')}
    idx=defaultdict(list)
    for x in rows:idx[int(x['gana']),x['aupadeshika_guess'],x['artha_guess']].append(x)
    counts=Counter((int(e.code[:2]),e.upadesa,e.artha) for e in root_inventory().values() if e.source.startswith('extra'))
    if counts!={k:len(v) for k,v in idx.items()}:raise ValueError('supplemental join drift')
    return idx,removed

def mw_present(r,g,v,words):
    # Require a whole, unabridged citation of the regular class-specific
    # third singular. No prefixes, sibling roots, inferred voices or snippets.
    ops=operations(r,g)
    keys={1:['Bhu'],2:['Ad','AdG'],3:['Ju','JuG'],4:['Div'],
          5:['Su','SuR'],6:['Tud','TudN'],7:['RudhS'],8:['Tan'],
          9:['Kri','KriR'],10:['Cur','CurV','Cur0']}[g]
    if g in (1,4,6,10):name='T'
    elif g in (5,8):name='Nuv' if len(r)==1 or r[-1] in VOWELS or g==8 else 'Nuuv'
    elif g==9:name='Na'
    elif g==2 and r.endswith('A') and v=='p':name='AA'
    else:return ''
    suffix=PATTERNS['Lat',v,name].endings[0]
    for key in keys:
        if ops[key]+suffix in words:return name+':'+key
    return ''

def cited_cells(r,g,voice,words,templates):
    """Require a literal, unabridged, uniquely parsed dictionary citation.

    Reuse only fully productive patterns observed on at least two primary
    identities in this class. Isolated present exceptions and homographic
    perfect persons cannot establish a new lexical license.
    """
    by_word=defaultdict(lambda:defaultdict(set))
    for v in voice:
        for l in LAS:
            for (name,ops),n in templates[g,v,l].items():
                if n<2 or (l=='Lat' and name!='T'):continue
                pattern=PATTERNS[l,v,name]
                for i in range(9):
                    if l=='Lot' and i==3:continue  # bare nominal and imperative overlap
                    op,suffix=pattern.split(ops,i)
                    word=stem(r,g,op)+suffix
                    if l in PAST:word=augment(word)
                    if word in words:
                        by_word[word][v,l,i].add(':'.join((name,*ops)))
    for interpretations in by_word.values():
        if len(interpretations)!=1:continue
        (v,l,i),matches=next(iter(interpretations.items()))
        yield v,l,i,min(matches)

def compile_rows(kartari,karmani,spec,cross):
    idx,removed=supplements(spec,cross)
    templates=defaultdict(Counter)
    mw_counts=Counter(x['mw_id'] for rows in idx.values() for x in rows)
    for e in root_inventory().values():
        if e.gap:continue
        c=e.code;g=int(c[:2]);meta=qualify_lexeme(c);decisions={};note=[]
        if e.source.startswith('extra'):
            sources=idx[g,e.upadesa,e.artha]
            if len({(s['root'],s['voice']) for s in sources})!=1:raise ValueError('ambiguous identity '+c)
            r=sources[0]['root'];evidence='mw:'+','.join(x['mw_id'] for x in sources)
            # When the two sarj entries cannot be distinguished by the pinned
            # key, license only evidence common to both dictionary senses.
            words=set.intersection(*(set(x['attested'].split('|')) for x in sources))
            words={w for w in words if (r,w) not in removed and SLP.fullmatch(w)}
            voice=sources[0]['voice']
            declared=('p' if 'P.' in voice else '')+('a' if 'Ā.' in voice else '')
            if not declared:
                note.append('voice-absent')
                cited=sources[0]['voice_attested']
                declared=('p' if 'P.' in cited else '')+('a' if 'Ā.' in cited else '')
                if declared:note.append('citation-voice')
            if len(sources)>1:note.append('shared-sarj-evidence')
            if any(x['note'] for x in sources):note.append('source-caution')
            if not SLP.fullmatch(r) or 'L' in r:note.append('unsupported-phoneme')
            else:
                for v in declared:
                    op=mw_present(r,g,v,words)
                    if op:decisions[v,'Lat']=op+'@0'
                if all(mw_counts[x['mw_id']]==1 for x in sources):
                    for v,l,i,op in cited_cells(r,g,declared,words,templates):
                        if (v,l) not in decisions:
                            decisions[v,l]=op+'@'+str(i)
                        elif decisions[v,l].split('@')[0]==op and str(i) not in decisions[v,l].split('@')[1]:
                            decisions[v,l]+=str(i)
            if not decisions:
                note.append('no-supported-class-witness')
                if not any(x['attested'] for x in sources):note.append('no-citation')
                elif not words:note.append('no-usable-whole-token')
                else:note.append('citation-needs-analysis')
            if 'citation-voice' in note:
                declared=''.join(v for v in 'pa' if any(k[0]==v for k in decisions))
            yield [c,r,evidence,declared or '-',','.join(note) or '-',*(decisions.get((v,l),'') for v in 'pak' for l in LAS)]
            continue
        r=CONFLICT[c] if c in CONFLICT else slp(meta.canonical_root)
        evidence='pinned-variant' if c in CONFLICT else 'primary'
        declared={'A':'a','P':'p','U':'pa'}[source_rows()[c]['pada']]
        if c in CONFLICT:note.append('reading-diverges')
        if e.prescribed_prefixes:note.append('inherent-prefix')
        for v in 'pak':
            data=karmani[c] if v=='k' else kartari[c]
            p='a' if v=='k' else v
            if v=='k' and c in CONFLICT:continue
            if v!='k' and v not in declared:
                if v+'lat' in data:note.append('extra-pada-withheld')
                continue
            if v!='k' and v+'lat' not in data:note.append('pada-disagreement')
            for la,key in KEYS.items():
                op=infer(r,g,la,v,data.get(p+key),c)
                if op:
                    decisions[v,la]=op
                    if v!='k' and '!' not in op:
                        name,*ops=op.split(':')
                        templates[g,v,la][name,tuple(ops)]+=1
        yield [c,r,evidence,declared,','.join(note) or '-',*(decisions.get((v,l),'') for v in 'pak' for l in LAS)]

def write(rows,target):
    temp=target.with_suffix('.tmp')
    with temp.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['code','root','source','voice','flags',*(v+l for v in 'pak' for l in LAS)])
        w.writerows(rows)
    temp.replace(target)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    d=parser.parse_args().directory
    check_inputs(d)
    write(compile_rows(*(references(d/('dhatuforms_vidyut_shuddha_'+v+'.txt')) for v in ('kartari','karmani')),
                       d/'extra-dhatu-specs.tsv',d/'extra-dhatu-cross-root.tsv'),
          ROOT/'sanskrit_engine/data/gana_045.tsv')
