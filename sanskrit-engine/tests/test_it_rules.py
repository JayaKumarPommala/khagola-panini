import unittest
from sanskrit_engine.phonology import parse
from sanskrit_engine.it_rules import Upadesa, identify, delete_markers
from sanskrit_engine.affixes import instruction


def form(text, kind, suffix_class="other", **kwargs):
    return Upadesa(parse(text), kind, suffix_class, **kwargs)


class ItRuleTests(unittest.TestCase):
    def test_root_initial_sequences_and_final(self):
        result = identify(form("ḍukṛñ", "dhatu"))
        self.assertEqual([(m.index, m.sound, m.rule) for m in result.markers],
                         [(0,"ḍ","1.3.5"),(1,"u","1.3.5"),(4,"ñ","1.3.3")])
        self.assertEqual(delete_markers(form("ḍukṛñ", "dhatu")), ("k","ṛ"))
        self.assertEqual(identify(form("ṭuvepṛ", "dhatu")).markers[0].rule, "1.3.5")
        self.assertEqual(identify(form("ñimī", "dhatu")).markers[0].rule, "1.3.5")
        self.assertFalse(identify(form("paṭū", "dhatu")).markers)

    def test_suffix_initial_and_exclusions(self):
        for text, rule in (("ṣa","1.3.6"),("ja","1.3.7"),("ṭa","1.3.7"),
                           ("śa","1.3.8"),("kha","1.3.8")):
            with self.subTest(text=text):
                self.assertEqual(identify(form(text,"pratyaya")).markers[0].rule, rule)
        result = identify(form("śa","pratyaya","taddhita"))
        self.assertFalse(result.markers)
        self.assertEqual(result.decisions[0].rule,"1.3.8")
        self.assertFalse(result.decisions[0].marked)
        self.assertEqual(identify(form("ja","pratyaya","taddhita")).markers[0].rule,"1.3.7")
        self.assertFalse(identify(form("śa","dhatu")).markers)

    def test_vibhakti_final_exclusion(self):
        for sound in ("t","th","d","dh","n","s","m"):
            with self.subTest(sound=sound):
                result = identify(Upadesa(("a",sound),"pratyaya","vibhakti"))
                self.assertFalse(result.markers)
                self.assertEqual(result.decisions[-1].rule,"1.3.4")
                self.assertEqual(identify(Upadesa(("a",sound),"pratyaya")).markers[-1].rule,"1.3.3")
        self.assertEqual(identify(form("ap","pratyaya","vibhakti")).markers[-1].rule,"1.3.3")

    def test_nasalization_and_retention(self):
        self.assertEqual(identify(form("su","pratyaya","vibhakti",nasalized=(1,))).markers[0].rule,
                         "1.3.2")
        result = identify(instruction("jhi"))
        self.assertFalse(result.markers)
        self.assertEqual(result.decisions[0].rule,"1.3.7")
        self.assertIn("7.1.3",result.decisions[0].reason)

    def test_complete_sup_and_tin_instruction_inventory(self):
        from sanskrit_engine.nominal_derivation import SUP
        from sanskrit_engine.affixes import AFFIXES
        tin = ("tip","tas","jhi","sip","thas","tha","mip","vas","mas",
               "ta","ātām","jha","thās","āthām","dhvam","iḍ","vahi","mahiṅ")
        for name in set(tin) | {x for row in SUP.values() for x in row}:
            self.assertIn(name,AFFIXES)
            self.assertEqual(instruction(name).kind,"pratyaya")
        self.assertEqual(identify(instruction("ṭā")).markers[0].rule,"1.3.7")
        self.assertEqual(identify(instruction("ṅas")).decisions[-1].rule,"1.3.4")
        self.assertEqual(identify(instruction("mahiṅ")).markers[-1].sound,"ṅ")

    def test_single_sound_can_match_both_positions(self):
        result = identify(Upadesa(("k",),"pratyaya"))
        self.assertEqual(len(result.markers),1)
        self.assertEqual([d.rule for d in result.decisions],["1.3.8","1.3.3"])

    def test_reject_invalid_metadata(self):
        for args in ((("a",),"word"), (("a",),"dhatu","taddhita"),
                     (("k",),"pratyaya","other",(0,)),
                     (("a",),"pratyaya","other",(0,0))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Upadesa(*args)
