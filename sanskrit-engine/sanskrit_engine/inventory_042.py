"""Pinned Dhātupāṭha and grammatical argument inventory (not output lookup)."""
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
from types import MappingProxyType
import csv, json, re

REVISION='b93b06f6e82f3205fa0ab7a3fc648171616a7fe6'
ROOT_FILES=('dhatupatha_042.tsv','extra_dhatus_042.tsv')
GANAS=('Bhvadi','Adadi','Juhotyadi','Divadi','Svadi','Tudadi','Rudhadi','Tanadi','Kryadi','Curadi')
SLP=re.compile(r'[aAiIuUfFxXeEoOMHkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshL]+\Z')
UPADESA=re.compile(r'[aAiIuUfFxXeEoOMHkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshL~\\^]+\Z')

@dataclass(frozen=True)
class RootEntry:
    code: str
    upadesa: str
    artha: str
    gana: str
    antargana: str|None
    prescribed_prefixes: tuple[str,...]
    source: str
    @property
    def gap(self):return self.upadesa=='-'

def metadata(code,upadesa):
    g,n=map(int,code.split('.'))
    gana=GANAS[g-1]
    sub=None
    for gg,lo,hi,name in ((1,867,932,'Ghatadi'),(6,93,137,'Kutadi'),
                          (10,192,236,'Akusmiya'),(10,279,337,'Asvadiya'),(10,338,388,'Adhrshiya')):
        if g==gg and lo<=n<=hi:sub=name
    prefixes=('aDi',) if upadesa in ('i\\N','i\\k') else ('AN',) if upadesa=='SAsu~\\' or (g==10 and upadesa=='za\\da~') else ()
    return gana,sub,prefixes

@lru_cache(maxsize=1)
def root_inventory():
    result={}
    for name in ROOT_FILES:
        with files('sanskrit_engine').joinpath('data',name).open(encoding='utf8',newline='') as f:
            reader=csv.DictReader(f,delimiter='\t')
            if reader.fieldnames!=['code','dhatu','artha']:raise ValueError('root inventory header mismatch')
            for row in reader:
                code,up,artha=(row[k] for k in reader.fieldnames)
                if not re.fullmatch(r'(0[1-9]|10)\.\d{4}',code) or code in result or (up!='-' and not UPADESA.fullmatch(up)):
                    raise ValueError('invalid or repeated source root '+code)
                result[code]=RootEntry(code,up,artha,*metadata(code,up),name)
    return MappingProxyType(result)

@lru_cache(maxsize=1)
def grammar_inventory():
    raw=json.loads(files('sanskrit_engine').joinpath('data','grammar_inventory_042.json').read_text(encoding='utf8'))
    if any(not v or len(set(v))!=len(v) for v in raw.values()):raise ValueError('malformed grammar inventory')
    return MappingProxyType({k:tuple(v) for k,v in raw.items()})

def root(code):
    e=root_inventory().get(code)
    if e is None or e.gap:raise ValueError('unknown or non-root Dhātupāṭha position: '+str(code))
    return e

def lookup(upadesa):
    """Return all identities; never silently merge homonymous roots."""
    return tuple(e for e in root_inventory().values() if not e.gap and e.upadesa==upadesa)

def enum(kind,value,*,optional=False):
    if optional and value is None:return None
    if value not in grammar_inventory()[kind]:raise ValueError('invalid '+kind+': '+str(value))
    return value
