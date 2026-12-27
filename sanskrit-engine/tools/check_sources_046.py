"""Check Sanskrit data against the actual native output. See Run 16 for inputs."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

from sanskrit_engine import LexicalTinanta, RootRef, derive_prakriya, gana_profile
from sanskrit_engine.gana_045 import P, A, iast, slp, LAS
from sanskrit_engine.lexical_native_042 import PE, NU
from sanskrit_engine.phonology import parse, render
from sanskrit_engine.vedic_046 import witnesses

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return path.read_text(encoding='utf8')


def source_index(directory):
    entries = {}
    for name in ('skd', 'vcp'):
        raw = read(directory / (name+'_verb1.txt'))
        for block in raw.split(';; Case ')[1:]:
            header, body = block.split('\n', 1)
            number = re.search(r'L=([^,]+)', header)[1]
            lemma = re.search(r'mw=([^ ,\n]+)', header)[1]
            # Remove typographical line wraps, preserving word boundaries.
            text = body.split(';---')[0].replace('-\n<>', '').replace('\n<>', ' ')
            entries[name.upper()+':'+number] = lemma, text
    return entries


def vedic_index(directory):
    rv = {}
    for line in read(directory/'pada-and-analysis.dat').splitlines()[1:]:
        book, hymn, verse, pada, text, lemmas, *_ = line.split('\t')
        if len(text.split()) == len(lemmas.split()):
            rv[f'RV{book}.{hymn}.{verse}{pada}'] = set(zip(text.split(), lemmas.split()))
    ud = {}
    for split in ('train','test','dev'):
        with (directory/f'sa_vedic-ud-{split}.conllu').open(encoding='utf8') as stream:
            for line in stream:
                if line.startswith('# sent_id'):
                    sid = line.strip().split()[-1]
                elif 'Mood=Sub' in line and not line.startswith('#'):
                    index, word, lemma, _, _, features, *_ = line.split('\t')
                    tags = dict(item.split('=') for item in features.split('|'))
                    cell = (3-int(tags['Person']))*3 + ['Sing','Dual','Plur'].index(tags['Number'])
                    ud[f'UD{sid}:{index}'] = word, lemma, cell
    return rv, ud


def check(directory):
    counts = Counter()
    dhatus = {row['baseindex']:row for row in json.loads(read(directory/'data.txt'))['data']}
    sources = source_index(directory)
    rows = read(ROOT/'sanskrit_engine/data/sources_046.tsv').splitlines()
    for code, base, link, voices, part in list(csv.reader(rows, delimiter='\t'))[1:]:
        if link.startswith('DP:'):
            target = dhatus[link[3:]]
            pada = {'P':'p','A':'a','U':'pa'}[target['pada']]
            if (target['artha'] != part or int(target['gana']) != int(code[:2]) or
                    set(voices)-set(pada) or gana_profile(link[3:]).base != base):
                raise ValueError((code, link, part))
            counts['primary_links'] += 1
            continue
        lemma, text = sources[link]
        if lemma != base:
            raise ValueError((link, lemma, base))
        tokens = set(re.findall('[A-Za-z]+', text))
        for voice in voices:
            for la in LAS:
                q = LexicalTinanta(RootRef(code), la, PE[0], NU[0], P if voice=='p' else A)
                result = derive_prakriya(q)
                if not result.completed:
                    if la == 'Lat':
                        raise ValueError(q)
                    continue
                word = slp(result.output)
                if word in tokens:
                    counts['literal_'+la] += 1
                elif la == 'Lat' and voice=='a' and word.endswith('te') and re.search(
                        r'\b'+word[:-2]+r'ti[ -]+te\b', text):
                    counts['abbreviated_Lat'] += 1
                elif la == 'Lat' or (la in ('Lun','Lit') and not code.startswith('10.')):
                    raise ValueError((link, q, word))
                else:
                    counts['other_modeled_third_singular'] += 1

    rv, ud = vedic_index(directory)
    commentaries = {key:json.loads(read(directory/name)) for key,name in
                    [('KV','kashika.txt'),('SK','kaumudi.txt')]}
    for (code, v, i, system), (_, citation) in witnesses().items():
        request = LexicalTinanta(RootRef(code),'Let',PE[i//3],NU[i%3],
                                 P if v=='p' else A,chandasi=True,let_stem=system)
        word = derive_prakriya(request).output
        if citation.startswith('RV'):
            loc, tag = citation.split('/')
            lemma = iast(gana_profile(code).base)
            if (word,lemma) not in rv[loc] or ud[tag] != (word,lemma,i):
                raise ValueError((citation, request, word))
            counts['RV_and_UD'] += 1
        else:
            a, b, n = map(int, citation[2:].split('.'))
            entry = commentaries[citation[:2]][str(a*10000+b*1000+n)]
            text = entry.replace('॑','').replace('॒','')
            if citation == 'KV3.4.96':
                text = text.replace('पशूनामीशै', 'पशूनाम् ईशै')
            if render(parse(word),'devanagari') not in re.split(r'[\s।,]+', text):
                raise ValueError((citation, request, word))
            counts[citation[:2]] += 1
    q = LexicalTinanta(RootRef('02.2018'),'Lat',PE[0],NU[0],P,chandasi=True)
    for location in ('RV1.173.6d','RV6.13.3b'):
        if (derive_prakriya(q).output,'bhṛ') not in rv[location]:
            raise ValueError(location)
        counts['RV_bharti'] += 1
    print(json.dumps(counts, indent=2, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    check(parser.parse_args().directory)
