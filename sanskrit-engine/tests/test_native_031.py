"""500 bounded proposals: per-rule positive and negative input contracts.

The generated fixtures exercise guard dispatch and operation shape, not
independent philological validation. Hand-authored examples additionally test
specific outcomes, optionality, phoneme edits and missing context.
"""
import unittest
from dataclasses import replace
from sanskrit_engine.context_proposals import Context, TAG_FIELDS, SCALAR_FIELDS
from sanskrit_engine import native_031 as n
from sanskrit_engine.phonology import parse, render, VOWELS, CONSONANTS
from sanskrit_engine.catalogue import coverage, load
from sanskrit_engine.coverage_map import HANDLERS

def dev(s):return render(tuple(s), 'devanagari')

def sample(r):
    # Build a satisfying explicit context; no external reference witness involved.
    d={'stem':'देव','root':'भू','a':'क्त','left':'राम','right':'देव','evidence':'synthetic guard-contract fixture'}
    selectors={}
    for key,vs in n.guard_clauses(r.guard):
        v=sorted(vs)[0]
        if key in TAG_FIELDS:d[key]=d.get(key,frozenset())|{v}
        elif key in SCALAR_FIELDS:d[key]='' if v=='~' else v
        else:selectors[key]=vs
    if not any(k=='stem' for k,_ in n.guard_clauses(r.guard)):
        d['stem']=d['root'] or 'देव'
        if any(k in selectors for k in ('end','pen','start','firstv','phoneme_count')):
            s=['k','a','m','a']
            if 'firstv' in selectors:s[1]=sorted(selectors['firstv'])[0]
            if 'start' in selectors:s[0]=sorted(selectors['start'])[0]
            if 'pen' in selectors:s[-2]=sorted(selectors['pen'])[0]
            if 'end' in selectors:s[-1]=sorted(selectors['end'])[0]
            if selectors.get('phoneme_count')=={'1'}:s=[s[-1]]
            # For transformations exact old segment is part of the output contract.
            for action in r.action.split(','):
                if action.startswith('R:'):s[-1]=action[2:].split('>')[0]
                if action.startswith('I:'):s[0]=action[2:].split('>')[0]
            # shortening requires a long vowel
            if r.action=='L:shorten_final':s[-1]='ā' if 'ā' in selectors['end'] else 'ī' if 'ī' in selectors['end'] else next(iter(selectors['end']))
            d['stem']=dev(s)
    if any(k.startswith('root_') for k in selectors):
        s=['k','a','m']
        if 'root_end' in selectors:s[-1]=sorted(selectors['root_end'])[0]
        if 'root_pen' in selectors:s[-2]=sorted(selectors['root_pen'])[0]
        if 'root_start' in selectors:s[0]=sorted(selectors['root_start'])[0]
        d['root']=dev(s)
    if r.action=='O:fewer_vowels':d.update(left='अग्नि',right='देवता')
    if r.action=='T:affix_first_udatta':d['a']='क्त'
    return Context(**d)

EVENTS={'A':'select','Q':'replace_affix','D':'elide_affix','G':'set_feature','N':'designate','V':'select_voice','M':'constraint','X':'block','S':'substitute_stem','F':'fixed_form','R':'rewrite_segments','I':'rewrite_segments','L':'rewrite_segments','C':'classify_compound','O':'order_members','T':'target_tone','U':'replace_affix','JX':'nasalized_substitution_and_designation'}

class Native031Tests(unittest.TestCase):
    def test_first_500_distinct_records_and_catalogue(self):
        rows=n.rules(); ids={r.id for r in rows}
        self.assertEqual(len(rows),500);self.assertEqual(len(ids),500)
        old={rid for rid,v in HANDLERS.items() if not v.startswith(("native_031.","native_032.","native_033.","native_034."))}
        ordered=[s.id for s in load() if s.id not in old]
        ordered.sort(key=lambda rid:tuple(map(int,rid.split('.'))))
        self.assertEqual([r.id for r in rows],ordered[:500])
        self.assertEqual({r.id:r.text for r in rows},{s.id:s.text for s in load() if s.id in ids})
        c=coverage();self.assertEqual(c['bounded_handler_rules'],3983);self.assertEqual(c['without_mapped_handler'],0);self.assertEqual(c['combined_mapped_rules'],3983)

    def test_all_guards_produce_expected_operation_and_reject_missing_context(self):
        for r in n.rules():
            with self.subTest(rule=r.id):
                c=sample(r)
                self.assertTrue(n.matches(r,c),(r.guard,c))
                events=n.propose(c,rule_id=r.id)
                self.assertTrue(events,(r.action,c))
                self.assertEqual([e.action for e in events],[EVENTS[a.split(':')[0]] for a in r.action.split(',')])
                for event,spec in zip(events,r.action.split(',')):
                    op,val=spec.rstrip('?').split(':',1)
                    self.assertEqual(event.rule,r.id);self.assertEqual(event.evidence,c.evidence)
                    if op in ('A','Q'):self.assertEqual(event.affix,val)
                    if op in ('N','G','V','X','M','D'):self.assertEqual(event.value,val)
                    if op in ('F','S'):self.assertEqual(event.stem,val)
                    if op in ('R','I','L'):self.assertEqual(parse(event.stem,'devanagari'),event.segments)
                    if op=='C':self.assertEqual(len(event.members),2)
                    if spec.endswith('?'):self.assertTrue(event.optional)
                self.assertFalse(n.propose(Context('अज्ञात',evidence='negative without required facts'),rule_id=r.id))

    def test_every_explicit_tag_is_required(self):
        for r in n.rules():
            c=sample(r)
            for key,targets in n.guard_clauses(r.guard):
                if key in TAG_FIELDS:
                    with self.subTest(rule=r.id,tag=key+str(targets)):
                        negative=replace(c,**{key:getattr(c,key)-targets})
                        # A root identity may be essential to Context validity; roots stay present.
                        self.assertFalse(n.propose(negative,rule_id=r.id))

    def test_concrete_pragma_voice_affix_and_rewrite(self):
        def run(r,stem,**kw):return n.propose(Context(stem,evidence='saved-research example contract',**kw),rule_id=r)
        self.assertEqual(run('1.1.11','अग्नी',number='dual')[0].value,'pragṛhya')
        self.assertFalse(run('1.1.11','अग्नी',number='singular'))
        self.assertFalse(run('1.1.11','अग्नि',number='dual'))
        self.assertEqual(run('1.1.18','उ',a='उञ्',right='इति',school='shakalya')[0].segments,('ū',))
        self.assertEqual(run('1.2.17','स्था',root='स्था',a='सिच्',voice='atmanepada')[0].stem,'स्थि')
        self.assertEqual(run('1.2.47','माला',gender='neuter',tag=frozenset({'pratipadika'}))[0].stem,'माल')
        self.assertEqual(run('1.3.19','जि',root='जि',prefix='वि')[0].value,'atmanepada')
        self.assertFalse(run('1.3.19','जि',root='जि',prefix='प्र'))
        self.assertEqual(run('2.4.72','अद्',root='अद्',a='शप्',tag=frozenset({'adadi_member'}))[0].action,'elide_affix')
        self.assertEqual(run('3.1.68','पठ्',root='पठ्',rel='agent',tag=frozenset({'verbal_root','sarvadhatuka'}))[0].affix,'शप्')
        self.assertFalse(run('3.1.68','पठ्',root='पठ्',rel='karman',tag=frozenset({'verbal_root','sarvadhatuka'})))
        self.assertEqual(run('3.2.25','हृ',root='हृ',up='दृति',tag=frozenset({'object_upapada','animal_agent'}))[0].affix,'इन्')
        self.assertFalse(run('3.2.25','हृ',root='हृ',up='दृति',tag=frozenset({'object_upapada'})))
        self.assertEqual(run('3.3.41','चि',root='चि',rel='residence')[1].stem,'कि')
