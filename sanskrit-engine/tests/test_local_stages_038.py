import unittest
from sanskrit_engine.derivation_coordinator import Coordinator,Stage,State,AffixSlot,coverage,specialized_context
from sanskrit_engine.local_stages_038 import RULES,MARKERS,NOMINAL
from sanskrit_engine.phonology import parse,render
from sanskrit_engine.it_rules import Upadesa

def execute(rule,state,**facts):
    return Coordinator((Stage(rule,(rule,),'bounded prior native context',True),)).run(
        state,lambda s,r:specialized_context(s,evidence='fixture',**facts))
def state(base,name=None,ending=None,right=''):
    a=AffixSlot(render(parse(name),'devanagari'),parse(ending) if ending else None) if name else None
    return State.from_text(render(parse(base),'devanagari'),right=render(parse(right),'devanagari') if right else '',affix=a)

class LocalStages(unittest.TestCase):
    def test_marker_coordinates(self):
        cases=[
            ('1.3.2',Upadesa(('s','u'),'pratyaya','vibhakti',(1,)), 'affix',True),
            ('1.3.3',Upadesa(('t','i','p'),'pratyaya','vibhakti'), 'affix',True),
            ('1.3.4',Upadesa(('t','a','s'),'pratyaya','vibhakti'), 'affix',False),
            ('1.3.5',Upadesa(('ñ','i','p','a','c'),'dhatu'), 'base',True),
            ('1.3.6',Upadesa(('ṣ','a'),'pratyaya'), 'affix',True),
            ('1.3.7',Upadesa(('c','a'),'pratyaya'), 'affix',True),
            ('1.3.8',Upadesa(('ś','a','p'),'pratyaya'), 'affix',True),
        ]
        self.assertEqual({r for r,*_ in cases},MARKERS)
        for rid,f,owner,marked in cases:
            with self.subTest(rule=rid):
                text=render(f.sounds)
                s=state('rāma',text) if owner=='affix' else state(text)
                r=execute(rid,s,form=f,owner=owner)
                self.assertTrue(r.completed,r.pending)
                self.assertTrue(r.state.instruction_decisions)
                self.assertTrue(all(x[3]==marked for x in r.state.instruction_decisions))
                self.assertEqual(r.state.base,s.base)
                self.assertEqual(r.state.affix,s.affix)
                stale=execute(rid,state('rāma','am'),form=f,owner=owner)
                self.assertFalse(stale.completed)
    def test_nominal_local_rules(self):
        # rule, base, original ending identity, realized ending, paradigm, case,
        # number, expected base, expected realized ending
        F='feminine_ap'; M='masculine_a'; N='neuter_a'; S='singular';D='dual';P='plural'
        cases=[
          ('6.1.68','latā','su','s',F,'nominative',S,'latā',''),
          ('6.1.69','rāma','su','s',M,'vocative',S,'rāma',''),
          ('6.1.102','rāma','jas','as',M,'nominative',P,'rāmā','s'),
          ('6.1.103','rāmā','śas','s',M,'accusative',P,'rāmā','n'),
          ('6.1.107','rāma','am','am',M,'accusative',S,'rāma','m'),
          ('6.4.3','rāma','ām','nām',M,'genitive',P,'rāmā','nām'),
          ('6.4.8','phalan','jas','i',N,'nominative',P,'phalān','i'),
          ('7.1.9','rāma','bhis',None,M,'instrumental',P,'rāma','ais'),
          ('7.1.12','rāma','ṭā',None,M,'instrumental',S,'rāma','ina'),
          ('7.1.13','rāma','ṅe',None,M,'dative',S,'rāma','ya'),
          ('7.1.18','latā','au',None,F,'nominative',D,'latā','ī'),
          ('7.1.19','phala','au',None,N,'nominative',D,'phala','ī'),
          ('7.1.20','phala','jas',None,N,'nominative',P,'phala','i'),
          ('7.1.24','phala','su',None,N,'nominative',S,'phala','am'),
          ('7.1.54','rāma','ām','ām',M,'genitive',P,'rāma','nām'),
          ('7.1.72','phala','jas','i',N,'nominative',P,'phalan','i'),
          ('7.3.102','rāma','ṅe','ya',M,'dative',S,'rāmā','ya'),
          ('7.3.103','rāma','sup','su',M,'locative',P,'rāme','su'),
          ('7.3.104','rāma','os','os',M,'genitive',D,'rāme','os'),
          ('7.3.105','latā','ṭā','ā',F,'instrumental',S,'late','ā'),
          ('7.3.106','latā','su','s',F,'vocative',S,'late','s'),
          ('7.3.113','latā','ṅe','e',F,'dative',S,'latā','yāe'),
          ('7.3.116','latā','ṅi','yāi',F,'locative',S,'latā','yāām'),
          ('8.3.59','rāme','sup','su',M,'locative',P,'rāme','ṣu'),
        ]
        self.assertEqual({r for r,*_ in cases},NOMINAL)
        for rid,b,n,a,p,c,num,expected,ending in cases:
            with self.subTest(rule=rid):
                s=state(b,n,a)
                r=execute(rid,s,paradigm=p,case=c,number=num)
                self.assertTrue(r.completed,r.pending)
                self.assertEqual(render(r.state.base),expected)
                self.assertEqual(render(r.state.affix.sounds),ending)
                self.assertEqual(r.state.affix.name,s.affix.name)
                bad=execute(rid,state(b,'tip',a),paradigm=p,case=c,number=num)
                self.assertFalse(bad.completed)
    def test_other_coordinates(self):
        s=state('kṛ')
        r=execute('1.1.51',s,position=1,operation='guna',licensed=True)
        self.assertTrue(r.completed,r.pending);self.assertEqual(render(r.state.base),'kar')
        r=execute('1.1.54',state('a',right='iha'),replacement=('e',),licensed=True)
        self.assertTrue(r.completed,r.pending);self.assertEqual(render(r.state.right),'eha')
        r=execute('1.4.13',state('rāma','am'),suffix_prescribed_after=True)
        self.assertTrue(r.completed,r.pending);self.assertTrue(r.state.spans)
        r=execute('1.4.14',state('rāma','am','am'),final_affix='suP')
        self.assertTrue(r.completed,r.pending);self.assertTrue(r.state.pada_designated)
        r=execute('7.3.101',state('paṭha','mip','mi'),theme_is_shap=True)
        self.assertTrue(r.completed,r.pending);self.assertEqual(render(r.state.base),'paṭhā')
    def test_neuter_composition(self):
        plan=Coordinator(tuple(Stage(r,(r,),'explicit neuter nominal',True) for r in
                               ('7.1.20','7.1.72','6.4.8')))
        result=plan.run(state('phala','jas'),lambda s,r:specialized_context(s,evidence='neuter plural',paradigm='neuter_a',case='nominative',number='plural'))
        self.assertTrue(result.completed,result.pending)
        self.assertEqual(render(result.state.base+result.state.affix.sounds),'phalāni')
        self.assertEqual(len(result.trace),3)
    def test_grade_prohibitions(self):
        from sanskrit_engine.derivation_coordinator import BlockBinding
        cases=[
            ('1.1.4',state('ji','śap'),dict(root_lopa_before_ardhadhatuka=True)),
            ('1.1.5',state('ji','ṅe'),{}),
            ('1.1.6',state('dīdhī','śap'),dict(target=('dhatu','dīdhī'))),
        ]
        for rid,s,extra in cases:
            with self.subTest(rule=rid):
                i=len(s.base)-1
                plan=Coordinator((Stage('grade',(rid,'1.1.3'),'explicit grade scope',True),),
                    blocks=(BlockBinding(rid,'1.1.3',('1.1.3',),'licensed local prohibition'),))
                result=plan.run(s,lambda s,r:specialized_context(s,evidence='fixture',position=i,operation='guna',
                    **(dict(license_rule='1.1.3',**extra) if r==rid else dict(licensed=True))))
                self.assertTrue(result.completed,result.pending)
                self.assertEqual(result.state,s)
                self.assertEqual(result.trace[0].defeated,('1.1.3',))
    def test_relations_substitute_and_lopa(self):
        for rid,b,pair,name in [('1.1.9','kakh',(0,2),'savarna'),('1.1.10','ak',(0,1),'not_savarna')]:
            r=execute(rid,state(b),positions=pair)
            self.assertTrue(r.completed,r.pending)
            self.assertEqual(r.state.phoneme_relations[0][3],name)
        r=execute('1.1.50',state('k'),position=0,candidates=('kh','p'),licensed=True)
        self.assertTrue(r.completed,r.pending);self.assertEqual(r.state.base,('kh',))
        bad=execute('1.1.50',state('k'),position=0,candidates=('kh','g'),licensed=True)
        self.assertFalse(bad.completed)
        for rid,mode in [('1.1.60','ordinary'),('1.1.61','luk')]:
            r=execute(rid,state('rāma','am','am'),licensed=True,mode=mode)
            self.assertTrue(r.completed,r.pending)
            self.assertTrue(r.state.affix.elided)
            self.assertEqual(r.state.affix.deleted,(mode,('a','m')))
    def test_count(self):
        self.assertEqual(len(RULES),44)
        self.assertEqual(coverage()['specialized_queries_only'],49)
