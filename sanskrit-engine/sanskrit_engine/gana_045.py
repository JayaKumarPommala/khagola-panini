"""Shared Gaṇa and lakāra morphology in phoneme-aligned SLP1.

Lexical data consists of licensed stem operations and principal parts. No
reference engine, complete surface paradigms or request-keyed form cache.
"""
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
from types import MappingProxyType
import csv
from .inventory_042 import root_inventory, root, SLP
from .input_adapter import _TO_IAST
from .phonology import parse, render

P='Parasmaipada'
A='Atmanepada'
LAS=('Lat','Lot','Lan','VidhiLin','Lrt','Lrn','Lut','AshirLin','Lit','Lun')
NAMES=('lat','lot','lang','vidhiling','lrut','lrung','lut','ashirling','lit','lung')
PRESENT=LAS[:4]
PAST=('Lan','Lrn','Lun')
VOWELS='aAiIuUfFxXeEoO'
VRDDHI=dict(zip(VOWELS,('A','A','E','E','O','O','Ar','Ar','Al','Al','E','E','O','O')))
REVERSE={v:k for k,v in _TO_IAST.items()}
def slp(iast):
    return ''.join(REVERSE[x] for x in parse(iast))
def sounds(word):
    return tuple(_TO_IAST[c] for c in word)
def iast(word):
    return render(sounds(word))

def augment(word):
    return VRDDHI[word[0]]+word[1:] if word[0] in VRDDHI else 'a'+word

def grade(r,vrddhi=False):
    """Final vowel or light penultimate. Licensing is specific to a stem."""
    i=len(r)-1 if r[-1] in VOWELS else len(r)-2
    if i<0 or r[i] not in VOWELS:return r
    if vrddhi:v=VRDDHI[r[i]]
    else:v={'i':'e','I':'e','u':'o','U':'o','f':'ar','F':'ar','x':'al'}.get(r[i],r[i])
    if i==len(r)-1:v={'e':'ay','o':'av','E':'Ay','O':'Av'}.get(v,v)
    return r[:i]+v+r[i+1:]

def nasal(r):
    group=next((n for letters,n in [('kKgG','N'),('cCjJ','Y'),('wWqQ','R'),('tTdD','n'),('pPbB','m')] if r[-1] in letters),'M')
    return r[:-1]+group+r[-1]

def reduplicate(r):
    i=next((i for i,c in enumerate(r) if c in VOWELS),None)
    if not i:return ''
    c=r[1] if i>1 and r[0] in 'Szs' and r[1] in 'kKcCwWtTpP' else r[0]
    c=c.translate(str.maketrans('kKgGhCJWQTD PB'.replace(' ',''),'ccjjjcjwqtdpb'))
    return c+('i' if r[i] in 'iIeE' else 'u' if r[i] in 'uUoO' else 'a')

@lru_cache(maxsize=4096)
def operations(r,g):
    """Named productive transformations. An unlicensed operation cannot run."""
    base=grade(r);high=grade(r,True);red=reduplicate(r)
    ops={'=':r,'G':base,'V':high,'Y':r+'y','GY':base+'y','N':nasal(r),
         'D':red+r,'DG':red+base,'DV':red+high}
    if g==1:ops={'Bhu':base,**ops}
    elif g==2:ops={'Ad':r,'AdG':base,**ops}
    elif g==3:ops={'Ju':red+r,'JuG':red+base,**ops}
    elif g==4:ops={'Div':r+'y',**ops}
    elif g==5:ops={'Su':r+'n','SuR':r+'R',**ops}
    elif g==6:ops={'Tud':r,'TudN':nasal(r),**ops}
    elif g==7:ops={'Rudh':nasal(r),'RudhS':r[:-1]+'na'+r[-1],**ops}
    elif g==8:ops={'Tan':r,**ops}
    elif g==9:ops={'Kri':r+'n','KriR':r+'R',**ops}
    elif g==10:ops={'Cur':base+'ay','CurV':high+'ay','Cur0':r+'ay',**ops}
    return MappingProxyType(ops)

def stem(r,g,recipe):
    if recipe.startswith('!'):
        part=recipe[1:]
        if not SLP.fullmatch(part):raise ValueError('invalid principal part')
        return part
    return operations(r,g)[recipe]

# Families group cells sharing one lexical allomorph. Cell order is
# prathama, madhyama, uttama, each singular, dual, plural.
@dataclass(frozen=True)
class Pattern:
    name: str
    endings: tuple
    groups: str
    def __post_init__(self):
        if len(self.endings)!=9 or len(self.groups)!=9:raise ValueError(self.name)
    def split(self,parts,i):
        return parts[int(self.groups[i])],self.endings[i]

PATTERNS={}
def add(la,v,name,ends,groups='000000000'):
    key=(la,v,name)
    if key in PATTERNS:raise ValueError(key)
    PATTERNS[key]=Pattern(name,tuple(ends.split()),groups)

def pair(la,name,p,a):
    add(la,'p',name,p)
    add(la,'a',name,a)

pair('Lat','T','ati ataH anti asi aTaH aTa Ami AvaH AmaH','ate ete ante ase eTe aDve e Avahe Amahe')
pair('Lot','T','atu atAm antu a atam ata Ani Ava Ama','atAm etAm antAm asva eTAm aDvam E AvahE AmahE')
add('Lot','p','TR','atu atAm antu a atam ata ARi Ava Ama')
pair('Lan','T','at atAm an aH atam ata am Ava Ama','ata etAm anta aTAH eTAm aDvam e Avahi Amahi')
pair('VidhiLin','T','et etAm eyuH eH etam eta eyam eva ema','eta eyAtAm eran eTAH eyATAm eDvam eya evahi emahi')
# Adādi long ā, Juhotyādi reduplicated strong/weak, Rudhādi junctions.
add('Lat','p','AA','ti taH nti si TaH Ta mi vaH maH')
add('Lan','p','AA','t tAm n H tam ta m va ma')
add('Lot','p','AA','tu tAm ntu hi tam ta ni va ma')
for ending in ('si','zi'):
    for plural in ('anti','ati'):
        add('Lat','p','C'+ending+plural,'ti taH '+plural+' '+ending+' TaH Ta mi vaH maH','012011011')
add('Lat','a','C','te Ate ate se ATe Dve e vahe mahe','011010100')
add('Lat','a','CZ','te Ate ate ze ATe Dve e vahe mahe','011010100')
add('Lan','a','C','ta AtAm ata TAH ATAm Dvam i vahi mahi','011010100')
add('Lan','p','C','t tAm an H tam ta am va ma','012011211')
add('Lan','p','J','t tAm uH H tam ta m va ma','012011011')
add('Lat','p','Rd','atti taH danti atsi TaH Ta admi dvaH dmaH')
add('Lan','p','Rd','at tAm dan at tam ta adam dva dma')
add('Lat','a','Rd','te dAte date tse dATe Dve de dvahe dmahe')
add('Lat','p','Rk','akti ktaH janti akzi kTaH kTa ajmi jvaH jmaH','012011022')
add('Lat','a','Rk','kte jAte jate kze jATe gDve je jvahe jmahe','011010111')
for vv in ('v','uv'):
    key='Nu'+vv
    pair('Lat',key,'oti utaH '+vv+'anti ozi uTaH uTa omi uvaH umaH',
         'ute '+vv+'Ate '+vv+'ate uze '+vv+'ATe uDve '+vv+'e uvahe umahe')
    pair('Lan',key,'ot utAm '+vv+'an oH utam uta avam uva uma',
         'uta '+vv+'AtAm '+vv+'ata uTAH '+vv+'ATAm uDvam '+vv+'i uvahi umahi')
    pair('Lot',key,'otu utAm '+vv+'antu uhi utam uta avAni avAva avAma',
         'utAm '+vv+'AtAm '+vv+'atAm uzva '+vv+'ATAm uDvam avE avAvahE avAmahE')
    add('Lot','p',key+'0','otu utAm '+vv+'antu u utam uta avAni avAva avAma')
    add('Lot','p',key+'R','otu utAm '+vv+'antu uhi utam uta avARi avAva avAma')
pair('Lat','Na','Ati ItaH anti Asi ITaH ITa Ami IvaH ImaH','Ite Ate ate Ize ATe IDve e Ivahe Imahe')
pair('Lan','Na','At ItAm an AH Itam Ita Am Iva Ima','Ita AtAm ata ITAH ATAm IDvam i Ivahi Imahi')
pair('Lot','Na','Atu ItAm antu Ihi Itam Ita Ani Ava Ama','ItAm AtAm atAm Izva ATAm IDvam E AvahE AmahE')
add('Lot','p','NaR','Atu ItAm antu Ihi Itam Ita ARi Ava Ama')
add('Lot','p','NaA','Atu ItAm antu Ana Itam Ita Ani Ava Ama')
pair('VidhiLin','C','yAt yAtAm yuH yAH yAtam yAta yAm yAva yAma','Ita IyAtAm Iran ITAH IyATAm IDvam Iya Ivahi Imahi')
# Future systems. sya, ṣya and iṣya are kept separate from tāsi.
for la,ref in [('Lrt','Lat'),('Lrn','Lan')]:
    for v in 'pa':
        for name,affix in [('it','izy'),('anit','sy'),('satva','zy')]:
            add(la,v,name,' '.join(affix+x for x in PATTERNS[ref,v,'T'].endings))
for name,affix in [('it','it'),('t','t'),('retro','w'),('asp','D'),('retroasp','Q')]:
    for v,suffixes in [('p','A ArO AraH Asi AsTaH AsTa Asmi AsvaH AsmaH'),('a','A ArO AraH Ase AsATe ADve Ahe Asvahe Asmahe')]:
        add('Lut',v,name,' '.join(affix+x for x in suffixes.split()))
add('AshirLin','p','Y','yAt yAstAm yAsuH yAH yAstam yAsta yAsam yAsva yAsma')
for sib in ('s','z','iz'):
    for dh in ('D','Q'):
        add('AshirLin','a',sib+dh,' '.join(sib+x for x in ('Izwa IyAstAm Iran IzWAH IyAsTAm I'+dh+'vam Iya Ivahi Imahi').split()))
# Liṭ. Strong, weak and second singular parts are separate. Alternate
# auxiliary constructions share a lexical base plus the inflected auxiliary.
for second in ('iTa','Ta','ATa'):
    for ending in ('a','O'):
        for last in ('i',''):
            add('Lit','p','R'+second+ending+last,ending+' atuH uH '+second+' aTuH a '+ending+' '+last+'va '+last+'ma','011211011')
            add('Lit','p','S'+second+ending+last,ending+' atuH uH '+second+' aTuH a '+ending+' '+last+'va '+last+'ma','011211211')
for dh in ('D','Q'):
    add('Lit','a','R'+dh,'e Ate ire ize ATe i'+dh+'ve e ivahe imahe')
    add('Lit','a','Z'+dh,'e Ate ire ze ATe '+dh+'ve e vahe mahe','000101011')
pair('Lit','Aux','AmAsa AmAsatuH AmAsuH AmAsiTa AmAsaTuH AmAsa AmAsa AmAsiva AmAsima',
     'AYcakre AYcakrAte AYcakrire AYcakfze AYcakrATe AYcakfQve AYcakre AYcakfvahe AYcakfmahe')
# Luṅ. Each subtype uses its own secondary endings and augment.
pair('Lun','T','at atAm an aH atam ata am Ava Ama','ata etAm anta aTAH eTAm aDvam e Avahi Amahi')
add('Lun','p','Is','It izwAm izuH IH izwam izwa izam izva izma')
add('Lun','p','S','sIt stAm suH sIH stam sta sam sva sma')
add('Lun','p','Z','zIt zwAm zuH zIH zwam zwa zam zva zma')
add('Lun','p','Sis','sIt sizwAm sizuH sIH sizwam sizwa sizam sizva sizma')
add('Lun','p','A','At AtAm uH AH Atam Ata Am Ava Ama')
for dh in ('D','Q'):
    add('Lun','a','Is'+dh,'izwa izAtAm izata izWAH izATAm i'+dh+'vam izi izvahi izmahi')
    add('Lun','a','Z'+dh,'zwa zAtAm zata zWAH zATAm '+dh+'vam zi zvahi zmahi')
    add('Lun','a','S'+dh,'sta sAtAm sata sTAH sATAm '+dh+'vam si svahi smahi')
    add('Lun','a','C'+dh,'ta zAtAm zata TAH zATAm '+dh+'vam zi zvahi zmahi','011010111')

# Consonant junctions and ablaut groups in the athematic present system.
# Group indices select shared strong, weak and prevocalic principal parts.
for final in ('c','j'):
    for pl in ('anti','ati'):
        add('Lat','p','Stop'+final+pl,
            'kti ktaH '+final+pl+' kzi kTaH kTa '+final+'mi '+final+'vaH '+final+'maH','012011022')
    add('Lat','a','Stop'+final,'kte '+final+'Ate '+final+'ate kze '+final+'ATe gDve '+final+'e '+final+'vahe '+final+'mahe','011010111')
    add('Lan','p','Stop'+final,'k ktAm '+final+'an k ktam kta '+final+'am '+final+'va '+final+'ma','012011022')
    add('Lan','a','Stop'+final,'kta '+final+'AtAm '+final+'ata kTAH '+final+'ATAm gDvam '+final+'i '+final+'vahi '+final+'mahi','011010111')
    add('Lot','p','Stop'+final,'ktu ktAm '+final+'antu gDi ktam kta '+final+'Ani '+final+'Ava '+final+'Ama','012111000')
    add('Lot','a','Stop'+final,'ktAm '+final+'AtAm '+final+'atAm kzva '+final+'ATAm gDvam '+final+'E '+final+'AvahE '+final+'AmahE','011010222')
for final in ('z','S','j'):
    for pl in ('anti','ati'):
        add('Lat','p','Retro'+final+pl,'zwi zwaH '+final+pl+' kzi zWaH zWa '+final+'mi '+final+'vaH '+final+'maH','012011022')
    add('Lat','a','Retro'+final,'zwe '+final+'Ate '+final+'ate kze '+final+'ATe qQve '+final+'e '+final+'vahe '+final+'mahe')
    add('Lan','p','Retro'+final,'w zwAm '+final+'an w zwam zwa '+final+'am '+final+'va '+final+'ma','012011022')
    add('Lan','a','Retro'+final,'zwa '+final+'AtAm '+final+'ata zWAH '+final+'ATAm qQvam '+final+'i '+final+'vahi '+final+'mahi')
for nasal_end,dental in [('s',''),('Ms','n')]:
    for la,ending in [('Lat','te Ate ate se ATe Dve e vahe mahe'),('Lan','ta AtAm ata TAH ATAm Dvam i vahi mahi'),('Lot','tAm AtAm atAm sva ATAm Dvam E AvahE AmahE')]:
        add(la,'a','Sibilant'+nasal_end,' '.join((dental if i==5 else nasal_end)+x for i,x in enumerate(ending.split())))
add('Lat','p','Dental','tti ttaH danti tsi tTaH tTa dmi dvaH dmaH','011011011')
add('Lat','p','Aspirate','gDi gDaH hanti kzi gDaH gDa hmi hvaH hmaH','011211011')
add('Lat','a','Aspirate','gDe hAte hate kze hATe gDve he hvahe hmahe','000101000')
add('Lat','p','H','Qi QaH hanti kzi QaH Qa hmi hvaH hmaH','012011022')
add('Lat','a','H','Qe hAte hate kze hATe Qve he hvahe hmahe','011110111')
add('Lat','a','D','dDe DAte Date tse DATe dDve De Dvahe Dmahe')
add('Lat','p','D','adDi dDaH Danti atsi dDaH dDa aDmi DvaH DmaH','011011011')
add('Lat','p','Da','Ati ttaH ati Asi tTaH tTa Ami vaH maH','010011000')
add('Lat','a','Da','tte Ate ate tse ATe dDve e vahe mahe','011010111')
add('Lan','p','Da','At ttAm uH AH ttam tta Am va ma','010011000')
add('Lan','a','Da','tta AtAm ata tTAH ATAm dDvam i vahi mahi','011010111')
add('Lat','p','Nasal','nti ntaH nati Msi nTaH nTa nmi nvaH nmaH')
add('Lat','a','LongA','te te te se Te Dve E vahe mahe','000000100')
add('Lat','a','Rest','te Ate rate ze ATe Dve e vahe mahe','010010100')
add('Lat','a','Ksh','zwe kzAte kzate kze kzATe qQve kze kzvahe kzmahe')
add('Lat','a','Ish','zwe SAte Sate Size SATe SiDve Se Svahe Smahe')
add('Lat','a','Id','wwe qAte qate qize qATe qiDve qe qvahe qmahe')
add('Lat','p','Shas','ti waH ati si WaH Wa mi vaH maH','010011011')
add('Lat','p','NasalJ','nti taH ati Msi TaH Ta nmi nvaH nmaH','012011000')
add('Lat','p','Bhas','sti DaH sati ssi DaH Da smi svaH smaH','012011022')
add('Lat','p','Kri','oti utaH vanti ozi uTaH uTa omi vaH maH','011011011')
add('Lat','a','Kri','ute vAte vate uze vATe uDve ve vahe mahe')

# Sigmatic aorist junctions before dental, retroflex and aspirated stops.
# The passive third singular has an independent ciṇ stem and i ending.
add('Lun','p','RootU','t tAm van H tam ta vam va ma')
for sib in ('s','z'):
    for stop in ('t','zw','D','Q'):
        add('Lun','p','Sig'+sib+stop,
            f'{sib}It {stop}Am {sib}uH {sib}IH {stop}am {stop}a {sib}am {sib}va {sib}ma','010011000')
    for stop,second,dh in [('t','T','D'),('D','D','D'),('zw','zW','Q')]:
        endings=f'{stop}a {sib}AtAm {sib}ata {second}AH {sib}ATAm {dh}vam {sib}i {sib}vahi {sib}mahi'
        add('Lun','a','Sig'+sib+stop,endings,'011012111')
        add('Lun','a','Cin'+sib+stop,'i '+endings.split(' ',1)[1],'011213111')
add('Lun','a','Ksa','ata AtAm anta aTAH ATAm aDvam i Avahi Amahi')
for dh in ('D','Q'):
    for sib in ('iz','z','s'):
        for second in ('zW','sT'):
            add('Lun','a','Cin'+sib+dh+second,
                f'i {sib}AtAm {sib}ata {second}AH {sib}ATAm {dh}vam {sib}i {sib}vahi {sib}mahi','011213111')

@dataclass(frozen=True)
class GanaProfile:
    code: str
    base: str
    source: str
    declared: str
    flags: tuple
    licenses: object
    cited: object
    @property
    def supplemental(self):return self.source.startswith('mw:')
    @property
    def gana(self):return int(self.code[:2])
    def padas(self,la=None):
        return tuple(p for v,p in [('p',P),('a',A)]
                     if any(k==v and (la is None or l==la) for k,l in self.licenses))

@lru_cache(maxsize=2)
def profiles(*, run50=False):
    data={}
    with files('sanskrit_engine').joinpath('data','gana_045.tsv').open(encoding='utf8',newline='') as f:
        rows=csv.reader(f,delimiter='\t')
        keys=tuple((v,l) for v in 'pak' for l in LAS)
        if next(rows)!=['code','root','source','voice','flags',*(v+l for v,l in keys)]:
            raise ValueError('gaṇa table header mismatch')
        for code,r,source,voice,flags,*values in rows:
            e=root(code)
            if (code in data or len(values)!=len(keys) or not SLP.fullmatch(r)
                or source.startswith('mw:')!=e.source.startswith('extra')):
                raise ValueError('invalid lexical row '+code)
            licenses={};cited={}
            for (v,la),expr in zip(keys,values):
                if not expr:continue
                expr,sep,mask=expr.partition('@')
                if source.startswith('mw:'):
                    if not sep or not mask or set(mask)-set('012345678'):raise ValueError('missing citation mask '+code)
                    cited[v,la]=frozenset(map(int,mask))
                elif sep:raise ValueError('unexpected citation mask '+code)
                name,*ops=expr.split(':')
                pattern=PATTERNS[la,'a' if v=='k' else v,name]
                if len(ops)!=1+int(max(pattern.groups)) or (v!='k' and v not in voice):
                    raise ValueError('invalid principal parts or pada '+code)
                if source.startswith('mw:') and (v=='k' or any(x.startswith('!') for x in ops)):
                    raise ValueError('unlicensed supplemental extension '+code)
                for op in ops:sounds(stem(r,int(code[:2]),op))
                licenses[v,la]=(pattern,tuple(ops))
            data[code]=GanaProfile(code,r,source,voice,tuple(x for x in flags.split(',') if x!='-'),MappingProxyType(licenses),MappingProxyType(cited))
    if set(data)!={c for c,e in root_inventory().items() if not e.gap}:
        raise ValueError('incomplete gaṇa table')
    from .families_046 import extend_profiles
    extend_profiles(data, run50=run50)
    return MappingProxyType(data)

def gana_profile(code):
    return profiles()[root(code).code]

def environment(q):
    return not (q.root.prefixes or q.root.gatis or q.root.sanadi or q.root.artha
                or q.chandasi or q.svaras or q.skip_at_agama or q.let_stem)

@lru_cache(maxsize=4096)
def karma(code):
    from .lexical_044 import qualify_lexeme
    return qualify_lexeme(code).transitivity

def resolve(q,profile):
    """Return a licensed voice, pattern and operations for a compiled request."""
    if q.chandasi and 'citation-050' in profile.flags:
        from .families_050 import isolated
        return isolated(q)
    if q.chandasi and q.lakara in ('Lat','Lot') and 'review-049' in profile.flags:
        from .families_049 import isolated
        return isolated(q)
    if profile.code in ("02.2041","02.2042") and q.chandasi:
        from .vedic_048 import noncanonical
        return noncanonical(q,profile)
    if (profile.code=='02.2018' and q.lakara=='Lat' and q.chandasi and
        q.prayoga=='Kartari' and q.pada==P and q.person=='Prathama' and q.number=='Eka' and
        not (q.root.prefixes or q.root.gatis or q.root.sanadi or q.root.artha or
             q.skip_at_agama or q.svaras or q.let_stem)):
        # Ṛgveda 1.173.6d, 6.13.3b. Root-present bhṛ, not reduplicated bibhṛ.
        return 'p', PATTERNS['Lat','p','Csianti'], ('AdG','Ad','Ad')
    if q.lakara=='Let':
        # Keep the older, detailed siP path for the unmarked juṣ request.
        if profile.code=='06.0008' and not q.let_stem and q.person=='Prathama' and q.number=='Eka':
            return None
        from .vedic_046 import select
        return select(q,profile)
    if not environment(q):return None
    if q.prayoga=='Kartari':
        pada=q.pada
        if pada is None:
            # Missing evidence for another branch does not disambiguate a U root.
            if profile.declared not in ('p','a'):return None
            if profile.code in ('01.0991','06.0164','06.0139','01.0508'):
                permitted=profile.padas(q.lakara)
                if len(permitted)!=1:return None
                pada=permitted[0]
            else:pada=P if profile.declared=='p' else A
        v='p' if pada==P else 'a'
    else:
        if q.pada not in (None,A):return None
        kind=karma(profile.code)
        if q.prayoga=='Bhave':
            if kind!='akarmaka' or q.person!='Prathama' or q.number!='Eka':return None
        elif q.prayoga!='Karmani' or kind not in ('sakarmaka','dvikarmaka'):return None
        v='k'
    found=profile.licenses.get((v,q.lakara))
    if not found:return None
    if profile.cited:
        from .lexical_native_042 import PE,NU
        if PE.index(q.person)*3+NU.index(q.number) not in profile.cited[v,q.lakara]:return None
    return v,*found

def selected_rule(g,la,voice,name):
    if la in PRESENT:
        if voice=='k':return '3.1.67'
        return ('3.1.68','2.4.72','2.4.75','3.1.69','3.1.73','3.1.77','3.1.78','3.1.79','3.1.81','3.1.25')[g-1]
    if la in ('Lrt','Lut','Lrn'):return '3.1.33'
    if la=='Lit':return '3.1.35' if name=='Aux' else '6.1.8'
    if la=='Lun':
        if name.startswith('Cin'):return '3.1.66'
        if name=='T':return '3.1.48' if g==10 else '3.1.55'
        return '2.4.77' if name=='A' else '3.1.44'
    return '3.3.173'

@lru_cache(maxsize=256)
def ting(pada,i,lakara):
    from .advanced_041 import candidates
    from .derivation_coordinator import State,AffixSlot
    ti=candidates(State(('a',),affix=AffixSlot(lakara)),('3.4.78',),evidence='typed tiṅ axes',
                  voice='parasmaipada' if pada==P else 'atmanepada',
                  position=('third','second','first')[i//3],number=('singular','dual','plural')[i%3])
    if len(ti)!=1:raise ValueError('tiṅ license unresolved')
    return ti[0].affix

@lru_cache(maxsize=65536)
def lakara_license(base,la,pada,past_context):
    from .advanced_041 import LakaraRequest, license_lakara, candidates
    from .lexical_native_042 import LA_MAP
    from .derivation_coordinator import State,AffixSlot
    from .prakriya_040 import Runner
    r=Runner('lakara','explicit finite lakāra and pada')
    s=State(sounds(base))
    if past_context:
        opts=candidates(s,('3.3.140',),evidence=r.evidence,root=s.stem,time='past',tag={'lin_environment','noncompletion','verbal_root'})
        if len(opts)!=1:raise ValueError('conditional license unresolved')
        return opts[0].rule,opts[0].affix
    # Lakāra licensing reads the verb, time/mood and register. Person and
    # number feed the separate tiṅ license above.
    request=LakaraRequest(iast(base),LA_MAP[la],'prathama','singular',r.evidence,
                          pada='parasmaipada' if pada==P else 'atmanepada',
                          register='vedic' if la=='Let' else 'classical')
    event=license_lakara(request,r,s)
    return event.rule,event.affix

def derive_gana(q,profile,selection,decision=None,*,citation=None):
    from .lexical_native_042 import PE,NU
    from .derivation_coordinator import State,AffixSlot
    from .prakriya_040 import Runner
    from .history_041 import Patch,CHANNELS,image
    from .history_040 import Reader
    v,pattern,ops=selection
    la=q.lakara
    i=PE.index(q.person)*3+NU.index(q.number)
    pada=P if v=='p' else A
    op,end=pattern.split(ops,i)
    part=stem(profile.base,profile.gana,op)
    sources=' '.join(f for f in profile.flags if f.startswith(('DP:', 'VCP:', 'SKD:', 'MDP:', 'KV:', 'middle-set', 'WDP:', 'FSKD:', 'FVCP:', 'SK:', 'BM:', 'BH:', 'PS:', 'GBr:', 'preverbs:')))
    if citation:sources=citation
    elif profile.code=='02.2018' and q.chandasi and la=='Lat':sources='RV1.173.6d RV6.13.3b'
    evidence=f'{profile.code} {profile.source} {sources} {pattern.name} stem operation {op}'
    r=Runner('gana-lakara',evidence)
    rid,lakara=lakara_license(profile.base,la,pada,bool(decision and decision.rule=='3.3.140'))
    tin=ting(pada,i,lakara)
    ending_rule='3.4.78'
    if la=='Let':
        from .vedic_046 import rules
        rule,ending_rule=rules(profile,v,pattern,i)
    else:rule=selected_rule(profile.gana,la,v,pattern.name)
    facts=frozenset(('root:'+profile.code,'gana:'+root(profile.code).gana,'pada:'+pada,'prayoga:'+q.prayoga,'lakara:'+la))
    if q.root.sanadi:
        facts = facts | {'sanadi:'+'+'.join(q.root.sanadi)}
    state=State(sounds(profile.base))
    def transition(phase,rule,base,affix=None):
        # This linear schedule has no hidden reads. Preserve the same typed
        # owner images and replay checks as a StateHistory patch.
        nonlocal state
        after=State(base,affix=affix,facts=facts|{'phase:'+phase})
        reads=tuple((owner,image(state,owner)) for owner in CHANNELS)
        changes=tuple((o,b,a) for o,b in reads if (a:=image(after,o))!=b)
        r.history.append(Patch(Reader(rule),reads,changes))
        r.note(phase,rule,(state.base,state.affix),(after.base,after.affix))
        state=after
    transition('lakara',rid,state.base,AffixSlot(lakara))
    if q.prayoga=='Kartari' and la!='Let' and profile.code in ('01.0991','06.0164','06.0139'):
        condition='1.3.61' if profile.code=='06.0139' else '1.3.60'
        transition('conditional-pada',condition,state.base,state.affix)
    transition('ting','3.4.78',state.base,AffixSlot(tin))
    if la in PRESENT or (la=='Let' and pattern.name.startswith('Lat ')):
        if profile.code=='01.2476':
            rule='3.1.72'
        elif profile.code=='05.2031':
            rule='3.1.76'
        elif 'KV:31082' in profile.flags or profile.code=='05.2003':
            rule='3.1.82'
        elif profile.code in ('01.0677','05.2027','05.2000'):
            rule='3.1.80'
    if la=='Let' and q.prayoga!='Kartari' and pattern.name.startswith('Lat '):
        rule='3.1.67'
    if la=='Let' and profile.code=='06.0008' and part=='joziz':
        transition('sip','3.1.34',sounds('joz'),state.affix)
        rule='7.2.35'
    transition('gana-stem' if la in PRESENT else 'tense-stem',rule,sounds(part),state.affix)
    if la=='Let':
        # The mode vowel is represented in the combined ending below.
        transition('let-augment','3.4.94',state.base,AffixSlot(tin,sounds(end[0])))
    if pattern.name=='KV:72078':ending_rule='7.2.78'
    if pattern.name=='KV:72034':ending_rule='7.2.34'
    transition('ending',ending_rule,state.base,AffixSlot(tin,sounds(end)))
    word=part+end
    transition('surface-boundary','3.4.78',sounds(word))
    if la in PAST and pattern.name!='RV augmentless':
        if profile.code in ('01.2476','01.2316'):
            transition('at-after-sam','6.4.71',sounds('sama' + word[3:]))
        elif profile.code=='01.2432':
            transition('aat-after-anu','6.4.72',sounds('anvE'+word[4:]))
        elif profile.code=='04.2010':
            transition('at-after-ava','6.4.71',sounds('aDyavA'+word[6:]))
        elif word[0] in VOWELS:
            transition('aat-augment','6.4.72',('ā',)+state.base)
            transition('aat-vrddhi','6.1.90',sounds(augment(word)))
        else:transition('at-augment','6.4.71',sounds(augment(word)))
    if 'review-050' in profile.flags or 'review-051' in profile.flags or q.root.prefixes:
        from .families_050 import PREFIXES,junction
        prefixes = q.root.prefixes or PREFIXES.get(profile.code,())
        if prefixes:
            surface = ''.join(REVERSE[x] for x in state.base)
            for prefix in reversed(prefixes):
                surface,rule = junction(prefix,surface)
                transition('upasarga-'+prefix,rule,sounds(surface))
    return r.result('complete',render(state.base))

