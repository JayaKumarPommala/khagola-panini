"""Check original Sanskrit anchors, exercise the native readings and log every Run 19 open ID."""
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
from check_sources_046 import ROOT
from sanskrit_engine import (RootRef,LexicalTinanta,derive_at_verse,derive_prakriya,
                             alternatives,derive_alternative)
from sanskrit_engine.families_050 import CITATIONS,records
from sanskrit_engine.gana_045 import LAS,P,A,profiles,slp
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.rigveda_047 import index

KV = {'14080':'धातोः प्राक्','61077':'इको यणादेशो','61089':'इण् गतौ',
      '73078':'जिघ्रति','64025':'दशति'}
WEST = {'31.60':'heQa','23.9':'Yikzviqa','31.59':'Kaca','26.18':'vrIqa','32.90':'sPiwwa'}
NOTES = {
    '01.2254':'GBr 2.6.14vv chandate. RV 10.27.8 explicitly uses the derived chanday stem',
    '01.2257':'Same witnesses as Cad. Spelling and sense remain conditional',
    '03.2012':'BhP 6.9.22 has ati-titarti. Only the shared DCS tur perfect subjunctive is enabled',
    '01.2385':'Nirukta 9.11 sthirater is metalinguistic. No independently inflected witness',
    '01.2440':'KalRs 1.21 in GRETIL reads avekṣamāṇam. No gaveṣate in this edition',
    '09.2025':'Divyāvadāna 270 reads cchindāmi. No support for a class 9 middle here',
    '01.2492':'VCP quotes a different perfect dual. Model uses the DP vah perfect',
    '01.2204':'Manu 4.64 kṣveḍet, active sound sense. VCP 16231 middle has a different gloss',
    '01.2332':'Select VCP 18743 active. The competing middle is not inferred',
    '01.2461':'Mahābhārata dual only, class analysis uncertain',
    '02.2013':'RV 10.86.7 uve is ADV in DCS 4328760. No verified finite parse',
    '02.2020':'DCS present darṣi and aorist subjunctives. MW also analyses darṣi as subjunctive',
    '03.2011':'Perfect optative only. No separate present or proof of praise sense',
    '03.2020':'Perfect optative only. Does not establish jaganti',
    '04.2063':'DCS dṛh. Middle imperative dṛhyasva only',
    '06.2058':'Active evidence only. The middle remains unverified',
    '07.2001':'DCS tags ṛñjate singular under ṛj. MW requests plural. Number unresolved',
    '09.2033':'RV 1.174.2 DCS 4532815 gives dan injunctive, not dam Leṭ',
    '10.2065':'RV 8.26.10 ḻ in both padapāṭhas, DCS normalizes to ḍ',
    '10.2097':'RV 10.123.7 janata is augmentless imperfect in DCS. Causative excluded',
}
for c in ('01.2005','01.2012','03.2004','03.2008'):
    NOTES[c] = 'Shared pyā witness. Cannot distinguish pi from pī'
for c in ('02.2037','06.2040'):
    NOTES[c] = 'Shared aorist subjunctive ṛdhat. Present class undetermined'


def dictionary(path):
    entries = {}
    with path.open(encoding='utf8') as f:
        for line in f:
            if line.startswith('<L>'):
                number = line[3:].split('<pc>')[0]
                entries[number] = line
            elif line.startswith('<LEND>'):
                continue
            elif 'number' in locals():
                entries[number] += line
    return {n:s.replace('-\n','').replace('--','') for n,s in entries.items()}


def request(c,v,la='Lat',i=0,**kw):
    return LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,**kw)


def check(src,wdp,vcp,skd,gretil,out):
    with (ROOT/'docs/SUPPLEMENT_049.tsv').open(encoding='utf8') as f:
        pending = {r['code']:r for r in csv.DictReader(f,delimiter='\t') if r['open_question']!='-'}
    dp = {r['baseindex']:r for r in json.loads((src/'data.txt').read_text(encoding='utf8'))['data']}
    kv = json.loads((src/'kashika.txt').read_text(encoding='utf8'))
    west = {r.get('wsid'):r.text for r in ElementTree.parse(wdp).iter('root')}
    texts = {'VCP':dictionary(vcp),'SKD':dictionary(skd)}
    data = profiles(run50=True)
    for name,witness in [('gopathabrAhmaNa','(GBr_2,6.14vv) sarvebhyo bhūtebhyo chandate'),
                         ('bhAgavatapurANa','śvalāṅgulenātititarti sindhum // BhP_06.09.022'),
                         ('manusmRti','nāsphoṭayen na ca kṣveḍen'),
                         ('yAska-nirukta','9,11: sthirater.vā.syād.viparītasya')]:
        if witness not in (gretil/('sa_'+name+'.xml')).read_text(encoding='utf8'):
            raise ValueError(name)

    def verify(ref,word):
        kind,n = ref.split(':')
        if ref=='GBr:2.6.14vv' and word=='Candate':
            return
        if kind=='DP':
            if n not in dp or int(dp[n]['gana'])!=data[n].gana:
                raise ValueError(ref)
        elif kind=='KV':
            if KV[n] not in kv[n]:
                raise ValueError(ref)
        elif kind=='WDP':
            if west[n]!=WEST[n]:
                raise ValueError(ref)
        elif word not in texts[kind.lstrip('F')][n]:
            raise ValueError((ref,word))

    added = {}
    for c,base,voices,recipe,prefix,ref,w in records():
        verify(ref,w)
        if recipe[0].isdigit():
            verify('DP:'+recipe,w)
        q = request(c,voices[0],'VidhiLin' if c=='01.2204' else 'Lat')
        expected = 'saMvahati' if c=='01.2492' else w
        if slp(derive_prakriya(q).output)!=expected:
            raise ValueError((c,expected))
        n = sum(all((v,l) in data[c].licenses for v in voices) for l in LAS)
        for v in voices:
            for la in LAS:
                for i in range(9):
                    d = derive_prakriya(request(c,v,la,i))
                    if d.completed!=((v,la) in data[c].licenses) or d.completed and not d.history:
                        raise ValueError((c,v,la,i))
        added[c] = ('ten-categories' if n==10 else 'partial',ref,w,recipe,prefix)
    for c,(v,i,part,end,ref) in CITATIONS.items():
        verify(ref,part+end)
        if slp(derive_prakriya(request(c,v,i=i,chandasi=True)).output)!=part+end:
            raise ValueError(c)
        added[c] = ('isolated',ref,part+end,'-','-')
    verses = defaultdict(set)
    for (c,v,la,i),rows in index(run50=True).items():
        if c not in pending:
            continue
        for r in rows:
            q = request(c,v,la,i,chandasi=True,svaras=True,let_stem=r.system if la=='Let' else None)
            d = derive_at_verse(q,r.verse,token=r.token)
            if not d.completed or not d.history:
                raise ValueError((c,r))
            verses[c].add(r.verse)
    for c,refs in verses.items():
        extra = added[c][1]+'+' if c in added else ''
        added[c] = ('rigvedic',extra+'RV:'+','.join(sorted(refs)),'-','-','-')
    counts = Counter()
    for c,(target,ref,w) in alternatives().items():
        verify(ref,w)
        verify('DP:'+target,w)
        v = 'a' if w.endswith('te') else 'p'
        if slp(derive_alternative(request(c,v),target=target).output)!=w:
            raise ValueError(c)
        for la in LAS:
            for i in range(9):
                d = derive_alternative(request(c,v,la,i),target=target)
                if not d.completed or not d.history:
                    raise ValueError((c,target,la,i))
                counts['alternate_cells'] += 1
    if len(pending)!=133 or set(added)&alternatives().keys() or (set(added)|alternatives().keys())-pending.keys():
        raise ValueError('review population drift')
    with out.open('w',encoding='utf8',newline='') as f:
        write = csv.writer(f,delimiter='\t',lineterminator='\n').writerow
        write('code base source decision anchor witness recipe preverbs categories missing alternate alternate_source alternate_present note open_question'.split())
        for c,r in pending.items():
            p = data[c]
            alt = alternatives().get(c,('-','-','-'))
            status,ref,word,recipe,prefix = added.get(c,('alternate-only' if c in alternatives() else 'open','-','-','-','-'))
            missing = [la for la in LAS if not p.padas(la)]
            counts[status] += 1
            write([c,p.base,p.source,status,ref,word,recipe,prefix,len(LAS)-len(missing),
                   ','.join(missing) or '-',*alt,NOTES.get(c,'-'),'-' if c in added else r['open_question']])
    print(counts)


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
