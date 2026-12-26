"""Run 3 contract and independently specified representative operations."""
import unittest
from dataclasses import replace
from sanskrit_engine.context_proposals import Context,TAG_FIELDS,SCALAR_FIELDS
from sanskrit_engine.native_031 import guard_clauses,matches
from sanskrit_engine import native_033 as n
from sanskrit_engine.phonology import render,parse,VOWELS
from sanskrit_engine.catalogue import load,coverage
from sanskrit_engine.coverage_map import HANDLERS

def sample(r):
    d=dict(stem='देव',root='भू',a='क्त',evidence='run 3 guard-contract fixture')
    selectors={}
    for key,vs in guard_clauses(r.guard):
        v=sorted(vs)[0]
        if key in TAG_FIELDS:d[key]=d.get(key,frozenset())|{v}
        elif key in SCALAR_FIELDS:d[key]='' if v=='~' else v
        else:selectors[key]=v
    explicit=any(k=='stem' for k,_ in guard_clauses(r.guard))
    if not explicit:
        s=['k','a','m','a']
        if 'n' in selectors:s=['k','a']*int(selectors['n'])
        if 'start' in selectors:s[0]=selectors['start']
        if 'pen' in selectors:s[-2]=selectors['pen']
        if 'end' in selectors:s[-1]=selectors['end']
        if 'tail' in selectors:
            tail={'ya':('y','a'),'ky':('k','y'),'ans':('a','n','s'),'as':('a','s')}[selectors['tail']]
            s=['k','a']+list(tail)
        if r.action.startswith('Z:samprasarana'):
            s=list(parse(d['root'],'devanagari')) if any(k=='root' for k,_ in guard_clauses(r.guard)) else ['v','a','c']
        if 'Z:others_anudatta' in r.action:s=['k','a','m','a']
        d['stem']=render(tuple(s),'devanagari')
    if 'root_pen' in selectors:d['root']=render(('k',selectors['root_pen'],'t'),'devanagari')
    if 'rightstart' in selectors and not d.get('right'):d['right']=render((selectors['rightstart'],'k','a'),'devanagari')
    if 'righttail' in selectors and not d.get('right'):
        tail={'an':('a','n'),'in':('i','n'),'īyas':('ī','y','a','s')}[selectors['righttail']]
        d['right']=render(('k',)+tail,'devanagari')
    if 'leftend' in selectors and not d.get('left'):d['left']=render(('k',selectors['leftend']),'devanagari')
    if r.action.startswith('Z:shorten_preserve') and not d.get('right'):d['right']='अ'
    return Context(**d)

class Native033Tests(unittest.TestCase):
    def test_exact_next_batch(self):
        ids=[r.id for r in n.rules()]
        old={rid for rid,v in HANDLERS.items() if not v.startswith(('native_033.','native_034.'))}
        pending=sorted((s.id for s in load() if s.id not in old),key=lambda x:tuple(map(int,x.split('.'))))
        self.assertEqual(len(ids),500);self.assertEqual(ids,pending[:500])
        self.assertEqual({r.id:r.text for r in n.rules()},{s.id:s.text for s in load() if s.id in ids})
        self.assertEqual(coverage()['bounded_handler_rules'],3983)
        self.assertEqual(coverage()['without_mapped_handler'],0)

    def test_contracts(self):
        for r in n.rules()+n.variants():
            with self.subTest(rule=r.id,guard=r.guard):
                c=sample(r)
                self.assertTrue(matches(r,c),(r.guard,c))
                events=n.execute(r,c)
                self.assertTrue(events,(r.action,c))
                self.assertTrue(set(events).issubset(n.propose(c,rule_id=r.id)))
                self.assertTrue(all(e.rule==r.id and e.evidence==c.evidence for e in events))
                self.assertEqual(len(events),len(r.action.split(',')),(r.action,events))
                for spec,e in zip(r.action.split(','),events):
                    op,val=spec.rstrip('?').split(':',1)
                    if op in {'A','Q','B','Y','JX'}:self.assertEqual(e.affix,val)
                    if op in {'N','X','M','G'}:self.assertEqual(e.value,val)
                    if op in {'F','S'}:self.assertEqual(e.stem,val)
                    if spec.endswith('?'):self.assertTrue(e.optional)
                    if e.segments:self.assertEqual(parse(e.stem,'devanagari'),e.segments)
                self.assertFalse(n.propose(Context('अज्ञात',evidence='missing required facts'),rule_id=r.id))
                for key,vs in guard_clauses(r.guard):
                    if key in TAG_FIELDS:self.assertFalse(matches(r,replace(c,**{key:getattr(c,key)-vs})))

    def test_concrete(self):
        def run(i,stem,**kw):return n.propose(Context(stem,evidence='concrete fixture',**kw),rule_id=i)
        self.assertEqual(run('5.2.42','त्रि',rel='constituents_of_whole',tag=frozenset({'numeral'}))[0].affix,'तयप्')
        self.assertEqual(run('5.3.4','इदम्',right='था',tag=frozenset({'pragdishiya'}))[0].stem,'इत्')
        self.assertEqual(run('6.1.88','देव',right='इति',tag=frozenset({'samhita'})),())
        self.assertEqual(run('6.1.88','देव',right='एव',tag=frozenset({'samhita'}))[0].stem,'देवैव')
        self.assertEqual(run('6.1.109','हरे',right='अत्र',tag=frozenset({'pada_final','samhita'}))[0].stem,'हरेत्र')
        self.assertEqual(run('6.1.73','इ',right='छ',tag=frozenset({'samhita'}))[0].segments,('i','t'))
        self.assertEqual(run('6.4.7','राजन्',a='नाम्')[0].stem,'राजान्')
        self.assertEqual(run('6.4.26','रञ्ज्',root='रञ्ज्',a='शप्')[0].stem,'रज्')
        self.assertEqual(run('6.4.79','स्त्री',tag=frozenset({'vowel_initial_affix'}))[0].segments,('s','t','r','i','y'))
        self.assertFalse(run('6.4.79','स्त्री'))
