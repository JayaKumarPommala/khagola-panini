"""Additional Vedic stem branches. The indexed path requires a verse and a token."""
from .gana_045 import PATTERNS, Pattern

# DCS lexical IDs distinguish e.g. praising from aging, and raṇ from ran.
# They select candidates at build time. No accent or whole pada is stored here.
THEMES = {
    '01.2027':('157149','jar','pa'), '01.2028':('218803','jar','a'),
    '01.2145':('218689','rej','pa'), '01.2381':('219270','pIy','p'),
    '01.2403':('157145','jinv','pa'), '01.2404':('219252','jUrv','p'),
    '01.2431':('158956','vaS','p'), '01.2489':('218812','maMh','a'),
    '04.2024':('209525','raRy','p'), '04.2034':('218939','raRy','p'),
    '06.2005':('157237','tir','pa'), '10.2149':('218735','pruzAy','pa'),
}
# Root allomorph, ending. Permit the listed junction only in its own cell.
JUNCTIONS = {
    '09.2017':('219299',{('a','Lat',0):('hfR','Ite'),('a','Lat',3):('hfR','Ize')}),
    '02.2019':('156168',{('p','Lat',4):('kf','TaH'),('p','Lat',5):('kf','Ta')}),
    '02.2044':('157164',{('p','Lat',2):('takz','ati')}),
    '03.2014':('157505',{('p','Lat',0):('SiSA','ti'),('p','Lat',6):('SiSA','mi'),
                         ('a','Lat',0):('SiSI','te'),('p','Lot',0):('SiSA','tu'),
                         ('p','Lot',3):('SiSI','hi'),('p','Lot',4):('SiSI','tam'),
                         ('p','Lot',5):('SiSI','ta')}),
    '01.2247':('159049',{('p','Lot',3):('SnaT','ihi')}),
    '02.2024':('163183',{('p','Lat',0):('prE','ti')}),
    '02.2049':('217463',{('a','Lat',2):('rih','ate')}),
    '03.2006':('217507',{('p','Lot',3):('dIdi','hi'),('p','Lat',2):('dIdy','ati')}),
    '03.2009':('158431',{('p','Lat',0):('yuyo','ti'),('p','Lot',0):('yuyo','tu'),
                         ('p','Lot',3):('yuyo','Di'),('p','Lot',4):('yuyo','tam'),
                         ('p','Lot',5):('yuyo','ta'),('p','VidhiLin',1):('yuyu','yAtAm')}),
    '03.2015':('158529',{('p','Lot',3):('pipfg','Di'),('p','Lot',5):('pipfk','ta')}),
    '05.2013':('157237',{('a','Lat',0):('tar','ute')}),
}
SUBJUNCTIVE = {'07.2004':('156150','fRaD'), '03.2009':('158431','yuyav'),
               '01.2247':('159049','SnaT')}


def present(code,v,la,i):
    if code in THEMES and v in THEMES[code][2]:
        return PATTERNS[la,v,'T'], ('!'+THEMES[code][1],)
    pair = JUNCTIONS.get(code,(None,{}))[1].get((v,la,i))
    if pair:
        part,end = pair
        return Pattern('RV junction',(end,)*9,'000000000'), ('!'+part,)


def noncanonical(q,p):
    # 7.2.34 explicitly names the Vedic forms. Do not extrapolate the row.
    from .gana_045 import P
    if (p.code in ('02.2041','02.2042') and q.chandasi and q.lakara=='Lat'
            and q.pada==P and q.prayoga=='Kartari' and q.person=='Prathama'
            and q.number=='Eka' and not (q.skip_at_agama or q.svaras or q.let_stem
            or q.root.artha or q.root.sanadi or q.root.prefixes or q.root.gatis)):
        return 'p',Pattern('KV:72034',('iti',)*9,'000000000'),('=',)


def modeled_base(profile,v,system):
    """Extrapolate only on explicit modeling requests. No verse is implied."""
    from .vedic_046 import principal
    from .gana_045 import stem
    regular = principal(profile,v,system)
    if regular:
        return (*regular,'shared principal part')
    if system=='Lat':
        # Thematic 3sg exposes the entire pre-mode-vowel base. This
        # is a modeling operation only, not a new classical license.
        if profile.cited and 0 in profile.cited.get((v,'Lat'),()):
            pat,ops = profile.licenses[v,'Lat']
            if pat.name=='T':
                return stem(profile.base,profile.gana,pat.split(ops,0)[0]), True, 'cited thematic base'
        if profile.code in SUBJUNCTIVE and v=='p':
            return SUBJUNCTIVE[profile.code][1],False,'RV stem'
        from .rigveda_047 import present as rv_present, EXTRA
        if (profile.code,system) in EXTRA and (v,system) in profile.licenses:
            return EXTRA[profile.code,system],False,'alternate RV stem'
        branch = rv_present(profile.code,v,'Lat',0)
        if branch and branch[0].name=='T':
            return branch[1][0][1:],True,'RV thematic stem'
        return
    if profile.cited or (v,system) not in profile.licenses:
        return
    pat,ops = profile.licenses[v,system]
    def base(i):
        return stem(profile.base,profile.gana,pat.split(ops,i)[0])
    if system=='Lit':
        # Use a strong perfect where available. -ām + auxiliary is
        # periphrastic and cannot be followed by a second finite ending.
        active = profile.licenses.get(('p','Lit'))
        if active:
            pat,ops = active
        if pat.name in ('RiTaai','RTaai','RD','RQ','ZD','ZQ'):
            return base(0),False,'perfect '+pat.name
        if pat.name=='RiTaOi':
            return base(0),True,'perfect in au'
        if pat.name in ('VocalicRTa','VocalicRiTa'):
            return base(0)+'Ar',False,'vocalic perfect'
        if pat.name in ('VocalicU','VocalicUi'):
            return base(0)+'Av',False,'vocalic perfect'
        return
    name = pat.name
    if name in ('T','A','Ksa'):
        return base(0),True,'aorist '+name
    if name.startswith('Sig'):
        return base(0 if v=='p' else 1)+name[3],False,'sigmatic '+name
    if name in ('CD','CQ'):
        return base(1)+'z',False,'sigmatic '+name
    marker = {'Is':'iz','IsD':'iz','IsQ':'iz','Z':'z','ZD':'z','ZQ':'z',
              'S':'s','SD':'s','SQ':'s','Sis':'siz'}.get(name)
    if marker:
        return base(0)+marker,False,'aorist '+name
