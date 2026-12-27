"""Atomic reader-relative history for the complete coordinator State.

Conservative compare-and-swap of typed channels. Coordinates travel with
their owner; edits in distinct owners can rebase, overlapping ones fail.
The older token history remains available for within-owner phoneme edits.
"""
from dataclasses import dataclass, fields, replace
from .history_040 import Reader, visible
from .tripadi import is_tripadi, rule_key
from .visibility import VisibilityError
from .derivation_coordinator import State, inspect_rule, _bundle, DEFAULT_BOOK, registry
from . import specialized_adapters as sa, affix_licensing as al, compound_accent as ca
from .context_proposals import Context

# Every State field belongs to exactly one channel. Coordinate-sensitive
# facts are grouped conservatively, not silently copied to a new operand.
CHANNELS = {
    'base': ('base','tones','moras','spans','phoneme_relations'),
    'right': ('right','right_tones'),
    'affix': ('affix',),
    'grammar': ('facts','syntax','pada_designated','instruction_decisions'),
}
assert set(sum(CHANNELS.values(),())) == {f.name for f in fields(State)}

def image(state, owner):
    return tuple(getattr(state,f) for f in CHANNELS[owner])

@dataclass(frozen=True)
class Patch:
    reader: Reader
    reads: tuple
    changes: tuple

@dataclass(frozen=True)
class StateView:
    state: State
    shown: tuple[Patch,...]
    hidden: tuple[Patch,...]

@dataclass(frozen=True)
class StateRead:
    reader: Reader
    visible: State
    before: State
    after: State
    events: tuple
    hidden: tuple[str,...]
    patch: Patch | None

def replay(state, patch):
    for owner,expected in patch.reads:
        if image(state,owner)!=expected:
            raise VisibilityError('hidden or conflicting '+owner+' dependency')
    updates={}
    for owner,old,new in patch.changes:
        if image(state,owner)!=old:raise VisibilityError('conflicting '+owner+' write')
        updates.update(zip(CHANNELS[owner],new))
    # Do not preserve owner-indexed grammar assertions across changed operands
    # unless the writer explicitly supplied a coherent grammar channel.
    return replace(state,**updates)

class StateHistory:
    def __init__(self, initial):
        if not isinstance(initial,State):raise TypeError('State required')
        self.initial=initial;self._patches=[]
    @property
    def patches(self):return tuple(self._patches)
    def view(self,reader):
        if not isinstance(reader,Reader):reader=Reader(reader)
        state=self.initial;shown=[];hidden=[]
        for p in self._patches:
            if visible(p.reader.rule,reader):
                state=replay(state,p);shown.append(p)
            else:hidden.append(p)
        return StateView(state,tuple(shown),tuple(hidden))
    def surface(self):
        s=self.initial
        for p in self._patches:s=replay(s,p)
        return s
    def commit(self,reader,after,*,reads):
        if not isinstance(reader,Reader):raise TypeError('Reader required')
        if not isinstance(after,State):raise TypeError('State required')
        if not isinstance(reads,(tuple,frozenset)) or not set(reads)<=CHANNELS.keys():
            raise ValueError('explicit read owners required')
        if self._patches and is_tripadi(self._patches[-1].reader.rule) and (
            not is_tripadi(reader.rule) or rule_key(reader.rule)<rule_key(self._patches[-1].reader.rule)):
            raise VisibilityError('Tripādī write order')
        before=self.view(reader).state
        changes=tuple((o,image(before,o),image(after,o)) for o in CHANNELS if image(before,o)!=image(after,o))
        if not changes:return None
        owners={o for o,_,_ in changes}
        if after.base!=before.base and any(getattr(before,f) and getattr(after,f)==getattr(before,f) for f in ('tones','moras','spans','phoneme_relations')):
            raise VisibilityError('base coordinates require explicit new annotation or clearance')
        if after.right!=before.right and before.right_tones and before.right_tones==after.right_tones:
            raise VisibilityError('right coordinates require explicit new annotation or clearance')
        if not owners<=set(reads):raise VisibilityError('writes must declare owner reads')
        # Changes in coordinate owners require renewed grammatical facts if
        # any old assertions exist rather than implicitly carrying stale facts.
        if any(getattr(before,f) for f in ('facts','pada_designated','instruction_decisions')) and owners&{'base','right','affix'} and 'grammar' not in owners:
            raise VisibilityError('changed operand with unrenewed grammar assertions')
        if before.syntax!=type(before.syntax)() and owners&{'base','right'} and 'grammar' not in owners:
            raise VisibilityError('changed constituent with unrenewed syntax')
        dependencies=set(reads)
        if owners&{'base','right','affix'}:dependencies.add('grammar')
        if 'grammar' in owners:dependencies.update(('base','right','affix'))
        patch=Patch(reader,tuple((o,image(before,o)) for o in CHANNELS if o in dependencies),changes)
        replay(self.surface(),patch) # all validation before append
        self._patches.append(patch)
        return patch

def execute_state_reader(history, reader, provider, *, reads=tuple(CHANNELS), book=DEFAULT_BOOK, choices=None):
    """Execute actual registered events over the reader's full typed State.

    Caller supplies the context builder. Registered readers conservatively
    declare all channels, while low-level commit supports explicit narrower reads. Choices are event indices, never surface forms.
    """
    if not isinstance(reader,Reader):raise TypeError('Reader required')
    if set(reads)!=set(CHANNELS):raise VisibilityError('registered reader dependencies conservatively include every channel')
    view=history.view(reader);s=view.state;before=history.surface()
    c=provider(s,reader.rule)
    if isinstance(c,sa.StageContext):valid=c.state==s
    elif isinstance(c,al.Context):valid=(c.stem,c.affix)==(s.stem,s.affix.name if s.affix and not s.affix.elided else '')
    elif isinstance(c,ca.Compound):
        valid=(c.left.stem,c.right.stem,c.suffix)==(s.stem,s.right_text,s.affix.name if s.affix and not s.affix.elided else '')
        # Lexical member accents are supplied from the state, not from a stale external view.
        names={'udātta':'udatta','svarita':'svarita','independent-svarita':'independent_svarita'}
        valid=valid and tuple((i,names[t]) for i,t in c.left.accents or ())==tuple((i,t) for i,t in s.tones if t!='anudatta') and tuple((i,names[t]) for i,t in c.right.accents or ())==tuple((i,t) for i,t in s.right_tones if t!='anudatta')
    elif isinstance(c,Context):
        owned=s.context(evidence=c.evidence);valid=(c.stem,c.right,c.a,c.tones)==(owned.stem,owned.right,owned.a,owned.tones)
    else:valid=False
    if not valid:raise VisibilityError('stale or unowned context')
    events=inspect_rule(reader.rule,c)
    if choices is not None:
        if len(set(choices))!=len(choices) or any(type(i)!=int or not 0<=i<len(events) for i in choices):raise VisibilityError('invalid event choice')
        if not choices and any(not e.optional for e in events):raise VisibilityError('mandatory event cannot be skipped')
        events=tuple(events[i] for i in choices)
    elif len(events)>1 or any(e.optional for e in events):raise VisibilityError('explicit alternative required')
    after=_bundle(s,events,book,{}) if events else s
    patch=history.commit(reader,after,reads=reads) if after!=s else None
    return StateRead(reader,s,before,history.surface(),events,tuple(p.reader.rule for p in view.hidden),patch)
