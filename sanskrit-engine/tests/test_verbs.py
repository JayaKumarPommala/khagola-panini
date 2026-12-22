import unittest
from sanskrit_engine import conjugate

class VerbTests(unittest.TestCase):
    def test_present(self):
        forms={
          "prathama": ("paṭhati","paṭhataḥ","paṭhanti"),
          "madhyama": ("paṭhasi","paṭhathaḥ","paṭhatha"),
          "uttama": ("paṭhāmi","paṭhāvaḥ","paṭhāmaḥ"),
        }
        for person, row in forms.items():
            for number,expected in zip(("singular","dual","plural"),row):
                self.assertEqual(conjugate("paṭh",person,number).output,expected)
        self.assertEqual(conjugate("लिख्","prathama","plural",script="devanagari").output,"लिखन्ति")

    def test_unlisted(self):
        with self.assertRaises(ValueError): conjugate("bhū","prathama","singular")
