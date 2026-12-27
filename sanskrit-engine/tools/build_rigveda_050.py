"""Reconcile supplemental junctions with DCS and two padapāṭhas."""
import csv
from pathlib import Path
import sys
from build_rigveda_047 import accent,pada_words,MODES,SUB
from sanskrit_engine.vedic_050 import JOINS,SUBJ
from sanskrit_engine.vedic_046 import endings
from sanskrit_engine.gana_045 import gana_profile,slp,augment

# DCS lexical IDs disambiguate homographs. pi/pī share the pyā reading.
LEXEMES = {
    '160380':('01.2254','01.2257'),
    '156168':('03.2011',), '158229':('04.2063',), '156150':('02.2037','06.2040'),
    '156584':('01.2301','10.2097'), '160126':('01.2352',),
    '157770':('02.2020',), '158770':('01.2005','01.2012','03.2004','03.2008'),
    '157784':('03.2007',), '156214':('03.2020',), '219597':('06.2041',),
    '219612':('06.2058','03.2012'), '159689':('09.2036',), '221062':('10.2065',),
    '221031':('10.2094',),
}
MODES = {**MODES,'Perfect optative':'VidhiLin','Perfect imperative':'Lot','Present injunctive':'Lan'}


def build(dcs,pada,xml,out):
    tokens = dict(pada_words(pada,xml))
    rows = []
    with dcs.open(encoding='utf8') as f:
        for line in f:
            x = line.rstrip().split('#')
            if (len(x)!=20 or x[14]!='VERB' or x[18] not in ('1','2','3')
                    or x[11] not in LEXEMES or x[10] or (x[9] and x[12] not in ('4726353','4304572'))):
                continue
            i = (3-int(x[18]))*3+int(x[16])-1
            verse = '.'.join(x[:3])
            system = SUB.get(x[19],'-')
            la = 'Let' if system!='-' else MODES.get(x[19])
            w = slp(x[7].replace('ṁ','ṃ'))
            if x[12]=='4726353' and w=='kUqayAtaH' and verse=='8.26.10':
                w = 'kULayAtaH'
            marks = accent(w,tokens.get(verse,()))
            if x[12] in ('4726353','4730889'):
                # Both padapāṭhas put the final low mark after visarga.
                marks = accent(w,{t.replace("ः॒","॒ः") for t in tokens[verse]})
            if not marks:
                continue
            for code in LEXEMES[x[11]]:
                if code=='03.2012' and system!='Lit':
                    continue
                if code=='10.2097' and x[12]!='4352809':
                    continue
                for v in ('p','a'):
                    if la=='Let' and (code,v,system) in SUBJ:
                        part,long = SUBJ[code,v,system]
                        for k,end in enumerate(endings(gana_profile(code),v,system,long,i)):
                            if w==part+end:
                                rows.append((code,v,la,i,system,'vedic50'+str(k),marks,verse,x[12]))
                    elif (code,v,la,i) in JOINS:
                        word = ''.join(JOINS[code,v,la,i])
                        if la=='Lan' and code=='01.2301':
                            word = augment(word)
                        if w==word:
                            rows.append((code,v,la,i,'-','junction50',marks,verse,x[12]))
    if (len(rows)!=len(set(rows)) or set(JOINS)-{r[:4] for r in rows}
            or set(SUBJ)-{(r[0],r[1],r[4]) for r in rows}):
        raise ValueError((set(JOINS)-{r[:4] for r in rows},set(SUBJ)-{(r[0],r[1],r[4]) for r in rows}))
    with out.open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(sorted(rows))


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
