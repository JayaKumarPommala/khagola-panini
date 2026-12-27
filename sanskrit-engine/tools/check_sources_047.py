"""Check the new Sanskrit anchors and produce the 411-ID review queue."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from tempfile import TemporaryDirectory

from build_rigveda_047 import build, pada_words
from check_sources_046 import source_index
from sanskrit_engine import derive_prakriya, LexicalTinanta, RootRef
from sanskrit_engine.gana_045 import profiles, P, A, LAS, slp, render, sounds, root, nasal
from sanskrit_engine.rigveda_047 import index, derive_at_verse
from sanskrit_engine.lexical_native_042 import PE, NU

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'sanskrit_engine'/'data'


def check(previous, mdp, original, dcs, pada, xml, out):
    sources = source_index(previous)
    kv = json.loads((previous/'kashika.txt').read_text(encoding='utf8'))
    links = defaultdict(list)
    for group in mdp.read_text(encoding='utf8').split('; Case ')[1:]:
        header, *lines = group.splitlines()
        lemma = header.split(' = ')[1].strip()
        for line in lines:
            match = re.search(r'mdp: fullroot=([^,]+), .*sid=([^,]+),',line)
            if match:
                full, sid = match.groups()
                links[lemma,int(sid[:2])].append((sid,full))
    # Inspect the Sanskrit entries themselves. The cross-reference omits
    # some variants and sometimes groups an idit reading under another key.
    direct = {}
    for entry in ET.parse(original).getroot().findall('entry'):
        sid = entry.attrib['sid']
        full = entry.findtext('fullDAtu')
        direct[sid] = full, entry.findtext('sense/senseterm')
        for item in entry.findall('lemma/root'):
            for base in {item.text,item.attrib.get('normal')}:
                if not base:
                    continue
                if entry.findtext('lemma/marker')=='i':
                    base = nasal(base)
                links[base,int(sid[:2])].append((sid,full))
    approved = {}
    counts = Counter()
    with (DATA/'sources_047.tsv').open(encoding='utf8') as stream:
        for code,b,voices,recipe,ref,word in csv.reader(stream,delimiter='\t'):
            kind, num = ref.split(':')
            q = LexicalTinanta(RootRef(code),'Lat','Prathama','Eka',P if voices[0]=='p' else A)
            native = slp(derive_prakriya(q).output)
            if kind in ('VCP','SKD'):
                valid = word in re.findall('[a-zA-Z]+',sources[ref][1]) and native==word
            elif kind=='KV':
                valid = word in kv[num] and render(sounds(native),'devanagari')==word
            elif kind=='MDP':
                full, sense = direct[num]
                valid = bool(full==word and sense and int(num[:2])==int(code[:2]) and
                             ((num,word) in links[b,int(code[:2])] or code=='04.2045'))
            elif kind=='DP':
                valid = recipe==num and root(num).artha==word
            else:
                raise ValueError(ref)
            if not valid or code in approved:
                raise ValueError((code,ref,word,native))
            approved[code] = ref
            counts[kind]+=1
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'rebuild.tsv'
        build(dcs,pada,xml,path)
        if path.read_bytes()!=(DATA/'rigveda_047.tsv').read_bytes():
            raise ValueError('verse, selection or accent mismatch')

    # Compare rendered native signs directly. A round trip through an
    # accent parser alone could hide a consistent vowel-offset error.
    witnesses = dict(pada_words(pada,xml))
    verses = defaultdict(list)
    for (c,v,l,i),records in index(legacy=True).items():
        q = LexicalTinanta(RootRef(c),l,PE[i//3],NU[i%3],P if v=='p' else A,
                           chandasi=True,svaras=True)
        for r in records:
            result = derive_at_verse(q,r.verse,token=r.token)
            if not result.completed or result.output not in witnesses[r.verse]:
                raise ValueError((c,v,l,i,r,result.output))
            verses[c].append(r.verse)
    by_lemma = defaultdict(set)
    with dcs.open(encoding='utf8') as stream:
        for line in stream:
            a = line.strip().split('#')
            if len(a)<20 or a[14]!='VERB' or a[9] or a[10]:
                continue
            try:
                by_lemma[slp(a[8])].add(a[11])
            except (ValueError,KeyError):
                continue
    decisions = Counter()
    rows = []
    with (ROOT/'docs/SUPPLEMENT_046.tsv').open(encoding='utf8') as stream:
        for prev in csv.DictReader(stream,delimiter='\t'):
            if prev['decision'] in ('aligned','dictionary','vedic-lat-only'):
                continue
            code = prev['code']
            p = profiles()[code]
            full = 0 if 'review-050' in p.flags or 'review-049' in p.flags or 'review-048' in p.flags else sum(bool(p.padas(l)) for l in LAS)
            if code in approved:
                status = 'ten-categories' if full==10 else 'partial'
            elif code in verses:
                status = 'vedic-only'
            else:
                status = prev['decision']
                if status=='no-candidate' and (links[p.base,p.gana] or by_lemma[p.base]):
                    status = 'check-class-or-sense'
            decisions[status]+=1
            mdp_candidates = ','.join(sorted({s for s,_ in links[p.base,p.gana]})) or '-'
            candidates = ','.join(sorted(by_lemma[p.base])) or '-'
            rows.append([code,p.base,p.source,status,approved.get(code,prev['selected_source']),
                         full,len(verses[code]),min(verses[code],default='-'),mdp_candidates,candidates])
    if len(rows)!=411 or len(approved)!=69 or not set(approved)<={r[0] for r in rows}:
        raise ValueError('review population drift')
    with out.open('w',encoding='utf8',newline='') as stream:
        writer = csv.writer(stream,delimiter='\t',lineterminator='\n')
        writer.writerow(['code','base','source','decision','anchor','classical_categories',
                         'RV_tokens','RV_example','MDP_class_candidates','DCS_lemma_candidates'])
        writer.writerows(rows)
    print(json.dumps({'anchors':counts,'decisions':decisions},indent=2))


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
