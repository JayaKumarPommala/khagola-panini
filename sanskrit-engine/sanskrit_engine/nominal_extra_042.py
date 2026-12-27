"""More native lexical formations, with qualified rule adapters."""
from .advanced_041 import (KrtRequest,TaddhitaRequest,CompoundRequest,license_one,markers,rewrite,candidates)
from .prakriya_040 import Runner, Unsupported, Ambiguous, Derivation, GeneratedPlan
from .derivation_coordinator import State,AffixSlot
from .phonology import parse,render

def purpose(q,r):
    s=State(parse(q.root,q.script));label=render(s.base)
    choice=render(parse(q.affix,q.script),'devanagari') if q.affix else ''
    e=license_one(r,s,('3.3.10',),action='select',choice=choice,root=s.stem,
        tag={'verbal_root'},time='future',rel='purpose_of_other_action')
    if e.affix!='तुमुन्' or label not in ('bhū','kṛ','paṭh','aj'):
        raise Unsupported('qualified tumun root only')
    if label in ('bhū','kṛ'):s=rewrite(r,s,'7.3.84',tag={'sarva_or_ardhadhatuka'})
    base=s.base
    if label in ('bhū','paṭh','aj'):
        base=r.vowel(base,('i',),'infinitive-it')
        r.note('it-augment-pattern','7.2.35',(s.base,),(base,))
    return base+markers(r,e.affix,nasalized=(3,))

def possession(q,r):
    s=State(parse(q.stem,q.script));label=render(s.base)
    choice=render(parse(q.affix,q.script),'devanagari') if q.affix else ''
    e=license_one(r,s,('5.2.94',),action='select',choice=choice,rel='possession',tag={'existence_relation'})
    if e.affix!='मतुप्' or label not in ('go','dhana','jñāna','uras'):
        raise Unsupported('matup lexical exception data missing')
    ending=markers(r,e.affix,taddhita=True,nasalized=(3,))
    if label!='go':
        lic=State(s.base,affix=AffixSlot(e.affix,ending))
        ev=candidates(lic,('8.2.9',),evidence=r.evidence,tag={'final_or_pen_m_avarna','not_yavadi'})
        if len(ev)!=1 or ev[0].affix!='वतुप्':raise Unsupported('matup substitution not licensed')
        before=ending;ending=('v',)+ending[1:]
        r.note('matup-initial-pattern','8.2.9',(before,),(ending,))
    return s.base+ending

def tatpurusa(q,r):
    if not isinstance(q.flags,frozenset) or 'regular_compound_no_special_operations' not in q.flags or 'compatible_members' not in q.flags:
        raise Unsupported('explicit compound exception/order qualification required')
    if q.kind!='tatpurusa':raise Unsupported('tatpuruṣa required')
    pairs={'instrumental':('2.1.35','tatpurusa'),'dative':('2.1.36','tatpurusha'),
           'ablative':('2.1.37','tatpurusha'),'locative':('2.1.41','tatpurusha')}
    if q.case not in pairs:raise Unsupported('case not covered')
    a,b=parse(q.left,q.script),parse(q.right,q.script);s=State(a,right=b);rid,kind=pairs[q.case]
    facts=dict(left=s.stem,rel=q.relation,case=q.case,kind=q.kind,tag=q.flags)
    if q.case=='instrumental':
        if (render(a),render(b),q.relation)!=('dadhi','odana','mixing'):raise Unsupported('instrumental compound lexical restriction')
        facts.update(ltag=frozenset({'relish'}),rtag=frozenset({'food'}))
    e=license_one(r,s,(rid,),action='classify_compound',choice=kind,**facts)
    if a[-1] not in ('a','ā','i','ī','u','ū','ṛ','e','ai','o','au'):raise Unsupported('unqualified consonant boundary')
    return r.vowel(a,b,'compound-junction')

def derive_extra(q):
    fn=purpose if isinstance(q,KrtRequest) else possession if isinstance(q,TaddhitaRequest) else tatpurusa
    try:r=Runner('additional-native-formation',q.evidence)
    except Unsupported as exc:return Derivation('unsupported',None,GeneratedPlan('additional-native-formation',()),(),str(exc))
    try:out=fn(q,r)
    except Ambiguous as exc:return r.result('ambiguous',reason=str(exc))
    except (ValueError,TypeError,KeyError) as exc:return r.result('unsupported',reason=str(exc))
    return r.result('complete',render(out,q.script))
