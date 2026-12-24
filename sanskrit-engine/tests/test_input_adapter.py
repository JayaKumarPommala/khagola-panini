import unittest
from sanskrit_engine import join_text, join_tokens, tokens_from_text


class InputAdapterTest(unittest.TestCase):
    def test_scripts_share_tokens(self):
        self.assertEqual(tokens_from_text('देव', profile='devanagari'),
                         tokens_from_text('deva', profile='itrans53-core'))
        self.assertEqual(tokens_from_text('संस्कृतम्', profile='devanagari'),
                         tokens_from_text('saMskR^itam', profile='itrans53-core'))

    def test_boundary_uses_tokens(self):
        result = join_text('देव', 'इन्द्र', profile='devanagari', script='devanagari')
        self.assertEqual(result.output, 'देवेन्द्र')
        result = join_text('a{}i', 'A', profile='itrans53-core')
        self.assertEqual(result.output, 'ayā')
        self.assertEqual(result.steps[0].rule, '6.1.77')
        self.assertEqual(join_tokens(('a', 'i'), ('ā',)).output, 'ayā')

    def test_unsupported_input_is_rejected(self):
        for text, profile in [('रामः॑', 'devanagari'), ('ॐ', 'devanagari'),
                              ('अँ', 'devanagari'), ('deva indra', 'itrans53-core'),
                              ('LLI', 'itrans53-core')]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                tokens_from_text(text, profile=profile)

    def test_invalid_tokens_rejected(self):
        with self.assertRaises(ValueError):
            join_tokens((), ('a',))
        with self.assertRaises(ValueError):
            join_tokens(('?',), ('a',))
