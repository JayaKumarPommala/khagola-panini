"""Class- and sense-qualified supplemental readings, including isolated citations."""
import csv
from dataclasses import replace
from importlib.resources import files
from functools import lru_cache
from .families_047 import readings
from .gana_045 import PRESENT, Pattern, P, A, stem
from .lexical_native_042 import PE,NU

# Only the cited active reading replaces a conflicting inferred middle tag.
ACTIVE = {'04.2022','05.2018','05.2019','05.2031'}
SHARED = {'04.2022':'06.0102','05.2031':'01.0743'}

# Kāśikā 7.2.78, loss of śyan in chandas.
JAN = {('Lat',3):('jan','ize'), ('Lat',5):('jan','iDve'),
       ('Lot',3):('jan','izva'), ('Lot',5):('jan','iDvam')}

# Different analyses of the same surface stay separate. The index builder
# requires a matching DCS token and agreement between both padapāṭhas.
JUNCTIONS = {
    '01.2004':{('a','Lat',0):('cay','ate')},
    '01.2299':{('p','Lat',3):('yot','si')},
    '01.2424':{('p','Lat',2):('naS','anti')},
    '01.2426':{('p','Lat',2):('naS','anti')},
    '03.2017':{('p','Lat',1):('vivik','taH')},
    '03.2021':{('p','Lot',0):('didez','wu'),('p','Lot',3):('didiq','Qi'),
               ('p','Lot',5):('didiz','wana')},
    '05.2018':{('p','Lat',2):('daBnuv','anti')},
}


@lru_cache(maxsize=1)
def records():
    path = files('sanskrit_engine').joinpath('data','sources_049.tsv')
    with path.open(encoding='utf8') as stream:
        return tuple(tuple(r) for r in csv.reader(stream,delimiter='\t'))


def extend(data,install):
    for code,base,voices,recipe,ref,token in records():
        p = data[code]
        if (not p.supplemental or p.licenses or p.cited or p.base!=base or not token
                or 'review-049' in p.flags or voices not in ('p','a','pa')
                or (code not in ACTIVE and p.declared!='-' and set(voices)-set(p.declared))):
            raise ValueError(code)
        flags = tuple(x for x in p.flags if x!='no-supported-class-witness')
        if code in ACTIVE:
            if p.declared!='a' or voices!='p':
                raise ValueError(code)
            flags += ('source-corrected-pada',)
        if code=='01.2446':
            flags += ('FSKD:27467',)
        data[code] = replace(p,flags=flags+('review-049',ref),
                             declared=voices if p.declared=='-' or code in ACTIVE else p.declared)
        if recipe.startswith('vedic:') or recipe=='junction':
            continue
        for v in voices:
            evidence = 'DP:'+recipe if recipe[0].isdigit() else ref
            for la,expr in readings(p,v,recipe,data):
                install(code,v,la,expr,evidence)
            if code in SHARED:
                target = data[SHARED[code]]
                for (tv,la),(pattern,ops) in target.licenses.items():
                    if tv==v and la not in PRESENT:
                        parts = ['!'+stem(target.base,target.gana,op) for op in ops]
                        install(code,v,la,':'.join((pattern.name,*parts)),'DP:'+target.code)
            if code=='01.2270':
                install(code,v,'Lit','RD:!mamfd',ref)
            if code=='01.2388':
                install(code,v,'Lun','Is:=',ref)
            if not all((v,la) in data[code].licenses for la in PRESENT):
                raise ValueError((code,v))


def isolated(q):
    """A finite form quoted in a Vedic list licenses only its own junction."""
    if (q.root.code=='02.2038' and q.chandasi and q.pada==A and q.prayoga=='Kartari'
            and not (q.skip_at_agama or q.svaras or q.let_stem or q.root.artha
                     or q.root.sanadi or q.root.prefixes or q.root.gatis)):
        pair = JAN.get((q.lakara,PE.index(q.person)*3+NU.index(q.number)))
        if pair:
            part,end = pair
            return 'a',Pattern('KV:72078',(end,)*9,'000000000'),('!'+part,)
    if (q.chandasi and q.lakara=='Lat' and q.pada==P and q.prayoga=='Kartari'
            and q.person=='Prathama' and q.number=='Eka' and not (q.skip_at_agama
            or q.svaras or q.let_stem or q.root.artha or q.root.sanadi or q.root.prefixes
            or q.root.gatis)):
        for code,_,_,recipe,ref,_ in records():
            if code==q.root.code and recipe.startswith('vedic:'):
                _,part,end = recipe.split(':')
                return 'p',Pattern(ref,(end,)*9,'000000000'),('!'+part,)
