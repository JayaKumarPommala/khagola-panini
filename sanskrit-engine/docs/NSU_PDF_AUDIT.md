# National Sanskrit University PDF audit

## Source and method

National Sanskrit University, Prak-Sastri first year, course/paper 3,
[Tarkasaṅgraha, Śabdadhāturūpāṇi](https://nsktu.ac.in/storage/2022/11/CDOE-Study-PRAK-Sastri-Paper.3-Tarkasangraha-Shabdarupam-Dhaturupam.pdf).

- PDF pages 191, including covers and blank pages.
- SHA-256 `649df3c02b69551d6fc25d9a079c1e61ea18966ae8859b49dc18748aeaf9e020`.
- Pages were rendered and OCRed for indexing. The PDF uses legacy font
  encodings, so ordinary text extraction is unreliable. Relevant tables
  were transcribed from the page content and compared with engine output.
- Page numbers below are PDF page numbers, starting at 1.

## Whole-document scope

| PDF pages | Content | Engine review |
|---|---|---|
| 1–2 | First cover and blank page | Identified |
| 3–119 | Tarkasaṅgraha, units I–VIII, including substances, qualities, cognition and inference | Indexed; philosophical content lies outside the grammar engine |
| 120–121 | Śabdadhāturūpāṇi cover and blank page | Identified |
| 122–129 | Vowel-ending nouns across genders and classes | Rāma table compared; other paradigms generally unsupported |
| 130–140 | Pronouns and their gender/case forms | Indexed; pronoun morphology unsupported |
| 141–143 | Numerals | Indexed; numeral morphology unsupported |
| 144–146 | Root classification introduction | Indexed; general lexical classification unsupported |
| 147–191 | Root paradigms and ten lakāra presentations, including parasmaipada, ātmanepada and ubhayapada | Present-active tables compared where supported; other lakāras and ātmanepada unsupported |

## Direct comparisons

| Root or stem | PDF page | Scope | Result |
|---|---:|---|---|
| bhū | 150 | 9 laṭ parasmaipada forms | 9 match |
| paṭh | 151 | 9 laṭ parasmaipada forms | 9 match |
| ji | 153 | 9 laṭ parasmaipada forms | 9 match |
| vad | 160 | 9 laṭ parasmaipada forms | 9 match |
| likh | 161 | 9 laṭ parasmaipada forms | 9 match |
| nī (ṇīñ) | 182 | 9 laṭ parasmaipada forms | 9 match |
| rāma | 123 | 24 case/number forms including address | 23 exact; accusative singular differs in citation spelling |

The PDF prints रामं for accusative singular. The engine returns रामम्
at pause. This is recorded explicitly in the test rather than silently
normalizing all anusvāra and m spellings.

The comparisons are encoded in `tests/fixtures/nsu_paradigms.json` and
run by `tests/test_nsu_paradigms.py`. The six root tables are independent
source checks for the supported present-active forms. The root cal and
the other supported nominal stems have no dedicated tables identified
in this PDF.

## Remaining work

The PDF also contains other root classes, irregular present stems,
other lakāras and ātmanepada forms. These require separate derivation
paths and tests. Source coverage of a paradigm does not establish the
correctness of every intermediate rule trace. The logic section and
unsupported paradigms have been indexed for scope, without independent
scholarly verification of every statement or table cell. Manuscript
collation and commentary-level adjudication remain open.
