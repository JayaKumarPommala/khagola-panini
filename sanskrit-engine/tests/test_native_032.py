"""Contract tests for the next 500 saved-record implementations.
Synthetic contexts test the implemented branch, not linguistic exhaustiveness.
"""
import unittest
from dataclasses import replace
from sanskrit_engine.context_proposals import Context,TAG_FIELDS,SCALAR_FIELDS
from sanskrit_engine.native_031 import guard_clauses,matches,execute
from sanskrit_engine import native_032 as n
from sanskrit_engine.phonology import render,parse
from sanskrit_engine.catalogue import load,coverage
from sanskrit_engine.coverage_map import HANDLERS

def sample(r):
    d=dict(stem='देव',root='भू',a='क्त',evidence='run 2 guard-contract fixture')
    derived={}
    for key,vs in guard_clauses(r.guard):
        v=sorted(vs)[0]
        if key in TAG_FIELDS:d[key]=d.get(key,frozenset())|{v}
        elif key in SCALAR_FIELDS:d[key]='' if v=='~' else v
        else:derived[key]=v
    explicit=any(k=='stem' for k,_ in guard_clauses(r.guard))
    if not explicit:
        s=['k','a','m','a']
        if derived.get('n')=='2':s=['k','a','m','a']
        if 'pen' in derived:s[-2]=derived['pen']
        if 'end' in derived:s[-1]=derived['end']
        if 'tail' in derived:s=['k','a','m','a','n']
        d['stem']=render(tuple(s),'devanagari')
    if 'root_end' in derived:d['root']=render(('k',derived['root_end']),'devanagari')
    return Context(**d)

class Native032Tests(unittest.TestCase):
    def test_exact_next_batch(self):
        rows=n.rules();ids=[r.id for r in rows]
        old={rid for rid,v in HANDLERS.items() if not v.startswith(('native_032.','native_033.','native_034.'))}
        pending=sorted((s.id for s in load() if s.id not in old),key=lambda x:tuple(map(int,x.split('.'))))
        self.assertEqual(len(ids),500);self.assertEqual(ids,pending[:500])
        self.assertEqual({r.id:r.text for r in rows},{s.id:s.text for s in load() if s.id in ids})
        self.assertEqual(coverage()['bounded_handler_rules'],3983)
        self.assertEqual(coverage()['without_mapped_handler'],0)
    def test_all_contracts(self):
        for r in n.rules():
            with self.subTest(rule=r.id):
                c=sample(r)
                self.assertTrue(matches(r,c),(r.guard,c))
                events=execute(r,c)
                self.assertTrue(set(events).issubset(n.propose(c,rule_id=r.id)))
                self.assertTrue(events,(r.action,c))
                self.assertTrue(all(e.rule==r.id and e.evidence==c.evidence for e in events))
                for spec,e in zip(r.action.split(','),events):
                    op,val=spec.rstrip('?').split(':',1)
                    if op in {'A','Q'}:self.assertEqual(e.affix,val)
                    if op in {'M','X','G','N'}:self.assertEqual(e.value,val)
                    if op in {'S','F'}:self.assertEqual(e.stem,val)
                    if op=='R':self.assertEqual(parse(e.stem,'devanagari'),e.segments)
                    if spec.endswith('?'):self.assertTrue(e.optional)
                self.assertFalse(n.propose(Context('अज्ञात',evidence='missing facts'),rule_id=r.id))
    def test_tags_individually_required(self):
        for r in n.rules():
            c=sample(r)
            for key,vs in guard_clauses(r.guard):
                if key in TAG_FIELDS:
                    with self.subTest(rule=r.id,fact=vs):
                        self.assertFalse(matches(r,replace(c,**{key:getattr(c,key)-vs})))
    def test_variant_contracts(self):
        for r in n.variants():
            with self.subTest(rule=r.id, guard=r.guard):
                c=sample(r)
                self.assertTrue(matches(r,c))
                events=execute(r,c)
                self.assertTrue(events)
                self.assertTrue(set(events).issubset(n.propose(c,rule_id=r.id)))
        for voice in ('parasmaipada','atmanepada'):
            for person in ('third','second','first'):
                for number in ('singular','dual','plural'):
                    c=Context('भू',a='लट्',voice=voice,position=person,number=number,evidence='finite ending table')
                    self.assertEqual(len(n.propose(c,rule_id='3.4.78')),1)

    def test_concrete_examples(self):
        def run(i,stem,**kw):return n.propose(Context(stem,evidence='concrete fixture',**kw),rule_id=i)
        self.assertEqual(run('3.3.50','रु',root='रु',prefix='आ',tag=frozenset({'nominal_derivation'}))[0].affix,'घञ्')
        self.assertFalse(run('3.3.50','रु',root='रु',prefix='प्र',tag=frozenset({'nominal_derivation'})))
        self.assertEqual(run('3.4.80','भू',a='थास्',tag=frozenset({'tit_lakara'}))[0].affix,'से')
        self.assertEqual(run('4.1.5','पितृ',gender='feminine',tag=frozenset({'pratipadika'}))[0].affix,'ङीप्')
        self.assertEqual(run('4.2.33','अग्नि',rel='deity')[0].affix,'ढक्')
        self.assertFalse(run('4.2.33','अग्नि',rel='collection'))
        self.assertEqual(run('4.4.24','लवण',case='instrumental',rel='blended',a='ठक्',tag=frozenset({'salt_substance'}))[0].action,'elide_affix')
        self.assertEqual(run('5.2.2','व्रीहि',rel='field_of_growth',tag=frozenset({'field'}))[0].affix,'ढक्')
