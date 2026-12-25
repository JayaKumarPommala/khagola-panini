"""Final 72 IDs: concrete outputs, negative cases and exact catalogue accounting."""
import csv
import json
from dataclasses import asdict
from importlib.resources import files
import unittest

from sanskrit_engine import context_proposals_030 as cp, meta_030 as m
from sanskrit_engine import context_proposals as base
from sanskrit_engine.catalogue import load, coverage
from sanskrit_engine.coverage_map import HANDLERS
from sanskrit_engine.reference_backend import witness_data
from sanskrit_engine.pvm_reference import witness_data as pvm_witnesses
from test_context_proposals_029 import context, norm
from sanskrit_engine.phonology import parse, ALL


def rows(name):
    with files("sanskrit_engine").joinpath("data/"+name+".tsv").open(encoding="utf8",newline="") as f:
        return tuple(csv.DictReader(f,delimiter="\t"))


class TestFinalMappings(unittest.TestCase):
    def test_context_outputs_and_rejections(self):
        expected={r["rule_id"]:json.loads(r["expected"]) for r in rows("context_proposals_030")}
        for r in cp.rules():
            with self.subTest(rule=r.id):
                c,n=context(r.positive),context(r.negative)
                self.assertTrue(base.matches(r,c))
                # Some semantic or accent guards are enforced inside the typed handler.
                got=[e for e in cp.propose(c) if e.rule==r.id]
                self.assertFalse(any(e.rule==r.id for e in cp.propose(n)))
                self.assertEqual(len(got),len(expected[r.id]))
                for e,want in zip(got,expected[r.id]):
                    d=json.loads(json.dumps(asdict(e),ensure_ascii=False))
                    self.assertEqual({k:d[k] for k in want},want)
                    self.assertEqual(e.evidence,c.evidence)
                    if e.action=="rewrite_segments" and e.stem is not None and set(e.segments)<=ALL:
                        self.assertEqual(parse(e.stem,"devanagari"),e.segments)
                    self.assertTrue(e.action)

    def test_1_2_53_conventional_features(self):
        self.assertEqual(m.conventional_features("पञ्चालाः"),m.NominalFeatures("masculine","plural"))
        self.assertEqual(m.conventional_features("आपः"),m.NominalFeatures("feminine","plural"))
        self.assertIsNone(m.conventional_features("अज्ञात"))

    def test_1_2_54_no_invented_lup(self):
        self.assertEqual(m.conventional_derivation("वरणाः",relationship_attested=False),m.NameDerivation("वरणाः",()))
        self.assertIsNone(m.conventional_derivation("वरणाः",relationship_attested=True))
        self.assertIsNone(m.conventional_derivation("देवदत्त",relationship_attested=False))

    def test_1_2_55_etymology_counterexample(self):
        self.assertEqual(m.evaluate_yoga_hypothesis(relationship_present=False,usage_attested=True),m.YogaHypothesis(True,True,True))
        self.assertEqual(m.evaluate_yoga_hypothesis(relationship_present=False,usage_attested=False),m.YogaHypothesis(True,False,False))
        self.assertEqual(m.evaluate_yoga_hypothesis(relationship_present=True,usage_attested=True),m.YogaHypothesis(False,True,False))
        with self.assertRaises(TypeError):m.evaluate_yoga_hypothesis(relationship_present=None,usage_attested=True)

    def test_1_2_56_conventional_meaning(self):
        self.assertEqual(m.conventional_meaning("राजपुरुष"),("person","associated_with","king"))
        self.assertEqual(m.conventional_meaning("औपगव"),("offspring","descendant_of","उपगु"))
        self.assertIsNone(m.conventional_meaning("राजन्"))

    def test_1_2_57_usage_domains(self):
        self.assertEqual(m.usage_meaning("अद्य",domain="time"),"today")
        self.assertEqual(m.usage_meaning("श्वः",domain="time"),"tomorrow")
        self.assertEqual(m.usage_meaning("ह्यः",domain="time"),"yesterday")
        self.assertEqual(m.usage_meaning("उपसर्जन",domain="relative_role"),"non_principal")
        self.assertIsNone(m.usage_meaning("उपसर्जन",domain="time"))
        self.assertIsNone(m.usage_meaning("अद्य",domain="technical_day_boundary"))

    def test_1_2_69_mixed_gender(self):
        a=m.NominalMember("शुक्ल","masculine","शुक्लः")
        b=m.NominalMember("शुक्ल","feminine","शुक्ला")
        c=m.NominalMember("शुक्ल","neuter","शुक्लम्")
        self.assertEqual(m.mixed_gender_retention((a,b,c)),(m.Retention("शुक्ल",m.NominalFeatures("neuter","singular")),m.Retention("शुक्ल",m.NominalFeatures("neuter","plural"))))
        self.assertEqual(m.mixed_gender_retention((a,c))[1].features.number,"dual")
        self.assertFalse(m.mixed_gender_retention((c,c,c)))
        self.assertFalse(m.mixed_gender_retention((a,b)))
        self.assertFalse(m.mixed_gender_retention((a,m.NominalMember("कृष्ण","neuter","कृष्णम्"))))
        self.assertFalse(m.mixed_gender_retention((a,m.NominalMember("शुक्ल","neuter","शुक्ला"))))

    def test_2_4_19_domain(self):
        for n in range(20,26):
            self.assertEqual(m.neuter_domain(f"2.4.{n}",compound_kind="tatpurusha"),"neuter")
        for rid in ("2.4.19","2.4.26","2.4.18"):
            self.assertIsNone(m.neuter_domain(rid,compound_kind="tatpurusha"))
        self.assertIsNone(m.neuter_domain("2.4.25",compound_kind="bahuvrihi"))
        self.assertIsNone(m.neuter_domain("2.4.25",compound_kind="tatpurusha",negative=True))
        self.assertIsNone(m.neuter_domain("2.4.25",compound_kind="tatpurusha",karmadharaya=True))

    def test_3_4_1_temporal_licence(self):
        for t in ("past","future"):
            self.assertTrue(m.temporal_licence("present",t,relation="qualifier_to_qualified"))
        self.assertTrue(m.temporal_licence("past","future",relation="qualifier_to_qualified"))
        self.assertFalse(m.temporal_licence("present","past",relation="qualified_to_qualifier"))
        self.assertFalse(m.temporal_licence("present","future",relation="unrelated"))
        self.assertFalse(m.temporal_licence("present","present",relation="qualifier_to_qualified"))
        self.assertFalse(m.temporal_licence("unknown","future",relation="qualifier_to_qualified"))

    def test_3_4_4_same_root(self):
        self.assertEqual(m.repeated_root("लू",governing_rule="3.4.2"),"लू")
        self.assertNotEqual(m.repeated_root("लू",governing_rule="3.4.2"),"छिद्")
        self.assertIsNone(m.repeated_root("लू",governing_rule="3.4.3"))
        self.assertIsNone(m.repeated_root("",governing_rule="3.4.2"))

    def test_3_4_5_common_root(self):
        self.assertEqual(m.coordinated_root(("भुज्","पा","खाद्"),governing_rule="3.4.3"),"अभ्यवहृ")
        self.assertEqual(m.coordinated_root(("अट्","अट्"),governing_rule="3.4.3"),"अट्")
        self.assertIsNone(m.coordinated_root(("भुज्","अट्"),governing_rule="3.4.3"))
        self.assertIsNone(m.coordinated_root(("भुज्","पा"),governing_rule="3.4.2"))
        self.assertIsNone(m.coordinated_root(("अज्ञात","अज्ञात"),governing_rule="3.4.3"))

    def test_3_4_75_unadi_domain(self):
        for role in ("kartr","karman","karana","adhikarana"):
            self.assertTrue(m.unadi_role_eligible(role,affix_family="unadi"))
        for role in ("sampradana","apadana","unknown"):
            self.assertFalse(m.unadi_role_eligible(role,affix_family="unadi"))
        self.assertFalse(m.unadi_role_eligible("karman",affix_family="sup"))

    def test_4_2_66_attested_prokta_reading(self):
        self.assertEqual(m.prokta_subject_use("कठ",text_type="chandas",derivation="prokta"),("studies","knows"))
        self.assertEqual(m.prokta_subject_use("ताण्डिन्",text_type="brahmana",derivation="prokta"),("studies","knows"))
        self.assertFalse(m.prokta_subject_use("कठ",text_type="chandas",derivation="ownership"))
        self.assertFalse(m.prokta_subject_use("पाणिनि",text_type="grammar",derivation="prokta"))
        self.assertFalse(m.prokta_subject_use("याज्ञवल्क्य",text_type="brahmana",derivation="prokta"))

    def test_5_3_119_tadraja(self):
        for rid,a in (("5.3.112","ञ्य"),("5.3.113","ञ्य"),("5.3.114","ञ्यट्"),
                      ("5.3.115","टेण्यण्"),("5.3.116","छ"),("5.3.117","अण्"),
                      ("5.3.117","अञ्"),("5.3.118","यञ्")):
            self.assertEqual(m.tadraja(a,introduced_by=rid),"तद्राज")
        self.assertIsNone(m.tadraja("ञ्य",introduced_by="5.3.114"))
        self.assertIsNone(m.tadraja("च्फञ्",introduced_by="5.3.113"))
        self.assertIsNone(m.tadraja("अण्",introduced_by="4.1.83"))

    def test_complete_catalogue_alignment_and_disjoint_increment(self):
        cat={r.id:r.text for r in load()}
        allrows=rows("context_proposals_030")+rows("meta_030")
        ids={r["rule_id"] for r in allrows}
        self.assertEqual(len(ids),72)
        self.assertEqual(len(allrows),72)
        self.assertFalse(ids & (set(witness_data()[1])|set(pvm_witnesses())))
        self.assertEqual(ids,{rid for rid,v in HANDLERS.items() if "_030." in v})
        for r in allrows:
            rid=r["rule_id"]
            self.assertEqual(cat[rid],r["source_text"])
            self.assertEqual(norm(r["source_text"])==norm(r["vritti_sutra"]),r["alignment"]=="normalized_exact")
            self.assertTrue(r["collation"])
            self.assertIn(rid,HANDLERS)
        c=coverage()
        self.assertEqual(c["combined_mapped_rules"],3983)
        self.assertEqual(c["without_either_mapping"],0)
        self.assertEqual(set(cat),set(HANDLERS)|set(witness_data()[1])|set(pvm_witnesses()))
