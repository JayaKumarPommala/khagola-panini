"""Reader-bound instruction operators over typed source context and actual state.

Metarules are not surface rewrites. Their decisions gate an explicitly named
downstream reader, supply optionality, or resolve a scoped conflict. History
operators consume committed coordinator steps, never a fabricated prior form.
"""
from dataclasses import dataclass
from . import metarules as m, meta_028 as a, meta_029 as b, meta_030 as d
from .phonology import parse,render,VOWELS,ALL
from .affixes import instruction
from .it_rules import delete_markers
from .tripadi import rule_key
from .paribhasha import equal_strength_pair

RULES=frozenset('''1.1.44 1.1.49 1.1.56 1.1.57 1.1.58 1.1.59 1.1.62 1.1.63
1.1.66 1.1.67 1.1.68 1.1.69 1.1.70 1.1.71 1.1.72 1.2.32 1.2.41 1.2.43
1.2.53 1.2.54 1.2.55 1.2.56 1.2.57 1.2.69 1.3.10 1.3.11 1.4.2
1.4.101 1.4.102 1.4.103 1.4.104 1.4.105 1.4.107 1.4.108 1.4.109 1.4.110
2.4.19 3.4.1 3.4.4 3.4.5 3.4.75 4.2.66 5.3.119 6.1.85 6.1.86 6.4.22
8.2.1 8.2.2 8.2.3'''.split())

@dataclass(frozen=True)
class Ref:
    """A named earlier result within the same reader evaluation."""
    name: str

_UNSET=object()

@dataclass(frozen=True)
class Use:
    name: str
    rule: str
    reader: str
    evidence: str
    facts: tuple=()
    expected: object=_UNSET
    effect: str='require'
    def __post_init__(self):
        if not self.name or self.rule not in RULES or not self.evidence.strip():
            raise ValueError('known metarule, unique name and source evidence required')
        rule_key(self.reader)
        if self.reader in RULES:raise ValueError('reader must be an executable stage rule')
        if not isinstance(self.facts,tuple) or len(dict(self.facts))!=len(self.facts):
            raise ValueError('distinct immutable instruction input names required')
        if self.effect=='require' and self.expected is _UNSET:raise ValueError('explicit expected reader condition required')
        expected_effect={'1.1.44':'optional','1.4.2':'precedence'}.get(self.rule)
        if self.effect not in ('require','optional','precedence') or self.effect!='require' and self.effect!=expected_effect:
            raise ValueError('unsupported effect for metarule')

def use(name,rule,reader,*,evidence,expected=_UNSET,effect='require',**facts):
    return Use(name,rule,reader,evidence,tuple(sorted(facts.items())),expected,effect)

@dataclass(frozen=True)
class Receipt:
    name: str
    rule: str
    reader: str
    value: object
    accepted: bool
    effect: str
    evidence: str

@dataclass(frozen=True)
class Evaluation:
    receipts: tuple[Receipt,...]
    passed: bool
    optional: bool
    grounds: tuple
    @property
    def values(self):
        return {r.name:r.value for r in self.receipts}

def _last(trace,writer):
    matches=[x for x in trace if x.rule==writer]
    if len(matches)!=1:raise ValueError('one committed writer occurrence required: '+writer)
    return matches[0]

def _unchanged_since(trace,step,field):
    seen=False
    for item in trace:
        if item is step:seen=True;continue
        if seen and getattr(item.before,field)!=getattr(item.after,field):
            raise ValueError('intervening edit invalidates reader coordinate: '+field)

def _diff(old,new):
    i=0
    while i<min(len(old),len(new)) and old[i]==new[i]:i+=1
    j=0
    while j<min(len(old)-i,len(new)-i) and old[-1-j]==new[-1-j]:j+=1
    return i,old[i:len(old)-j],new[i:len(new)-j]

def _affix(s):
    if not s.affix:raise ValueError('actual affix required')
    return s.affix

def _flag(x):
    if type(x) is not bool:raise ValueError('explicit Boolean context required')
    return x

def _vowel_edit(s,trace,writer):
    step=_last(trace,writer)
    _unchanged_since(trace,step,'base')
    i,old,new=_diff(step.before.base,step.after.base)
    if len(old)!=1 or old[0] not in VOWELS or not new or s.base!=step.after.base:
        raise ValueError('current base must match a committed isolated vowel substitution')
    return step,old[0],new

def _join(s,trace,writer):
    step=_last(trace,writer)
    _unchanged_since(trace,step,'base');_unchanged_since(trace,step,'right')
    left,right=step.before.base,step.before.right
    if not right or step.after.right or s.base!=step.after.base or s.right or not any(e.action=='boundary_rewrite' for e in step.events):
        raise ValueError('current base must match a committed boundary substitution')
    tail=right[1:]
    stop=len(s.base)-len(tail)
    if s.base[:len(left)-1]!=left[:-1] or s.base[stop:]!=tail:
        raise ValueError('junction is not local to the two boundary phonemes')
    merged=s.base[len(left)-1:stop]
    if len(merged)!=1:raise ValueError('single substitute required')
    return left,right,merged

def evaluate(rule,s,reader,trace,planned,**k):
    """Each return value is a typed instruction operand, not an applied sūtra."""
    if rule=='1.1.44':
        got=m.optional_instruction(k.pop('expression'))
        if k:raise ValueError('unexpected optional instruction input')
        return got.name if got else None
    if rule in ('1.1.49','1.1.66','1.1.67'):
        case={'1.1.49':'genitive','1.1.66':'locative','1.1.67':'ablative'}[rule]
        got=m.instruction_target(k.pop('terms'),k.pop('index'),case,**k)
        return got.output if got else None
    if rule=='1.1.56':
        step=_last(trace,k.pop('writer'))
        _unchanged_since(trace,step,'base')
        if step.before.base==step.after.base or s.base!=step.after.base:raise ValueError('retained features require current substituted base')
        got=m.retained_features(step.before.facts,s.facts,**k)
        return got.output if got else None
    if rule in ('1.1.57','1.1.58','1.1.59'):
        step,old,new=_vowel_edit(s,trace,k.pop('writer'))
        op=k.get('operation'); following=_flag(k.get('caused_by_following'))
        if not following:return None
        if rule=='1.1.57' and (op in b.EXCEPTIONS or not k.get('operates_before',False)):return None
        trigger=step.before.affix.sounds if step.before.affix and step.before.affix.sounds else step.before.right
        if 'trigger' in k:raise ValueError('history owns trigger')
        if rule=='1.1.58' and (op not in b.EXCEPTIONS or op=='reduplication' and trigger and trigger[0] in VOWELS):return None
        if rule=='1.1.59':
            if op!='reduplication':return None
            # The trigger is an existing following phoneme sequence, not text fabricated by a reader.
            if not trigger or trigger[0] not in VOWELS:return None
            k['trigger']=trigger
        return b.previous_vowel_view(old,new,**k)
    if rule in ('1.1.62','1.1.63'):
        slot=_affix(s)
        if not slot.elided or not slot.deleted:return None
        mode,sounds=slot.deleted
        got=m.affix_effect(m.DeletedTerm(sounds,'pratyaya',mode),**k)
        return got.output if got and got.rule==rule else None
    if rule=='1.1.68':
        # Reference is instructional; actual form is current constituent.
        matches,source=m.expression_matches(k.pop('reference'),s.stem,**k)
        return matches if source==rule else None
    if rule=='1.1.69':
        got=m.eligible_savarna(k.pop('sounds'),**k)
        return got.output if got else None
    if rule=='1.1.70':
        sound,candidates=k.pop('sound'),k.pop('candidates')
        if k:raise ValueError('unexpected duration input')
        return m.tapara(sound,candidates).output
    if rule=='1.1.71':
        return m.pratyahara(k.pop('start'),k.pop('marker'),**k).output
    if rule=='1.1.72':
        got=m.ending_target(s.base,k.pop('ending'),**k)
        return got.output if got else None
    if rule=='1.2.32':
        i=k.pop('vowel_index')
        if k or type(i) is not int or dict(s.tones).get(i)!='svarita' or i not in dict(s.moras):
            raise ValueError('committed svarita and mora coordinates required')
        return m.svarita_initial(dict(s.moras)[i]).output
    if rule=='1.2.41':
        slot=_affix(s)
        if k or slot.elided:return None
        form=instruction(render(parse(slot.name,'devanagari')))
        if slot.sounds is not None and slot.sounds!=delete_markers(form):raise ValueError('affix realization differs from instruction')
        got=m.aprkta(form)
        return got.name if got else None
    if rule=='1.2.43':
        if not s.right:return None
        return tuple(i for i,_,_ in m.upasarjana((s.stem,s.right_text),k.pop('first_case_indices'),**k))
    if rule=='1.2.53':
        if k:raise ValueError('state owns conventional form')
        return d.conventional_features(s.stem)
    if rule=='1.2.54':
        return d.conventional_derivation(s.stem,**k)
    if rule=='1.2.55':
        return d.evaluate_yoga_hypothesis(**k)
    if rule=='1.2.56':
        if k:raise ValueError('state owns lexeme')
        return d.conventional_meaning(s.stem)
    if rule=='1.2.57':
        return d.usage_meaning(s.stem,**k)
    if rule=='1.2.69':
        members=k.pop('members')
        if k or not members or members[0].form!=s.stem:raise ValueError('first member must match current constituent')
        if s.right and (len(members)!=2 or members[1].form!=s.right_text):raise ValueError('right member mismatch')
        return d.mixed_gender_retention(members)
    if rule=='1.3.10':
        got=m.yathasamkhya(k.pop('left'),k.pop('right'))
        if k:raise ValueError('unexpected correspondence input')
        return got.output if got else None
    if rule=='1.3.11':
        return a.adhikara_marked(k.pop('tone')) if len(k)==1 else _unexpected()
    if rule=='1.4.2':
        other=k.pop('other')
        if other==reader or other not in planned:raise ValueError('other candidate must be planned')
        return equal_strength_pair(reader,other,**k)
    if rule in ('1.4.101','1.4.102','1.4.103','1.4.104'):
        slot=_affix(s)
        if slot.elided:return None
        family=k.pop('family')
        if family=='ting' and rule!='1.4.103':name,tags=m.ting_designations(**k)
        elif family=='sup' and rule in ('1.4.103','1.4.104'):name,tags=m.sup_designations(**k)
        else:return None
        if render(parse(slot.name,'devanagari'))!=name:raise ValueError('ending inventory coordinate does not own current affix')
        return next((x.name for x in tags if x.rule==rule),None)
    if rule in ('1.4.105','1.4.107','1.4.108'):
        if 'aligned_pronoun' not in k:raise ValueError('explicit co-reference or absence required')
        got=m.verb_person(**k)
        return got.name if got.rule==rule else None
    if rule=='1.4.109':
        if s.affix and not s.affix.elided or not s.right:return None
        got=m.speech_boundary(s.base[-1],s.right[0],**k)
        return got.name if got else None
    if rule=='1.4.110':
        if s.right or not _flag(k.pop('pause')) or k:return None
        if s.affix and not s.affix.elided:
            if not s.affix.sounds:raise ValueError('unrealized word ending')
            left=s.affix.sounds[-1]
        else:left=s.base[-1]
        return m.speech_boundary(left).name
    if rule=='2.4.19':return d.neuter_domain(reader,**k)
    if rule=='3.4.1':return d.temporal_licence(**k)
    if rule=='3.4.4':return d.repeated_root(s.stem,**k)
    if rule=='3.4.5':
        roots=k.pop('roots')
        if not roots or roots[0]!=s.stem or s.right and (len(roots)!=2 or roots[1]!=s.right_text):
            raise ValueError('coordinated root operands not owned by state')
        return d.coordinated_root(roots,**k)
    if rule=='3.4.75':return d.unadi_role_eligible(**k)
    if rule=='4.2.66':return d.prokta_subject_use(s.stem,**k)
    if rule=='5.3.119':
        slot=_affix(s)
        writer=k.pop('introduced_by')
        if k:raise ValueError('unexpected tadrāja input')
        step=_last(trace,writer)
        _unchanged_since(trace,step,'affix')
        if step.after.affix is None or slot.name!=step.after.affix.name or step.before.affix==step.after.affix:
            raise ValueError('current affix must come from the named committed writer')
        return d.tadraja(slot.name,introduced_by=writer)
    if rule in ('6.1.85','6.1.86'):
        left,right,merged=_join(s,trace,k.pop('writer'))
        if rule=='6.1.85':
            if k:raise ValueError('unexpected edge input')
            return b.joint_edges(merged)
        return b.joint_view(left,right,merged,**k)
    if rule in ('6.4.22','8.2.1'):
        writer=k.pop('writer')
        if k or writer not in planned or writer==reader:raise ValueError('distinct planned writer required')
        return (a.asiddhavat_visible if rule=='6.4.22' else a.purvatrasiddha_visible)(writer,reader)
    if rule=='8.2.2':
        step=_last(trace,'8.2.7')
        if step.after.base!=step.before.base[:-1] or s.base!=step.after.base:raise ValueError('committed final-n loss required')
        return b.final_n_view(step.before.base,reader=k.pop('reader_kind'),**k)
    if rule=='8.2.3':
        if k or '8.2.80' not in planned:raise ValueError('planned mu writer required')
        return b.mu_visible(reader,following_affix=s.affix.name if s.affix else '')
    raise ValueError('unknown instruction operator: '+rule)

def _unexpected():raise ValueError('unexpected instruction inputs')

class InstructionPlan:
    def __init__(self,uses):
        self.uses=tuple(uses)
        if any(not isinstance(x,Use) for x in self.uses):raise ValueError('typed Use entries required')
        if len({(x.reader,x.name) for x in self.uses})!=len(self.uses):raise ValueError('duplicate reader-local result name')
    def for_reader(self,reader):
        return tuple(x for x in self.uses if x.reader==reader)
    def evaluate(self,state,reader,trace,planned):
        values={};receipts=[];grounds=[];optional=False;passed=True
        for q in self.for_reader(reader):
            facts={key:values[value.name] if isinstance(value,Ref) else value for key,value in q.facts}
            value=evaluate(q.rule,state,reader,trace,planned,**facts)
            if q.effect=='optional':ok=value=='vibhāṣā';optional|=ok
            elif q.effect=='precedence':ok=value is not None;grounds.extend((value,) if ok else ())
            else:
                # Neither None nor empty output is a wildcard. Explicit comparison
                # also supports negative predicates and empty grammatical views.
                ok=type(value)==type(q.expected) and value==q.expected
            receipts.append(Receipt(q.name,q.rule,reader,value,ok,q.effect,q.evidence))
            values[q.name]=value
            # 1.1.63's actual empty view is an aṅga prohibition, not an
            # authorization to proceed after a matching expectation.
            prohibited=q.rule=='1.1.63' and value==()
            # A visibility policy can report a hidden writer, but the existing
            # surface coordinator cannot safely rebase an edit through it.
            # Refuse that reader if the hidden writer has genuinely changed the
            # surface. A prospective visibility check remains usable as a guard.
            hidden=q.rule in ('6.4.22','8.2.1','8.2.3') and value is False and any(
                step.rule==('8.2.80' if q.rule=='8.2.3' else facts.get('writer')) and
                (step.before.base,step.before.right,step.before.affix)!=(step.after.base,step.after.right,step.after.affix)
                for step in trace)
            passed&=ok and not prohibited and not hidden
            if not passed:break
        return Evaluation(tuple(receipts),passed,optional,tuple(grounds))
