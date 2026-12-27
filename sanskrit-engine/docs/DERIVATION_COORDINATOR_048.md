# Run 18 · Finite paradigms and automatic Vedic accent

27 December 2026 · 0.48.0 · `feature/sanskrit-engine`

## Decisions on the 304 open entries

The [decision table](SUPPLEMENT_048.tsv) retains each inventory ID,
including homographs. These counts describe coverage of IDs. Several
spellings can stand for the same Sanskrit root.

| Decision | IDs | Evidence and limits |
|---|---:|---|
| Ten classical categories | 96 | At least one licensed nine-cell kartari row per category |
| Partial | 1 | 10.2042 sniṭ has nine rows. Luṅ remains open |
| Vedic only | 24 | 22 with Ṛgveda readings and two with only the specified Kāśikā form |
| Excluded from the root queue | 2 | A sandhi spelling of a participle and a noun |
| Class or meaning still uncertain | 119 | A different class, homonym or interpretation can yield the same form |
| Voice or meaning still uncertain | 8 | No licensed transfer to the requested reading |
| No accepted source candidate | 54 | No sufficient class-specific witness in the checked materials |
| Total | 304 | 121 new native IDs, two exclusions and 181 open |

One of the 23 additional Ṛgveda IDs, 01.2403 jinv, also has a classical
paradigm and is counted only once. Across runs, native output now reaches
3,011 of 3,198 IDs. The 187 without output include six excluded readings.
The two new exclusions are MW L38947 ṛdhad (sandhi for ṛdhat) and L79396
jinana (a neuter noun). The dictionary's grammatical labels establish these
exclusions. Neither record licenses a ninth or sixth class finite paradigm.

### What the sources support

The [classical overlay](../sanskrit_engine/data/sources_048.tsv) contains
28 Dhātupāṭha anchors, 36 Vācaspatyam anchors, 26 Śabdakalpadruma anchors,
five Mādhavīyadhātuvṛtti anchors and two Kāśikā anchors. A source can
attest a root, sense, variant spelling, optional class marker or individual
form. Extending an anchor to a nine-cell row is a grammatical model.
The checker verifies source strings and inflectional consistency. Semantic
equivalence of variant headwords remains a review judgment.

* Kāśikā 3.1.72 gives संयस्यति and संयसति. The supplemental 01.2476
  path retains the latter present. Laṅ inserts the augment after sam.
  Vācaspatyam L44596 likewise supplies अध्यवस्यति with adhi + ava.
* The optional non-ṇic branch is distinct from the Curādi base.
  Compare घण्टति (01.2163) and घण्टयति (10.0298).
  The checker compares both with the corresponding reference alternatives.
* Śabdakalpadruma L28652 explicitly lists मुच्छति as a variant.
  The short-vowel cch junction is preserved in the other modeled stems.
  Vācaspatyam L32393 supports पुच्छति. The glosses differ between witnesses.
* Kāśikā 7.2.34 explicitly lists क्षमिति and क्षरिति in the Vedic register.
  Only parasmaipada Laṭ third singular is enabled through this exception.
* Śabdakalpadruma L40754 supports स्नेटयति (SLP1 snewayati). The
  divergent aorist spelling in Vācaspatyam L47309 requires verification.
* The retroflex lateral ळ in the history of heḻ is distinct from vocalic ऌ.
  Its reviewed variant yields हेडते in IAST heḍate.

[Run 16](DERIVATION_COORDINATOR_046.md) and
[Run 17](DERIVATION_COORDINATOR_047.md) give pinned Sanskrit text,
dictionary, DCS and padapāṭha sources. The supplemental MW article IDs
were checked against the
[Cologne transcription](https://github.com/sanskrit-lexicon/csl-orig/blob/6fc1ae9665faeac7297a693c717f944a2e98217d/v02/mw/mw.txt).
Four positions refer to two source numbers missing from the checked subset.
A dash in the MW article column records that gap. The 01.2162 reading
uses the Dhātupāṭha independently.

## Modeling and verse selection

The [incremental verse index](../sanskrit_engine/data/rigveda_048.tsv)
adds 235 readings. All 9,345 readings across 346 IDs and 6,275 stanzas
rendered with the signs in both padapāṭha transcriptions. The two
transcriptions can share an editorial tradition. DCS provides token,
lemma and inflection metadata. The earlier 9,110-token index rebuilds
unchanged. No numerical comparison here establishes unrestricted Vedic grammar.

`derive_at_verse` selects a witnessed derivation. `derive_vedic_clause`
predicts alternatives from an unaccented, segmented pāda and a typed
finite request. For Leṭ, omitting the stem system asks for all available
present, aorist and perfect alternatives. Supply an explicit system when
providing a sourced `LetBase`. Periphrastic perfects do not supply a
simple subjunctive stem. The model assumes bare kartari inputs with a
specified voice. It cannot authorize arbitrary derived roots, preverb
chains, lexical exceptions, or all Vedic endings.

```python
from sanskrit_engine import LexicalTinanta, RootRef, derive_vedic_clause, derive_at_verse

q = LexicalTinanta(RootRef('01.0001'), 'Let', 'Prathama', 'Eka',
                   'Parasmaipada', chandasi=True, svaras=True, let_stem='Lat')
assert derive_vedic_clause(q, before='kiyāti ā yat samayā')[0].output == 'भवा॑ति'
assert derive_vedic_clause(q, before='bhadram', after='naḥ puraḥ')[0].output == 'भ॒वा॒ति॒'
assert derive_at_verse(q, '1.113.10').output == 'भवा॑ति'
```

The prediction API treats an empty left context as pāda-initial. It uses
8.1.18 and 8.1.28 with selected exceptions from 8.1.29–36, 56 and 66.
A finite predecessor may be specified explicitly. Lexical placement
uses the stem, suffix, strength and augment, with a dependent svarita
under 8.4.66. This is a word-level approximation. Multiple clauses,
vocatives, independent svarita, semantic exceptions and accent spanning
word boundaries require additional analysis.

### Accent errors

The [accent audit](ACCENT_048.json) fixes the morphological branch
and uses DCS predecessor analysis. No recorded tone is passed to the
predictor. This is an in-corpus diagnostic after rule refinement.
It does not measure independent end-to-end performance on unseen texts.

| Test | Exact | Scored | Agreement |
|---|---:|---:|---:|
| All aligned readings | 8,305 | 9,321 | 89.10% |
| Observed all-low | 6,288 | 6,365 | 98.79% |
| Observed accented | 2,017 | 2,956 | 68.23% |
| Leṭ | 545 | 639 | 85.29% |

[Disagreements](ACCENT_048_ERRORS.tsv) include 822 retention errors and
194 placement errors. [24 tokens](ACCENT_048_UNALIGNED.tsv) had no unique
aligned context, including one Leṭ token. These predictions never replace
the recorded verse readings.

## Reproduction

Use the original inputs described in Runs 16 and 17. DIR contains the
Run 16 files. REFS contains the pinned Run 15 comparison data. The
morphology file uses the first 20 hash-delimited fields of DCS verb rows.
MW may be the full Cologne dump or a JSON subset indexed by L number.

```sh
export PYTHONPATH=.
python tools/check_sources_048.py DIR mdp.xml verbs.csv rigveda.json swara.xml MW docs/SUPPLEMENT_048.tsv
python tools/audit_gana_048.py --out docs --reference REFS
python tools/audit_accent_048.py DIR/pada-and-analysis.dat verbs.csv docs
python -m unittest discover -s tests
```

## Native execution

The [audit](GANA_048_AUDIT.json) enumerated 1,899,612 requests and returned
438,833 completions, 8,819 more than Run 17. The 1,460,779 unsupported
requests include inadmissible voices and constructions. Of the completed
requests, 400,354 matched directly, 25,425 matched through reviewed
links, and 343 matched supplemental citations. The audit distinguishes
other models and documented exceptions. It found no unexpected differences
in the comparable cells. Agreement with a development corpus measures
consistency and does not establish historical attestation.

The [per-ID report](GANA_048_ROOT_COVERAGE.tsv) counts complete nine-cell
kartari rows. 2,568 IDs have at least one such row in every classical
category by default. Explicit iṭ selection on iṣ brings this to 2,569.
The licensed pada can differ between categories.

| Classical category | IDs with a full row |
|---|---:|
| Laṭ | 2,627 |
| Loṭ | 2,627 |
| Laṅ | 2,627 |
| Vidhi-liṅ | 2,627 |
| Lṛṭ | 2,617 |
| Lṛṅ | 2,617 |
| Luṭ | 2,616 |
| Āśīr-liṅ | 2,617 |
| Liṭ | 2,578 |
| Luṅ | 2,589 |

| Leṭ system, modeled separately | Complete ID and voice rows | Outputs including variants |
|---|---:|---:|
| Present | 3,291 | 47,319 |
| Aorist | 3,200 | 46,012 |
| Perfect | 2,014 | 28,847 |

These counts include hypotheses from licensed principal parts. The same
surface form can occur under more than one analysis. They do not count
unique Sanskrit words. The default Leṭ matrix has 183 completions.

The source tree and isolated wheel produced byte-identical finite reports,
review tables and accent audits. Each ran 348 tests, with 337 passing and
11 optional skips. Regression cases include the first dual dudhuviva,
the cch junction in the perfect of chṛp, and the distinction between
vocalic and consonantal laterals. Run 17's index and queue also rebuilt
byte-for-byte.
