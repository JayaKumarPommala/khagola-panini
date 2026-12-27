"""Vedic subjunctive. Keep cited choices separate from explicit modeling."""
import csv
from functools import lru_cache
from importlib.resources import files
from .gana_045 import P, A, Pattern, stem, selected_rule
from .lexical_native_042 import PE, NU

# First member is the productive choice. Other branches require witnesses.
ACTIVE = ('ati at','ataH','an','asi aH','aTaH','aTa','Ani A','Ava AvaH','Ama AmaH')
MIDDLE = ('ate AtE','Ete','anta ante AntE','ase AsE','ETe','aDve ADvE','E','AvahE','AmahE Amahe')
# Explicit stem-family readings. A surface tagged past in the treebank
# alone does not establish which principal part to use.
OTHER = {
    'Lun': {'01.0001':'Buv', '01.1137':'gam', '08.0010':'kar',
            '01.1049':'nez', '01.1151':'pakz', '01.1157':'yakz',
            '01.1159':'vakz', '01.1092':'Srav', '01.1164':'vAdiz',
            '06.0008':'joz', '02.0044':'yAs', '04.0069':'yoDiz'},
    'Lit': {'06.0008':'jujoz', '08.0001':'tatan', '01.1140':'tatap',
            '01.0039':'ciket', '01.0994':'buboD'},
}


def principal(profile, v, system):
    """Recover the strong prevocalic base shared with the Loṭ first dual."""
    if system != 'Lat':
        part = OTHER[system].get(profile.code)
        if part:
            return part, False
        return None
    present = profile.licenses.get((v,'Lat'))
    command = profile.licenses.get((v,'Lot'))
    if not present or not command or profile.cited:
        return None
    pattern, ops = command
    op, ending = pattern.split(ops, 7)
    strong = stem(profile.base, profile.gana, op) + ending
    suffix = 'Ava' if v == 'p' else 'AvahE'
    if not strong.endswith(suffix) or strong == suffix:
        return None
    long = present[0].name in ('T','AA','LongA','Na')
    return strong[:-len(suffix)], long


def endings(profile, v, system, long, i):
    options = (ACTIVE if v == 'p' else MIDDLE)[i].split()
    if long:
        options = ['A'+e[1:] if e.startswith('a') else e for e in options]
    if i == 6 and v == 'p' and system == 'Lat' and (v,'Lot') in profile.licenses:
        pat, ops = profile.licenses[v,'Lot']
        if pat.endings[6].endswith('Ri'):
            options[0] = 'ARi'
    return tuple(options)


@lru_cache(maxsize=1)
def witnesses():
    records = {}
    with files('sanskrit_engine').joinpath('data','vedic_046.tsv').open(encoding='utf8') as f:
        for c, v, cell, system, choice, citation in csv.reader(f, delimiter='\t'):
            key = c, v, int(cell), system
            if key in records or not citation or system not in ('Lat','Lit','Lun'):
                raise ValueError(key)
            records[key] = int(choice), citation
    return records


def select(q, profile):
    if (q.lakara=='Let' and q.chandasi and q.let_stem=='Lat' and q.prayoga!='Kartari'
            and q.pada==A and not q.svaras):
        from dataclasses import replace
        from .gana_045 import resolve
        ordinary = resolve(replace(q,lakara='Lat',let_stem=None,chandasi=False),profile)
        if not ordinary:
            return None
        _,pattern,ops = ordinary
        if pattern.name!='T':
            return None
        ends = tuple(endings(profile,'a','Lat',True,i)[0] for i in range(9))
        return 'a', Pattern('Lat modeled-yak',ends,pattern.groups),ops
    if (q.lakara != 'Let' or not q.chandasi or q.prayoga != 'Kartari' or
            q.pada not in (P,A) or q.svaras or q.skip_at_agama or q.root.prefixes or
            q.root.gatis or q.root.sanadi or q.root.artha):
        return None
    v = 'p' if q.pada == P else 'a'
    i = PE.index(q.person)*3+NU.index(q.number)
    for system in ((q.let_stem,) if q.let_stem else ('Lat','Lun','Lit')):
        record = witnesses().get((profile.code,v,i,system))
        if not record and (q.let_stem != 'Lat' or profile.supplemental):
            continue
        result = principal(profile,v,system)
        if not result:
            continue
        part, long = result
        choice, source = record or (0,'modeled-present')
        options = endings(profile,v,system,long,i)
        if not 0 <= choice < len(options):
            raise ValueError((profile.code,i,choice))
        ends = tuple(endings(profile,v,system,long,j)[choice if i == j else 0] for j in range(9))
        return v, Pattern(system+' '+source, ends, '000000000'), ('!'+part,)


def rules(profile, v, pattern, i):
    system = pattern.name.split()[0]
    rid = (selected_rule(profile.gana, 'Lat', v, '') if system == 'Lat'
           else '6.1.8' if system == 'Lit' else '3.1.43')
    end = pattern.endings[i]
    rule = '3.4.78'
    if v == 'a' and i in (1,4):
        rule = '3.4.95'
    elif v == 'a' and end.endswith('E'):
        rule = '3.4.96'
    elif v == 'p' and i in (0,2,3,6) and not end.endswith('i'):
        rule = '3.4.97'
    elif v == 'p' and i in (7,8) and not end.endswith('H'):
        rule = '3.4.98'
    return rid, rule
