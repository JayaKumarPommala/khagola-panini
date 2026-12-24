import unittest
from sanskrit_engine.savarna import family, expand_families, pratyahara_with_savarna

class SavarnaTests(unittest.TestCase):
    def test_explicit_families(self):
        self.assertEqual(family("kh"),("k","kh","g","gh","ṅ"))
        self.assertEqual(expand_families(("i","ī","k")),("i","ī","k","kh","g","gh","ṅ"))
        self.assertEqual(family("y"),("y",))
    def test_pratyahara_opt_in(self):
        self.assertIn("kh",pratyahara_with_savarna("k","Y"))
        self.assertIn("ī",pratyahara_with_savarna("i","K"))
