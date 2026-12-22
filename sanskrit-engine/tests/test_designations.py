import unittest
from sanskrit_engine import join
from sanskrit_engine.designations import designation, grade

class DesignationTests(unittest.TestCase):
    def test_classes(self):
        self.assertEqual(designation("ā"),("vṛddhi",))
        self.assertEqual(designation("e"),("guṇa",))
        self.assertEqual(designation("i"),())
        with self.assertRaises(ValueError): designation("xyz")

    def test_licensed_grade(self):
        with self.assertRaises(ValueError): grade("i","guna")
        self.assertEqual(grade("i","guna",licensed=True),("e",))
        self.assertEqual(grade("ṛ","vrddhi",licensed=True),("ā","r"))
        with self.assertRaises(ValueError): grade("ḷ","guna",licensed=True)

    def test_internal_ec(self):
        for x,y in [("ne","ana"),("go","indra"),("ai","a"),("au","a")]:
            self.assertEqual(join(x,y).status,"unsupported")
            self.assertEqual(join(x,y,boundary="external").status,"unsupported")
            self.assertEqual(join(x,y,boundary="internal").steps[0].rule,"6.1.78")
        self.assertEqual(join("ne","ana",boundary="internal").output,"nayana")
        self.assertEqual(join("go","indra",boundary="internal").output,"gavindra")
        self.assertEqual(join("ने","अन",script="devanagari",boundary="internal").output,"नयन")
