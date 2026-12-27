# Run 19 · Supplemental roots, Leṭ and finite accent

27 December 2026 · 0.49.0 · `feature/sanskrit-engine`

## Disposition of the 181 remaining IDs

The [review register](SUPPLEMENT_049.tsv) preserves the original inventory IDs.
The unit is a lexical record. Several records can refer to related spellings.
Each open row has a question or conflicting reading in the last column.
A WDP candidate indicates a dictionary cross-reference and carries no
automatic license. The three open decision labels are inherited from Run 18.

| Outcome | IDs | Scope |
|---|---:|---|
| Ten classical categories | 16 | At least one complete nine-cell kartari row for each category |
| Partial classical coverage | 19 | Missing categories listed for each ID |
| Vedic only | 11 | Six with verse evidence and five restricted to individual Sanskrit junctions |
| Vedic aliases | 2 | Existing perfect subjunctives of cit and juṣ |
| Open | 133 | 87 class or sense checks, 2 sense or pada checks, 44 without an earlier candidate |

The [license table](../sanskrit_engine/data/sources_049.tsv) and
[verse additions](../sanskrit_engine/data/rigveda_049.tsv) retain evidence
separately. Numeric recipes reuse a reviewed Dhātupāṭha profile.
A tilde restricts the thematic stem to the present system, a plus enables
the additional applicable dictionary families, and Na and Nu introduce
nasal stems. Finite paradigms are grammatical extrapolations. A dictionary
form supports a junction or an analysis and rarely gives all nine cells.
Semantic identity of a variant is a review judgment.

* Kāśikā 3.1.76 licenses तक्ष्णोति in the thinning sense. The śnu
  branch gives तक्ष्णुवन्ति. Other categories use the corresponding
  tanūkaraṇa entry. Prakriyāsarvasvam 7.3.74 gives त्रुट्यति beside
  त्रुटति. Prakriyāsarvasvam 3.4.123 gives दभ्नोति. An inferred
  middle label on 04.2022, 05.2018, 05.2019 and 05.2031 conflicted
  with these active readings. Their profiles record the correction.
* Kāśikā 7.2.78 supplies जनिषे, जनिध्वे, जनिष्व and जनिध्वम्
  with Vedic loss of śyan. The 02.2038 exception is restricted to
  these four cells. The inventory class number is retained for lookup.
* Vācaspatyam L8434 and L8406 support संवपति and अन्वेषति.
  The augment follows the lexical prefix in समवपत् and अन्वैषत्.
* Bālamanoramā 7.4.68 supports मर्दते and ममृदे. The class 1
  middle receives those two stem families. The active movement gloss
  in Vācaspatyam L16916 requires a separate sense decision.
* RV 6.28.3 and 10.27.20 both have नशन्ति. The DCS lexical IDs
  157399 and 157258 keep the two analyses separate. RV 7.40.2
  दिदेष्टु is a reduplicated imperative, tagged perfect imperative
  in DCS. The Loṭ request selects the cited junction only.
* RV 1.43.3 चिकेतति and 10.32.1 जुजोषति are available under
  03.2018 and 03.2023 as active perfect-system Leṭ. Reusing the
  indexed readings adds no tokens to the corpus.
* The five special ID routes use the Vedic request flag. This
  restriction on generation does not assert that every occurrence
  of a surface such as प्रैति is Vedic.

## Sources and reproduction

See [Run 16](DERIVATION_COORDINATOR_046.md), [Run 17](DERIVATION_COORDINATOR_047.md)
and [Run 18](DERIVATION_COORDINATOR_048.md) for the reference files, text editions
and earlier joins. Additional inputs are as follows.

* [Westergaard Sanskrit Dhātupāṭha and concordance](https://github.com/sanskrit-lexicon/KRM/tree/e2e4cd174fc8125a5b296f7925b908e1b6a33b28/verbs01/westergaard)
  supply the WDP root, sense and MW article relation. In particular
  7.58 kaja made and 9.56 SuWa gatipratiGAte identify the proposed
  readings of 01.2133 and 01.2185. These are lexical anchors.
* [Cologne Sanskrit dictionaries](https://github.com/sanskrit-lexicon/csl-orig/tree/6fc1ae9665faeac7297a693c717f944a2e98217d/v02)
  supply FSKD and FVCP by L number. VCP denotes the earlier verb extract.
* [Sanskrit commentaries](https://github.com/ashtadhyayi-com/data/tree/1ad4bfdf66bf73763e4be689d37382e46288bfe4/sutraani)
  supply BM (Bālamanoramā), BH (Mahābhāṣya), PS (Prakriyāsarvasvam),
  SK (Siddhāntakaumudī) and KV (Kāśikā). The key 72078 means 7.2.78.
* [Ṛgveda morphology](https://github.com/sanskrit-texts/rigveda/blob/5a070cfcbd8b08395a6b9f44338e8233b01528d8/morpho-lexical/rigveda.csv)
  supplies token identity, verbal analysis, vocative case and segmentation.
  New readings require agreement between the two Run 17 padapāṭhas.

DIR contains the Run 16 files. EXTRA contains skd.txt, vcp.txt,
balamanorama.txt, bhashya.txt and prakriyasarvasvam.txt. The run used
concordance extracts from the pinned texts with reference, word and
surrounding Sanskrit. The checker also accepts those three-column TSVs.
Use the Run 18 first 20 hash-delimited verb fields for verbs.csv.
For context use the full DCS file or tab-separated columns 13, 16,
14, 15, 9 and 8 in that order, counting from one. REFS holds the
offline Run 15 comparator.

```sh
export PYTHONPATH=.
python tools/check_sources_049.py DIR EXTRA wdp-mw.xml west_mw_map.txt docs/SUPPLEMENT_049.tsv
python tools/build_rigveda_049.py verbs.csv rigveda.json swara.xml /tmp/rv049.tsv
cmp /tmp/rv049.tsv sanskrit_engine/data/rigveda_049.tsv
python tools/audit_accent_049.py DIR/pada-and-analysis.dat verbs.csv rigveda.csv docs/ACCENT_048_ERRORS.tsv docs
python tools/audit_gana_049.py --out docs --reference REFS
python tools/check_let_049.py docs/LET_049.json
python -m unittest discover -s tests
```

## Automatic accent and witness comparison

The [accent audit](ACCENT_049.json) holds the Run 18 population and
morphological choices fixed. The 11 additional tokens are excluded from
the before/after comparison. Context includes unaccented pāda words,
vocatives, possible gati, finite neighbors and a possible continuation
within the same half-stanza. The heuristics approximate clause boundaries.
Kāśikā 8.1.28, 30, 35–36, 56–59, 66 and 72 guide retention.
Placement uses gaṇa, stem system, pada and cell. The model was developed
against these examples. The reported agreement is an in-sample diagnostic.

| Measure | Run 18 | Run 19 |
|---|---:|---:|
| Exact out of 9,321 aligned readings | 8,305 | 8,910 |
| Retention disagreements | 822 | 392 |
| Placement disagreements | 194 | 19 |
| Exact Leṭ out of 639 aligned | 545 | 594 |

[Per-token transitions](ACCENT_049_CHANGES.tsv) show 650 original corrections,
366 persistent disagreements and 45 new disagreements. The [411 remaining
errors](ACCENT_049_ERRORS.tsv) include 45 Leṭ retention cases.
[24 unaligned tokens](ACCENT_049_UNALIGNED.tsv) remain outside the denominator.
The model does not infer arbitrary syntax, independent svarita or all
metrical and recitational choices.

`review_vedic_accent` verifies a stanza and DCS token against the requested
morphological path and returns separate predicted and attested derivations.
The audit compares their native tone histories for all 1,016 original
disagreements and the 45 regressions. The attested path never contributes
an automatic correction to the score.

## Native execution

The source tree and isolated wheel gave identical [matrix results](GANA_049_AUDIT.json)
and [root-level counts](GANA_049_ROOT_COVERAGE.tsv). Each ran 354 tests,
343 passing and 11 optional skips. The native matrix completed 441,313 of
1,899,612 requests, up 2,480. The other 1,458,299 include inadmissible
voices and constructions. The reference comparison found 400,354 direct
matches, 26,613 matches through reviewed links, 343 citation checks and
no unexpected differences. Dictionary models and other separately counted
cases do not have that same comparison. The comparator was used offline.

Native output including Vedic selection reaches 3,059 of 3,198 IDs. The
139 without output include 133 open IDs and six earlier exclusions.
2,584 IDs have at least one complete nine-cell kartari row in each
classical category. Explicit iṭ selection for 06.0078 adds one.
The licensed voice may differ across categories.

| Category | IDs with a complete default row |
|---|---:|
| Laṭ, Loṭ, Laṅ, Vidhi-liṅ | 2,662 each |
| Lṛṭ, Lṛṅ, Āśīr-liṅ | 2,638 each |
| Luṭ | 2,637 |
| Liṭ | 2,599 |
| Luṅ | 2,606 |

## Leṭ limits

`let_paradigm` enumerates the nine person-number cells for each requested
pada and system. With both omitted, the 54 entries include empty tuples
where a stem is unavailable. An explicit `LetBase` is scoped to its
(pada, system) key. The model includes the nasal and other Vedic stem
alternatives, simple vocalic perfects and four active stems absent from
the corresponding classical voice licenses.

| System | Complete modeled rows | Forms including alternatives |
|---|---:|---:|
| Present | 3,335 | 47,978 |
| Aorist | 3,217 | 46,358 |
| Perfect | 2,121 | 30,362 |

The [accented grid check](LET_049.json) exercised 172,692 requests on
3,198 IDs. It replayed all 124,698 alternatives in 78,057 populated
cells across 2,706 IDs with pāda-initial accent. All 640 indexed Leṭ
tokens have a matching segmental alternative. This checks inclusion,
not historical validity of every modeled output. Finite verbs with
prefixes supplied separately, derived stems, non-kartari constructions,
unresolved stem choices and free-text accent inference still require work.
