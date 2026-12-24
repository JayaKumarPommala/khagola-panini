import unittest
from sanskrit_engine.it_rules import Upadesa
from sanskrit_engine.phonology import parse
from sanskrit_engine.designations import grade_before
from sanskrit_engine.affixes import instruction


class GradeMarkerTests(unittest.TestCase):
    def test_markers_survive_deletion_for_grade_decisions(self):
        for suffix in ("kta", "ṅa", "ag"):
            with self.subTest(suffix=suffix):
                typed = Upadesa(parse(suffix),"pratyaya")
                decision = grade_before("ī","guna",typed,license_rule="7.3.84")
                self.assertEqual((decision.status,decision.output,decision.rule),
                                 ("blocked",("ī",),"1.1.5"))
                self.assertTrue(decision.blocking_markers)

    def test_ordinary_suffix_and_explicit_exception(self):
        d = grade_before("ī","guna",instruction("śap"),license_rule="7.3.84")
        self.assertEqual((d.status,d.output),("applied",("e",)))
        for target, sound in ((("dhatu","dīdhī"),"ī"),(("dhatu","vevī"),"ī"),
                              (("agama","iṭ"),"i")):
            d = grade_before(sound,"guna",instruction("śap"),license_rule="7.3.84",
                             target=target)
            self.assertEqual((d.status,d.output,d.rule),("blocked",(sound,),"1.1.6"))
        d = grade_before("ī","guna",instruction("śap"),license_rule="7.3.84",
                         root_lopa_before_ardhadhatuka=True)
        self.assertEqual((d.status,d.output,d.rule),("blocked",("ī",),"1.1.4"))

    def test_invalid_license_and_metadata(self):
        with self.assertRaises(ValueError):
            grade_before("i","guna",Upadesa(("i",),"dhatu"),license_rule="7.3.84")
        with self.assertRaises(ValueError):
            grade_before("i","guna",instruction("śap"),license_rule="7.3.84",
                         target="dīdhī")
