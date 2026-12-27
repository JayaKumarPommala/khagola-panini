"""Rebuild isolated tokens from the DCS morphological text and both padapāṭhas."""
import csv
from pathlib import Path
import sys
from build_rigveda_047 import accent,pada_words
from sanskrit_engine.families_049 import JUNCTIONS
from sanskrit_engine.gana_045 import slp

# Token, supplemental ID, lexical identity. Identical strings need not denote
# the same sense. RV 6.28.3 has naś 'perish', 10.27.20 'reach'.
TOKENS = {
    '4530843':('01.2004','156254'), '4501015':('01.2299','158901'),
    '4304749':('01.2424','157258'), '4560559':('01.2426','157399'),
    '4717759':('03.2017','218831'), '4399980':('05.2018','160126'),
    **{t:('03.2021','157375') for t in ('4620580','4413700','4416378','4333717','4357330')},
}


def build(dcs,pada,xml,out):
    tokens = dict(pada_words(pada,xml))
    rows = []
    with dcs.open(encoding='utf8') as f:
        for line in f:
            x = line.rstrip().split('#')
            if len(x)<20 or x[12] not in TOKENS:
                continue
            c,lemma = TOKENS[x[12]]
            v = 'a' if c=='01.2004' else 'p'
            i = (3-int(x[18]))*3+int(x[16])-1
            la = {'Present indikative':'Lat','Perfect imperative':'Lot'}[x[19]]
            w = ''.join(JUNCTIONS[c][v,la,i])
            verse = '.'.join(x[:3])
            marks = accent(w,tokens[verse])
            if (x[11]!=lemma or x[9] or x[10] or x[14]!='VERB' or slp(x[7])!=w or not marks):
                raise ValueError((c,x[12],verse))
            rows.append((c,v,la,i,'-','vedic',marks,verse,x[12]))
    if len(rows)!=len(TOKENS) or {r[-1] for r in rows}!=set(TOKENS):
        raise ValueError('missing or duplicate DCS token')
    with out.open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(sorted(rows))


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
