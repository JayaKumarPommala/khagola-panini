# Run 16 · Sanskrit witnesses and finite paradigms

27 December 2026 · version 0.46.0 · branch `feature/sanskrit-engine`

## What the counts mean

The native API produces at least one form for 2,787 of the 3,198
source positions, including one Vedic-only present. A position is an
inventory ID. Multiple positions may denote the same Sanskrit root.
Ten classical categories count the two uses of liṅ separately.

All 2,229 primary positions now have a complete nine-cell kartari row in
at least one licensed pada per classical category, allowing the pada to
change across categories. This includes 270 inferred cells across three
disputed middle readings. For 06.0078 iṣ, Luṭ needs an explicit iṭ choice.
The default matrix therefore has 2,228 such primary IDs and 182 additional
supplemental IDs. The separate test of both iṣ branches covers another
18 requests. These are execution counts. They do not establish all padas,
senses, prayogas, optional variants, accents or historical readings.

## The 644 previously blocked positions

| Evidence and scope | IDs |
| --- | ---: |
| Matched Dhātupāṭha reading, complete classical rows | 154 |
| Sanskrit dictionary evidence, complete classical rows | 28 |
| Sanskrit dictionary evidence, nine categories | 27 |
| Sanskrit dictionary evidence, eight categories | 17 |
| Sanskrit dictionary evidence, four categories | 6 |
| Vedic Laṭ only, bharti at Ṛgveda 1.173.6d and 6.13.3b | 1 |
| Class or sense unresolved | 239 |
| Sense or pada unresolved | 56 |
| Vedic context unresolved | 2 |
| No candidate in the searched indexes | 110 |
| Non-root gloss in the supplemental list | 3 |
| Bhvādi kṛ marked non-Pāṇinian in Vācaspatyam | 1 |
| Total | 644 |

[Individual decisions](SUPPLEMENT_046.tsv) preserve the MW source ID,
primary candidates, dictionary L numbers and Ṛgveda token candidates.
Candidates are search leads. Only the selected source field authorizes
a reading after review. A missing candidate means that this search found no match. Of 411 positions without
output, 407 need further evidence. Two entries for jātavedas (02.2045
and 06.2067) share MW 78614, and taudādika (06.2000, MW 87297)
describes membership in a class. These glosses do not establish verbal
roots. For 01.2024, Vācaspatyam L14621 explicitly flags the Bhvādi
reading. The inventory retains all four IDs for traceability.

The previous 325 citation-restricted entries retain their masks.
The 154 newly aligned positions have 155 reviewed links because
01.2199 uses different sources for the two padas. Each link requires the
same gaṇa and canonical base, a compatible pada and an explicit Sanskrit
sense. The sense mapping is a human-readable interpretation of the MW
meaning and the Sanskrit source. The upstream artha and upadeśa guesses
are provisional. No passive is inherited. Source metadata and flags
from the earlier assessment remain visible for provenance.

The Sanskrit dictionaries establish stems and individual forms. The
checker found 83 literal third-singular presents and four abbreviated
middle forms, plus literal matches for 24 perfects, 48 aorists, one
imperfect and one periphrastic future. Other tested third singulars are
modeled. A literal token match alone cannot disambiguate every sense or
grammatical analysis. The remaining persons and numbers use shared
inflection families, subject to the licenses in the code.

## Grammatical changes

* Added 297 primary row licenses and 69 additional ending patterns,
  including strong and weak imperative bases, imperfect consonant
  junctions, vowel-final perfects, and passive ciṇ alternations.
  The offline selection used all nine cells from the comparison corpus.
  The checked-in overlay stores stem operations and ending families.
* Kāśikā 1.3.60 and 1.3.61 distinguish śad and mṛ by affix environment.
  The planner and execution now distinguish śīyate from śatsyati and
  mriyate from mariṣyati. Siddhāntakaumudī under 6.4.48 supports panāyati.
* For 01.0150, 01.0248 and 01.0946, the lexical table marks middle seṭ
  and the generated comparator has only active kartari rows. The engine
  selects the middle model and records a separate inference count.
  Compare Siddhāntakaumudī 7.1.61 for jambhate and jajambhe,
  Vācaspatyam L39796 for rebate and Śabdakalpadruma L10216 for khuṇḍate.
* The dictionary model preserves long penultimate vowels before iṭ,
  retains kuṭādi blocking, and distinguishes ch-initial stems after aṭ.
  The traces are compact grammatical anchors. An exceptional principal
  part can still require a separate sūtra-by-sūtra derivation.

## Vedic register

With `chandasi=True`, an unspecified Leṭ stem selects a cited branch.
There are 87 such outputs over 53 IDs. The previous detailed siP
derivation of joṣiṣat retains precedence. An explicit stem request
can select among 95 reviewed readings, 84 paired with Ṛgveda tokens
and treebank analyses and 11 from Sanskrit commentaries. The readings
overlap the default set. The source checker verifies the selected word,
lemma and person/number where annotated. A Ṛgveda token and treebank
tag can come from different occurrences of the same word. The choice of
present, aorist or perfect family is an analysis.

Explicit `let_stem="Lat"` also enables a **modeled** present subjunctive
for primary roots. It shares the strong prevocalic base with first dual
Loṭ and applies the thematic or athematic mode vowel, the appropriate
tiṅ ending and selected Vedic alternations. Its evidence field says
`modeled-present` unless a witness was selected. The 25,254 completed
cells across 2,229 primary IDs include these projections. A modeled
form may be unattested or historically inappropriate for that lexeme.
Explicit `Lun` and `Lit` stem choices remain restricted to cited cells.
Unrestricted aorist and perfect subjunctives, all optional endings,
additional prefixes and Vedic accent remain open.

## Audit and reproduction

[Default matrix](GANA_046_ROOT_COVERAGE.tsv) and [totals](GANA_046_AUDIT.json)
cover 1,899,612 requests, of which 423,167 completed and 1,476,445
were unsupported or inadmissible. The matrix uses Vedic register for Leṭ
only. The 412 IDs with no default output include the Vedic Laṭ exception.
The extra tests cover that exception, the iṭ branches, explicit Leṭ readings
and the modeled present Leṭ matrix. They overlap and should not be added
to the default total.

| Default matrix output category | Cells |
| --- | ---: |
| Primary corpus agreement | 400,354 |
| Linked primary corpus agreement | 15,300 |
| Earlier MW citation agreement | 343 |
| Modeled from Sanskrit dictionary entries | 6,804 |
| Three inferred middle paradigms | 270 |
| Reviewed āsa alternatives | 9 |
| Default Leṭ | 87 |

The machine-generated comparison data also informed the primary
licenses. The audit found no unexpected differences in comparable cells.
The models have separate counters, so agreement on compared cells is
not an accuracy score for all generated forms. The audit checks the
native path and replays a sample per ID and category. Both the checkout
and the isolated wheel ran 335 tests with 324 passes and 11 optional
skips. No external generator is needed to execute the engine.

Use the [Run 15 inputs](DERIVATION_COORDINATOR_045.md) for REF and the
following files in a flat SRC directory for the additional checks.

* [ashtadhyayi.com](THIRD_PARTY_ASHTADHYAYI.md), revision
  [1ad4bfdf](https://github.com/ashtadhyayi-com/data/tree/1ad4bfdf66bf73763e4be689d37382e46288bfe4).
  Use dhatu/data.txt and sutraani/kashika.txt and kaumudi.txt.
* Cologne Digital Sanskrit Dictionaries, Sanskrit text in SLP1.
  Use [Śabdakalpadruma](https://github.com/sanskrit-lexicon/SKD/blob/275ec85901eafaa1960111f3011755d07d40fa1f/verbs01/skd_verb1.txt)
  and [Vācaspatyam](https://github.com/sanskrit-lexicon/VCP/blob/b03a069bbf979884b04a7cf4f72fc1e3f8f045b2/verbs01/vcp_verb1.txt).
  The MW cross-index identifies candidates. The Sanskrit articles supply
  the lexical evidence.
* Oliver Hellwig, Digital Corpus of Sanskrit,
  [Ṛgveda pada-and-analysis.dat](https://github.com/OliverHellwig/sanskrit/blob/8aeed5a1343d0e48b64eb32af8c00e8c6eb29359/dcs/data/rigveda/pada-and-analysis.dat).
  These data have no accents.
* [UD Sanskrit Vedic](https://github.com/UniversalDependencies/UD_Sanskrit-Vedic/tree/3ce6c31c379d4fc65a4f5073d126b1b24b45dadf),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Use the three sa_vedic-ud-*.conllu splits. The runtime index gives
  sentence and token locators. The checker reads sentence IDs and
  subjunctive annotations only.
* Pāṇini 3.4.7, 3.4.94–98, Kāśikā and Siddhāntakaumudī.
  Compare [Whitney §§558–562](https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_VIII)
  for the modeled endings.

```sh
python -m unittest discover -s tests
PYTHONPATH=. python tools/check_sources_046.py "$SRC"
PYTHONPATH=. python tools/audit_gana_046.py --out docs --reference "$REF"
```
