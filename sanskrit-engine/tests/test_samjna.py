import unittest
from sanskrit_engine.samjna import weight, number_tag, pada, pratipadika, anga
from sanskrit_engine.phonology import parse

class SamjnaTests(unittest.TestCase):
    def test_weight(self):
        for word,position,name,rule in [
            ("pata",1,"laghu","1.4.10"),("pusta",1,"guru","1.4.11"),
            ("īha",0,"guru","1.4.12"),("artha",0,"guru","1.4.11")]:
            tag=weight(parse(word),position)
            self.assertEqual((tag.name,tag.rule),(name,rule))
        self.assertIsNone(weight(parse("aṃ"),0))
        with self.assertRaises(ValueError):
            weight(parse("a"),2)
    def test_number(self):
        self.assertEqual(number_tag(1,literal_number=True).name,"ekavacana")
        self.assertEqual(number_tag(2,literal_number=True).name,"dvivacana")
        self.assertEqual(number_tag(3,literal_number=True).name,"bahuvacana")
        self.assertIsNone(number_tag(3,literal_number=False))
    def test_technical(self):
        self.assertEqual(pada(final_affix="suP",affix_present=True).rule,"1.4.14")
        self.assertIsNone(pada(final_affix="suP",affix_present=False))
        self.assertEqual(pratipadika(meaningful=True,is_dhatu=False,is_affix=False).rule,"1.2.45")
        self.assertEqual(pratipadika(meaningful=True,is_dhatu=False,is_affix=False,
                                     derived_as="samāsa").rule,"1.2.46")
        self.assertIsNone(pratipadika(meaningful=True,is_dhatu=True,is_affix=False))
        self.assertEqual(anga(suffix_prescribed_after=True,stem_span=(0,2))[1].rule,"1.4.13")
