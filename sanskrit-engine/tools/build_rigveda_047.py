"""Rebuild from DCS rigveda.csv, rigveda.json and swara.xml. See run 17."""
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path
from sanskrit_engine import LexicalTinanta, RootRef
from sanskrit_engine.gana_045 import P,A,profiles,stem,sounds,render,PAST,augment,slp
from sanskrit_engine.lexical_native_042 import PE, NU
from sanskrit_engine.phonology import VOWELS
from sanskrit_engine.rigveda_047 import candidates

MODES = {'Present indikative':'Lat','Present imperative':'Lot','Imperfect':'Lan',
         'Present optative':'VidhiLin','Perfect indicative':'Lit','Future':'Lrt',
         'Conditional':'Lrn','Prekativ':'AshirLin','Root aorist (Ind.)':'Lun',
         'Athematic s aor. (Ind.)':'Lun','Athematic is aor. (Ind.)':'Lun',
         'Thematic aorist (Ind.)':'Lun','Redupl. Aorist (Ind.)':'Lun'}
SUB = {'Present conjunctive (subjunctive)':'Lat','Aorist conj./subj.':'Lun',
       'Perfect conjunctive (subj.)':'Lit'}


def pada_words(path, xml):
    if path.suffix=='.json':
        obj = json.loads(path.read_text(encoding='utf8'))
        lines = ((k,v['pada_dev_acc']) for k,v in obj.items() if v.get('pada_dev_acc'))
    else:
        lines = (line.rstrip().split('\t',1) for line in path.read_text(encoding='utf8').split('\n') if line)
    deva = {'.'.join(str(int(n)) for n in k.split('.')): [w.strip() for w in re.split('[।॥]',v)]
            for k,v in lines}
    # Transliterate corresponding Kannada codepoints without moving accents.
    table = {n:n-0x380 for n in range(0xc80,0xd00)}
    for entry in ET.parse(xml).getroot().findall('entry'):
        k = entry.attrib['rukkuid']
        words = [(w.text or '').translate(table).strip() for w in entry.findall('word')]
        # Repeated tokens are usable only if both witnesses agree on the
        # number of occurrences and there is only one accent reading.
        def group(items):
            groups = defaultdict(Counter)
            for w in items:
                groups[w.replace('॒','').replace('॑','')][w] += 1
            return groups
        devanagari = group(deva.get(k,[]))
        yield k, {next(iter(w)) for key,w in group(words).items()
                  if len(w)==1 and w==devanagari.get(key)}


def accent(word, tokens):
    seq = sounds(word)
    dev = render(seq,'devanagari')
    same = [w for w in tokens if w.replace('॑','').replace('॒','')==dev]
    if len(same)!=1:
        return
    token = same[0]
    # Keep a low-only word or one unambiguous udātta and its dependent
    # svarita. Reject independent, compound or irregular sign sequences.
    marks = ''
    offset = 0
    for j,x in enumerate(seq):
        if x in VOWELS:
            pos = len(render(seq[:j+1],'devanagari'))+offset
            mark = {'॒':'L','॑':'S'}.get(token[pos:pos+1],'_')
            offset += mark!='_'
            marks += mark
    if offset != len(token)-len(dev):
        return
    if re.fullmatch('L+',marks):
        return marks
    if re.fullmatch('L*_(S_*)?',marks):
        return marks.replace('_','U',1).replace('_','N')


# Sense decisions for competing homographs, restricted to a particular
# stem system. Never infer the gaṇa from the DCS lemma by itself.
SENSE = {
    ('156168','Let','Lat'):'08.0010',  # kṛ, karaṇe
    ('158145','Lat','-'):'01.2294',    # sidh, repel
    ('158145','Lot','-'):'01.2294',
    ('159581','Lat','-'):'06.2017',    # majj, sink
    ('218704','Lat','-'):'06.2061',    # inv, drive
    ('218704','Lot','-'):'06.2061',
    ('218704','Let','Lat'):'06.2061',
}


def build(dcs,pada,xml,out):
    tokens = dict(pada_words(pada,xml))
    from sanskrit_engine.vedic_048 import THEMES, JUNCTIONS, SUBJUNCTIVE
    roots = defaultdict(list)
    for c,p in profiles().items():
        if 'review-050' in p.flags or 'review-049' in p.flags or "review-048" in p.flags or c in THEMES or c in JUNCTIONS or c in SUBJUNCTIVE:
            continue  # frozen Run 17 candidate inventory
        roots[p.base].append(c)

    @lru_cache(None)
    def choices(lemma,la,i,system):
        result = defaultdict(dict)
        for c in roots[lemma]:
            p = profiles()[c]
            for v in 'pa':
                q = LexicalTinanta(RootRef(c),la,PE[i//3],NU[i%3],P if v=='p' else A,
                                    chandasi=True,let_stem=None if system=='-' else system)
                for key,(_,pat,ops) in candidates(q,system):
                    op,end = pat.split(ops,i)
                    word = stem(p.base,p.gana,op)+end
                    if la in PAST:
                        word = augment(word)
                    result[word].setdefault((c,v),key)
        return result

    rows = set()
    with dcs.open(encoding='utf8') as stream:
        for line in stream:
            a = line.rstrip('\n').split('#')
            if len(a)<20 or a[14]!='VERB' or a[9] or a[10]:
                continue
            verse = '.'.join(a[:3])
            system = SUB.get(a[19],'-')
            la = 'Let' if system!='-' else MODES.get(a[19])
            if not la or a[16] not in ('1','2','3') or a[18] not in ('1','2','3'):
                continue
            i = (3-int(a[18]))*3+int(a[16])-1
            try:
                lemma,word = slp(a[8]),slp(a[7])
            except (ValueError,KeyError):
                continue
            options = choices(lemma,la,i,system).get(word,{})
            target = SENSE.get((a[11],la,system))
            if target:
                options = {k:b for k,b in options.items() if k[0]==target}
            if len(options)!=1:
                continue
            (c,v),key = next(iter(options.items()))
            if c=='09.2015' and a[11]!='157393':
                continue  # do not transfer pṛ 'fill' to the protection entry
            marks = accent(word,tokens.get(verse,()))
            if marks:
                rows.add((c,v,la,i,system,key,marks,verse,a[12]))
    with out.open('w',encoding='utf8',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(sorted(rows))
    print(len(rows),'readings',len({x[0] for x in rows}),'IDs')


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
