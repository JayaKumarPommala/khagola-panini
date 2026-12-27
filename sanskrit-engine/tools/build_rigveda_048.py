"""Rebuild Run 18's incremental DCS and two-padapāṭha join."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

from build_rigveda_047 import MODES, SUB, pada_words, accent
from sanskrit_engine import RootRef, LexicalTinanta
from sanskrit_engine.gana_045 import P,A,stem,slp,gana_profile,augment,PAST
from sanskrit_engine.lexical_native_042 import PE,NU
from sanskrit_engine.rigveda_047 import candidates
from sanskrit_engine.vedic_048 import THEMES,JUNCTIONS,SUBJUNCTIVE


def build(dcs,pada,xml,out):
    by_id = defaultdict(set)
    for table in (THEMES,JUNCTIONS,SUBJUNCTIVE):
        for c,row in table.items():
            by_id[row[0]].add(c)
    tokens = dict(pada_words(pada,xml))
    rows = set()
    with dcs.open(encoding='utf8') as stream:
        for line in stream:
            a = line.rstrip('\n').split('#')
            if len(a)<20 or a[11] not in by_id or a[14]!='VERB':
                continue
            # The supplemental head itself incorporates pra + i or the
            # denominal -āy-. Reject every other prefixed or derived entry.
            if (a[9] or a[10]) and (a[11],a[8],a[9],a[10]) not in {
                    ('163183','pre','i','pra'),('218735','pruṣāy','pruṣ','')}:
                continue
            verse = '.'.join(a[:3])
            system = SUB.get(a[19],'-')
            la = 'Let' if system=='Lat' else MODES.get(a[19])
            if not la or a[16] not in '123' or a[18] not in '123':
                continue
            i = (3-int(a[18]))*3+int(a[16])-1
            try:
                word = slp(a[7])
            except (KeyError,ValueError):
                continue
            matches = {}
            for c in by_id[a[11]]:
                profile = gana_profile(c)
                for v in 'pa':
                    if profile.declared!='-' and v not in profile.declared:
                        continue
                    q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,
                                        chandasi=True,let_stem=None if system=='-' else system)
                    for key,(_,pat,ops) in candidates(q,system):
                        op,end = pat.split(ops,i)
                        surface = stem(profile.base,profile.gana,op)+end
                        if (augment(surface) if la in PAST else surface)==word:
                            matches.setdefault((c,v),key)
            if len(matches)!=1:
                continue
            (c,v),key = next(iter(matches.items()))
            marks = accent(word,tokens.get(verse,()))
            if marks:
                rows.add((c,v,la,i,system,key,marks,verse,a[12]))
    with out.open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(sorted(rows))
    print(len(rows),'readings',len({r[0] for r in rows}),'IDs')


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
