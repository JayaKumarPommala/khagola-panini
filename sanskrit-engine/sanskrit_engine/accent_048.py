"""Predict finite accent from unaccented morphology and a segmented pāda.

This interface is for modeling. It never looks up an attested accent. A
clause boundary and semantic overrides are the caller's responsibility.
"""
from dataclasses import replace
import unicodedata
from .gana_045 import P,A,PAST,gana_profile,stem,sounds,derive_gana,resolve
from .grammar_042 import LexicalTinanta,compile_request
from .lexical_native_042 import PE,NU
from .phonology import VOWELS,parse
from .rigveda_047 import candidates,accented,let_variants

RELATIVE = frozenset("""yaḥ yaṃ yam yat yad yena yasmai yasmāt yasya yasmin yā yau
ye yebhiḥ yebhis yābhyām yayoḥ yān yaiḥ yebhyaḥ yeṣām yeṣu yām yayā yasyai yasyāḥ yasyām
yāḥ yābhiḥ yābhyaḥ yāsām yāsu yāni yadā yatas yataḥ""".split())
PROTECTED = frozenset('yat yad yadi hanta kuvit kuvid net cet caṇ kaccit yatra'.split())


def words(tokens):
    if isinstance(tokens,str):
        tokens = tokens.split()
    for token in tokens:
        if not isinstance(token,str) or not token or len(token.split())!=1:
            raise ValueError('expected individual unaccented IAST words')
        yield unicodedata.normalize('NFC',token.strip().lower())


def environment(la,before,after,previous_finite=False):
    left,right = tuple(words(before)),tuple(words(after))
    if type(previous_finite) is not bool or (not left and previous_finite):
        raise ValueError('invalid finite predecessor')
    if not left:
        return '8.1.18'
    if la=='Lut':
        return '8.1.29'
    if PROTECTED.intersection(left):
        return '8.1.30'
    if 'hi' in left:
        return '8.1.35'
    if {'yāvat','yāvad','yathā'}.intersection(left):
        return '8.1.36'
    if RELATIVE.intersection(left):
        return '8.1.66'
    if right and right[0] in ('yat','yad','hi','tu'):
        return '8.1.56'
    if previous_finite:
        return 'after-tiṅ'
    return '8.1.28'


def lexical(q,part,n):
    """Zero-based predicted high vowel, clamped for coalesced junctions."""
    count = sum(v in VOWELS for v in sounds(part))
    g = gana_profile(q.root.code).gana
    i = PE.index(q.person)*3+NU.index(q.number)
    strong = q.pada==P and (i%3==0 or (q.lakara=='Lot' and i>=6))
    la = q.lakara
    if la in PAST:
        return 0,'6.4.71'
    if la=='Lot' and i==3 and q.pada==P and g==2:
        # 3.4.87 replaces si with non-pit hi.
        return min(n-1,count),'3.4.87'
    if la=='Lit' and q.pada==P and i in (0,6) and part in ('pap','dad','daD','yay','taT'):
        return n-1,'3.1.3'
    if la=='Lit':
        return (max(0,count-1) if strong else min(n-1,count)),'3.1.3'
    if la=='Lrt':
        return n-2 if n>1 else 0,'3.1.3'
    if la=='Lut':
        return min(n-1,count),'6.1.186'
    if la=='Let' and q.let_stem in ('Lit','Lun'):
        return max(0,count-1),'6.1.162'
    if q.root.code in ('01.1092','01.0677','05.2000','05.2004','05.2027'):
        # The present vikaraṇa determines the accent across gaṇa numbers.
        g = 5
    if g in (1,4,10):
        return max(0,count-1),'6.1.162'
    if g==3 and (strong or i==2):
        if part.startswith(('biB','juho','jihre')):
            return max(0,count-1),'6.1.192'
        return 0,'6.1.190' if strong else '6.1.189'
    if g in (2,3,7) and (strong or la=='Let'):
        return max(0,count-1),'6.1.162'
    if la=='Let' and g in (5,8):
        return max(0,count-1),'3.1.3'
    return min(n-1,count),'3.1.3'


def predict(q,part,n,context):
    if n<1:
        raise ValueError('no vowel in word')
    if context=='8.1.28':
        return 'L'*n,context
    pos,rule = lexical(q,part,n)
    if not 0<=pos<n:
        raise ValueError('invalid inferred vowel')
    marks = 'L'*pos+'U'+('S'+'N'*(n-pos-2) if pos+1<n else '')
    return marks,rule


def inflect(q,d,part,context):
    n = sum(v in VOWELS for v in parse(d.output))
    marks,rule = predict(q,part,n,context)
    source = 'predicted '+context+' '+rule+(' 8.4.66' if 'S' in marks else '')
    return accented(d,marks,source,rule)


def derive_vedic_clause(q, *, before=(), after=(), previous_finite=False, base=None):
    """Return modeled alternatives. before and after contain unaccented IAST.

    Omitted before means initial in this pāda. Use a finite predecessor
    flag only when a lexical or syntactic analysis has established it.
    """
    if not isinstance(q,LexicalTinanta):
        raise ValueError('typed finite request required')
    compile_request(q)
    if (not q.chandasi or not q.svaras or q.pada not in (P,A) or q.prayoga!='Kartari'
            or q.skip_at_agama or q.root.prefixes or q.root.gatis or q.root.sanadi or q.root.artha):
        raise ValueError('bare Vedic kartari request with svaras and voice required')
    before,after = tuple(words(before)),tuple(words(after))
    context = environment(q.lakara,before,after,previous_finite)
    if q.lakara=='Let':
        systems = (q.let_stem,) if q.let_stem else ('Lat','Lun','Lit')
        if base is not None and not q.let_stem:
            raise ValueError('specify the system for a supplied base')
        return tuple(d for system in systems for d in let_variants(
            replace(q,let_stem=system),base=base,context='inferred',
            before=before,after=after,previous_finite=previous_finite))
    if base is not None:
        raise ValueError('external bases are for Leṭ only')
    p = gana_profile(q.root.code)
    i = PE.index(q.person)*3+NU.index(q.number)
    options = dict(candidates(q,'-'))
    if p.code in ('02.2041','02.2042'):
        kv = resolve(replace(q,svaras=False),p)
        if kv:
            options['KV:72034'] = kv
    result = {}
    for label,selection in options.items():
        _,pat,ops = selection
        part = stem(p.base,p.gana,pat.split(ops,i)[0])
        d = derive_gana(q,p,selection,citation='modeled '+label)
        predicted = inflect(q,d,part,context)
        result.setdefault(predicted.output,predicted)
    return tuple(result.values())
