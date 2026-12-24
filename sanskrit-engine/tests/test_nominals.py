import unittest
from sanskrit_engine import inflect

class NominalTests(unittest.TestCase):
    def test_paradigm(self):
        expected={
            "nominative": ("rāmaḥ","rāmau","rāmāḥ"),
            "accusative": ("rāmam","rāmau","rāmān"),
            "vocative": ("rāma","rāmau","rāmāḥ"),
        }
        for case,forms in expected.items():
            for number,form in zip(("singular","dual","plural"),forms):
                self.assertEqual(inflect("rāma",case,number).output,form)
        self.assertEqual(inflect("देव","nominative","plural",script="devanagari").output,"देवाः")
        self.assertEqual(inflect("nara","accusative","plural").output,"narān")

    def test_invalid(self):
        for stem,case,num in [("guru","nominative","singular"),
                              ("nara","instrumental","singular"),
                              ("rāmā","nominative","dual")]:
            with self.assertRaises(ValueError):
                inflect(stem,case,num)
