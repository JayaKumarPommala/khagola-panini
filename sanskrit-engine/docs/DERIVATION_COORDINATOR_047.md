# Run 17 · Supplemental roots and Ṛgveda readings

27 December 2026 · version 0.47.0 · branch `feature/sanskrit-engine`

## Inventory

This review covers the [411 positions](SUPPLEMENT_047.tsv) left by
[Run 16](DERIVATION_COORDINATOR_046.md). A position is a source ID.
A single Sanskrit lemma can occupy several positions.

| Decision | IDs |
| --- | ---: |
| At least one complete nine-cell kartari row in each of ten classical categories | 62 |
| Some classical rows | 7 |
| Vedic readings only | 34 |
| Class or meaning still uncertain | 183 |
| Meaning or pada still uncertain | 28 |
| Vedic context still uncertain | 2 |
| No candidate in the indexes searched | 91 |
| Excluded readings or glosses | 4 |
| Total | 411 |

103 gained native output. Of the 308 without output, 304 remain unresolved.
Keep 01.2024 out of the ordinary Bhvādi class under Vācaspatyam L14621.
02.2045 and 06.2067 repeat the Jātavedas gloss, and 06.2000 is the
Tudādi label. The full inventory retains the four source positions.

The seven partial rows are 01.2391, 01.2420, 01.2439, 01.2484, 06.2070,
09.2007 and 09.2009. In particular, Śabdakalpadruma L30709 gives two
readings, ल्पिनाति and ल्यिनाति. The present system preserves both.
The evidence does not settle the other six categories.

## Classical derivation

[The overlay](../sanskrit_engine/data/sources_047.tsv) records the ID,
SLP1 base, licensed voice, derivation recipe, source locator and anchor.
A numeric recipe reuses a reviewed primary paradigm. An initial plus
sign admits a dictionary family, a tilde restricts it to the present
system unless a separate qualification is present, and Nu or Na selects
a nasal family. All generated cells are models unless verified individually.

| Anchor checked | IDs | Scope |
| --- | ---: | --- |
| Vācaspatyam | 23 | Sanskrit L-number and matching present form |
| Śabdakalpadruma | 19 | Sanskrit L-number and matching present form |
| Mādhavīyadhātuvṛtti extract | 13 | Entry ID, marked root, class and sense record |
| Kāśikā | 12 | Present examples under 3.1.80 and 3.1.82 |
| Dhātupāṭha | 2 | Primary entry and meaning |

For alternate spellings, selection used a review of the class, voice,
meaning and source stem. These links remain editorial decisions. For
example, 04.2023 retains the dictionary retroflex spelling in the
present system and uses 04.0159 for the other systems. 01.2018 and
01.2021 use the short-u aniṭ model. 01.2484 follows the middle
reading of Vācaspatyam L35792. 10.2014 uses the iṣ-aorist family of
the Curādi speech group. The source checker verifies the anchors and
the modeled branches are counted separately in the audit.

| ID | Laṭ | Laṅ | Lṛṭ |
| --- | --- | --- | --- |
| 01.2059 | riṅkhati | ariṅkhat | riṅkhiṣyati |
| 05.2025 | stabhnoti | astabhnot | stambhiṣyati |
| 09.2029 | stabhnāti | astabhnāt | stambhiṣyati |
| 09.2019 | spṛṇāti | aspṛṇāt | spariṣyati |
| 10.2014 | juñcayati | ajuñcayat | juñcayiṣyati |

Kāśikā 3.1.82 licenses śnu and śnā. The two series retain distinct
present and imperative paths and restore the lexical nasal outside the
present system. The comparator's choice of śnu in Loṭ is counted
separately from the explicit śnā alternative.

## Vedic readings

The [runtime index](../sanskrit_engine/data/rigveda_047.tsv) contains
9,110 annotated tokens in 6,202 stanzas for 323 IDs. Of these tokens,
632 are Leṭ, with 367 present-system, 215 aorist-system and 50
perfect-system readings. These are occurrences. The 632 include 206
distinct combinations of ID, pada, person, number, system and branch.

The join uses the DCS unprefixed verb lemma, person, number and mood or
tense. A candidate must generate the segmented form. Where forms
coincide, selection requires a unique path after the documented sense
filters. For example DCS 156168 selects kṛ in the sense of making,
158145 identifies sidh in the sense of repelling, and 159581 selects
majj in the sense of sinking. The engine excludes ambiguous candidates.
The DCS lemma label alone cannot establish the intended sense in every
passage. Verse IDs and token IDs support further philological review.

Both Sanskrit padapāṭha transcriptions must agree on the accented word
and its multiplicity. Their agreement establishes consistency across
the two files. Their textual ancestry may overlap. The compiler accepts
all-low words or one unambiguous udātta with an optional dependent
svarita and following unmarked syllables. It excludes uncertain sign
placement, complex accents and compounds. The index stores U, L, S and
N for udātta, anudātta, dependent svarita and pracaya. The final patch
records vowel coordinates and the verse. Default requests with multiple
accent readings require verse selection.

```python
from dataclasses import replace
from sanskrit_engine import (LexicalTinanta, RootRef, derive_at_verse,
                             let_variants, vedic_readings)

q = LexicalTinanta(RootRef("01.0001"), "Let", "Prathama", "Eka",
                   "Parasmaipada", chandasi=True, let_stem="Lat", svaras=True)
assert derive_at_verse(q, "1.113.10").output == "भवा॑ति"
assert derive_at_verse(q, "2.41.11").output == "भ॒वा॒ति॒"
assert any(r.verse == "1.113.10" for r in vedic_readings(q))
assert [d.output for d in let_variants(replace(q, svaras=False))] == ["bhavāti", "bhavāt"]
```

`let_variants` enumerates the modeled endings of 3.4.94–98 for an
explicit system and voice. An optional `LetBase(part, long, evidence)`
accepts a sourced SLP1 prevocalic principal part and mode-vowel length.
A supplied base or accent is a caller hypothesis. For accent modeling,
provide a zero-based udātta ordinal with `pada-initial`, `after-ting` or
`protected-8.1.30`. For an ordinary noninitial verb after a non-tiṅ
word with all exceptions ruled out, `after-nonting` applies 8.1.28.
The caller supplies the syntactic classification. The model handles
dependent svarita within the word. Unrestricted stem inference, optional
endings, preverb combinations, independent svarita, continuous recitation,
school variation and automatic clause analysis remain open.

## Reproduction

Use the [Run 15 comparator directory](DERIVATION_COORDINATOR_045.md)
as REF and the [Run 16 Sanskrit sources](DERIVATION_COORDINATOR_046.md)
as SRC. The following additional files belong in EXTRA.

* [Mādhavīyadhātuvṛtti, Sanskrit extract](https://github.com/sanskrit-lexicon/KRM/blob/e2e4cd174fc8125a5b296f7925b908e1b6a33b28/verbs01/mdp.xml)
  and [KRM cross-reference](https://github.com/sanskrit-lexicon/KRM/blob/e2e4cd174fc8125a5b296f7925b908e1b6a33b28/verbs01/krm_mdp_mw.txt).
  The XML contains marked roots and senses from the digitization by
  Peter Scharf. It omits the surrounding commentary.
* [Ṛgveda morphology, Digital Corpus of Sanskrit](https://github.com/sanskrit-texts/rigveda/blob/5a070cfcbd8b08395a6b9f44338e8233b01528d8/morpho-lexical/rigveda.csv).
  The checker uses the first 20 hash-delimited fields of verb rows.
* [Devanagari Sanskrit padapāṭha](https://github.com/deeplearningforsanskrit/rigveda-samhita/blob/c4dca44eb2197b48a890697e0bb89cef02abcbca/rigveda.json).
  The checker uses stanza keys and the pada_dev_acc field.
* [Kannada-script Sanskrit padapāṭha](https://github.com/SrirangaDigital/grm/blob/e01d96e1ebeb91e2e7240eda9559db4a60721951/swara.xml).
  The checker transliterates the corresponding Kannada code points and preserves the accent signs.

```sh
python -m unittest discover -s tests
PYTHONPATH=. python tools/check_sources_046.py "$SRC"
PYTHONPATH=. python tools/check_sources_047.py "$SRC" "$EXTRA/krm_mdp_mw.txt" \
  "$EXTRA/mdp.xml" "$EXTRA/rigveda.csv" "$EXTRA/rigveda.json" \
  "$EXTRA/swara.xml" docs/SUPPLEMENT_047.tsv
PYTHONPATH=. python tools/audit_gana_047.py --out docs --reference "$REF"
```

The run used the verb-field and stanza-field projections described above.
The checker accepts those projections or the full source files. It
rebuilds the index byte for byte and then compares every rendered
accented form directly with both padapāṭhas.

## Final validation

[Audit totals](GANA_047_AUDIT.json) and [per-ID matrix](GANA_047_ROOT_COVERAGE.tsv)
cover 1,899,612 requests. The matrix requests Vedic register for Leṭ only.
430,014 completed, 1,469,598 were unsupported or inadmissible. The default
matrix reaches 2,863 IDs. Counting additional Vedic readings brings
the total to 2,890 of 3,198. Explicit iṭ selection for 06.0078 is still
required for Luṭ. This brings the number of roots with at least one
nine-cell kartari row per classical category from 2,472 to 2,473.
The licensed pada may change between categories.

| Classical category | IDs with a complete default kartari row |
| --- | ---: |
| Lat | 2,530 |
| Lot | 2,530 |
| Lan | 2,530 |
| VidhiLin | 2,530 |
| Lrt | 2,520 |
| Lrn | 2,520 |
| Lut | 2,519 |
| AshirLin | 2,520 |
| Lit | 2,481 |
| Lun | 2,493 |

| Default validation group | Completions |
| --- | ---: |
| match | 400,354 |
| vedic-default | 175 |
| source-middle-model | 270 |
| reviewed-as-perfect | 9 |
| dictionary-model | 8,469 |
| aligned-match | 20,025 |
| citation | 343 |
| explicit-shnu-or-u | 324 |
| explicit-shna | 45 |

The offline comparator informed primary licenses and checks consistency.
Comparable cells had zero unexpected differences. Dictionary models,
alternate markers, inferred middle forms, reviewed exceptions and Vedic
readings have separate counters. The audit makes no independent
correctness claim for every modeled form.

The Leṭ variant sweep exercised 3,141 present, 24
aorist and 10 perfect nine-cell voice rows. A row counts
one ID and one modeled voice. The sweep produced 45,676
options. Model and verse checks overlap the default matrix. Their totals
are separate. The earlier Run 16 checks still exercise 95 explicit
branches, 18 iṭ alternatives and the root present bharti.

The checkout and a clean wheel installation each ran 343 tests,
332 passing with 11 optional skips. They produced byte-identical matrix
and JSON reports. The verse tests checked planner and execution agreement
on 3,702 requests, rejected the corresponding unsupported prefix requests
and replayed every recorded accent path in the audit. The native path
requires no external generator or source files.
