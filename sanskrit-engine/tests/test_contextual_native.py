import unittest
from dataclasses import replace
from sanskrit_engine.contextual_rules import Context, contextual_roles, particle_designation, particle_case, specific_cases, genitive_prohibition

def c(rel,**kw): return Context(rel,evidence="explicit bounded Sanskrit construction",**kw)

class ContextualNativeTests(unittest.TestCase):
    def test_karaka_positive_and_near_miss(self):
        fixtures=(
            ("1.4.26",c("unbearable_obstacle",root="ji",prefixes=("parā",)),(("apādāna",),)),
            ("1.4.27",c("desired_object_protected_from_obstacle",root="vṛ"),(("apādāna",),)),
            ("1.4.28",c("person_from_whom_disappearance_is_desired"),(("apādāna",),)),
            ("1.4.29",c("teacher_in_formal_instruction"),(("apādāna",),)),
            ("1.4.30",c("material_source_of_birth",root="jan"),(("apādāna",),)),
            ("1.4.31",c("origin_of_emergence",root="bhū"),(("apādāna",),)),
            ("1.4.34",c("intended_to_be_informed",root="ślāgh"),(("sampradāna",),)),
            ("1.4.39",c("destiny_inquiry_target",root="īkṣ"),(("sampradāna",),)),
            ("1.4.40",c("prior_action_agent",root="śru",prefixes=("prati",)),(("sampradāna",),)),
            ("1.4.41",c("prior_action_agent",root="gṝ",prefixes=("anu",)),(("sampradāna",),)),
            ("1.4.43",c("gaming_instrument",root="div",selected_instrument=True),(("karaṇa","karman"),)),
            ("1.4.44",c("fixed_term_hiring_payment",selected_instrument=True),(("karaṇa",),("sampradāna",))),
            ("1.4.46",c("locus_of_action",root="sthā",prefixes=("adhi",)),(("karman",),)),
            ("1.4.47",c("locus_of_action",root="viś",prefixes=("abhi","ni")),(("karman",),)),
            ("1.4.48",c("locus_of_action",root="vas",prefixes=("upa",)),(("karman",),)),
            ("1.4.51",c("secondary_object_not_designated_elsewhere",root="duh"),(("karman",),)),
            ("1.4.53",c("causee_agent",root="hṛ",causative=True),(("karman",),("kartṛ",))),
        )
        for rid,ctx,expected in fixtures:
            with self.subTest(rid=rid):
                self.assertEqual([(r.rule,r.alternatives) for r in contextual_roles(ctx)],[(rid,expected)])
                self.assertFalse(contextual_roles(replace(ctx,relation="unrelated")))
        self.assertFalse(contextual_roles(c("unbearable_obstacle",root="ji")))
        self.assertFalse(contextual_roles(c("locus_of_action",root="vas",prefixes=("pra",))))
        self.assertFalse(contextual_roles(c("causee_agent",root="hṛ",causative=False)))
        self.assertFalse(contextual_roles(c("causee_agent",root="hṛ",causative=True,prior_causative=True)))

    def test_particle_conditions(self):
        fixtures=(
            ("anu","characteristic_sign","1.4.84"),
            ("anu","instrumental_sense","1.4.85"),
            ("anu","inferiority","1.4.86"),
            ("upa","superiority","1.4.87"),
            ("apa","exclusion","1.4.88"),
            ("ā","boundary_limit","1.4.89"),
            ("prati","distribution","1.4.90"),
            ("abhi","state_description","1.4.91"),
            ("prati","exchange_reference","1.4.92"),
            ("pari","nonsemantic_particle","1.4.93"),
            ("su","praise","1.4.94"),
            ("ati","transgression","1.4.95"),
            ("api","possibility","1.4.96"),
            ("adhi","lordship","1.4.97"),
        )
        for form,meaning,rid in fixtures:
            with self.subTest(rid=rid):
                self.assertEqual(particle_designation(form,meaning).rule,rid)
                self.assertIsNone(particle_designation(form,"unrelated"))
        self.assertIsNone(particle_designation("abhi","share"))
        self.assertIsNone(particle_designation("upa","exclusion"))
        self.assertIsNone(particle_designation("pra","praise"))

    def test_particle_case(self):
        for form,rel,rid,case in (
            ("anu","characteristic_sign","2.3.8","accusative"),
            ("adhi","lordship","2.3.9","locative"),
            ("upa","superiority","2.3.9","locative"),
            ("ā","boundary_limit","2.3.10","ablative"),
            ("pari","exclusion","2.3.10","ablative"),
            ("prati","exchange_reference","2.3.11","ablative"),
        ):
            ctx=c(rel,governor=form)
            with self.subTest(rid=rid):
                d=particle_case(ctx)
                self.assertEqual([(x.case,x.rules[-1]) for x in d.options],[(case,rid)])
                self.assertIsNone(particle_case(replace(ctx,expressed=True)))
                self.assertIsNone(particle_case(replace(ctx,relation="unrelated")))
                self.assertFalse(particle_case(replace(ctx,available_cases=frozenset(("vocative",)))).options)

    def test_special_cases(self):
        fixtures=(
            ("2.3.3",c("vedic_hu_object",root="hu",register="vedic",role="karman"),("accusative","instrumental")),
            ("2.3.4",c("governed_nominal",governor="antarā"),("accusative",)),
            ("2.3.7",c("intervening_duration_or_distance_between_karakas"),("locative","ablative")),
            ("2.3.14",c("object_of_implied_infinitive",affix="kriyārtha_upapada"),("dative",)),
            ("2.3.15",c("purpose",affix="action_noun_tum_equivalent"),("dative",)),
            ("2.3.17",c("disdain_inanimate_object",root="man",role="karman"),("accusative","dative")),
            ("2.3.20",c("body_part_defect_identifies_person"),("instrumental",)),
            ("2.3.22",c("recognition_object",root="jñā",prefixes=("sam",),role="karman"),("accusative","instrumental")),
            ("2.3.24",c("debt_as_nonagent_cause"),("ablative",)),
            ("2.3.25",c("quality_as_cause",gender="neuter"),("instrumental","ablative")),
            ("2.3.29",c("exclusion_or_direction_reference",governor="ṛte"),("ablative",)),
            ("2.3.30",c("direction_reference",affix="atas"),("genitive",)),
            ("2.3.31",c("direction_reference",affix="enap"),("accusative","genitive")),
            ("2.3.32",c("separation_reference",governor="vinā"),("ablative","instrumental","accusative")),
            ("2.3.33",c("nonentity_quantity_or_difficulty",governor="kṛcchra",role="karaṇa"),("ablative","instrumental")),
            ("2.3.34",c("distance_reference",governor="dūra"),("ablative","genitive")),
            ("2.3.35",c("nonentity_distance_expression",governor="antika"),("ablative","instrumental","accusative")),
            ("2.3.37",c("action_marks_time_of_another_action"),("locative",)),
            ("2.3.38",c("contemptuous_concurrent_action"),("locative","genitive")),
            ("2.3.39",c("linked_governing_nominal",governor="svāmin"),("locative","genitive")),
            ("2.3.40",c("nonservice_competence_domain",governor="kuśala"),("locative","genitive")),
            ("2.3.41",c("selection_out_of_group"),("locative","genitive")),
            ("2.3.42",c("separate_comparison_from_group"),("ablative",)),
            ("2.3.43",c("honoured_person",governor="sādhu"),("locative",)),
            ("2.3.44",c("object_of_eagerness",governor="utsuka"),("locative","instrumental")),
            ("2.3.45",c("nakṣatra_date",affix="lup"),("locative","instrumental")),
            ("2.3.51",c("nonknowing_sense",root="jñā",role="karaṇa"),("genitive",)),
            ("2.3.52",c("remembering_or_compassion",root="day",role="karman"),("genitive",)),
            ("2.3.53",c("existing_substrate_receiving_additional_quality",root="kṛ"),("genitive",)),
            ("2.3.54",c("affliction_object_with_action_noun_agent",root="ruj",role="karman"),("genitive",)),
            ("2.3.55",c("benediction",root="nāth"),("genitive",)),
            ("2.3.56",c("injury_object",root="piṣ",role="karman"),("genitive",)),
            ("2.3.57",c("commercial_transaction_object",root="paṇ",role="karman"),("genitive",)),
            ("2.3.58",c("stake_at_play",root="div"),("genitive",)),
            ("2.3.59",c("stake_at_play",root="div",prefixes=("pra",)),("genitive","accusative")),
            ("2.3.60",c("stake_at_play",root="div",register="brahmana"),("accusative",)),
            ("2.3.61",c("oblation_object_with_deity_recipient",root="brū",role="karman"),("genitive",)),
            ("2.3.62",c("dative_sense",register="vedic",role="sampradāna",vedic_license="explicit licensed Vedic reading"),("genitive",)),
            ("2.3.63",c("sacrificial_instrument",root="yaj",role="karaṇa"),("genitive",)),
            ("2.3.64",c("time_of_repeated_action",affix="kṛtvasuc"),("genitive",)),
            ("2.3.65",c("one_unexpressed_kṛt_argument",affix="kṛt",role="kartṛ"),("genitive",)),
            ("2.3.66",c("both_agent_object_genitive_eligible",affix="kṛt",role="karman"),("genitive",)),
            ("2.3.67",c("present_meaning",affix="kta",role="kartṛ"),("genitive",)),
            ("2.3.68",c("locus_denoting_kta",affix="kta",role="karman"),("genitive",)),
            ("2.3.71",c("agent_of_gerundive",affix="kṛtya",role="kartṛ"),("instrumental","genitive")),
            ("2.3.72",c("equality_reference",governor="tulya"),("genitive","instrumental")),
            ("2.3.73",c("benedictive_beneficiary",governor="hita"),("genitive","dative")),
        )
        for rid,ctx,expected in fixtures:
            with self.subTest(rule=rid):
                got=specific_cases(ctx)
                self.assertEqual(len(got),1)
                self.assertEqual(tuple(o.case for o in got[0].options),expected)
                self.assertTrue(all(o.rules[-1]==rid for o in got[0].options))
                self.assertFalse(specific_cases(replace(ctx,expressed=True)))
                filtered=specific_cases(replace(ctx,available_cases=frozenset(("vocative",))))
                self.assertFalse(filtered[0].options)
                # Relation is required except for the literal yaj-instrument case.
                if rid!="2.3.63":
                    self.assertFalse(specific_cases(replace(ctx,relation="unrelated")))
        self.assertFalse(specific_cases(c("dative_sense",register="vedic",role="sampradāna")))
        self.assertFalse(specific_cases(c("quality_as_cause",gender="feminine")))
        self.assertFalse(specific_cases(c("vedic_hu_object",root="hu",role="karman")))
        self.assertFalse(specific_cases(c("honoured_person",governor="sādhu",prefixes=("prati",))))
        self.assertFalse(specific_cases(c("both_agent_object_genitive_eligible",affix="kṛt",role="kartṛ")))
        self.assertFalse(specific_cases(c("sacrificial_instrument",root="yaj",role="karman")))

    def test_prohibitions(self):
        for affix in ("kta","ktavatU","avyaya","tṛn"):
            ctx=c("one_unexpressed_kṛt_argument",affix=affix,role="kartṛ")
            g=genitive_prohibition(ctx,proposed_rule="2.3.65")
            self.assertEqual((g.rule,g.blocked),("2.3.69","2.3.65"))
            self.assertIsNone(genitive_prohibition(ctx,proposed_rule="2.3.67"))
        for affix,meaning in (("aka","future_action"),("ina","debt_liability")):
            ctx=c(meaning,affix=affix,role="karman")
            self.assertEqual(genitive_prohibition(ctx,proposed_rule="2.3.66").rule,"2.3.70")
            self.assertIsNone(genitive_prohibition(replace(ctx,relation="unrelated"),proposed_rule="2.3.66"))
        self.assertIsNone(genitive_prohibition(c("one_unexpressed_kṛt_argument",affix="kṛt",role="kartṛ"),proposed_rule="2.3.65"))
