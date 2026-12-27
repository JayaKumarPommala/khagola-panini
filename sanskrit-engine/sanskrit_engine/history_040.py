"""Variable-width historical projection for bounded unaccented phoneme edits.

Visibility is chosen per reader, not from the final surface. Stable token
identities rebase disjoint edits and reject hidden dependencies atomically.
"""
from dataclasses import dataclass
from .visibility import Token, Edit, Projection, VisibilityError, EditHistory
from .tripadi import rule_key,is_tripadi
from .meta_028 import asiddhavat_visible
from .meta_029 import mu_visible
from .phonology import ALL

@dataclass(frozen=True)
class Reader:
    rule: str
    purpose: str=''
    following_affix: str=''
    following_krt: bool=False
    def __post_init__(self):
        rule_key(self.rule)
        if type(self.following_krt) is not bool:raise ValueError('explicit kṛt flag')

def visible(writer,reader):
    """Bounded 6.4.22, 8.2.1 and the recorded 8.2.2–3 exceptions."""
    if writer=='8.2.7' and (reader.purpose in ('sup','accent','designation') or
                           reader.purpose=='tuk' and reader.following_krt):
        return False
    if writer=='8.2.80' and reader.following_affix=='ना':
        return mu_visible(reader.rule,following_affix=reader.following_affix)
    if is_tripadi(writer):
        return is_tripadi(reader.rule) and rule_key(writer)<rule_key(reader.rule)
    return asiddhavat_visible(writer,reader.rule)

class RuleHistory:
    def __init__(self,base):
        base=tuple(base)
        if not base or not set(base)<=ALL:raise ValueError('nonempty phoneme sequence required')
        self.base=tuple(Token(i,x) for i,x in enumerate(base))
        self._edits=[];self._next=len(base)
    @property
    def edits(self):return tuple(self._edits)
    def view(self,reader):
        if isinstance(reader,str):reader=Reader(reader)
        if not isinstance(reader,Reader):raise TypeError('typed reader required')
        tokens=self.base;shown=[];hidden=[]
        for edit in self._edits:
            if visible(edit.rule,reader):
                tokens=EditHistory._replay(tokens,edit);shown.append(edit)
            else:hidden.append(edit)
        return Projection(tokens,tuple(shown),tuple(hidden))
    def surface(self):
        tokens=self.base
        for edit in self._edits:tokens=EditHistory._replay(tokens,edit)
        return tokens
    def write(self,reader,start,stop,replacement):
        if isinstance(reader,str):reader=Reader(reader)
        replacement=tuple(replacement)
        if not set(replacement)<=ALL:raise ValueError('invalid replacement')
        if self._edits and is_tripadi(self._edits[-1].rule) and (
            not is_tripadi(reader.rule) or rule_key(reader.rule)<rule_key(self._edits[-1].rule)):
            raise VisibilityError('Tripādī writes must follow ascending rule order')
        tokens=self.view(reader).tokens
        if type(start) is not int or type(stop) is not int or not 0<=start<=stop<=len(tokens):
            raise ValueError('invalid visible span')
        removed=tokens[start:stop]
        if tuple(t.sound for t in removed)==replacement:raise ValueError('no change')
        inserted=tuple(Token(self._next+i,x) for i,x in enumerate(replacement))
        edit=Edit(reader.rule,tokens[start-1].id if start else None,
                  tokens[stop].id if stop<len(tokens) else None,removed,inserted)
        # Validate on actual surface before changing any persistent state.
        current=EditHistory._replay(self.surface(),edit)
        if not current:raise VisibilityError('empty surface unsupported')
        self._edits.append(edit);self._next+=len(inserted)
        return edit
    def rewrite(self,reader,after):
        """Translate a single contiguous visible rewrite into an anchored edit."""
        before=tuple(t.sound for t in self.view(reader).tokens);after=tuple(after)
        if before==after:return None
        a=0
        while a<min(len(before),len(after)) and before[a]==after[a]:a+=1
        z=0
        while z<min(len(before)-a,len(after)-a) and before[-1-z]==after[-1-z]:z+=1
        return self.write(reader,a,len(before)-z,after[a:len(after)-z])

@dataclass(frozen=True)
class HistoricalStep:
    reader: Reader
    visible_before: tuple
    surface_before: tuple
    surface_after: tuple
    hidden_writers: tuple[str,...]
    edit: Edit | None

def execute_reader(history,reader,context_for):
    """Inspect an actual registered rule on its visible base, then rebase.

    Only unaccented single-base phoneme rewrites are admitted. An active
    affix, semantic delta, optional alternative or multi-channel rewrite
    requires a different owner-aware executor; no silent flattening.
    """
    from .derivation_coordinator import State,inspect_rule
    if isinstance(reader,str):reader=Reader(reader)
    view=history.view(reader)
    before=tuple(t.sound for t in view.tokens)
    current=tuple(t.sound for t in history.surface())
    state=State(before)
    context=context_for(state,reader.rule)
    # Enforce state ownership instead of trusting stale caller operands.
    from .specialized_adapters import StageContext
    from .context_proposals import Context
    if isinstance(context,StageContext):
        if context.state!=state:raise VisibilityError('stale historical state')
    elif isinstance(context,Context):
        if (context.stem,context.right,context.a)!=(state.stem,'','') or context.tones is not None:
            raise VisibilityError('historical context has unowned state')
    else:raise VisibilityError('historical reader requires a single-base context')
    events=inspect_rule(reader.rule,context)
    if not events:return HistoricalStep(reader,before,current,current,tuple(x.rule for x in view.hidden),None)
    if len(events)==1 and events[0].action=='retain' and not events[0].optional:
        return HistoricalStep(reader,before,current,current,tuple(x.rule for x in view.hidden),None)
    if len(events)!=1 or events[0].optional or events[0].action!='rewrite_segments' or not events[0].segments:
        raise VisibilityError('reader not a single, mandatory phoneme rewrite')
    edit=history.rewrite(reader,events[0].segments)
    return HistoricalStep(reader,before,current,tuple(t.sound for t in history.surface()),tuple(x.rule for x in view.hidden),edit)
