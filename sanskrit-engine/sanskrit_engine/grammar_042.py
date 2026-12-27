"""Structured full-inventory request compiler for the pinned protocol-2 backend.

No output snapshots are used to generate forms. Native execution and explicit
external reference execution remain separately attributed.
"""
from dataclasses import dataclass
from .inventory_042 import root, enum, SLP

@dataclass(frozen=True)
class RootRef:
    code: str
    prefixes: tuple[str,...]=()
    sanadi: tuple[str,...]=()
    # Gati and dhātu semantic qualifiers are explicit optional protocol data.
    gatis: tuple[tuple[int,str],...]=()
    artha: str|None=None

@dataclass(frozen=True)
class LexicalTinanta:
    root: RootRef
    lakara: str
    person: str
    number: str
    pada: str|None
    prayoga: str='Kartari'
    chandasi: bool=False
    svaras: bool=False
    skip_at_agama: bool=False
    let_stem: str|None=None

@dataclass(frozen=True)
class BasicStem:
    text: str
    nyap: bool=False
    avyaya: bool=False

@dataclass(frozen=True)
class NominalMember:
    stem: object
    gender: str
    case: str
    number: str='Eka'
    avyaya: bool=False
    bhashita_pumska: bool=False

@dataclass(frozen=True)
class Primary:
    root: RootRef
    suffix: str
    artha: str|None=None
    lakara: str|None=None
    prayoga: str|None=None
    upapada: NominalMember|None=None
    unadi: bool=False

@dataclass(frozen=True)
class Secondary:
    stem: object
    suffix: str
    artha: str|None=None

@dataclass(frozen=True)
class Samasa:
    members: tuple[NominalMember,...]
    kind: str
    stri: bool=False
    artha: str|None=None
    vigraha: NominalMember|None=None
    anushatikadi: bool=False

def flag(x):
    if type(x) is not bool:raise ValueError('explicit boolean required')
    return x

def word(x):
    if not isinstance(x,str) or not SLP.fullmatch(x):raise ValueError('plain SLP1 operand required')
    return x

def root_args(q):
    if not isinstance(q,RootRef):raise TypeError('RootRef required')
    e=root(q.code)
    if not isinstance(q.prefixes,tuple) or not isinstance(q.sanadi,tuple) or not isinstance(q.gatis,tuple):raise ValueError('immutable root qualifiers required')
    prefixes=list(e.prescribed_prefixes)+[word(p) for p in q.prefixes]
    gatis=[]
    # No free-form semantic/gati values accepted without a pinned inventory.
    if q.gatis:
        for ix,kind in q.gatis:
            if type(ix) is not int or not 0<=ix<len(prefixes):raise ValueError('invalid gati position')
            if any(j==ix for j,_ in gatis):raise ValueError('duplicate gati position')
            gatis.append([ix,enum('GatiKind',kind)])
    if q.artha is not None and q.artha not in ('Vidhunana','Snehavipatana','Hetubhaya','Gati'):raise ValueError('invalid DhatuArtha')
    return {'Mula':{'aupadeshika':e.upadesa,'gana':e.gana,'antargana':e.antargana,'prefixes':prefixes,
                    'sanadi':[enum('Sanadi',s) for s in q.sanadi],'gatis':gatis,'artha':q.artha}}

def member_args(q,depth=0):
    if not isinstance(q,NominalMember):raise TypeError('NominalMember required')
    return {'pratipadika':stem_args(q.stem,depth+1),'linga':enum('Linga',q.gender),
            'vibhakti':enum('Vibhakti',q.case),'vacana':enum('Vacana',q.number),
            'is_avyaya':flag(q.avyaya),'is_bhashita_pumska':flag(q.bhashita_pumska)}

def primary_args(q,depth=0):
    if depth>64:raise ValueError('nested derivation depth exceeded')
    return {'dhatu':root_args(q.root),'krt':{'Unadi' if flag(q.unadi) else 'Base':enum('Unadi' if q.unadi else 'BaseKrt',q.suffix)},
            'artha':enum('KrtArtha',q.artha,optional=True),'lakara':enum('Lakara',q.lakara,optional=True),
            'prayoga':enum('Prayoga',q.prayoga,optional=True),'upapada':member_args(q.upapada,depth+1) if q.upapada is not None else None,'require':None}
def secondary_args(q,depth=0):
    return {'pratipadika':stem_args(q.stem,depth+1),'taddhita':enum('Taddhita',q.suffix),
            'artha':enum('TaddhitaArtha',q.artha,optional=True),'require':None}
def samasa_args(q,depth=0):
    if not isinstance(q.members,tuple) or len(q.members)<2:raise ValueError('two or more typed compound members required')
    return {'padas':[member_args(m,depth+1) for m in q.members],'samasa_type':enum('SamasaType',q.kind),
            'stri':flag(q.stri),'artha':enum('SamasaArtha',q.artha,optional=True),
            'vigraha_pada':member_args(q.vigraha,depth+1) if q.vigraha is not None else None,
            'anushatikadi':flag(q.anushatikadi)}
def stem_args(q,depth=0):
    if depth>64:raise ValueError('nested derivation depth exceeded')
    if isinstance(q,BasicStem):return {'Basic':{'text':word(q.text),'is_nyap':flag(q.nyap),'is_avyaya':flag(q.avyaya)}}
    if isinstance(q,Primary):return {'Krdanta':primary_args(q,depth)}
    if isinstance(q,Secondary):return {'Taddhitanta':secondary_args(q,depth)}
    if isinstance(q,Samasa):return {'Samasa':samasa_args(q,depth)}
    raise TypeError('typed stem required')

def compile_request(q,*,chandasi=False,svaras=False):
    """Compile without consulting expected surfaces; retained typed arguments."""
    if isinstance(q,LexicalTinanta):
        if q.lakara=='Let' and not q.chandasi:raise ValueError('Leṭ requires Vedic register')
        if q.let_stem is not None and q.lakara!='Let':raise ValueError('let_stem only with Leṭ')
        kind='tinanta';args={'dhatu':root_args(q.root),'lakara':enum('Lakara',q.lakara),'purusha':enum('Purusha',q.person),
          'vacana':enum('Vacana',q.number),'pada':enum('DhatuPada',q.pada,optional=True),'prayoga':enum('Prayoga',q.prayoga),
          'skip_at_agama':flag(q.skip_at_agama),'let_stem':enum('LetStem',q.let_stem,optional=True)}
        chandasi,svaras=q.chandasi,q.svaras
    elif isinstance(q,RootRef):kind='dhatu';args=root_args(q)
    elif isinstance(q,Primary):kind='krdanta';args=primary_args(q)
    elif isinstance(q,Secondary):kind='taddhitanta';args=secondary_args(q)
    elif isinstance(q,Samasa):kind='samasa';args=samasa_args(q)
    elif isinstance(q,NominalMember):kind='subanta';args=member_args(q)
    elif isinstance(q,BasicStem):kind='pratipadika';args=stem_args(q)
    else:raise TypeError('typed grammar request required')
    return {'kind':'rust_current_'+kind,'args':args,'options':{'chandasi':flag(chandasi),'svaras':flag(svaras),'nlp':False}}

@dataclass(frozen=True)
class ReferenceResult:
    status: str
    branches: tuple
    reason: str=''
    engine: str='vidyut-pinned-protocol-2'
    @property
    def completed(self):return self.status=='complete'

class FullReferenceEngine:
    """Explicit, live Rust reference route; no Python wheel dependency or fallback."""
    def __init__(self,executable=None):
        self.executable=executable;self._backend=None
    def derive(self,q,*,chandasi=False,svaras=False):
        try:request=compile_request(q,chandasi=chandasi,svaras=svaras)
        except (TypeError,ValueError,KeyError) as exc:return ReferenceResult('invalid',(),str(exc))
        from .rust_reference import RustReplay
        try:
            if self._backend is None:self._backend=RustReplay(self.executable,current=True)
            branches=self._backend.derive(request)
        except RuntimeError as exc:return ReferenceResult('backend_unavailable',(),str(exc))
        except ValueError as exc:return ReferenceResult('rejected',(),str(exc))
        return ReferenceResult('complete' if branches else 'no_derivation',branches)
    def close(self):
        if self._backend is not None:self._backend.close();self._backend=None
    def __enter__(self):return self
    def __exit__(self,*_):self.close()
