"""Rule-local projections of previously mapped instruction and inflection rules.

Only the requested rule changes its owned coordinates. Paradigm and case are
explicit evidence, not inferred from spelling; no composite output is imported.
"""
from dataclasses import replace
from .context_proposals import Event
from .phonology import parse, render
from .it_rules import Upadesa, identify
from .affixes import instruction,strip_markers
from .nominal_derivation import SUP, NUMBERS
from .augments import attach

MARKERS=frozenset(f'1.3.{n}' for n in range(2,9))
NOMINAL=frozenset(('6.1.68','6.1.69','6.1.102','6.1.103','6.1.107','6.4.3','6.4.8',
                   '7.1.9','7.1.12','7.1.13','7.1.18','7.1.19','7.1.20','7.1.24',
                   '7.1.54','7.1.72','7.3.102','7.3.103','7.3.104','7.3.105',
                   '7.3.106','7.3.113','7.3.116','8.3.59'))
GRADE_BLOCKS=frozenset(('1.1.4','1.1.5','1.1.6'))
RULES=MARKERS|NOMINAL|GRADE_BLOCKS|frozenset(('1.1.9','1.1.10','1.1.50','1.1.51','1.1.54','1.1.60','1.1.61','1.4.13','1.4.14','7.3.101'))

def project(rule,c,invoke):
    s=c.state; k=dict(c.facts)
    def emit(action,value='',target='',segments=(),members=()):
        return (Event(rule,action,value,s.stem,target=target,segments=segments,
                      members=members,evidence=c.evidence),)
    def plain():
        if s.tones or s.moras or s.right_tones:
            raise ValueError('accented operand needs independent coordinate mapping')
    if rule in MARKERS:
        # Instruction identity is supplied as a typed teaching form and bound
        # to the actual pending affix, or to the actual root/augment operand.
        form=k.pop('form')
        owner=k.pop('owner')
        if not isinstance(form,Upadesa) or k:raise ValueError('typed instruction context required')
        if owner=='affix':
            if not s.affix or s.affix.elided or s.affix.sounds is not None or form.kind!='pratyaya':
                raise ValueError('pending instructional affix required')
            if parse(s.affix.name,'devanagari')!=form.sounds:raise ValueError('instruction identity mismatch')
        elif owner=='base':
            if s.base!=form.sounds or form.kind not in ('dhatu','agama'):
                raise ValueError('root/augment instruction identity mismatch')
        else:raise ValueError('unknown instruction owner')
        got=invoke(rule,form,source_evidence=c.evidence).result
        decisions=tuple(x for x in got.decisions if x.rule==rule)
        if not decisions:return ()
        return emit('record_instruction_decisions',owner, members=tuple(
            f'{x.index}:{int(x.marked)}' for x in decisions))
    if rule in ('1.1.9','1.1.10'):
        pair=k.pop('positions')
        if k or len(pair)!=2 or any(type(i) is not int or not 0<=i<len(s.base) for i in pair):
            raise ValueError('two actual base coordinates required')
        a,b=pair
        same,source=invoke(rule,s.base[a],s.base[b],source_evidence=c.evidence).result
        if source!=rule or rule=='1.1.9' and not same:return ()
        return emit('record_phoneme_relation','savarna' if same else 'not_savarna',members=tuple(map(str,pair)))
    if rule=='1.1.50':
        plain();i=k.pop('position')
        if type(i) is not int or not 0<=i<len(s.base):raise ValueError('base coordinate required')
        if k.pop('licensed',None) is not True:raise ValueError('independent substitution licence required')
        got=invoke(rule,s.base[i],source_evidence=c.evidence,**k).result
        return emit('rewrite_segments',segments=s.base[:i]+got.output+s.base[i+1:]) if got else ()
    if rule in ('1.1.60','1.1.61'):
        if not s.affix or s.affix.elided or not s.affix.sounds:return ()
        if k.pop('licensed',None) is not True:raise ValueError('independent deletion licence required')
        mode=k.pop('mode','ordinary')
        if k:raise ValueError('unexpected deletion context')
        if rule=='1.1.60' and mode!='ordinary' or rule=='1.1.61' and mode=='ordinary':return ()
        deleted,ids=invoke(rule,s.affix.sounds,kind='pratyaya',mode=mode,source_evidence=c.evidence).result
        return emit('delete_owned_affix',mode,target=s.affix.name,segments=deleted.original) if rule in ids else ()
    if rule in GRADE_BLOCKS:
        i=k.pop('position')
        if type(i) is not int or not 0<=i<len(s.base):raise ValueError('grade target coordinate required')
        if not s.affix or s.affix.elided:raise ValueError('active instructional suffix required')
        suffix=instruction(render(parse(s.affix.name,'devanagari')))
        # An explicitly supplied exceptional root identity must match the
        # base; augment ownership is not inferred from the surface.
        target=k.get('target')
        if target is not None and (target[0]!='dhatu' or target[1]!=render(s.base)):
            raise ValueError('exceptional root identity not bound to base')
        got=invoke(rule,s.base[i],suffix=suffix,source_evidence=c.evidence,**k).result
        if got.status!='blocked' or got.rule!=rule:return ()
        return emit('block',got.license_rule)
    if rule=='1.1.51':
        plain();i=k.pop('position')
        if type(i) is not int or not 0<=i<len(s.base):raise ValueError('base coordinate required')
        if s.base[i] not in ('ṛ','ṝ'):return ()
        got=invoke(rule,s.base[i],source_evidence=c.evidence,**k).result
        x=next((x for x in got or () if x.rule==rule),None)
        # The native result includes the vowel-plus-r substitute as a unit.
        return emit('rewrite_segments',segments=s.base[:i]+x.output+s.base[i+1:]) if x else ()
    if rule=='1.1.54':
        plain()
        if not s.right or (s.affix and not s.affix.elided):raise ValueError('adjacent following term required')
        got=invoke(rule,s.right,source_evidence=c.evidence,**k).result
        return emit('rewrite_right_local',segments=got.output) if got else ()
    if rule=='1.4.13':
        if 'stem_span' in k:raise ValueError('state owns base span')
        got=invoke(rule,stem_span=(0,len(s.base)),source_evidence=c.evidence,**k).result
        return emit('record_span','aṅga',f'0:{len(s.base)}') if got else ()
    if rule=='1.4.14':
        if not s.affix:return ()
        kind=k.pop('final_affix')
        if k:raise ValueError('unexpected pada context')
        name=render(parse(s.affix.name,'devanagari'))
        from .affixes import AFFIXES
        known=AFFIXES.get(name)
        if known is None or known.kind!=("tiṅ" if kind=="tiṄ" else kind):raise ValueError('affix class not established by inventory')
        got=invoke(rule,final_affix=kind,affix_present=not s.right,source_evidence=c.evidence).result
        return emit('record_pada','pada',target=s.affix.name) if got else ()
    plain()
    if not s.affix or s.affix.elided or s.right:return ()
    a=s.affix; name=render(parse(a.name,'devanagari')); b=s.base; ending=a.sounds
    def change(base=b,sounds=ending):
        if sounds is None:raise ValueError('realized ending required')
        return emit('local_inflection',target=a.name,segments=base,members=sounds)
    if rule=='7.3.101':
        if k.pop('theme_is_shap') is not True or k:raise ValueError('explicit thematic a required')
        if name not in ('mip','vas','mas') or b[-1]!='a' or ending is None:return ()
        if ending != parse({'mip':'mi','vas':'vas','mas':'mas'}[name]):return ()
        return change(b[:-1]+('ā',))
    paradigm=k.pop('paradigm');case=k.pop('case');number=k.pop('number')
    if k or paradigm not in ('masculine_a','neuter_a','feminine_ap') or case not in SUP or number not in NUMBERS:
        raise ValueError('explicit supported nominal context required')
    if (s.syntax.case and s.syntax.case!=case) or (s.syntax.number and s.syntax.number!=number):
        raise ValueError('conflicting committed nominal context')
    if name!=SUP[case][NUMBERS.index(number)]:return ()
    fem=paradigm=='feminine_ap'; neut=paradigm=='neuter_a'; strong=case in ('nominative','accusative','vocative')
    def sub(old,new):
        return change(sounds=parse(new)) if name in old and ending in (None,parse(name)) else ()
    final=b[-1]
    if rule=='7.1.9' and not fem and final=='a':return sub(('bhis',),'ais')
    if rule=='7.1.12' and not fem and final=='a' and name in ('ṭā','ṅasi','ṅas'):
        return sub((name,),{'ṭā':'ina','ṅasi':'āt','ṅas':'sya'}[name])
    if rule=='7.1.13' and not fem and final=='a':return sub(('ṅe',),'ya')
    if rule=='7.1.18' and fem and final=='ā' and strong and number=='dual':return sub(('au','auṭ'),'ī')
    if rule=='7.1.19' and neut and final=='a' and strong and number=='dual':return sub(('au','auṭ'),'ī')
    if rule=='7.1.20' and neut and final=='a' and strong and number=='plural':return sub(('jas','śas'),'i')
    if rule=='7.1.24' and neut and final=='a' and case=='nominative' and number=='singular':return sub(('su',),'am')
    if ending is None:return ()
    if rule=='6.1.68' and fem and final=='ā' and case in ('nominative','vocative') and number=='singular' and ending==('s',):return change(sounds=())
    if rule=='6.1.69' and not fem and final=='a' and case=='vocative' and number=='singular' and ending==('s',):return change(sounds=())
    if rule=='6.1.102' and not fem and not neut and final=='a' and strong and number=='plural' and ending==('a','s'):
        return change(b[:-1]+('ā',),('s',))
    if rule=='6.1.103' and not fem and not neut and final=='ā' and name=='śas' and ending==('s',):return change(sounds=('n',))
    if rule=='6.1.107' and not fem and final=='a' and ending==('a','m') and (name=='am' or (neut and name=='su')):return change(sounds=('m',))
    if rule=='7.1.54' and final==('ā' if fem else 'a') and name=='ām' and ending==('ā','m'):
        return change(sounds=attach(ending,instruction('nuṭ'),license_rule=rule).output)
    if rule=='6.4.3' and not fem and final=='a' and name=='ām' and ending==('n','ā','m'):return change(b[:-1]+('ā',))
    if rule=='7.1.72' and neut and final=='a' and strong and number=='plural' and ending==('i',):
        return change(attach(b,instruction('num'),license_rule=rule).output)
    if rule=='6.4.8' and neut and strong and number=='plural' and b[-2:]==('a','n') and ending==('i',):
        return change(b[:-2]+('ā','n'))
    if rule=='7.3.102' and not fem and final=='a' and ending in (parse('ya'),parse('bhyām')):return change(b[:-1]+('ā',))
    if rule=='7.3.103' and not fem and final=='a' and number=='plural' and ending in (parse('bhyas'),parse('su')):return change(b[:-1]+('e',))
    if rule=='7.3.104' and not fem and final=='a' and ending==parse('os'):return change(b[:-1]+('e',))
    if rule=='7.3.105' and fem and final=='ā' and (name=='ṭā' and ending==('ā',) or name=='os' and ending==parse('os')):return change(b[:-1]+('e',))
    if rule=='7.3.106' and fem and final=='ā' and case=='vocative' and number=='singular':return change(b[:-1]+('e',))
    if rule=='7.3.113' and fem and final=='ā' and name in ('ṅe','ṅasi','ṅas','ṅi') and ending==strip_markers(name):
        return change(sounds=('y','ā')+ending)
    if rule=='7.3.116' and fem and final=='ā' and name=='ṅi' and ending==('y','ā','i'):
        return change(sounds=('y','ā','ā','m'))
    if rule=='8.3.59' and not fem and final=='e' and name=='sup' and ending==('s','u'):return change(sounds=('ṣ','u'))
    return ()

def apply(s,e):
    if e.action=='record_pada':
        if not s.affix or s.affix.name!=e.target:raise ValueError('stale pada identity')
        return replace(s,pada_designated=True)
    if e.action=='record_phoneme_relation':
        rec=(e.rule,int(e.members[0]),int(e.members[1]),e.value)
        return replace(s,phoneme_relations=tuple(dict.fromkeys(s.phoneme_relations+(rec,))))
    if e.action=='delete_owned_affix':
        if not s.affix or s.affix.name!=e.target or s.affix.sounds!=e.segments:raise ValueError('stale deletion target')
        return replace(s,affix=replace(s.affix,sounds=(),elided=True,deleted=(e.value,e.segments)))
    if e.action=='record_instruction_decisions':
        # Distinct from a deletion; the marker/retention decisions remain
        # auditable until the associated instructional operand changes.
        records=tuple((e.rule,e.value,int(x.split(':')[0]),bool(int(x.split(':')[1]))) for x in e.members)
        return replace(s,instruction_decisions=tuple(dict.fromkeys(s.instruction_decisions+records)))
    if e.action=='rewrite_right_local':return replace(s,right=e.segments)
    if e.action=='local_inflection':
        if not s.affix or s.affix.name!=e.target:raise ValueError('stale local inflection target')
        return replace(s,base=e.segments,affix=replace(s.affix,sounds=e.members))
    raise ValueError('unsupported local event')
