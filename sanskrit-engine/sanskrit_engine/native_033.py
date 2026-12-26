"""Run 3 native proposals; phoneme-coordinate rewrites and typed instructions.

The rule-specific guards use grammatical facts already established by the caller.
Local events do not select the winning rule or infer an entire derivation.
"""
import csv
from functools import lru_cache
from dataclasses import replace
from importlib.resources import files
from .context_proposals import Context, Rule, Event, _surface
from .native_031 import matches, execute as prior_execute, guard_clauses
from .phonology import VOWELS, CONSONANTS, parse

@lru_cache(maxsize=1)
def rules():
    with files('sanskrit_engine').joinpath('data/native_033.tsv').open(encoding='utf8',newline='') as f:
        rows=tuple(Rule(r['id'],r['text'],r['action'],r['guard'],'','','','saved_E3',r['conditions']) for r in csv.DictReader(f,delimiter='\t'))
    if len({r.id for r in rows})!=len(rows):raise ValueError('duplicate native rule')
    return rows

@lru_cache(maxsize=1)
def by_id():return {r.id:r for r in rules()}

@lru_cache(maxsize=1)
def variants():
    with files('sanskrit_engine').joinpath('data/native_033_variants.tsv').open(encoding='utf8',newline='') as f:
        return tuple(replace(by_id()[r['id']],guard=r['guard'],action=r['action']) for r in csv.DictReader(f,delimiter='\t'))

LONG={'a':'ā','i':'ī','u':'ū','ṛ':'ṝ'}
SHORT={v:k for k,v in LONG.items()}
YAN={'i':'y','ī':'y','u':'v','ū':'v','ṛ':'r','ṝ':'r','ḷ':'l'}
SAMP={'y':'i','v':'u','r':'ṛ','l':'ḷ'}

def transform(r,c,val,opt):
    s=c.phonemes; right=parse(c.right,'devanagari') if c.right else (); vs=[i for i,x in enumerate(s) if x in VOWELS]
    def event(action,changed=None,**kw):
        return Event(r.id,action,val,c.stem if changed is None else _surface(changed),segments=() if changed is None else changed,optional=opt,evidence=c.evidence,**kw)
    def subst(i,new):
        if i<0:i+=len(s)
        if i<0 or i>=len(s):return ()
        return (event('rewrite_segments',s[:i]+tuple(new)+s[i+1:]),)
    def mapped(i,table):
        if len(s)<abs(i) or s[i] not in table:return ()
        return subst(i,(table[s[i]],))
    if val=='double_first_vowel_unit':
        # Copy the first consonant-vowel portion before subsequent abhyasa rules.
        if not vs or not vs[0]:return ()
        return (event('reduplication',s[:vs[0]+1]+s,target=str(vs[0]+1)),)
    if val=='samprasarana':
        index=next((i for i,x in enumerate(s) if x in SAMP),None)
        if index is None:return ()
        return subst(index,(SAMP[s[index]],))
    if val in {'lengthen_final','lengthen_pen','shorten_final','shorten_pen'}:
        return mapped(-2 if val.endswith('pen') else -1,LONG if val.startswith('lengthen') else SHORT)
    if val=='lengthen_before_n':
        for i in range(len(s)-1):
            if s[i] in LONG and s[i+1]=='n':return subst(i,(LONG[s[i]],))
        return ()
    if val=='final_to_aa':return subst(-1,('ā',))
    if val=='final_to_i':return subst(-1,('i',))
    if val=='final_to_o':return subst(-1,('o',))
    if val=='pen_to_uu':return subst(-2,('ū',))
    if val=='delete_final':return subst(-1,())
    if val=='delete_pen':return subst(-2,())
    if val=='delete_last_two':return (event('rewrite_segments',s[:-2]),) if len(s)>2 else ()
    if val=='numeral_aa':
        return (event('rewrite_segments',parse({'द्वि':'द्वा','अष्टन्':'अष्टा'}[c.stem],'devanagari')),) if c.stem in {'द्वि','अष्टन्'} else ()
    if val=='bhrasj_ram':return (event('rewrite_segments',parse('भर्ज्','devanagari')),)
    if val=='tuk':return (event('insert_boundary_augment',s+('t',),affix='तुक्',target='stem_final'),)
    if val in {'vantha','ay_substitution','avang','iyuv','yan'}:
        table={'vantha':{'o':('a','v'),'au':('ā','v')},'ay_substitution':{'e':('a','y')},'avang':{'o':('a','v')},'iyuv':{'i':('i','y'),'ī':('i','y'),'u':('u','v'),'ū':('u','v')},'yan':{k:(v,) for k,v in YAN.items()}}[val]
        return subst(-1,table[s[-1]]) if s[-1] in table else ()
    if val=='akac':
        if not vs:return ()
        return (event('insert_before_ti',s[:vs[-1]]+('a','k')+s[vs[-1]:],affix='अकच्',target=str(vs[-1])),)
    if val in {'vrddhi_boundary','aa_boundary','pararupa','imitative_pararupa','purvarupa','u_boundary','following_a_to_u','preserve_boundary','shorten_preserve','insert_n_right'}:
        if not right:return ()
        if val=='vrddhi_boundary':
            v={'a':('ā',),'ā':('ā',),'i':('ai',),'ī':('ai',),'e':('ai',),'ai':('ai',),'u':('au',),'ū':('au',),'o':('au',),'au':('au',),'ṛ':('ā','r'),'ṝ':('ā','r')}.get(right[0])
            if not v:return ()
            out=s[:-1]+v+right[1:]
        elif val=='aa_boundary':out=s[:-1]+('ā',)+right[1:]
        elif val=='u_boundary':out=s[:-1]+('u',)+right[1:]
        elif val in {'pararupa','imitative_pararupa'}:out=s[:-1]+right
        elif val=='purvarupa':out=s+right[1:]
        elif val=='following_a_to_u':out=s+('u',)+right[1:]
        elif val=='insert_n_right':out=s+('n',)+right
        elif val=='shorten_preserve':out=s[:-1]+(SHORT.get(s[-1],s[-1]),)+right
        else:out=s+right
        return (event('boundary_rewrite',out,members=(c.stem,c.right)),)
    if val=='penultimate_udatta':
        return (event('accent',tones=((len(vs)-2,'udatta'),)),) if len(vs)>1 else ()
    if val=='others_anudatta':
        return (event('accent',tones=tuple((i,'anudatta') for i in range(1,len(vs)))),) if len(vs)>1 else ()
    raise ValueError('unknown transform '+val)

def execute(r,c):
    if not any(x.startswith(('Y:','Z:','JX:')) for x in r.action.split(',')):return prior_execute(r,c)
    events=[]
    for spec in r.action.split(','):
        op,val=spec.rstrip('?').split(':',1);opt=spec.endswith('?')
        if op=='Z':events.extend(transform(r,c,val,opt))
        elif op=='Y':
            # Preserve technical marker-bearing augment until its placement/it processing.
            events.append(Event(r.id,'augment_base',val,c.stem,affix=val,target='base',optional=opt,evidence=c.evidence))
        elif op=='JX':
            target='affix_initial' if r.id=='5.2.40' else 'base_final'
            events.append(Event(r.id,'substitute_instruction',val,c.stem,affix=val,target=target,optional=opt,evidence=c.evidence))
        else:events.extend(prior_execute(replace(r,action=spec),c))
    return tuple(events)

def propose(context, *, rule_id=None):
    if not isinstance(context,Context):raise TypeError('Context required')
    candidates=rules() if rule_id is None else (by_id()[rule_id],) if rule_id in by_id() else ()
    candidates+=tuple(r for r in variants() if rule_id is None or r.id==rule_id)
    return tuple(dict.fromkeys(e for r in candidates if matches(r,context) for e in execute(r,context)))
