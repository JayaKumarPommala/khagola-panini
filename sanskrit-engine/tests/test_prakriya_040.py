"""End-to-end automatic construction, without caller rule plans."""
import json
from pathlib import Path
import unittest
from sanskrit_engine.prakriya_040 import (
    derive, NominalRequest, VerbRequest, JunctionRequest, ParticipantRequest,
)
from sanskrit_engine import inflect, inflect_neuter, inflect_ap, conjugate, join, join_stops
from sanskrit_engine.nominals import EXTENDED_STEMS, CASES, NUMBERS
from sanskrit_engine.verbs import ROOTS, AFFIX_ENDINGS
from sanskrit_engine.phonology import VOWELS, render, parse
from sanskrit_engine.stop_sandhi import PLACE, PALATAL
from sanskrit_engine.karaka import Fact
from sanskrit_engine.history_040 import RuleHistory, Reader, execute_reader
from sanskrit_engine.visibility import VisibilityError
from sanskrit_engine.derivation_coordinator import specialized_context

DATA = json.loads((Path(__file__).parent / 'fixtures/nsu_paradigms.json').read_text())

class AutomaticPrakriyaTests(unittest.TestCase):
    def check_form(self, request, expected):
        d=derive(request)
        self.assertEqual((d.status,d.output),('complete',expected), (request,d.reason))
        self.assertTrue(d.plan.phases)
        self.assertTrue(d.steps)
        for step in d.steps:
            self.assertIn(step.rule,step.candidates)
        return d

    def test_independent_nsu_verbs(self):
        for root, table in DATA['verbs'].items():
            for person,row in zip(AFFIX_ENDINGS,table['forms']):
                for number,expected in zip(NUMBERS,row.split()):
                    with self.subTest(root=root,person=person,number=number):
                        self.check_form(VerbRequest(render(parse(root),'devanagari'),person,number,'devanagari'),expected)

    def test_independent_nsu_rama(self):
        for case,row in DATA['rāma']['forms'].items():
            for number,expected in zip(NUMBERS,row.split()):
                with self.subTest(case=case,number=number):
                    if (case,number)==('accusative','singular'):
                        self.assertEqual(expected,'रामं')
                        expected='रामम्'  # citation-form spelling convention
                    self.check_form(NominalRequest('राम','masculine_a',case,number,'devanagari'),expected)

    def test_legacy_nominal_matrix(self):
        paradigms=[(stem,'masculine_a',inflect) for stem in sorted(EXTENDED_STEMS)]
        paradigms.extend([('phala','neuter_a',inflect_neuter),('latā','feminine_ap',inflect_ap)])
        for stem,paradigm,legacy in paradigms:
            for case in CASES:
                for number in NUMBERS:
                    with self.subTest(stem=stem,case=case,number=number):
                        self.check_form(NominalRequest(stem,paradigm,case,number),legacy(stem,case,number).output)

    def test_legacy_verb_matrix(self):
        for root in sorted(ROOTS):
            for person in AFFIX_ENDINGS:
                for number in NUMBERS:
                    with self.subTest(root=root,person=person,number=number):
                        self.check_form(VerbRequest(root,person,number),conjugate(root,person,number).output)

    def test_all_vowel_pairs(self):
        for a in VOWELS:
            for b in VOWELS:
                for boundary in ('internal','external'):
                    with self.subTest(a=a,b=b,boundary=boundary):
                        expected=join(a,b,boundary=boundary)
                        d=derive(JunctionRequest(a,b,boundary))
                        self.assertEqual(d.output,expected.output,(d.reason,expected.reason))
                        self.assertEqual(d.completed,expected.status=='applied')

    def test_all_stop_pairs(self):
        for a in PLACE:
            for b in sorted(set(PLACE)|set(PALATAL)|set(VOWELS)):
                left='a'+a
                right=b if b in VOWELS else b+'a'
                with self.subTest(left=left,right=right):
                    expected=join_stops(left,right,pada_boundary=True,samhita=True)
                    d=derive(JunctionRequest(left,right,'external'))
                    self.assertEqual(d.output,expected.output,(d.reason,expected.reason))
                    self.assertEqual(d.completed,expected.status=='applied')

    def test_semantic_context(self):
        def request(facts,construction='ordinary',**kwargs):
            return ParticipantRequest('rāma','masculine_a','singular',tuple(Fact(f,'explicit semantic judgment') for f in facts),kwargs.pop('expressed',False),construction,'explicit construction',**kwargs)
        d=self.check_form(request(['most_effective_means']),'rāmeṇa')
        self.assertIn('1.4.42',[s.rule for s in d.steps])
        self.assertIn('2.3.18',[s.rule for s in d.steps])
        self.check_form(request(['independent_doer'],expressed=True,stem_only=True),'rāmaḥ')
        self.check_form(request([], 'address'),'rāma')
        self.check_form(request(['most_desired_object'],'motion_destination',case_choice='accusative'),'rāmam')
        self.check_form(request(['most_desired_object'],'motion_destination',case_choice='dative'),'rāmāya')
        self.assertEqual(derive(request(['most_desired_object'],'motion_destination')).status,'ambiguous')
        self.assertEqual(derive(request(['most_desired_object','most_effective_means'])).status,'ambiguous')
        self.assertEqual(derive(request(['independent_doer'],expressed=True)).status,'unsupported')
        self.assertEqual(derive(request(['most_desired_object'],'motion_destination',case_choice='genitive')).status,'unsupported')

    def test_unsupported(self):
        for request in (NominalRequest('rāma','feminine_ap','nominative','singular'),
                        VerbRequest('gam','prathama','singular'),
                        VerbRequest('bhū','prathama','singular',tense='liṭ'),
                        JunctionRequest('a','i','external',protected=True),
                        JunctionRequest('a','i','external',samhita=False),
                        JunctionRequest('tat','ca','internal')):
            with self.subTest(request=request):
                d=derive(request)
                self.assertEqual((d.status,d.output),('unsupported',None))

    def test_derivation_actual_history(self):
        d=self.check_form(NominalRequest('rāma','masculine_a','nominative','singular'),'rāmaḥ')
        edits=[s for s in d.history if s.edit]
        self.assertEqual([s.reader.rule for s in edits],['8.2.66','8.3.15'])
        self.assertEqual(edits[1].visible_before,edits[0].surface_after)
        d=self.check_form(JunctionRequest('tat','ca','external'),'tacca')
        self.assertEqual([s.reader.rule for s in d.history],['8.2.39','8.4.40','8.4.55'])

class HistoricalTests(unittest.TestCase):
    def test_disjoint_variable_width_rebase(self):
        h=RuleHistory(('a','k','a','t','a'))
        h.write('6.4.25',0,1,('ā','i'))
        self.assertEqual(tuple(t.sound for t in h.view('6.4.26').tokens),('a','k','a','t','a'))
        h.write('6.4.26',3,4,('d',))
        self.assertEqual(tuple(t.sound for t in h.surface()),('ā','i','k','a','d','a'))
        self.assertEqual(h.view('6.4.130').tokens,h.surface())
        self.assertEqual(len(h.view('6.4.26').hidden),2)

    def test_hidden_overlap_rolls_back(self):
        h=RuleHistory(('a','k','a'))
        h.write('6.4.25',1,2,('g','h'))
        before=h.surface(),h.edits
        with self.assertRaises(VisibilityError):h.write('6.4.26',1,2,('c',))
        self.assertEqual((h.surface(),h.edits),before)

    def test_tripadi_and_exceptions(self):
        h=RuleHistory(('r','ā','j','a','n'))
        h.write('8.2.7',4,5,())
        self.assertEqual(h.view('7.1.1').tokens,h.base)
        self.assertEqual(h.view(Reader('8.3.1',purpose='sup')).tokens,h.base)
        self.assertEqual(h.view(Reader('8.3.1',purpose='tuk',following_krt=True)).tokens,h.base)
        self.assertEqual(h.view('8.3.1').tokens,h.surface())
        with self.assertRaises(VisibilityError):h.write('7.1.1',0,1,('l',))
        m=RuleHistory(('a','k'))
        m.write('8.2.80',1,1,('m',))
        self.assertEqual(m.view(Reader('7.1.1',following_affix='ना')).tokens,m.surface())
        self.assertEqual(m.view('7.1.1').tokens,m.base)

    def test_actual_registered_reader(self):
        h=RuleHistory(('r','ā','m','a','s'))
        def provider(s,r):
            return specialized_context(s,evidence='established pada',pada_boundary=True,pause=True,**({'ru_from_final_s':True} if r=='8.3.15' else {}))
        a=execute_reader(h,Reader('8.2.66'),provider)
        b=execute_reader(h,Reader('8.3.15'),provider)
        self.assertIsNotNone(a.edit)
        self.assertIsNotNone(b.edit)
        self.assertEqual(b.surface_after,('r','ā','m','a','ḥ'))

if __name__=='__main__':unittest.main()
