"""Recheck Run 18 anchors and produce a review decision for each open ID."""
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from build_rigveda_048 import build
from build_rigveda_047 import pada_words
from check_sources_046 import source_index
from sanskrit_engine import LexicalTinanta,RootRef,derive_prakriya,derive_at_verse
from sanskrit_engine.gana_045 import profiles,root,LAS,slp,render,sounds,P,A
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.rigveda_047 import index

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'sanskrit_engine/data'
CLOSED = {'ten-categories','partial','vedic-only','non-root-gloss','non-paninian-reading'}
KV_ONLY = {'02.2041':'क्षमिति','02.2042':'क्षरिति'}
# These decisions concern the part of speech of the source record itself.
EXCLUDED = {'06.2033':('38947','sandhi-participle','<s>fDat</s> <ab>pres.</ab> <ab>p.</ab>'),
            '09.2000':('79396','nominal-entry','<lex>n.</lex>')}


def letters(output):
    return render(sounds(slp(output)),'devanagari')


def check(directory,xml,dcs,pada,swara,mw,out):
    sources = source_index(directory)
    dp = {d['baseindex']:d for d in json.loads((directory/'data.txt').read_text(encoding='utf8'))['data']}
    kv = json.loads((directory/'kashika.txt').read_text(encoding='utf8'))
    mdp = {e.attrib['sid']:e for e in ElementTree.parse(xml).getroot().findall('entry')}
    accepted = {}
    with (DATA/'sources_048.tsv').open(encoding='utf8') as stream:
        for code,base,voices,recipe,ref,word in csv.reader(stream,delimiter='\t'):
            kind,num = ref.split(':')
            q = LexicalTinanta(RootRef(code),'Lat',PE[0],NU[2 if code=='01.2376' else 0],P if voices[0]=='p' else A)
            native = slp(derive_prakriya(q).output)
            if kind in ('VCP','SKD'):
                valid = word in re.findall('[a-zA-Z]+',sources[ref][1]) and native==word
                if code=='01.2140':
                    # mārjati + ālepanaiḥ, before vowel sandhi
                    valid = word in sources[ref][1] and native=='mArjati' and word.startswith('mArjatyA')
            elif kind=='KV':
                valid = word in kv[num] and letters(derive_prakriya(q).output)==word
            elif kind=='MDP':
                e = mdp[num]
                valid = e.findtext('fullDAtu')==word and bool(e.findtext('sense/senseterm'))
            elif kind=='DP':
                valid = bool(dp[num]['artha']) and (native==word if recipe==num else
                         word in root(num).artha and profiles()[num].base==base)
            else:
                raise ValueError(ref)
            if code in accepted or not valid:
                raise ValueError((code,ref,native,word))
            accepted[code] = ref
    for code,word in KV_ONLY.items():
        q = LexicalTinanta(RootRef(code),'Lat',PE[0],NU[0],P,chandasi=True)
        if word not in kv['72034'] or letters(derive_prakriya(q).output)!=word:
            raise ValueError(code)
    with TemporaryDirectory() as tmp:
        target = Path(tmp)/'readings.tsv'
        build(dcs,pada,swara,target)
        if target.read_bytes()!=(DATA/'rigveda_048.tsv').read_bytes():
            raise ValueError('incremental reading index drift')
    witnesses = dict(pada_words(pada,swara))
    verses = defaultdict(list)
    for (c,v,la,i),rows in index(run48=True).items():
        for r in rows:
            q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,
                                chandasi=True,svaras=True,let_stem=r.system if la=='Let' else None)
            d = derive_at_verse(q,r.verse,token=r.token)
            if not d.completed or d.output not in witnesses[r.verse]:
                raise ValueError((c,r,d.output))
            verses[c].append(r.verse)

    # Accept the full Cologne MW dump or its L-number indexed subset.
    if mw.suffix=='.json':
        items = json.loads(mw.read_text(encoding='utf8'))
    else:
        items = {}
        num = None
        with mw.open(encoding='utf8') as stream:
            for line in stream:
                if line.startswith('<L>'):
                    num = line[3:].split('<pc>')[0]
                    items[num] = line[3:]
                elif line.startswith('<LEND>'):
                    num = None
                elif num:
                    items[num] += line
    rows = []
    with (ROOT/'docs/SUPPLEMENT_047.tsv').open(encoding='utf8') as stream:
        for old in csv.DictReader(stream,delimiter='\t'):
            if old['decision'] in CLOSED:
                continue
            c = old['code']
            p = profiles()[c]
            num = p.source[3:]
            article = items.get(num,'')
            link = re.search('Lbody=([0-9.]+)',article)
            if link:
                num = link[1]
                article = items.get(num,'')
            full = 0 if 'review-050' in p.flags or 'review-049' in p.flags else sum(bool(p.padas(la)) for la in LAS)
            ref = '-'
            if c in accepted:
                status = 'ten-categories' if full==10 else 'partial'
                ref = accepted[c]
            elif c in verses or c in KV_ONLY:
                status = 'vedic-only'
                ref = 'KV:72034' if c in KV_ONLY else 'RV:'+min(verses[c])
            elif c in EXCLUDED:
                expected,status,marker = EXCLUDED[c]
                if num!=expected or marker not in article:
                    raise ValueError(c)
                ref = 'MW:'+num
            else:
                status = old['decision']
                if full:
                    raise ValueError(('unreviewed',c))
            rows.append([c,p.base,p.source,status,ref,full,len(verses[c]),min(verses[c],default='-'),
                         num if article else '-',old['MDP_class_candidates'],old['DCS_lemma_candidates']])
    if len(rows)!=304 or not (set(accepted)|set(KV_ONLY)|set(EXCLUDED))<={r[0] for r in rows}:
        raise ValueError('review queue drift')
    with out.open('w',encoding='utf8',newline='') as stream:
        writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
        writer.writerow(['code','base','source','decision','anchor','classical_categories',
                         'RV_tokens','RV_example','MW_article','MDP_class_candidates','DCS_lemma_candidates'])
        writer.writerows(rows)
    print(Counter(r[3] for r in rows),Counter(v.split(':')[0] for v in accepted.values()))
    print('rendered tokens',sum(map(len,verses.values())))


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
