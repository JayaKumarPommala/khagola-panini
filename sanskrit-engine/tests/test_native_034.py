"""Final batch contract; fixtures are local witnesses, not linguistic validation."""
import unittest
from dataclasses import replace
from sanskrit_engine.context_proposals import Context,TAG_FIELDS,SCALAR_FIELDS
from sanskrit_engine.native_031 import guard_clauses,matches
from sanskrit_engine import native_034 as n
from sanskrit_engine.phonology import render,parse,VOWELS
from sanskrit_engine.catalogue import load,coverage
from sanskrit_engine.coverage_map import HANDLERS

# Representative input shapes for segment actions with no explicit stem.
SHAPES={
 'samprasarana':'द्युत्','pad_to_pat':'पाद्','vas_to_us':'वस्','r_to_ra':'ऋ','r_to_l':'कृप्','long_r_to_u':'कॄ',
 'a_before_k_to_i':'सक','paghra_substitution':'पा','guna_last_vowel':'मिद्',
 'guna_final':'कु','vrddhi_final':'कु','vrddhi_last_vowel':'कु','vrddhi_first_vowel':'कु',
 'shorten_last_vowel':'कू','lengthen_last_vowel':'कु','lengthen_prepen':'कुर्त्',
 'h_to_gh':'हन्','j_to_g':'जि','c_to_k':'चि','y_to_i':'व्यथ्','aspirate_bash':'बुध्',
 'abhyasa_shar_khay':'स्क','abhyasa_palatalize':'कु','all_n_to_nn':'अनन्',
 'n_to_nn':'अन्','initial_s_to_ss':'सद्','initial_s_to_d':'स्था','s_to_ss':'अस्',
 'nonfinal_s_to_ss':'असि','nonfinal_td_to_s':'तद्','adas_mu':'अदस्','adas_mii':'अदे',
 'final_velar':'वाच्','final_voiced_stop':'वाच्','final_voiceless_stop':'वाग्',
 'final_homorganic_nasal':'वाग्','right_h_to_aspirate':'वाग्','right_sh_to_ch':'वाग्',
 'pen_to_i':'काम','pen_to_r':'कृत्',
}
def fixture(r):
    d=dict(stem='देव',root='भू',a='क्त',right='अ',evidence='run 4 contract fixture')
    selectors={}
    for key,vs in guard_clauses(r.guard):
        v=sorted(vs)[0]
        if key in TAG_FIELDS:d[key]=d.get(key,frozenset())|{v}
        elif key in SCALAR_FIELDS:d[key]='' if v=='~' else v
        else:selectors[key]=v
    explicit=any(k=='stem' for k,_ in guard_clauses(r.guard))
    if not explicit:
        op,val=r.action.split(',')[0].rstrip('?').split(':',1)
        word=SHAPES.get(val,d['root'] if any(k=='root' for k,_ in guard_clauses(r.guard)) else 'काम')
        s=list(parse(word,'devanagari'))
        if len(s)<2:s=['k']+s
        if 'tail' in selectors:
            s=['p']+list({'ād':('ā','d'),'as':('v','a','s'),'an':('a','n'),'in':('i','n')}[selectors['tail']])
        if 'start' in selectors:s[0]=selectors['start']
        if 'pen' in selectors:s[-2]=selectors['pen']
        if 'end' in selectors:s[-1]=selectors['end']
        if op in ('R','I','H'):
            old=val.split('>')[0]
            s[{'R':-1,'I':0,'H':-2}[op]]=old
        d['stem']=render(tuple(s),'devanagari')
    if 'rightstart' in selectors:
        d['right']=render((selectors['rightstart'],'a') if selectors['rightstart'] not in VOWELS else (selectors['rightstart'],'k','a'),'devanagari')
    if r.id in {'7.3.78'}:d['root']='पा'
    if r.id in {'8.4.58','8.4.59'}:d['right']='क'
    return Context(**d)

class Native034Tests(unittest.TestCase):
    def test_exact_final_ids(self):
        ids=[r.id for r in n.rules()]
        old={rid for rid,v in HANDLERS.items() if not v.startswith('native_034.')}
        pending=sorted((s.id for s in load() if s.id not in old),key=lambda x:tuple(map(int,x.split('.'))))
        self.assertEqual(len(ids),539);self.assertEqual(ids,pending)
        self.assertEqual({r.id:r.text for r in n.rules()},{s.id:s.text for s in load() if s.id in ids})
        self.assertEqual(coverage()['bounded_handler_rules'],3983)
        self.assertEqual(coverage()['without_mapped_handler'],0)

    def test_guard_and_action_contracts(self):
        for r in n.rules():
            with self.subTest(rule=r.id,guard=r.guard):
                c=fixture(r)
                self.assertTrue(matches(r,c),(r.guard,c))
                events=n.execute(r,c)
                self.assertTrue(events,(r.action,c))
                self.assertEqual(events,n.propose(c,rule_id=r.id))
                for e in events:
                    self.assertEqual(e.rule,r.id);self.assertEqual(e.evidence,c.evidence)
                    if e.segments:self.assertEqual(parse(e.stem,'devanagari'),e.segments)
                for key,vs in guard_clauses(r.guard):
                    if key in TAG_FIELDS:self.assertFalse(matches(r,replace(c,**{key:getattr(c,key)-vs})))
                self.assertFalse(n.propose(Context('अज्ञात',evidence='missing facts'),rule_id=r.id))
    def test_concrete(self):
        def run(i,stem,**kw):return n.propose(Context(stem,evidence='concrete fixture',**kw),rule_id=i)
        self.assertEqual(run('6.4.112','दा',tag=frozenset({'shna_or_abhyasta','kit_ngit_sarvadhatuka'}))[0].stem,'द्')
        self.assertEqual(run('7.1.1','देव',a='यु',tag=frozenset({'qualified_nasal_semivowel'}))[0].affix,'अन')
        self.assertEqual(run('7.1.14','सर्व',a='ङे',tag=frozenset({'pronoun'}))[0].affix,'स्मै')
        self.assertEqual(run('7.2.115','नदी',tag=frozenset({'nyit_or_nit_affix'}))[0].stem,'नदै')
        self.assertEqual(run('7.3.84','भू',tag=frozenset({'sarva_or_ardhadhatuka'}))[0].stem,'भो')
        self.assertEqual(run('8.2.23','सन्त्',tag=frozenset({'pada','visible_final_cluster'}))[0].stem,'सन्')
        self.assertEqual(run('8.3.23','रामम्',tag=frozenset({'pada_final','consonant_following'}))[0].stem,'रामं')
        self.assertEqual(run('8.4.58','सं',right='कर',tag=frozenset({'yay_following'}))[0].stem,'सङ्')
        self.assertFalse(run('8.3.23','रामम्'))
