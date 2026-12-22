import json
import subprocess
import sys
import unittest
from sanskrit_engine import join, parse, render

class SandhiTests(unittest.TestCase):
    def test_examples(self):
        cases = [
            ("deva","indra","devendra","6.1.87"),
            ("deva","ālaya","devālaya","6.1.101"),
            ("mahā","utsava","mahotsava","6.1.87"),
            ("deva","ṛṣi","devarṣi","6.1.87"),
            ("iti","ādi","ityādi","6.1.77"),
            ("su","ukti","sūkti","6.1.101"),
            ("pra","eka","praika","6.1.88"),
            ("mahā","auṣadha","mahauṣadha","6.1.88"),
        ]
        for l,r,out,rule in cases:
            with self.subTest(l=l,r=r):
                res=join(l,r)
                self.assertEqual((res.status,res.output,res.steps[0].rule),("applied",out,rule))

    def test_devanagari(self):
        for l,r,out in [
            ("देव","इन्द्र","देवेन्द्र"), ("देव","आलय","देवालय"),
            ("इति","आदि","इत्यादि"), ("देव","ऋषि","देवर्षि"),
            ("महा","उत्सव","महोत्सव"), ("सु","उक्ति","सूक्ति"),
            ("प्र","एक","प्रैक"),
        ]:
            self.assertEqual(join(l,r,script="devanagari").output,out)

    def test_all_supported_vowel_pairs(self):
        # Independent expected junction table, in the order of vowels below.
        vowels=("a","ā","i","ī","u","ū","ṛ","ṝ","e","ai","o","au")
        rows={
            "a": ("ā","ā","e","e","o","o","ar","ar","ai","ai","au","au"),
            "ā": ("ā","ā","e","e","o","o","ar","ar","ai","ai","au","au"),
            "i": ("ya","yā","ī","ī","yu","yū","yṛ","yṝ","ye","yai","yo","yau"),
            "ī": ("ya","yā","ī","ī","yu","yū","yṛ","yṝ","ye","yai","yo","yau"),
            "u": ("va","vā","vi","vī","ū","ū","vṛ","vṝ","ve","vai","vo","vau"),
            "ū": ("va","vā","vi","vī","ū","ū","vṛ","vṝ","ve","vai","vo","vau"),
            "ṛ": ("ra","rā","ri","rī","ru","rū","ṝ","ṝ","re","rai","ro","rau"),
            "ṝ": ("ra","rā","ri","rī","ru","rū","ṝ","ṝ","re","rai","ro","rau"),
        }
        for x in vowels:
            for j,y in enumerate(vowels):
                with self.subTest(x=x,y=y):
                    result=join(x,y)
                    if x in rows:
                        self.assertEqual(result.output,rows[x][j])
                        self.assertEqual(result.status,"applied")
                    else:
                        self.assertEqual(result.status,"unsupported")

    def test_guards(self):
        self.assertEqual(join("deva","indra",protected=True).status,"blocked")
        for l,r in [("tat","api"),("deva","śiva"),("a","ḷ"),("e","a")]:
            result=join(l,r)
            self.assertEqual(result.status,"unsupported")
            self.assertIsNone(result.output)
            self.assertFalse(result.steps)
        for x in ("","xyz!","a b"):
            with self.assertRaises(ValueError):
                join(x,"a")

    def test_phonology(self):
        for text in ("देवेन्द्र","अष्टाध्यायी","इत्यादि","ऋषिः","क्","श्रीः","संस्कृतम्"):
            self.assertEqual(render(parse(text,"devanagari"),"devanagari"),text)
        self.assertEqual(parse("ā"),parse("a\u0304"))
        self.assertEqual(parse("इन्द्र","devanagari"),parse("indra"))
        self.assertEqual(join("deva","ṛṣi").steps[0].supporting_rules,("1.1.51",))

    def test_cli(self):
        p=subprocess.run([sys.executable,"-m","sanskrit_engine","join","deva","indra"],
                         text=True,capture_output=True,check=True)
        self.assertEqual(json.loads(p.stdout)["output"],"devendra")
        p=subprocess.run([sys.executable,"-m","sanskrit_engine","join","tat","api"],
                         text=True,capture_output=True)
        self.assertEqual(p.returncode,1)

if __name__=="__main__":
    unittest.main()
