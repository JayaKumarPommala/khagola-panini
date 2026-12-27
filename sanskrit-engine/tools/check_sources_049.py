"""Verify Sanskrit anchors, replay Vedic cells and account for all Run 18 open IDs."""
import csv
import json
import re
import sys
from collections import Counter,defaultdict
from pathlib import Path
from xml.etree import ElementTree

from check_sources_046 import ROOT,source_index
from check_sources_048 import letters
from sanskrit_engine import LexicalTinanta,RootRef,derive_prakriya,derive_at_verse
from sanskrit_engine.gana_045 import LAS,P,A,slp,profiles
from sanskrit_engine.families_049 import records
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.rigveda_047 import index,PERFECT_ALIASES,vedic_readings

OPEN = {'check-class-or-sense','check-sense-or-pada','no-candidate'}
TEXTS = {'BM':'balamanorama','BH':'bhashya','PS':'prakriyasarvasvam'}
WDP = {'7.58':('made','kajati'),'9.56':('gatipratiGAte','SuRWati'),
       '18.3':('snehane','medate'),'2.24':('kzaRane','sUdate'),'25.25':('stutO','jigAti')}


# Inventory IDs are sense-specific. Each open ID needs an explicit reason.
# References in these notes are leads or counterexamples, never licenses.
PENDING = {
    'RV 1.169.3 dadhati also parses as 03.0011 plural. Need independent class 1 evidence': '01.2000',
    'RV 4.18.11 jahati also parses as 03.0009 plural. WDP 25.8 is class 3': '01.2002',
    'Resolve pi versus pI before assigning payate or the participle piyAna': '01.2005 01.2012 02.2006 02.2009',
    'Verify prefix scope, stem junction and augment site against a finite witness': '01.2007 01.2029 01.2492 02.2007 02.2008 02.2021 02.2022 03.2010 05.2028 06.2039',
    'FVCP 2476 anveti does not settle anu plus A plus i': '02.2023',
    'Variant spelling or cross-reference needs a class-specific Sanskrit witness': '01.2050 01.2112 01.2213 01.2329 01.2496 06.2042 09.2020 09.2021 10.2108 10.2122',
    'Tudadi reading or variant does not establish Bhvadi. Compare FVCP 21638, 21639, 20761': '01.2095 01.2096 01.2113 01.2160',
    'A participle alone does not license the finite row': '01.2098 01.2375 09.2036 10.2009',
    'FSKD 4283 has IYjate. Need the requested active Ijati': '01.2131',
    'Distinguish the simple stem from a denominative or causative in aya': '01.2142 01.2143 01.2313 01.2380 01.2427 10.2024 10.2130',
    'WDP 6.7 reads Saci. Reconcile the variant with Svaj': '01.2155',
    'FSKD 33585 vIjate in the motion gloss does not settle fanning': '01.2159',
    'Middle citation conflicts with the active analysis': '01.2204 01.2442',
    'The WDP link points to a different stem, class or sense': '01.2222 01.2231 01.2284 01.2287 01.2301 01.2315 02.2002 02.2014 02.2020 02.2026 02.2028 03.2003 04.2004 04.2009 04.2013 04.2051 04.2063 06.2034 06.2041 06.2057 06.2065 10.2043 10.2121',
    'Active citation does not independently establish the requested middle': '01.2254 01.2257 01.2258 01.2320 01.2330 01.2332 06.2063 09.2025',
    'Distinguish a subjunctive stem from a class 1 present': '01.2352',
    'FVCP 47369 explicitly gives Tudadi': '01.2395',
    'FVCP 27318 gives a short i and a different sense': '01.2435',
    'Balamanorama 7.4.57 treats mokzate under reduplication loss. Check the desiderative': '01.2449',
    'Separate the family in as from the dual spelling in AS': '01.2461',
    'Separate class 1 and class 4 presents before deriving dasati': '01.2464',
    'FVCP 18949 is a nominal homograph. Compare the class 1 reading in FVCP 18943': '02.2003',
    'Separate passive or derived readings from a lexical middle': '02.2036 04.2002 04.2028 04.2064',
    'Several class assignments share the same citation. Verify the class marker': '02.2037 06.2040',
    'FSKD 11892 gives class 1 jiGrati. Reduplication alone cannot establish class 3': '03.2000',
    'Verify a reduplicated present independently of a perfect or isolated imperative': '03.2001 03.2002 03.2004 03.2008 03.2011 03.2012 03.2020',
    'FVCP 25103 lists dIDIte under Adadi': '03.2007',
    'Identify the exact Vedic mood, lexical ID and token before selecting a stem': '02.2013 04.2001 05.2020 06.2058 09.2033 09.2035',
    'MW article absent from the checked subset. Need a Tudadi witness': '06.2022 06.2025',
    'Separate the nasal infix from a lexical nasal in the root': '04.2019 06.2014 07.2001',
    'FSKD 5661 gives olaRqayati and olaRqati. Neither establishes a class 8 u stem': '08.2001',
    'Tattvabodhini 6.1.16 jinAti is active. Check jyA versus ji and the sense': '09.2001',
    'FVCP 16249 kroqayati does not verify the cited krUdayati': '10.2064',
    'Check janati against the causative janayati. Balamanorama 1.3.86 questions janayate': '10.2097',
    'Need a Sanskrit finite citation for this class and sense': '01.2088 01.2229 01.2237 01.2385 01.2440 01.2463 02.2027 02.2029 04.2000 04.2016 04.2059 06.2010 06.2053 07.2002 10.2048 10.2065 10.2094 10.2128',
}


def corpus(path,kind,needed):
    """Read complete source files or an indexed set of concordance lines."""
    result = set()
    if path.suffix=='.tsv':
        for line in path.read_text(encoding='utf8').splitlines():
            n,w,excerpt = line.split('\t',2)
            if w in excerpt:
                result.add((kind+':'+n,w))
        return result
    raw = path.read_text(encoding='utf8')
    if kind in ('FSKD','FVCP'):
        for entry in raw.split('<LEND>'):
            match = re.search(r'<L>([^<]+)<pc>',entry)
            if not match:
                continue
            ref = kind+':'+match[1]
            if ref in needed:
                result.update((ref,w) for w in re.findall('[a-zA-Z]+',entry.replace('-\n','')))
    else:
        for n,entry in json.loads(raw).items():
            ref = kind+':'+n
            if ref in needed:
                result.update((ref,w) for w in re.findall('[अ-हािीुूृॄॅेैोौंःँ्]+',
                                                      re.sub('[॒॑]','',entry)))
    return result


def check(src,extra,wdp,mapping,out):
    with (ROOT/'docs/SUPPLEMENT_048.tsv').open(encoding='utf8') as stream:
        pending = {x['code']:x for x in csv.DictReader(stream,delimiter='\t') if x['decision'] in OPEN}
    sources = source_index(src)
    required = {r[4] for r in records()}|{'FSKD:27467'}
    concordance = set()
    for kind,name in dict(TEXTS,FSKD='skd',FVCP='vcp').items():
        path = extra/(name+'.txt')
        concordance.update(corpus(path if path.exists() else path.with_suffix('.tsv'),kind,required))
    for kind,name in [('SK','kaumudi'),('KV','kashika')]:
        concordance.update(corpus(src/(name+'.txt'),kind,required))
    west = {a.get('wsid'):(a.text,e.findtext('sense'))
            for e in ElementTree.parse(wdp).iter('sutra') for a in e.findall('root')}
    links = defaultdict(set)
    for line in mapping.read_text(encoding='utf8').splitlines():
        parts = line.split(':')
        if len(parts)!=5:
            continue
        for key in parts[-1].split(';'):
            if ',' in key:
                links[key.split(',')[1]].add(parts[0])
    if len(pending)!=181:
        raise ValueError('unexpected review population')
    decisions = {}
    for c,b,voices,recipe,ref,word in records():
        kind,n = ref.split(':')
        p = profiles()[c]
        if c not in pending or p.base!=b or c in decisions:
            raise ValueError(c)
        isolated = recipe.startswith('vedic:') or recipe=='junction'
        q = LexicalTinanta(RootRef(c),'Lat',PE[1 if recipe=='junction' else 0],NU[0],
                            P if voices[0]=='p' else A,chandasi=isolated)
        d = derive_prakriya(q)
        if not d.completed or not d.history:
            raise ValueError(q)
        w = slp(d.output)
        if kind=='WDP':
            sense,expected = WDP[n]
            valid = (west[n]==(word,sense) and w==expected and n in links[pending[c]['MW_article']])
        elif kind=='VCP':
            valid = sources[ref][0]==b and w==word and word in re.findall('[a-zA-Z]+',sources[ref][1])
        else:
            valid = (ref,word) in concordance and (word==w if kind in ('FSKD','FVCP') else letters(d.output)==word)
        if c=='01.2446':
            valid &= ('FSKD:27467','lakzate') in concordance
        if not valid:
            raise ValueError((c,ref,word,w))
        decisions[c] = (ref,word,recipe)
    verses = defaultdict(set)
    for (c,v,la,i),rows in index(run49=True).items():
        if c not in pending:
            continue
        for r in rows:
            q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,
                                chandasi=True,svaras=True)
            if not derive_at_verse(q,r.verse,token=r.token).completed:
                raise ValueError((q,r))
            verses[c].add(r.verse)
    for c in PERFECT_ALIASES:
        for i in range(9):
            q = LexicalTinanta(RootRef(c),'Let',PE[i//3],NU[i%3],P,chandasi=True,let_stem='Lit',svaras=True)
            for r in vedic_readings(q):
                if not derive_at_verse(q,r.verse,token=r.token).completed:
                    raise ValueError((q,r))
                verses[c].add(r.verse)
    reasons = {c:reason for reason,codes in PENDING.items() for c in codes.split()}
    if len(reasons)!=sum(len(ids.split()) for ids in PENDING.values()):
        raise ValueError('repeated ID in open decisions')
    if set(reasons)!=set(pending)-set(decisions)-set(verses):
        raise ValueError('review ID mismatch',set(reasons)^(set(pending)-set(decisions)-set(verses)))
    results = Counter()
    with out.open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow('code base source decision anchor witness recipe categories missing WDP_candidates RV_verses open_question'.split())
        for c,row in pending.items():
            p = profiles()[c]
            ref,w,recipe = decisions.get(c,('-','-','-'))
            missing = [la for la in LAS if 'review-050' in p.flags or not p.padas(la)]
            if p.licenses and 'review-050' not in p.flags:
                if c not in decisions:
                    raise ValueError(c)
                status = 'partial' if missing else 'ten-categories'
            elif c in PERFECT_ALIASES:
                status = 'vedic-alias'
                ref = 'RV:'+PERFECT_ALIASES[c]
                if not verses[c]:
                    raise ValueError(c)
            elif c in decisions or verses[c]:
                status = 'vedic-only'
                if ref=='-':
                    ref = 'RV:'+min(verses[c])
            else:
                status = row['decision']
            refs = links[row['MW_article']]|links[p.source[3:]]
            writer.writerow([c,p.base,p.source,status,ref,w,recipe,len(LAS)-len(missing),
                             ','.join(missing) or '-',','.join(sorted(refs)) or '-',','.join(sorted(verses[c])) or '-',reasons.get(c,'-')])
            results[status]+=1
    print(results)


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
