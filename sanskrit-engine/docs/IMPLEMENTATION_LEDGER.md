# Pāṇini implementation ledger

Checkpoint 2026-12-27, version 0.51.0. Branch `feature/sanskrit-engine`.

## Current integration checkpoint

### Run 21 · 0.51.0

[Source decisions](SUPPLEMENT_051.tsv) · [Validation and limits](DERIVATION_COORDINATOR_051.md)

Of the 81 outstanding IDs, **46 gained output**. Two have all ten
classical categories, 37 have nonpresent forms and seven have only
Rigvedic readings. **35 remain open**, plus six earlier exclusions.

* [Native audit](GANA_051_AUDIT.json) · 446,581 completions in 1,899,612
  requests. 3,157 of 3,198 IDs have output including special readings.
  2,638 have a full nine-cell kartari voice for every classical category.
  [New rows](PRINCIPAL_051.tsv) cover 2,655 additional classical cells.
* [Leṭ](LET_051.json) · 82,845 kartari cells plus 14,809 modeled
  nonagentive present-system cells. All 701 indexed forms match segmentally.
  Other systems, sanādi bases and prefix junctions still have restrictions.
* [Accent](ACCENT_051.json) · 96 corrected, no regressions,
  [251 unresolved](ACCENT_051_ERRORS.tsv). The [passage index](CONCORDANCE_051.json)
  retrieves the witnessed accents for all 347 baseline cases separately.
* Source and wheel agree on the full matrix. Each passed 357 tests with
  11 optional reference checks skipped.

### Run 20 · 0.50.0

[Review of all 133 IDs](SUPPLEMENT_050.tsv) · **52 gained native output**.
Twenty-four gained all ten classical categories, two gained four, 22
have Ṛgvedic readings and four have isolated citations. **81 remain open**
under the requested ID. Thirty of these have explicit alternative analyses
tested across 2,700 cells. The other 51 have no selected alternative.

[Native matrix](GANA_050_AUDIT.json) · 443,924 of 1,899,612 requests completed.
Including Vedic selection, 3,111 of 3,198 IDs have output and 87 lack it.
The 87 include six pre-existing exclusions. A full nine-cell kartari row
is available in each classical category for 2,608 IDs.
[Leṭ](LET_050.json) covers 78,912 of 172,692 modeled cells and reproduces
689 indexed readings segmentally. Unrestricted generation remains open.

[Accent](ACCENT_050.json) · **64 of 411 errors fixed without lookup**,
zero regressions, **347 still open**. Unaided exact agreement is
8,974 of 9,321, including 602 of 639 Leṭ readings. Separate
[passage retrieval](CONCORDANCE_050.json) recovered all 411 using
unaccented context. Expanded retrieval reproduced 9,421 readings with
25 unaligned. The [report](DERIVATION_COORDINATOR_050.md) explains
shared witnesses, limits, reproduction and the 11 optional test skips.
Source and installed wheel each passed 351 tests.

### Run 19 · 0.49.0

[All 181 open supplemental IDs](SUPPLEMENT_049.tsv) were reviewed.
**48 gained native output**. Sixteen have full nine-cell kartari rows
in all ten classical categories, 19 have partial paradigms, 11 have
Vedic readings only, and two reuse attested perfect Leṭ branches.
**133 remain open** with reasons by ID. Including Vedic selection,
3,059 of 3,198 IDs have output. Six earlier exclusions account for
the rest of the 139 without a native reading.

The [native matrix](GANA_049_AUDIT.json) returned 441,313 completions
in 1,899,612 requests. The comparator found no unexpected differences.
[Complete classical rows](GANA_049_ROOT_COVERAGE.tsv) cover 2,584 IDs
by default and 2,585 with explicit iṭ selection. The source tree and
isolated wheel produced identical reports. Each passed 343 tests with
11 optional skips.

The [Leṭ grid](LET_049.json) covers 78,057 of 172,692 modeled requests
with 124,698 alternatives. All 640 indexed Leṭ occurrences had a matching
unaccented alternative. The verse index now contains 9,356 readings.
[Automatic accent](ACCENT_049.json) matched 8,910 of 9,321 aligned
Run 18 readings, including 594 of 639 Leṭ cases. [Native comparison](ACCENT_049_CHANGES.tsv)
rechecked all 1,016 prior disagreements. **650 were corrected, 366 persisted
and 45 new disagreements appeared.** [411 remain](ACCENT_049_ERRORS.tsv)
with [24 unaligned](ACCENT_049_UNALIGNED.tsv) outside the score.

Full paradigms, unrestricted Leṭ and general automatic accent remain
open. See the [source and validation report](DERIVATION_COORDINATOR_049.md).

### Earlier checkpoints

Run 18 / 0.48.0 reviewed all [304 open supplemental IDs](SUPPLEMENT_048.tsv).
**121 gained native output**. Of those, 96 gained complete nine-cell kartari
rows across all ten classical categories, one lacks Luṅ and 24 have Vedic
readings only. Two further records are a participial spelling and a noun.
**181 remain open**. Native coverage including Vedic selection is 3,011 of
3,198. The 187 without output include six exclusions across runs.

The [native matrix](GANA_048_AUDIT.json) returned 438,833 completions in
1,899,612 requests. No unexpected differences were found in comparable
cells. [Complete rows](GANA_048_ROOT_COVERAGE.tsv) in all ten classical
categories cover 2,568 IDs by default and 2,569 with explicit iṭ selection.
The source tree and isolated wheel produced identical reports. Each passed
337 tests with 11 optional skips.

The index adds 235 readings, bringing the total to 9,345 checked against
two padapāṭhas. The three Leṭ systems produced 122,178 modeled alternatives.
[Automatic accent](ACCENT_048.json) matched 8,305 of 9,321 aligned tokens
with the morphological analysis supplied, including 545 of 639 Leṭ tokens.
[1,016 disagreements](ACCENT_048_ERRORS.tsv) and [24 unaligned tokens](ACCENT_048_UNALIGNED.tsv)
remain. Unrestricted Leṭ, general accent inference and full paradigms are
open. See the [Run 18 source and validation report](DERIVATION_COORDINATOR_048.md).

Run 17 / 0.47.0 reviewed all [411 supplemental IDs](SUPPLEMENT_047.tsv). **103 gained native output**. 62 gained a complete kartari row in each of the ten classical categories, seven have partial classical rows and 34 have Vedic readings only. Native coverage is 2,890 of 3,198 IDs with verse selection. The 308 without output comprise 304 unresolved entries, three non-root glosses and one excluded Bhvādi reading. [Source decisions and limitations](DERIVATION_COORDINATOR_047.md).

The [native audit](GANA_047_AUDIT.json) counted 430,014 completions and 1,469,598 unsupported or inadmissible requests in the [default matrix](GANA_047_ROOT_COVERAGE.tsv). 2,472 IDs have a complete nine-cell kartari row in all ten classical categories by default. Explicit iṭ selection adds one. Comparable cells had zero unexpected differences. The source tree and isolated wheel produced identical reports. Each ran 343 tests with 332 passes and 11 optional skips.

The Ṛgveda index checks 9,110 accented tokens against two padapāṭha transcriptions, including 632 Leṭ occurrences. The explicit Leṭ model accepts a supplied principal part. Automatic stem and accent inference, unrestricted Vedic syntax and complete coverage of the remaining paradigms are open.

Run 16 / 0.46.0 reviewed the 644 remaining supplemental IDs against Sanskrit sources. **233 gained native output**. There are 182 with all ten classical categories, 50 with partial classical rows and one Vedic-only Laṭ reading. **411 still have no output**. Of those, 407 lack sufficient evidence and four have a non-root gloss or a non-Pāṇinian reading. Native coverage including the Vedic-only ID is 2,787 of 3,198. All 2,229 primary IDs now execute nine kartari cells per classical category in at least one eligible pada, including the explicit Luṭ choice for iṣ. Three middle paradigms are inferred. Leṭ has 87 default selections and 95 explicit source-backed choices with overlap. The optional present-stem model produced 25,254 cells across all primary IDs. Unrestricted Vedic and supplemental coverage remains open.

The default audit attempted 1,899,612 requests with 423,167 completions, 1,476,445 unsupported or inadmissible requests and zero unexpected differences in comparable cells. Explicit stem, Vedic Laṭ and iṭ checks are separate. The checkout and wheel each ran 335 tests with 324 passes and 11 skips. [Run 16 and sources](DERIVATION_COORDINATOR_046.md), [644 decisions](SUPPLEMENT_046.tsv), [per-root ledger](GANA_046_ROOT_COVERAGE.tsv), [audit](GANA_046_AUDIT.json).

Run 15 / 0.45.0 added reusable paths across all ten Gaṇas. Native coverage grew from 121 to 2,554 identities. All 2,104 source-aligned backlog IDs and four variant readings now execute. The supplemental join covers 969 IDs, with 325 producing cited cells and 644 still blocked (103 without citations, 68 without usable whole tokens, 473 needing interpretation). All 2,229 primary IDs have at least one output per classical category across eligible prayogas. Leṭ remains limited to one cell. The 1,899,612-request audit returned 398,229 completions and 1,501,383 unsupported or inadmissible requests. 397,876 primary matches, 343 supplemental matches, nine documented √as alternatives, one separate Vedic witness. Regression comparison uses the same primary data as the offline compiler. 326 tests ran, 315 passed, 11 optional skips, no failures. Full linguistic coverage remains open. [Run 15](DERIVATION_COORDINATOR_045.md), [per-root ledger](GANA_045_ROOT_COVERAGE.tsv), [audit](GANA_045_AUDIT.json).

Run 14 / 0.44.0: identity-specific lexical assessment for all 3,198 roots; 2,225 primary lexical alignments, four primary phonemic conflicts, 969 supplemental identities without matched source IDs. Added 70 native root identities (51 → 121), including restricted athematic exceptions, affix-specific futures and typed Vedic Leṭ. All 1,899,612 native finite cells attempted, 6,784 outputs, 1,892,828 not complete (including inadmissible requests); all 11 lakāra enum values have at least one output. 315 tests, 304 passed, 11 optional skips, no failures. 3,077 roots still lack a native output and existing profiles are partial; full exception closure not achieved. [Run 14](DERIVATION_COORDINATOR_044.md), [source credit](THIRD_PARTY_ASHTADHYAYI.md), [per-root ledger](LEXICAL_044_ROOT_COVERAGE.tsv), [audit](LEXICAL_044_AUDIT.json).

Run 13 / 0.43.0: native Kāla–Lakāra subsystem, all six primary tenses represented across all ten gaṇas, 51 native root identities (previously 19), full root/tense matrix 1,208,844 cells attempted, 2,640 outputs, 1,206,204 not complete (including inadmissible cells). Six-tense Kartari outputs 374 → 2,094. Corrected āṭ/vṛddhi, added affix-specific seṭ/aniṭ/veṭ, qualified middle/passive/impersonal patterns, conditional selection, and persistent four-channel history for new paths. 309 tests, 298 passed, 11 optional skips, zero failures. 3,147 roots still have no native output; no full linguistic coverage claim. [Run 13](DERIVATION_COORDINATOR_043.md), [validation](TENSE_043_VALIDATION.tsv), [per-root audit](TENSE_043_ROOT_COVERAGE.tsv).

Run 12 / 0.42.0: full pinned request inventory (3,198 root identities; 30 excluded gaps; 123 base kṛt, 312 uṇādi, 181 taddhita, 10 samāsa, 11 lakāra enum values). All 1,899,612 finite request cells compiled; 19 native root identities attempted 3,762 Kartari cells, of which 744 completed and 3,018 were unsupported. Expanded qualified nominal, middle and thematic paths, phase-qualified automatic selection with persistent history, and explicit multiword Vedic accent. 301 tests discovered, 290 passed, 11 optional skips, zero failures. No live external reference run; full native realization and unrestricted grammar execution remain open. [Run 12](DERIVATION_COORDINATOR_042.md), [validation](PRAKRIYA_042_VALIDATION.tsv), [per-root coverage](DHATUPATHA_042_COVERAGE.tsv).

Run 11 / 0.41.0: expanded automatic compound, kṛt, taddhita, irregular-root, finite lakāra and explicit accent paths; catalogue-wide candidate discovery and atomic four-channel StateHistory. All ten lakāras have a tested representative realization (liṅ has two sense paths); 80 form checks, 3 accent checks, 11 licenses, 12 negative checks, 6 overlapping stored-reference surface comparisons. 289 tests discovered, 278 passed, 11 optional skips, zero failures. Full unrestricted grammar execution remains open. See [Run 11](DERIVATION_COORDINATOR_041.md) and [validation matrix](PRAKRIYA_041_VALIDATION.tsv).

Run 10 / 0.40.0: automatic typed prakriyā construction, contextual proposal selection, rule-relative historical edits and end-to-end validation for bounded nominal, present-active verb, participant-case and junction paths. 1,223 matrix requests: 1,045 completed and 178 correctly unsupported; 78 source fixture cells (77 exact plus one documented orthographic difference); no mismatches. Full suite: 274 tests discovered, 263 passed, 11 optional skips, zero failures. The 3,983-ID integration inventory is unchanged; full autonomous selection and historical validation for all sūtras are not established. See [Run 10](DERIVATION_COORDINATOR_040.md) and [validation matrix](PRAKRIYA_040_VALIDATION.tsv).

Run 9 / 0.39.0: all 49 outstanding IDs now have reader-bound instruction operators. 3,881 state-stage IDs, 53 scope owners, 49 instruction operators, 0 query-only IDs; total 3,983. 261 tests, 250 passed, 11 optional skips. [Run 9](DERIVATION_COORDINATOR_039.md), [49-ID closure ledger](RUN039_INSTRUCTION_OPERATORS.tsv), [zero-item integration backlog](RUN039_PENDING.tsv). This closes the explicit-context integration inventory only, not autonomous or independently authenticated full grammar execution.

Run 8 / 0.38.0: 44 more bounded local state adapters, 3,881 stage IDs, 53 scope owners, 49 query-only IDs. 253 tests discovered, 242 passed, 11 optional skips. See [Run 8](DERIVATION_COORDINATOR_038.md) and [exact pending IDs](RUN038_PENDING.tsv).

Run 7 / 0.37.0: 143 additional specialized state adapters (121 participant/nominal decisions, 22 coordinate operations) and 53 source-bound plan scope guards. 3,837 stage adapters, 53 scope owners and 93 typed queries. 246 tests discovered, 235 passed, 11 optional skips. See [Run 7](DERIVATION_COORDINATOR_037.md).

Run 6 / 0.36.0: all 3,983 IDs have registered endpoints (4,107 definitions), including 14 new state projections and 289 typed-query-only adapters. See [Run 6](DERIVATION_COORDINATOR_036.md) and [replay audit](SPECIALIZED_ADAPTER_AUDIT.tsv). No native mapping or source research was repeated.

Run 5 / 0.35.0: 3,680 of 3,983 existing mapped IDs registered with the stage coordinator, 3,804 guarded definitions; 303 specialized adapters pending. All 3,680 dispatch contracts tested. 236 tests discovered, 225 passed, 11 optional skips. See [coordinator notes](DERIVATION_COORDINATOR_035.md) and [exact integration ledger](COORDINATOR_COVERAGE.tsv). Dispatch coverage is not end-to-end derivation coverage.

## Current native promotion

Run 4 added the last 539 bounded local mappings, 6.4.112–8.4.65. 220 tests discovered, 209 passed, 11 optional-backend skips, zero failures. See [run 4 notes](NATIVE_REFERENCE_PROMOTION_034.md). All 3,983 IDs now have a native mapping; complete derivational execution remains pending.

Run 3 added 500 bounded local proposals, 5.2.33–6.4.111, plus 34 variants. 217 tests discovered, 206 passed, 11 optional-backend skips, zero failures. See [run 3 notes](NATIVE_REFERENCE_PROMOTION_033.md).

Run 2 added 500 bounded local proposals, 3.3.50–5.2.32, plus 90 variants. 214 tests discovered, 203 passed, 11 optional-backend skips, zero failures. See [run 2 notes](NATIVE_REFERENCE_PROMOTION_032.md).

Run 1 added 500 bounded local proposal definitions from the frozen research backlog, 1.1.11–3.3.49. 209 tests discovered, 198 passed, 11 optional-backend skips, zero failures. See [run 1 implementation notes](NATIVE_REFERENCE_PROMOTION_031.md), [per-rule coverage](RULE_COVERAGE.tsv), [remaining native backlog](NATIVE_PENDING.tsv). Combined mapping was already complete; only native coverage changes.

## Coverage

The pinned catalogue contains 3,983 sūtras across eight adhyāyas and
32 pādas. Native bounded mappings: 3,983 (0 lack native mappings).
Reference witnesses: 2,088 (877 Python, 834 tagged Rust, 273 current
Rust, 104 typed PaniniVM). Native/reference overlap: 2,088. The union is
**3,983 unique IDs (100%)**, leaving **zero** without either mapping.
Full execution and independent textual authentication remain incomplete.

| Checkpoint | Newly mapped distinct IDs | Combined mappings | Pending |
|---|---:|---:|---:|
| 0.21.0 | — | 95 | 3,888 |
| 0.22.0 | 828 | 923 | 3,060 |
| 0.23.0 | 834 | 1,757 | 2,226 |
| 0.24.0 | 273 | 2,030 | 1,953 |
| 0.25.0 | 231 | 2,261 | 1,722 |
| 0.26.0 | 569 | 2,830 | 1,153 |
| 0.27.0 | 525 | 3,355 | 628 |
| 0.28.0 | 371 | 3,726 | 257 |
| 0.29.0 | 185 | 3,911 | 72 |
| 0.30.0 | 72 | 3,983 | 0 |

The historical 0.30 checkpoint mapped the final 72 IDs: 59 explicit contextual proposals
and 13 typed grammatical reasoning operations. All 72 passed their
bounded evidence checks. Reference coverage remains unchanged.
The mapping milestone is complete, not full native rule execution.
See [0.30 execution and benchmark report](NATIVE_CONTEXT_PROPOSALS_030.md),
[per-sūtra ledger](RULE_COVERAGE.tsv), and
[remaining-rule audit](REMAINING_RULES.tsv).

| Area | Status | Evidence and limits |
|---|---|---|
| Sūtra catalogue | Complete for pinned transcription | Checksum-verified text, exact identifiers, versioned SQLite import. Edition variants and commentary collation remain open. |
| Declarative compiler | Partial | Eleven bounded definitions compile from JSON, covering vowel junctions, it-marker deletion, vowel designations and the supported stop rules 8.2.39, 8.4.40 and 8.4.55. Other rules remain procedural or reference-only. See [compiler format](DECLARATIVE_GRAMMAR.md). |
| It markers and grade blocking | Partial | Typed instruction forms apply 1.3.2–1.3.9 with explicit retention, and 1.1.4–1.1.6 block licensed grades in supported contexts. See [marker rules](IT_MARKER_RULES.md). |
| Augment placement | Partial | 1.1.46–47 place licensed ṭit, kit and mit augments. 1.1.64–65 select ṭi and upadhā spans. Nominal genitive and neuter plural paths use the placement engine. See [positions](AUGMENTS.md). |
| Reference execution | Partial, optional | 1,984 Vidyut rule IDs through 1,396 stored requests plus 104 PaniniVM typed test witnesses. Four interfaces separately labeled; no native-handler inflation. |
| Context proposals | Partial | 1,072 bounded operations across versions 0.27–0.30 for verbal affixes, case/voice, compound features, repetition, accent, pluta, phoneme substitution and vowel grading; explicit context only. |
| Rule execution | Partial | Scoped scheduling, conflict detection, optional branches, insertions and deletions. Rule conditions and precedence require explicit curation. |
| Anuvṛtti and asiddha | Partial | Curated inheritance, 35 explicit commentary-located scope ranges and 18 source-listed scope instructions, versioned precedence, variable-width visibility and bounded asiddhavat policy. General exceptions remain open. |
| Sandhi | Partial | Five bounded vowel rules, external stop voicing and dental-to-palatal assimilation. Other consonant and visarga contexts remain open. |
| Affix prescriptions | Partial | 390 explicit-context affix conditions, including selection, prohibition, elision and substitution. No general derivation composition or inference. |
| Morphology | Partial | Masculine and neuter a-stems, feminine āp-stems, class-1 parasmaipada laṭ for listed roots. Other stems, voices, tenses and derivations remain open. |
| Lexical analysis | Partial | Inverts supplied supported paradigms and retains ambiguity. Unknown lexemes are not inferred. |
| Segmentation | Partial | Bounded search over supplied lexicon and supported external junctions. |
| Kāraka and case | Partial | `karaka.py` maps explicit semantic judgments to roles, handles selected exceptions and causatives, selects ordinary and selected special cases, and realizes inflections. New contextual role, particle, case and genitive-prohibition predicates cover explicitly supplied lexical/semantic conditions. Semantic judgments and exception licensing remain caller-supplied. |
| Technical designations | Partial | `samjna.py` handles bounded laghu/guru, number, pada, aṅga and prātipadika designations. New metarule operations cover supported instruction cases, sound classes, lopa labels, substitutions and designations. Other contexts remain open. |
| Syntax | Partial | Caller-supplied role frames and agreement, with case decisions connected to sentence roles. General semantic inference remains open. |
| Vedic grammar | Partial | Native source-labelled accent annotation and 179 bounded compound-accent proposals. Optional Rust references can use explicit chāndasa and svara flags; general Vedic execution remains open. |
| Corpus | Partial | Versioned rules and traces, frozen used versions, SQLite FTS5. External v3.1 compatibility remains unverified. |
| Textual validation | Partial | Digital transcription pinned. Independent manuscript and commentary review remains open. |

## Verification

Run from `sanskrit-engine/`.

```sh
python3 -m unittest discover -s tests -q
python3 -m sanskrit_engine.catalogue coverage
python3 -m sanskrit_engine.catalogue coverage --all > docs/RULE_COVERAGE.tsv
python3 -m sanskrit_engine.catalogue get 1.1.1
python3 -m sanskrit_engine.catalogue install /tmp/panini.sqlite
```

205 local tests passed with all four reference interfaces configured; the final 59 contextual rows have 118 contrasts, and 13 new grammatical reasoning functions have direct assertions. See [0.30 report](NATIVE_CONTEXT_PROPOSALS_030.md).

At 0.29.0, 190 local tests passed with all four reference interfaces configured. The 158 new contextual rows have 316 positive/negative rule-context checks; all 18 scope membership sets are checked and all nine metarules have direct contrasts. See [0.29 report](NATIVE_CONTEXT_PROPOSALS_029.md).

At 0.28.0, 185 local tests passed with all four reference interfaces configured. The 330 new contextual rows have 660 positive/negative rule-context checks; all 35 ranges have boundary checks and all six metarules have direct contrasts. See [0.28 report](NATIVE_CONTEXT_PROPOSALS_028.md).

At 0.26.0, 176 local tests passed with all four reference interfaces configured. The new 569 rows have 1,138 positive/negative execution checks. Native proposal benchmarks are documented in [the extension report](NATIVE_ACCENT_AFFIX_026.md).

At 0.25.0, 170 local tests passed with all four reference interfaces configured. The new upstream PaniniVM targeted suites comprise 375 and 563 tests, each independently run twice with all tests passing. The bundled witness set also passes the live replay test.

At 0.24.0, 151 local tests passed with the three Vidyut reference interfaces configured.
The newest pinned upstream Rust integration suite passed 3,456 tests,
zero failures, 118 ignored. Its captured test traces and targeted
surveys produced all 273 new replay-confirmed IDs. Full combined
verification of 1,396 requests and 1,984 rule records took a median
341.86 ms (five repeats). See [current reference report](CURRENT_REFERENCE_BACKEND.md).
Full validation requires both configured Rust executables, Python
Vidyut 0.4.0, and the configured pinned JVM launcher; each interface can be verified independently.

The previous native release passed 133 tests. The shared compiler also has tests for validation, context, insertion, deletion, conflicts, optional choices, marker removal, designations and stop conversion and staged stop assimilation. The declarative vowel scheduler is compared against the
existing implementation for 432 context/vowel combinations. Feminine
paradigm fixtures cover 24 case/number cells. These are software checks,
including internal consistency checks, and do not authenticate every rule.

A version 0.21.0 wheel was built and inspected. A local benchmark run
used Python 3.12.16 on Linux x86_64 with 10,000 iterations and five
repeats. Median times were 14,628 ns per call for the reference vowel join,
54,996 ns for the compiled vowel junction and 92,130 ns for the compiled
stop chain. The compiled vowel path was about 3.8 times slower in this run.
This compiler implementation improves rule-definition reuse and validation,
and has not shown a performance gain. Reproduce the measurement with
python3 benchmarks/bench_grammar_vm.py --iterations 10000 --repeats 5.

## Source

The classical sūtra text is transcribed from
[sanskrit/ashtadhyayi, data/sutrANi.tsv](https://github.com/sanskrit/ashtadhyayi/blob/5c9491ee9f30ebc263ef405e30194688aa532085/data/sutrANi.tsv)
at revision `5c9491ee9f30ebc263ef405e30194688aa532085`.
SHA-256 `4e1cbc419a7e83278bcf8ecc5babbb0a85e6ed842ace09920b8cda4f0c8cc74e`.
The bundled file preserves the transcription, including its spelling and
spacing. This is a digital witness. It is not a critical edition.

The upstream project describes its material as curated Sanskrit data.
No modern commentary translation is included here. Consult the
[upstream project](https://github.com/sanskrit/ashtadhyayi) for editorial
history and corrections.

## Examples

```python
from sanskrit_engine import inflect_ap, join_stops
from sanskrit_engine.lexicon import Lexeme, Lexicon
from sanskrit_engine.segmenter import segment

assert inflect_ap("latā","dative","singular").output == "latāyai"
assert join_stops("tat","ca",pada_boundary=True,samhita=True).output == "tacca"
lex = Lexicon([Lexeme("deva","masculine-a","caller lexicon")])
analyses = lex.analyze("deva")
```

## Completion gate

Each additional sūtra needs a documented interpretation, explicit scope,
exceptions and precedence, positive and negative fixtures, and independent
textual review. The catalogue alone supplies none of these. Record each
new handler and its evidence in the per-sūtra map. Full grammatical
coverage cannot be claimed until these gates are met.


## Kāraka example

```python
from sanskrit_engine.karaka import Fact, designate, select_case, realize
from sanskrit_engine.lexicon import Lexeme
role = designate([Fact("independent_doer","explicit agent in passive")])[0]
case = select_case(role.role, expressed=False, construction="ordinary",
                   evidence="passive agent")
forms = realize(Lexeme("rāma","masculine-a","caller lexicon"),case,"singular")
assert forms[0][2].output == "rāmeṇa"
```

`bridge.save_role_analysis` persists a selected designation, case decision
and inflection trace. The source judgments remain explicit inputs.

## References for this checkpoint

- [Kāśikāvṛtti and other commentaries, 2.3](https://www.ashtadhyayi.com/kashika/8)
- [S. C. Vasu, 1.4](https://ashtadhyayi.com/vasu_english/5)
- [1.4.52](https://ashtadhyayi.com/sutraani/1/4/52) and
  [1.4.55](https://ashtadhyayi.com/sutraani/1/4/55)
- [2.3.12](https://ashtadhyayi.com/sutraani/2/3/12) and
  [2.3.23](https://ashtadhyayi.com/sutraani/2/3/23)
- [1.4.11](https://ashtadhyayi.com/sutraani/1/4/11)

These references support the bounded interpretations. Independent review of
all examples and exceptions remains open.
