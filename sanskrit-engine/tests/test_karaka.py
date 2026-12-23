import unittest
from sanskrit_engine.karaka import (Fact, designate, select_case, realize, ORDINARY_CASE)
from sanskrit_engine.lexicon import Lexeme

class KarakaTests(unittest.TestCase):
    def test_designation_preserves_ambiguity(self):
        ds=designate((Fact("most_desired_object","context A"),
                      Fact("unwanted_object_equally_connected","context B")))
        self.assertEqual([d.rule for d in ds],["1.4.49","1.4.50"])
        self.assertEqual({d.role for d in ds},{"karman"})
        with self.assertRaises(ValueError):
            Fact("most_desired_object","")
    def test_ordinary_cases(self):
        for role,(case,rule) in ORDINARY_CASE.items():
            with self.subTest(role=role):
                d=select_case(role,expressed=False,construction="ordinary",evidence="fixture")
                self.assertEqual(d.options[0].case,case)
                self.assertEqual(d.options[0].rules,("2.3.1",rule))
                self.assertEqual(select_case(role,expressed=True,construction="ordinary",
                                             evidence="fixture").status,"expressed")
    def test_voice_and_realization(self):
        active=select_case("kartṛ",expressed=True,stem_only=True,
                           construction="ordinary",evidence="active tiṅ expresses agent")
        passive=select_case("kartṛ",expressed=False,construction="ordinary",
                            evidence="passive construction, agent unexpressed")
        lex=Lexeme("rāma","masculine-a","fixture")
        self.assertEqual(realize(lex,active,"singular")[0][2].output,"rāmaḥ")
        self.assertEqual(realize(lex,passive,"singular")[0][2].output,"rāmeṇa")
    def test_optional_motion_and_defer(self):
        d=select_case("karman",expressed=False,construction="motion_destination",
                      evidence="non-road destination of motion")
        self.assertEqual([x.case for x in d.options],["accusative","dative"])
        d=select_case("karman",expressed=False,construction="unresolved",evidence="special use")
        self.assertEqual(d.status,"deferred")
        with self.assertRaises(ValueError):
            select_case("kartṛ",expressed=False,construction="motion_destination",evidence="x")

class SpecialCaseTests(unittest.TestCase):
    def test_special_and_governed(self):
        from sanskrit_engine.karaka import special_case, governed_case
        self.assertEqual(special_case("continuous_time_extent",evidence="unbroken month").options[0].case,
                         "accusative")
        self.assertEqual(special_case("completed_result_time_extent",evidence="study completed").options[0].case,
                         "instrumental")
        self.assertEqual(governed_case("namaḥ",licensed=True,evidence="salutation").options[0].case,"dative")
        self.assertEqual(governed_case("alam",licensed=False,evidence="other sense").status,"deferred")
    def test_persistent_role_trace(self):
        from sanskrit_engine import corpus, bridge
        d=designate((Fact("independent_doer","explicit agent"),))[0]
        c=select_case(d.role,expressed=False,construction="ordinary",evidence="passive agent")
        db=corpus.connect()
        self.addCleanup(db.close)
        run=bridge.save_role_analysis(db,d,c,c.options[0],Lexeme("rāma","masculine-a","fixture"),"singular")
        trace=corpus.read_trace(db,run,0)
        self.assertEqual([e.rule for e in trace[:3]],["1.4.54","2.3.1","2.3.18"])

class CausativeTests(unittest.TestCase):
    def test_special_overrides(self):
        ds=designate((Fact("most_desired_object","desired"),
                      Fact("desired_with_sprih","spṛh object")))
        self.assertEqual([(d.role,d.rule) for d in ds],[("sampradāna","1.4.36")])
        ds=designate((Fact("anger_target_with_krudh_druh_irshya_asuya","anger target"),
                      Fact("prefixed_krudh_druh_target","prefixed predicate")))
        self.assertEqual([(d.role,d.rule) for d in ds],[("karman","1.4.38")])
    def test_causative_and_frame(self):
        from sanskrit_engine.karaka import causative_roles
        from sanskrit_engine.sentence import role_from_case
        roles=causative_roles("motion",evidence="causative of gam")
        self.assertEqual([(p,d.role) for p,d in roles],
                         [("instigator","hetu"),("instigator","kartṛ"),("original_agent","karman")])
        self.assertEqual(causative_roles("unclassified",evidence="unknown"),())
        d=select_case("karman",expressed=False,construction="motion_destination",evidence="fixture")
        self.assertEqual(role_from_case("karman",d).cases,("accusative","dative"))
        with self.assertRaises(ValueError):
            role_from_case("kartṛ",d)
    def test_mismatched_role_rejected(self):
        from sanskrit_engine import bridge,corpus
        d=designate((Fact("independent_doer","agent"),))[0]
        c=select_case("karman",expressed=False,construction="ordinary",evidence="object")
        db=corpus.connect()
        self.addCleanup(db.close)
        with self.assertRaises(ValueError):
            bridge.save_role_analysis(db,d,c,c.options[0],Lexeme("rāma","masculine-a","fixture"),"singular")

class CauseTests(unittest.TestCase):
    def test_cause_and_pronouns(self):
        from sanskrit_engine.karaka import cause_case, special_case
        self.assertEqual([o.case for o in cause_case(explicit_hetu_word=False,pronoun=True,
                         evidence="ordinary cause").options],["instrumental"])
        self.assertEqual([o.case for o in cause_case(explicit_hetu_word=True,pronoun=True,
                         evidence="pronoun with hetu").options],["genitive","instrumental"])
        self.assertEqual(special_case("subordinate_accompaniment_with_saha",
                         evidence="saha, subordinate participant").options[0].rules[-1],"2.3.19")
