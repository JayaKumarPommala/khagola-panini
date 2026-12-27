"""State-owned local coordinate operations from the native metarule library."""
from .context_proposals import Event
from .phonology import VOWELS,render
from .affixes import instruction

RULES=frozenset(('1.1.1','1.1.2','1.1.3','1.1.7','1.1.8','1.1.21','1.1.45','1.1.48',
                 '1.1.64','1.1.65','1.2.27','1.2.28','1.2.29','1.2.30','1.2.31',
                 '1.2.39','1.2.40','1.3.9','1.4.10','1.4.11','1.4.12','8.4.67'))

def project(rule,c,invoke):
    s=c.state; kw=dict(c.facts)
    def call(*a,**k):return invoke(rule,*a,source_evidence=c.evidence,**k).result
    def event(action,value='',target='',segments=(),tones=(),moras=()):
        return Event(rule,action,value,s.stem,target=target,segments=segments,tones=tones,moras=moras,evidence=c.evidence)
    def position():
        i=kw.pop('position')
        if type(i)!=int or not 0<=i<len(s.base):raise ValueError('base phoneme coordinate required')
        return i
    def vowel_position(i):
        if s.base[i] not in VOWELS:raise ValueError('vowel coordinate required')
        return sum(x in VOWELS for x in s.base[:i])
    def span(a,b,name):
        return event('record_span',name,target=f'{a}:{b}')
    if rule in {'1.1.64','1.1.65'}:
        got=call(s.base,**kw)
        if got.rule!=rule:return ()
        return (span(got.start,got.stop,'ṭi' if rule=='1.1.64' else 'upadhā'),)
    if rule=='1.1.21':
        if kw:raise ValueError('unexpected edge context')
        if len(s.base)!=1:return ()
        a,b=call(s.base)
        if a!=b:raise ValueError('single segment edge invariant')
        return (span(a,b+1,'initial_and_final'),)
    if rule=='1.1.7':
        got=call(s.base,**kw)
        return tuple(span(a,b,t.name) for a,b,t in got if t.rule==rule)
    if rule in {'1.1.1','1.1.2','1.1.8','1.4.10','1.4.11','1.4.12','1.2.27','1.2.28','1.2.29','1.2.30','1.2.31'}:
        i=position(); sound=s.base[i]
        if rule in {'1.1.1','1.1.2'}:
            name={'1.1.1':'vṛddhi','1.1.2':'guṇa'}[rule]
            return (span(i,i+1,name),) if name in call(sound,**kw) else ()
        if rule in {'1.4.10','1.4.11','1.4.12'}:got=call(s.base,i,**kw)
        else:got=call(sound,**kw)
        if rule in {'1.2.27','1.2.28'}:
            selected=next((t for t in got if t.rule==rule),None)
            if not selected:return ()
            if rule=='1.2.27':
                return (event('set_mora',selected.name,moras=((vowel_position(i),kw['matras']),)),)
            return (span(i,i+1,selected.name),)
        if not got or got.rule!=rule:return ()
        if rule.startswith('1.2.'):
            tone={'udātta':'udatta','anudātta':'anudatta','svarita':'svarita'}[got.name]
            return (event('accent',tone,tones=((vowel_position(i),tone),)),)
        return (span(i,i+1,got.name),)
    if rule in {'1.1.3','1.1.45','1.1.48'}:
        i=position()
        if s.tones or s.moras:raise ValueError('phoneme substitutions with existing accents require coordinate mapping')
        if rule=='1.1.3' and s.base[i] in {'ṛ','ṝ'}:
            raise ValueError('ṛ grade needs independent 1.1.51 composition')
        got=call(s.base[i],**kw)
        if rule=='1.1.3':got=next((x for x in (got or ()) if x.rule==rule),None)
        if not got or got.rule!=rule:return ()
        return (event('rewrite_segments',segments=s.base[:i]+got.output+s.base[i+1:]),)
    if rule in {'1.2.39','1.2.40','8.4.67'}:
        n=sum(x in VOWELS for x in s.base); tones=dict(s.tones)
        if len(tones)!=n:raise ValueError('complete base-vowel accent coordinates required')
        original=tuple(tones[i] for i in range(n));out=call(original,**kw)
        if tuple(out)==original:return ()
        return (event('accent','tone_sequence',tones=tuple((i,t) for i,t in enumerate(out) if t!=original[i])),)
    if rule=='1.3.9':
        if kw:raise ValueError('marker deletion is bound to the known affix inventory')
        if s.affix is None or s.affix.elided or s.affix.sounds is not None:return ()
        from .phonology import parse
        name=render(parse(s.affix.name,'devanagari'))
        # Native affix inventory owns technical form and marker exceptions.
        instruction(name)
        payload=call(name)
        return (event('materialize_known_affix',target=s.affix.name,segments=payload),)
    raise ValueError('unsupported coordinate rule')
