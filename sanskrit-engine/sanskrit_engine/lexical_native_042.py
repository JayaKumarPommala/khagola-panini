"""Identity-checked native finite forms atop the existing bounded engine."""
from .grammar_042 import LexicalTinanta, compile_request
from .inventory_042 import root
from .advanced_041 import (LakaraRequest, derive as prior, license_lakara, candidates, rewrite,
                           LAKARA, PRIMARY, SECONDARY, IMPERATIVE, OPTATIVE)
from .prakriya_040 import Runner, Derivation, GeneratedPlan, Unsupported
from .derivation_coordinator import State, AffixSlot
from .phonology import parse, render

# Explicit source-position bindings, not matching by stripped spelling.
ACTIVE={'01.0001':'bhū','01.0381':'paṭh','01.0642':'ji','01.0924':'cal',
        '01.1049':'nī','01.1074':'pā','01.1075':'ghrā','01.1077':'sthā',
        '01.0990':'sad','01.1143':'dṛś','01.1164':'vad'}
MIDDLE={'01.0002':'edh','01.0011':'vand','01.0574':'sev','01.1130':'labh'}
THEMATIC={'06.0092':('likh','3.1.77'),'01.1137':('gam','3.1.68'),
          '01.1031':('yam','3.1.68'),'06.0078':('iṣ','3.1.77')}
LA_MAP=dict(zip(('Lat','Lit','Lut','Lrt','Let','Lot','Lan','VidhiLin','AshirLin','Lun','Lrn'),LAKARA))
PE=('Prathama','Madhyama','Uttama');NU=('Eka','Dvi','Bahu')
MID={'Lat':('ate','ete','ante','ase','ethe','adhve','e','āvahe','āmahe'),
     'Lan':('ata','etām','anta','athāḥ','ethām','adhvam','e','āvahi','āmahi'),
     'Lot':('atām','etām','antām','asva','ethām','adhvam','ai','āvahai','āmahai'),
     'VidhiLin':('eta','eyātām','eran','ethāḥ','eyāthām','edhvam','eya','evahi','emahi')}
ACT={'Lat':PRIMARY,'Lan':SECONDARY,'Lot':IMPERATIVE,'VidhiLin':OPTATIVE}

def pending(reason):
    return Derivation('unsupported',None,GeneratedPlan('lexical-tinanta',()),(),reason)

def derive_lexical(q):
    try:compile_request(q)
    except (ValueError,KeyError,TypeError) as e:return pending(str(e))
    if not isinstance(q,LexicalTinanta):return pending('native identity-bound finite request required')
    if q.root.prefixes or q.root.sanadi or q.root.gatis or q.root.artha or root(q.root.code).prescribed_prefixes:
        return pending('native prefixed/derived root realization not established')
    if q.prayoga!='Kartari' or q.svaras or q.skip_at_agama or q.let_stem:
        return pending('native prayoga, accent or augmented variant unavailable')
    if q.chandasi and q.lakara!='Let':return pending('native Vedic finite variants not established')
    code=q.root.code;person=PE.index(q.person);number=NU.index(q.number);i=person*3+number
    evidence='pinned Dhātupāṭha identity '+code
    label=ACTIVE.get(code) or MIDDLE.get(code) or (THEMATIC.get(code) or (None,))[0]
    if label is None:return pending('native lexical class not implemented for '+code)
    request=LakaraRequest(label,LA_MAP[q.lakara],('prathama','madhyama','uttama')[person],
        ('singular','dual','plural')[number],evidence,pada='parasmaipada' if q.pada=='Parasmaipada' else 'atmanepada',
        register='vedic' if q.chandasi else 'classical',root_sense='drink' if code=='01.1074' else '')
    if code in ACTIVE and q.pada=='Parasmaipada':return prior(request)
    supported=(code in MIDDLE and q.pada=='Atmanepada' and q.lakara in MID) or (code in THEMATIC and q.pada=='Parasmaipada' and q.lakara in ACT)
    if not supported:return pending('native root/pada/lakāra combination not established')
    r=Runner('lexical-tinanta',evidence)
    try:
        s=State(parse(label));e=license_lakara(request,r,s)
        rootstate=s
        if code in THEMATIC and label in ('gam','yam','iṣ'):
            s=rewrite(r,s,'7.3.77',root=s.stem,tag={'shit_affix'})
            # 6.1.73 tUK before ch; 8.4.40 dental->palatal. The
            # compact theme pattern records these qualified changes.
            if s.base[-1]!='ch':raise Unsupported('expected ch substitution')
            t=s.base[:-1]+('t','ch')
            r.note('tuk-pattern','6.1.73',(s.base,),(t,))
            p=t[:-2]+('c','ch')
            r.note('palatal-pattern','8.4.40',(t,),(p,));s=State(p)
        theme_rule=THEMATIC[code][1] if code in THEMATIC else '3.1.68'
        tags={'verbal_root','sarvadhatuka'} if theme_rule=='3.1.68' else {'tudadi_root','sarvadhatuka'}
        options=candidates(rootstate,(theme_rule,),evidence=evidence,root=rootstate.stem,tag=tags,rel='agent')
        if not options:raise Unsupported('theme affix not licensed')
        r.note('theme-license',theme_rule,(s.base,),(options[0].affix,))
        ending=(MID if q.pada=='Atmanepada' else ACT)[q.lakara][i]
        # Select actual tiṅ instructions by lakāra/person/number/pada.
        lic=State(s.base,affix=AffixSlot(e.affix))
        ti=candidates(lic,('3.4.78',),evidence=evidence,voice='atmanepada' if q.pada=='Atmanepada' else 'parasmaipada',
                      position=('third','second','first')[person],number=('singular','dual','plural')[number])
        if len(ti)!=1:raise Unsupported('tiṅ license unresolved')
        r.note('ting-license','3.4.78',(s.base,e.affix),(ti[0].affix,))
        out=s.base+parse(ending)
        r.note('bounded-thematic-ending','3.4.79' if q.pada=='Atmanepada' and q.lakara=='Lat' else '3.4.78',(s.base,ti[0].affix),(out,))
        if q.lakara=='Lan':
            aug=('ā',) if s.base[0] in ('e','i','u','ṛ') else ('a',)
            new=r.vowel(aug,out,'past-augment')
            r.note('past-augment-pattern','6.4.72' if aug==('ā',) else '6.4.71',(out,),(new,));out=new
        return r.result('complete',render(out))
    except (ValueError,KeyError,TypeError) as exc:return r.result('unsupported',reason=str(exc))
