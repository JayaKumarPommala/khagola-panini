"""Reconcile supplemental junctions with DCS and two padapāṭhas."""
import csv
from pathlib import Path
import sys
from build_rigveda_047 import accent,pada_words,MODES,SUB
from sanskrit_engine.vedic_051 import JOINS,SUBJ
from sanskrit_engine.vedic_046 import endings
from sanskrit_engine.gana_045 import gana_profile,slp

# DCS lexical IDs disambiguate homographs. pi/pī share the pyā reading.
LEXEMES = {
    '157233':('01.2284',),
    '156255':('02.2036',), '219440':('04.2016',), '158389':('02.2014',),
    '156148':('04.2019','06.2014'), '158770':('02.2006','02.2009'),
}
MODES = {**MODES,'Perfect optative':'VidhiLin'}


def build(dcs,pada,xml,out):
    tokens = dict(pada_words(pada,xml))
    rows = []
    with dcs.open(encoding='utf8') as f:
        for line in f:
            x = line.rstrip().split('#')
            if (len(x)!=20 or x[14]!='VERB' or x[18] not in ('1','2','3')
                    or x[11] not in LEXEMES or x[10] or x[9]):
                continue
            i = (3-int(x[18]))*3+int(x[16])-1
            verse = '.'.join(x[:3])
            system = SUB.get(x[19],'-')
            la = 'Let' if system!='-' else MODES.get(x[19])
            w = slp(x[7].replace('ṁ','ṃ'))
            marks = accent(w,tokens.get(verse,()))
            if not marks:
                continue
            for code in LEXEMES[x[11]]:
                if code=='01.2284' and (verse,x[12])!=('1.58.1','4401258'):
                    continue
                for v in ('p','a'):
                    if la=='Let' and (code,v,system) in SUBJ:
                        part,long = SUBJ[code,v,system]
                        for k,end in enumerate(endings(gana_profile(code),v,system,long,i)):
                            if w==part+end:
                                rows.append((code,v,la,i,system,'vedic51'+str(k),marks,verse,x[12]))
                    elif (code,v,la,i) in JOINS:
                        word = ''.join(JOINS[code,v,la,i])
                        if w==word:
                            rows.append((code,v,la,i,'-','junction51',marks,verse,x[12]))
    if (len(rows)!=len(set(rows)) or set(JOINS)-{r[:4] for r in rows}
            or set(SUBJ)-{(r[0],r[1],r[4]) for r in rows}):
        raise ValueError((set(JOINS)-{r[:4] for r in rows},set(SUBJ)-{(r[0],r[1],r[4]) for r in rows}))
    with out.open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(sorted(rows))


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
