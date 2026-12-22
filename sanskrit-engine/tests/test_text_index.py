import unittest
from sanskrit_engine.text_index import *

class EngineTest(unittest.TestCase):
    def test_scripts(self):
        pairs=[('रामः','rAmaH'),('संस्कृतम्','saMskR^itam'),('क्षेत्रम्','kShetram'),
               ('ज्ञः','j~naH'),('कर्म','karma'),('अइ','a_i'),('क्','k'),
               ('ऐ','ai'),('ख','kha'),('क्ह','kha' if False else 'k{}ha')]
        for de,roman in pairs:
            with self.subTest(de=de):
                self.assertEqual(ids(lex(de)),ids(lex(roman,'itrans53-core')))
    def test_aliases(self):
        for a,b in [('aa','A'),('RRi','R^i'),('xa','kSha'),('GYa','j~na'),('Sa','Sha')]:
            self.assertEqual(ids(lex(a,'itrans53-core')),ids(lex(b,'itrans53-core')))
    def test_boundaries(self):
        self.assertNotEqual(ids(lex('ai','itrans53-core')),ids(lex('a{}i','itrans53-core')))
        self.assertNotEqual(ids(lex('kha','itrans53-core')),ids(lex('k{}ha','itrans53-core')))
    def test_database(self):
        db=open_db(':memory:')
        raw='ॐ रामः॑ ।'.encode()
        # Om sign is retained as a surface symbol.
        sid=ingest(db,raw,work='test',witness='edition',locator='1.1',profile='devanagari')
        self.assertEqual(raw,reconstruct(db,sid))
        self.assertTrue(find_class(db,mask('a')))
        self.assertEqual(sid,ingest(db,raw,work='test',witness='edition',locator='1.1',profile='devanagari'))
    def test_fail_closed(self):
        for text,profile in [('क़','devanagari'),('ि','devanagari'),('abc@','itrans53-core')]:
            with self.assertRaises(ValueError): lex(text,profile)
    def test_classes(self):
        self.assertEqual(pratyahara('i',1,savarna=True),mask('iIuUfFxX'))
        self.assertEqual(pratyahara('a',3,savarna=True),mask(V))
        self.assertEqual(pratyahara('h',13),mask(C.replace('L','')))
if __name__=='__main__': unittest.main()
