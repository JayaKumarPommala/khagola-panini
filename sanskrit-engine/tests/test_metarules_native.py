import unittest
from fractions import Fraction
from sanskrit_engine import metarules as m
from sanskrit_engine.it_rules import Upadesa
from sanskrit_engine.paribhasha import equal_strength_pair

class MetaRulesNativeTests(unittest.TestCase):
    def test_ik_grade_and_rapara(self):
        self.assertEqual(m.grade_ik("i","guna",licensed=True)[0].output,("e",))
        self.assertEqual(m.grade_ik("u","vrddhi",licensed=True)[0].rule,"1.1.3")
        out=m.grade_ik("ṛ","vrddhi",licensed=True)
        self.assertEqual([(x.rule,x.output) for x in out],[("1.1.3",("ā","r")),("1.1.51",("ā","r"))])
        self.assertIsNone(m.grade_ik("i","guna",licensed=False))
        self.assertEqual(len(m.grade_ik("u","guna",licensed=True)),1)
        with self.assertRaises(ValueError):m.grade_ik("a","guna",licensed=True)

    def test_phonetic_designations(self):
        spans=m.consonant_clusters(("a","k","t","r","a","m"))
        self.assertEqual([(a,b,t.rule) for a,b,t in spans],[(1,4,"1.1.7")])
        self.assertFalse(m.consonant_clusters(("k","a","t","a")))
        self.assertEqual(m.nasal_designation("a",oral=True,nasal=True).name,"anunāsika")
        self.assertIsNone(m.nasal_designation("a",oral=True,nasal=False))
        self.assertEqual(m.savarna_pair("k","gh"),(True,"1.1.9"))
        self.assertEqual(m.savarna_pair("i","ī"),(True,"1.1.9"))
        self.assertEqual(m.savarna_pair("t","k"),(False,"1.1.9"))
        self.assertEqual(m.savarna_pair("i","ś"),(False,"1.1.10"))
        self.assertNotEqual(m.savarna_pair("k","g")[1],"1.1.10")

    def test_option_and_replacement(self):
        self.assertEqual(m.optional_instruction(("na","vā")).name,"vibhāṣā")
        self.assertIsNone(m.optional_instruction(("na",)))
        self.assertEqual(m.samprasarana("v",licensed=True).output,("u",))
        self.assertIsNone(m.samprasarana("g",licensed=True))
        self.assertIsNone(m.samprasarana("r",licensed=False))
        self.assertEqual(m.ec_shortening("au",licensed=True).output,("u",))
        self.assertEqual(m.ec_shortening("ai",licensed=True).output,("i",))
        self.assertIsNone(m.ec_shortening("a",licensed=True))
        self.assertIsNone(m.ec_shortening("e",licensed=False))

    def test_case_addressing(self):
        ts=("a","i","u")
        for case,rule,index in (("genitive","1.1.49",1),("locative","1.1.66",0),("ablative","1.1.67",2)):
            with self.subTest(case=case):
                self.assertEqual(m.instruction_target(ts,1,case).rule,rule)
                self.assertEqual(m.instruction_target(ts,1,case).output,(index,ts[index]))
                self.assertIsNone(m.instruction_target(ts,1,case,explicit_relation=True))
        self.assertIsNone(m.instruction_target(ts,0,"locative"))
        self.assertIsNone(m.instruction_target(ts,2,"ablative"))
        self.assertEqual(m.closest_substitute("k",("g","m")).output,("g",))
        self.assertIsNone(m.closest_substitute("k",("g","kh")))
        self.assertIsNone(m.closest_substitute("k",("m","t")))
        self.assertEqual(m.replace_initial(("t","a"),("d",),licensed=True).output,("d","a"))
        self.assertIsNone(m.replace_initial(("t","a"),("d",),licensed=False))
        self.assertEqual(m.retained_features(("kit",),("pratyaya",),phoneme_dependent=False).output,("kit","pratyaya"))
        self.assertIsNone(m.retained_features(("kit",),("pratyaya",),phoneme_dependent=True))

    def test_lopa_provenance(self):
        d,r=m.lopa(("t","a"),kind="pratyaya")
        self.assertEqual((d.visible,d.original,r),((),("t","a"),("1.1.60",)))
        self.assertEqual(m.affix_effect(d,anga_operation=True).output,("t","a"))
        self.assertEqual(m.affix_effect(d,anga_operation=True).rule,"1.1.62")
        for mode in ("luk","ślu","lup"):
            d,r=m.lopa(("a",),kind="pratyaya",mode=mode)
            self.assertEqual(r,("1.1.60","1.1.61"))
            self.assertEqual(m.affix_effect(d,anga_operation=True).rule,"1.1.63")
            self.assertEqual(m.affix_effect(d,anga_operation=True).output,())
            self.assertEqual(m.affix_effect(d,anga_operation=False).rule,"1.1.62")
        with self.assertRaises(ValueError):m.lopa(("a",),kind="dhatu",mode="luk")
        d,_=m.lopa(("a",),kind="stem")
        self.assertIsNone(m.affix_effect(d,anga_operation=False))

    def test_reference_meaning(self):
        self.assertEqual(m.expression_matches("agni","agni"),(True,"1.1.68"))
        self.assertEqual(m.expression_matches("agni","anala"),(False,"1.1.68"))
        self.assertEqual(m.expression_matches("ac","i",technical=True,technical_expansion=("a","i","u")),(True,None))
        self.assertEqual(m.eligible_savarna(("i",),term_kind="reference",aṇ_or_udit=True).output,("i","ī"))
        self.assertIsNone(m.eligible_savarna(("i",),term_kind="pratyaya",aṇ_or_udit=True))
        self.assertIsNone(m.eligible_savarna(("i",),term_kind="reference",aṇ_or_udit=False))
        self.assertEqual(m.tapara("a",("i","ī","u","ā")).output,("i","u"))
        self.assertEqual(m.tapara("ā",("i","ī","u","ā")).output,("ī","ā"))
        self.assertEqual(m.pratyahara("a","C").output,("a","i","u","ṛ","ḷ","e","o","ai","au"))
        self.assertEqual(m.pratyahara("h","L",start_occurrence=1).output,("h",))
        with self.assertRaises(ValueError):m.pratyahara("a","INVALID")
        self.assertEqual(m.ending_target(("r","ā","m","a"),("a",),licensed=True).output,("r","ā","m","a"))
        self.assertIsNone(m.ending_target(("r","ā","m","a"),("i",),licensed=True))
        self.assertIsNone(m.ending_target(("r","ā","m","a"),("a",),licensed=False))

    def test_vowel_quantity_and_accent(self):
        for n,name in ((1,"hrasva"),(2,"dīrgha"),(3,"pluta")):
            self.assertEqual([(x.name,x.rule) for x in m.vowel_quantity("a",matras=n)],[(name,"1.2.27"),("ac","1.2.28")])
        self.assertFalse(m.vowel_quantity("k",matras=1))
        for contour,name,rid in ((("high",),"udātta","1.2.29"),(("low",),"anudātta","1.2.30"),(("high","low"),"svarita","1.2.31")):
            tag=m.accent_designation("i",contour)
            self.assertEqual((tag.name,tag.rule),(name,rid))
            self.assertIsNone(m.accent_designation("k",contour))
        self.assertIsNone(m.accent_designation("i",("low","high")))
        self.assertEqual(m.svarita_initial(1).output,(Fraction(1,2),Fraction(1,2)))
        self.assertEqual(m.svarita_initial(2).output,(Fraction(1,2),Fraction(3,2)))
        with self.assertRaises(ValueError):m.svarita_initial(0)

    def test_aprkta_and_compound(self):
        self.assertEqual(m.aprkta(Upadesa(("a",),"pratyaya")).rule,"1.2.41")
        self.assertIsNone(m.aprkta(Upadesa(("a","s","a"),"pratyaya")))
        self.assertIsNone(m.aprkta(Upadesa(("a",),"dhatu")))
        got=m.upasarjana(("nīla","utpala"),(0,),compound_instruction=True)
        self.assertEqual((got[0][1],got[0][2].rule),("nīla","1.2.43"))
        self.assertFalse(m.upasarjana(("nīla","utpala"),(0,),compound_instruction=False))
        self.assertEqual(m.yathasamkhya(("i","u","ṛ"),("y","v","r")).output,(("i","y"),("u","v"),("ṛ","r")))
        self.assertIsNone(m.yathasamkhya(("i","u"),("y",)))

    def test_suffix_position_and_person(self):
        for pada,index,name,person,number in (
            ("parasmaipada",0,"tip","prathama","ekavacana"),
            ("parasmaipada",4,"thas","madhyama","dvivacana"),
            ("ātmanepada",8,"mahiṅ","uttama","bahuvacana")):
            affix,tags=m.ting_designations(pada,index)
            self.assertEqual(affix,name)
            self.assertEqual([(t.name,t.rule) for t in tags],[(person,"1.4.101"),(number,"1.4.102"),("vibhakti","1.4.104")])
        with self.assertRaises(ValueError):m.ting_designations("parasmaipada",9)
        self.assertEqual(m.sup_designations(0,1)[0],"au")
        self.assertEqual(m.sup_designations(4,1)[0],"bhyām")
        self.assertEqual([(t.name,t.rule) for t in m.sup_designations(6,2)[1]],[("bahuvacana","1.4.103"),("vibhakti","1.4.104")])
        with self.assertRaises(ValueError):m.sup_designations(7,0)
        for pronoun,rid,name in (("yuṣmad","1.4.105","madhyama"),("asmad","1.4.107","uttama"),("other","1.4.108","prathama"),(None,"1.4.108","prathama")):
            t=m.verb_person(aligned_pronoun=pronoun)
            self.assertEqual((t.rule,t.name),(rid,name))
        with self.assertRaises(ValueError):m.verb_person(aligned_pronoun="unlinked")

    def test_boundary_and_precedence(self):
        self.assertEqual(m.speech_boundary("a","i").rule,"1.4.109")
        self.assertIsNone(m.speech_boundary("a","i",intervening=("k",)))
        self.assertEqual(m.speech_boundary("a").rule,"1.4.110")
        with self.assertRaises(ValueError):m.speech_boundary("a",intervening=("k",))
        self.assertEqual(equal_strength_pair("1.1.1","1.1.2",justification="Equal-strength fixture").winner,"1.1.2")
        with self.assertRaises(ValueError):equal_strength_pair("1.1.1","1.1.2",justification="")

class NativeExtensionLedgerTests(unittest.TestCase):
    def test_source_alignment_and_fixture_links(self):
        import csv
        from pathlib import Path
        from importlib import import_module
        from sanskrit_engine.catalogue import load
        from sanskrit_engine.coverage_map import HANDLERS
        from sanskrit_engine.reference_backend import witness_data
        cat={s.id:s.text for s in load()}
        _,ref=witness_data()
        p=Path(__file__).parents[1]/"sanskrit_engine/data/native_extension_025.tsv"
        with p.open(encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f,delimiter="\t"))
        self.assertEqual(len(rows),127)
        self.assertEqual(len({r["rule_id"] for r in rows}),127)
        for row in rows:
            rid=row["rule_id"]
            self.assertEqual(row["source_text"],cat[rid])
            self.assertIn(row["handler"],HANDLERS[rid])
            self.assertNotIn(rid,ref)
            mod,fn=row["handler"].split(".")
            self.assertTrue(callable(getattr(import_module("sanskrit_engine."+mod),fn)))
            m,cls,test=row["positive_negative_fixture"].split(".")
            self.assertTrue(callable(getattr(getattr(import_module(m),cls),test)))
