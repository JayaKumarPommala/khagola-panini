import unittest
from sanskrit_engine.affixes import instruction
from sanskrit_engine.augments import attach
from sanskrit_engine.it_rules import Upadesa
from sanskrit_engine.phonology import parse, render
from sanskrit_engine.positions import ti, upadha
from sanskrit_engine import inflect, inflect_neuter


class AugmentTests(unittest.TestCase):
    def test_placement_markers(self):
        prefix = attach(parse("ām"), instruction("nuṭ"), license_rule="7.1.54")
        self.assertEqual((render(prefix.output),prefix.position,prefix.placement_rule),
                         ("nām",0,"1.1.46"))
        suffix = attach(parse("a"), Upadesa(parse("tuk"),"agama",nasalized=(1,)),
                        license_rule="6.1.73")
        self.assertEqual((render(suffix.output),suffix.position,suffix.placement_rule),
                         ("at",1,"1.1.46"))
        middle = attach(parse("payas"), instruction("num"), license_rule="7.1.72")
        self.assertEqual((render(middle.output),middle.position,middle.placement_rule),
                         ("payans",4,"1.1.47"))

    def test_invalid_augment(self):
        with self.assertRaises(ValueError):
            attach(parse("a"), instruction("śap"), license_rule="7.1.54")
        with self.assertRaises(ValueError):
            attach(parse("a"), Upadesa(parse("na"),"agama"), license_rule="7.1.54")
        with self.assertRaises(ValueError):
            attach(parse("k"), instruction("num"), license_rule="7.1.72")

    def test_positional_designations(self):
        sounds = parse("agnicit")
        self.assertEqual((render(ti(sounds).extract(sounds)),ti(sounds).rule),("it","1.1.64"))
        self.assertEqual((render(upadha(sounds).extract(sounds)),upadha(sounds).rule),
                         ("i","1.1.65"))
        self.assertEqual(render(ti(parse("deva")).extract(parse("deva"))),"a")
        with self.assertRaises(ValueError): ti(parse("kṣ"))
        with self.assertRaises(ValueError): upadha(parse("a"))

    def test_nominal_paths_use_placement(self):
        gen = inflect("deva","genitive","plural")
        self.assertEqual(gen.output,"devānām")
        self.assertIn("1.1.46",[e.rule for e in gen.trace])
        neuter = inflect_neuter("phala","nominative","plural")
        self.assertEqual(neuter.output,"phalāni")
        self.assertIn("1.1.47",[e.rule for e in neuter.trace])
