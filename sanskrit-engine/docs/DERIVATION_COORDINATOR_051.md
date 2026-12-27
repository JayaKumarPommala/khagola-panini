# Run 21 · Classical paradigms, Vedic Leṭ and clause accent

27 December 2026 · 0.51.0 · `feature/sanskrit-engine`

## What changed

The [81-ID register](SUPPLEMENT_051.tsv) separates usable readings from
the question of whether the original class and voice are established.
None of the unverified present stems is replaced by the present of another Gaṇa.

| Disposition | IDs | Evidence boundary |
|---|---:|---|
| All ten classical categories | 2 | Middle saṃśyai and bhlāś |
| Six nonpresent categories | 35 | Class-specific present system still open |
| Five nonpresent categories | 1 | kṣubh lacks a unique aorist |
| Two nonpresent categories | 1 | śrā retains only perfect and aorist |
| Ṛgvedic readings only | 7 | Specific morphological readings |
| No output under this ID | 35 | Reasons and alternate analyses retained |

The register lists exact headword candidates from the primary inventory
and the Sanskrit dictionaries' verb indexes. Nineteen of the 35 open IDs
have such candidates. A hit may differ in meaning, voice, spelling or class.
The other 16 lack an exact hit in these indexes. This does not establish
absence from Sanskrit literature. Six older exclusions remain outside the 81.

### How the lexical choices work

* The 32 entries in [sources_051.tsv](../sanskrit_engine/data/sources_051.tsv)
  identify a specific Dhātupāṭha reading, voice and selected Sanskrit gloss.
  Transfer is limited to listed branches and uses the source's resolved
  principal parts. This is a modeling decision about shared lexemes.
  For example, hā in त्यागे takes 03.0009 rather than the motion sense
  03.0008. The two कम्पने entries agree for the middle of dhū.
  For सञ्चलने, 04.0154 and 09.0055 disagree on akṣubhat and akṣobhīt.
  For पाके, 01.0922 and 02.0048 give competing śrā futures.
  The middle jūr branch reuses the separately reviewed 04.2044 analysis
  under MW 80005. This does not license a class 6 present.
* Vācaspatyam 37159 explicitly distinguishes भ्लाश्यते and भ्लाशते.
  The former supports 04.2051. For 01.2029 the model combines the
  prefixed MW reading with the middle श्यायते in Vācaspatyam 44144
  and DP 01.1118. The augment follows sam, yielding समश्यास्त.
  The prefix analysis is inferred. The dictionary cites the bare form.
* Vācaspatyam 20755, 20761, 21638 and 21639 distinguish जर्च्,
  जर्छ्, झर्च्, झर्छ् and जर्झ्. The register preserves the individual
  SLP1 spellings. Entry 42795 supplies the middle aorist of vrīḍ.
  Entry 10974 distinguishes simple olaṇḍ from the causative branch.
  Their nonpresent paradigms are modeled from the selected lexical branches.
  Kāśikā 7.4.57 explicitly treats मोक्षते under intransitive muc with
  san. It cannot establish a separate simple 01.2449.
* The new [Ṛgvedic entries](../sanskrit_engine/data/rigveda_051.tsv)
  contain 44 readings over 35 DCS tokens, including a perfect optative
  of dhū under an ID that also gained nonpresent forms. RV 1.58.1
  separates ni and tundate under tud. RV 1.147.4 supplies the middle
  precative mṛkṣīṣṭa. The pi and pī entries share witnesses under pyā.
  The contextual index does not discriminate those two headwords.
  DCS treats ṛñjate as singular. It cannot independently verify the
  proposed plural under 07.2001.

The [295 new rows](PRINCIPAL_051.tsv) yield 2,655 native classical
cells with history and planning checks. Each listed third singular is
**generated**. A Sanskrit lexical anchor does not attest every person
and number. The 30 previously partial entries with new perfect or
aorist models include 28 that now span all ten categories. These
continuations use inherited lexical evidence and explicit stem choices.
They still need independent comparison with full Sanskrit paradigms.

## Native coverage

The [matrix](GANA_051_AUDIT.json) and [per-ID register](GANA_051_ROOT_COVERAGE.tsv)
cover 3,198 IDs and 1,899,612 requests. Native execution completed 446,581,
up from 443,924. The other 1,453,031 include both grammatical exclusions
and missing implementations. The Cartesian product includes disallowed
voices, prayogas and non-third-singular bhāve requests.

| Classical category | IDs with at least one complete nine-cell kartari voice |
|---|---:|
| Laṭ | 2,690 |
| Loṭ | 2,690 |
| Laṅ | 2,690 |
| VidhiLiṅ | 2,690 |
| Lṛṭ | 2,700 |
| Lṛṅ | 2,700 |
| Luṭ | 2,699 |
| ĀśīrLiṅ | 2,700 |
| Liṭ | 2,685 |
| Luṅ | 2,682 |

Across all ten categories, 2,638 IDs meet this nine-cell criterion,
up from 2,608. The voice may differ by category. The looser count of
2,639 needs just one output per category. There are 3,081 IDs with
default output and 3,157 including special readings. Forty-one have none.
No differences were found in the comparisons performed. Of the completed
requests, 400,354 directly matched the pinned forms and 29,574 matched
an aligned primary ID. See the other comparison buckets for models,
prefixed transformations, citations and reviewed exceptions.

The new `lakara_paradigm` API preserves unsupported slots. An opt-in
thematic model supplies 10,920 further present-system cells from isolated
third singulars. These count separately and cannot establish iṭ,
an aorist type or a perfect stem.

## Leṭ

[Native replay](LET_051.json) checks every returned accent history and
surface. The three systems are present, aorist and perfect.

| Prayoga | Requests | Nonempty cells | Variant forms |
|---|---:|---:|---:|
| Kartari | 172,692 | 82,845 | 132,278 |
| Karmaṇi | 42,471 | 14,157 | 23,595 |
| Bhāve | 1,956 | 652 | 1,304 |

Kartari produced models for 3,090 IDs. All 701 indexed Leṭ readings
matched segmentally. A cited thematic present can supply a modeled base.
For the other two prayogas only the present system is automatic, using
the licensed yak stem under 3.1.67. An explicit Lat-system request can
also run through the single-result planner. The enumerator requires
a sourced principal part for other nonagentive systems. A derived
kartari sanādi base must be supplied explicitly. Its derivation is not
inferred. Prefix junction and source restrictions remain. A missing
cell is not proof that a form is ungrammatical.

## Accent

The [comparison](ACCENT_051.json) keeps the Run 20 population and
morphology fixed. The [transition register](ACCENT_051_CHANGES.tsv)
accounts for all 347 previous disagreements. Clause segmentation,
relative dependencies, vocatives, parallel predicates and paired
indefinites improved the exact count from 8,974 to **9,070 of 9,321**
(97.31%). There were 96 corrections, zero regressions and
[251 remaining disagreements](ACCENT_051_ERRORS.tsv), comprising
245 retention errors and six placements. Leṭ has 612 exact out of 639.
Twenty-four older readings still lack aligned contexts.

The audit uses unaccented DCS dependencies for 9,249 cases and falls
back to the earlier context analysis for 72. No verse ID or tone enters
the predictive rule. The segmentation choices were developed on this
corpus, so this is an in-sample diagnostic. A repeated formula may
contribute several cases. Even the same grammatical cell can bear
different accents, as with indhate. The heuristic contrast and dependent
clause labels represent syntactic hypotheses. See Kāśikā 8.1.18, 28,
65, 66 and 72 for the underlying scope, paired eka/anya and vocative rules.

`derive_vedic_passage` first tries an agreeing indexed passage using
the preceding pāda and both unaccented surroundings. It reports
`padapatha`, `inferred` or `unsupported`. All 347 earlier disagreements
recover their witnessed tones by this route. Retrieval already existed
in Run 20 and contributes **zero** to the blind improvement.
The [expanded concordance](CONCORDANCE_051.json) matches 9,465 of 9,490
readings, leaving 25 unaligned. The expanded set and fixed scoring set
have different denominators.

## Reproduction

Use the [Run 16 Sanskrit inputs](DERIVATION_COORDINATOR_046.md),
[Run 20 corpus instructions](DERIVATION_COORDINATOR_050.md) and
[Run 15 reference directory](DERIVATION_COORDINATOR_045.md).
For UD use the directory of parsed hymns from
[Oliver Hellwig's DCS revision 8aeed5a1](https://github.com/OliverHellwig/sanskrit/tree/8aeed5a1343d0e48b64eb32af8c00e8c6eb29359/dcs/data/conllu/files/Ṛgveda)
or a tab-separated projection of occurrence ID, part of speech, relation,
head occurrence ID, lemma and case. The latter was used here.
The runtime has no dependency on the development corpora.

```sh
export PYTHONPATH=.
python tools/build_rigveda_051.py verbs.csv pada.tsv swara.xml sanskrit_engine/data/rigveda_051.tsv
python tools/audit_accent_050.py --build padas.tsv verbs.csv annotations.tsv sanskrit_engine/data/contexts_050.tsv
python tools/check_sources_051.py SRC docs
python tools/audit_accent_051.py padas.tsv verbs.csv annotations.tsv docs/ACCENT_050_ERRORS.tsv docs UD
python tools/check_concordance_050.py padas.tsv verbs.csv annotations.tsv docs/CONCORDANCE_051.json
python tools/check_let_051.py docs/LET_051.json
python tools/audit_gana_051.py --out docs --reference REFS
python -m unittest discover -s tests
```

Source and installed wheel produced byte-identical native matrix,
coverage, source register, generated principal parts, accent and Leṭ
reports. Each test run had 357 passes and 11 skipped optional JVM,
Vidyut and Rust reference checks.
