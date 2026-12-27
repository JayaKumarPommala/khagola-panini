"""Accent inference with pāda continuation and morphological context.

No verse identifiers, tone labels or target forms enter the predictor.
A caller may supply analyses of the surrounding *unaccented* words.
"""
from dataclasses import dataclass,replace
from .accent_048 import words,RELATIVE,PROTECTED,environment as local_rule
from .prakriya_040 import Derivation
from .gana_045 import P,A,PAST,gana_profile,stem,sounds,derive_gana,resolve
from .grammar_042 import LexicalTinanta,compile_request
from .lexical_native_042 import PE,NU
from .phonology import VOWELS,parse
from .rigveda_047 import candidates,accented,let_variants,choose,realize


@dataclass(frozen=True)
class ClauseContext:
    """Left-edge analysis. Supply a continuation only within one clause."""
    continuation: tuple = ()
    vocatives: int = 0
    preceding_gati: bool = False
    prior_finite: bool = False
    following_finite: bool = False
    # Optional unaccented syntactic analysis. A clause edge can follow
    # a completed predicate even within a single metrical pāda.
    clause_start: bool = False
    subordinate: bool = False
    contrast: bool = False
    paired_indefinites: bool = False

    def __post_init__(self):
        if (type(self.vocatives) is not int or self.vocatives<0
                or any(type(x) is not bool for x in (self.preceding_gati,self.prior_finite,self.following_finite,
                                                    self.clause_start,self.subordinate,self.contrast,
                                                    self.paired_indefinites))):
            raise ValueError('invalid clause analysis')
        object.__setattr__(self,'continuation',tuple(words(self.continuation)))


def environment(la,before,after,previous_finite=False,syntax=ClauseContext()):
    left,right = tuple(words(before)),tuple(words(after))
    if not isinstance(syntax,ClauseContext) or syntax.vocatives>len(left):
        raise ValueError('invalid vocative span')
    if type(previous_finite) is not bool or (previous_finite and not left):
        raise ValueError('invalid finite predecessor')
    if syntax.vocatives and previous_finite:
        raise ValueError('a finite verb cannot also be a vocative')
    if syntax.vocatives:
        left = left[:-syntax.vocatives]
        if not left:
            return '8.1.72'
    correlative = {'sa','sā','tam','tat','tān','tāḥ','tā','tatra','tena','te','tasya','tasmai','tad'}
    # Stop a relative dependency at a new demonstrative-led clause.
    if syntax.prior_finite and left and not previous_finite:
        for j in range(len(left)-1,0,-1):
            if left[j] in correlative and (set(left[:j-1]) & (RELATIVE | PROTECTED)) and left[j-1] not in RELATIVE:
                left = left[j:]
                break
    # Metrically lengthened particles and na + hi.
    def particles(seq):
        variants = {'nahi':'hi','yatrā':'yatra','yadī':'yadi','yenā':'yena',
                    'yaṁyam':'yam','yaṃyam':'yam','yadyat':'yat','yadyad':'yad',
                    'yathāyathā':'yathā'}
        return tuple(variants.get(w,w) for w in seq)
    left = particles(left)
    if syntax.prior_finite and 'tat' in left and 'yat' in left and left.index('yat')<left.index('tat'):
        left = left[left.index('tat'):]
    # A following yat introducing its own finite relative clause need
    # not govern the preceding verb under 8.1.56.
    rule = local_rule(la,left,() if right[:1]==('yat',) and syntax.following_finite else right,previous_finite)
    # A postposed yat can begin a separate nominal predication.
    if (rule=='8.1.56' and len(right)>1 and right[0]=='yat' and
            not previous_finite and (la=='Lot' or right[1].endswith(('ḥ','ām')))):
        rule = '8.1.28'
    if rule!='8.1.28':
        return rule
    if syntax.clause_start:
        return '8.1.18'
    if syntax.subordinate:
        return 'dependent-clause'
    if syntax.paired_indefinites:
        return '8.1.65'
    if syntax.contrast:
        return 'parallel-contrast'
    if right and not syntax.preceding_gati:
        if right[0] in ('cana','cit','cid','iva'):
            return '8.1.57'
        if right[0] in ('ca','vā','ha','aha','eva'):
            return '8.1.58'
    if ('ca' in left and (('ca' in right and la!='Lot') or 'iti' in left)) or (la=='Let' and 'vā' in left):
        return '8.1.59'
    # Under 8.1.59 the first conjunct can be accented.
    if (not syntax.prior_finite and {'ca','vā'}.intersection(left)
            and syntax.following_finite):
        return '8.1.59'
    # A final comparative yathā can close a simile. Do not carry it forward.
    if syntax.continuation and syntax.continuation[-1]!='yathā':
        prior = local_rule(la,particles(syntax.continuation),(),False)
        if prior in ('8.1.66','8.1.30') and (la=='Lot' or correlative.intersection(left)):
            return rule
        if prior in ('8.1.30','8.1.35','8.1.36','8.1.66'):
            return prior
    return rule


def lexical(q,part,n):
    from .accent_048 import lexical as regular
    la = q.lakara
    if la in PAST:
        return 0,'6.4.71'
    count = sum(x in VOWELS for x in sounds(part))
    i = PE.index(q.person)*3+NU.index(q.number)
    p = gana_profile(q.root.code)
    g = p.gana
    if la=='Let' and q.prayoga!='Kartari' and q.let_stem=='Lat':
        return count,'3.1.3'
    # Lexical accent classes for Vedic variants. Keep these separate from
    # the choice between retaining and suppressing word accent in a clause.
    if la=='Lat' and i==2:
        if p.code in ('01.0536','01.0745','02.0039','05.2030','10.2149'):
            return max(0,n-2),'3.1.3'
        if p.code=='09.0014' and q.pada==A:
            return n-1,'3.1.3'
        if p.code=='02.2044':
            return 0,'6.1.162'
    if la=='Lot':
        if (p.code,i) in (('03.0007',4),('03.2014',5)):
            return 0,'6.1.189'
        if (p.code,i) in (('01.1007',0),('04.0160',8)):
            return max(0,n-2),'3.1.3'
    if la=='VidhiLin' and g==9 and q.pada==A and i==5:
        return n-1,'3.1.3'
    if la=='Lat' and p.code=='03.2022' and i==3:
        return max(0,count-1),'6.1.192'
    if la=='Lit' and p.base=='Sru' and i==6:
        # śuśr- + ava, the root-grade vowel is in the ending operation.
        return min(n-1,count) if part.endswith('Sr') else max(0,count-1),'6.1.162'
    if la=='Let':
        if q.let_stem=='Lit' and p.base=='tap' and part=='tatap':
            return max(0,count-1),'6.1.162'
        if q.let_stem=='Lit' and part not in ('tatan','papraT'):
            return 0,'6.1.189'
        if q.let_stem=='Lun' and part.endswith('iz'):
            return max(0,count-2),'6.1.162'
        return regular(q,part,n)
    if la=='Lit':
        # The connecting iṭ in -ire, -iṣe, -idhve, -ima etc. is
        # distinct from the first vowel of the ending proper.
        if q.pada==A or i in (7,8):
            return n-1,'3.1.3'
        if i in (0,6) and n==count+1:
            row = p.licenses.get(('p',la))
            if row and (row[0].endings[i]=='O' or row[0].name.startswith('Vocalic')):
                return count,'3.1.3'
        return regular(q,part,n)
    if la not in ('Lat','Lot','VidhiLin'):
        return regular(q,part,n)
    if p.code in ('01.1092','01.0677','05.2000','05.2004','05.2027'):
        g = 5
    if g==2:
        # Anudāttet / ṅit Adādi, including īś and ās.
        if q.pada==A and p.base in {'cakz','Ir','Iq','IS','As','niMs','SI'}:
            return 0,'6.1.186'
        if q.pada==P and i==2 and part.endswith('A'):
            return max(0,count-1),'6.1.186'
        if p.base in ('brU','Svas') and la=='Lat' and i in (0,3,6):
            return 0,'6.1.162'
        if (la=='VidhiLin' and i in (0,6)) or (q.pada==A and i==2):
            return n-1,'3.1.3'
    if g==3:
        if q.pada==A and la=='Lat' and p.base=='DA' and i==0:
            return n-1,'3.1.3'
        if q.pada==A and la=='Lat' and count>0:
            return 0,'6.1.190'
        if la=='Lot' and i==5 and part.endswith('o'):
            return max(0,count-1),'6.1.192'
        if la=='Lot' and i in (3,4,5):
            return n-1,'3.1.3'
        if la=='VidhiLin' and q.pada==A and p.base=='DA':
            return 0,'6.1.189'
        if la=='VidhiLin':
            return min(n-1,count),'3.1.3'
        if q.pada==P and p.base=='Bf' and i in (0,3,6):
            return 0,'6.1.190'
        if q.pada==P and p.base in ('BI','hrI','hu') and i in (0,3,6):
            return max(0,n-2),'6.1.192'
    if g in (5,8,9) and la in ('Lat','Lot'):
        if q.pada==A:
            return (max(0,n-2) if i in (1,4,7,8) or (g==9 and i==2) else n-1),'3.1.3'
        if i in (1,3,4,5) and not (i==3 and la=='Lat'):
            return n-1,'3.1.3'
    if g==7 and la=='Lat':
        if q.pada==P and i in (0,3,6):
            return max(0,n-2),'3.1.3'
        if q.pada==A and i==2 and p.base=='inD':
            return n-1,'3.1.3'
    if p.code in ('06.2061','06.2017'):
        return max(0,count-1),'6.1.162'
    return regular(q,part,n)


def predict(q,part,n,context):
    if n<1:
        raise ValueError('no vowel in word')
    if context=='8.1.28':
        return 'L'*n,context
    pos,rule = lexical(q,part,n)
    if not 0<=pos<n:
        raise ValueError('invalid inferred vowel')
    return 'L'*pos+'U'+('S'+'N'*(n-pos-2) if pos+1<n else ''),rule


def inflect(q,d,part,context,*,bare=None):
    n = sum(v in VOWELS for v in parse(d.output))
    # For joined preverbs count only additional vowel nuclei after sandhi.
    offset = 0
    if bare is not None:
        offset = n-sum(v in VOWELS for v in sounds(bare))
        if offset<0:
            raise ValueError('lost lexical nucleus')
    marks,rule = predict(q,part,n-offset,context)
    marks = 'L'*offset+marks
    source = 'predicted '+context+' '+rule+(' 8.4.66' if 'S' in marks else '')
    return accented(d,marks,source,rule)


def derive_vedic_clause(q, *, before=(), after=(), previous_finite=False, base=None, syntax=ClauseContext()):
    """Return modeled alternatives. before and after contain unaccented IAST.

    Omitted before means initial in this pāda. Use a finite predecessor
    flag only when a lexical or syntactic analysis has established it.
    """
    if not isinstance(q,LexicalTinanta):
        raise ValueError('typed finite request required')
    compile_request(q)
    if (not q.chandasi or not q.svaras or q.pada not in (P,A) or (q.prayoga!='Kartari' and q.lakara!='Let')
            or q.skip_at_agama or (q.root.prefixes and q.lakara!="Let") or q.root.gatis or (q.root.sanadi and base is None) or q.root.artha):
        raise ValueError('Vedic request with svaras and voice required')
    before,after = tuple(words(before)),tuple(words(after))
    context = environment(q.lakara,before,after,previous_finite,syntax)
    if q.lakara=='Let':
        systems = (q.let_stem,) if q.let_stem else ('Lat','Lun','Lit')
        if base is not None and not q.let_stem:
            raise ValueError('specify the system for a supplied base')
        return tuple(d for system in systems for d in let_variants(
            replace(q,let_stem=system),base=base,context='inferred',
            before=before,after=after,previous_finite=previous_finite,syntax=syntax))
    if base is not None:
        raise ValueError('external bases are for Leṭ only')
    p = gana_profile(q.root.code)
    i = PE.index(q.person)*3+NU.index(q.number)
    options = dict(candidates(q,'-'))
    if p.code in ('02.2041','02.2042') or 'review-049' in p.flags or 'citation-050' in p.flags:
        kv = resolve(replace(q,svaras=False),p)
        if kv:
            options[kv[1].name] = kv
    result = {}
    for label,selection in options.items():
        _,pat,ops = selection
        part = stem(p.base,p.gana,pat.split(ops,i)[0])
        d = derive_gana(q,p,selection,citation='modeled '+label)
        predicted = inflect(q,d,part,context)
        result.setdefault(predicted.output,predicted)
    return tuple(result.values())


@dataclass(frozen=True)
class AccentReview:
    """Same morphological path with predicted and padapāṭha tones."""
    predicted: Derivation
    attested: Derivation

    @property
    def agrees(self):
        return self.predicted.steps[-1].after==self.attested.steps[-1].after


def review_vedic_accent(q,verse,token,*,before=(),after=(),previous_finite=False,syntax=ClauseContext()):
    """Compare a prediction with an identified witness. Never silently substitute it."""
    if not isinstance(q,LexicalTinanta) or not q.svaras or not verse or not token:
        raise ValueError('an accented request, verse and DCS token are required')
    pair = choose(q,verse,token)
    if not pair:
        raise ValueError('no unique witness for the supplied request')
    reading,selection = pair
    if q.lakara=='Let':
        q = replace(q,let_stem=reading.system)
    p = gana_profile(q.root.code)
    i = PE.index(q.person)*3+NU.index(q.number)
    _,pat,ops = selection
    part = stem(p.base,p.gana,pat.split(ops,i)[0])
    plain = derive_gana(q,p,selection,citation='RV morphology '+reading.verse+' DCS '+reading.token)
    condition = environment(q.lakara,before,after,previous_finite,syntax)
    predicted = inflect(q,plain,part,condition)
    return AccentReview(predicted,realize(q,pair))
