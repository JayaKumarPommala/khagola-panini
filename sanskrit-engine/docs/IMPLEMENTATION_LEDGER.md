# Pāṇini implementation ledger

Checkpoint 2026-12-25, version 0.22.0. Branch `feature/sanskrit-engine`.

## Coverage

The pinned catalogue contains 3,983 sūtras across all eight adhyāyas and
32 pādas. The native engine retains 95 bounded mappings; 3,888 rules
lack a native handler. The optional Vidyut reference path has 877 replayed
rule witnesses, including 828 new relative to the native map and 49
overlapping it. Combined distinct mappings: 923 (23.17%).
3,060 entries lack either mapping. This remains incomplete
Aṣṭādhyāyī execution; reference mappings are not native implementations.

| Metric | Before | Now |
|---|---:|---:|
| Native bounded mappings | 95 | 95 |
| Reference mappings | 0 | 877 |
| Newly mapped IDs (reference only) | 0 | 828 |
| Combined distinct mappings | 95 | 923 |
| Without either mapping | 3,888 | 3,060 |
| Without native handler | 3,888 | 3,888 |

[Per-sūtra ledger](RULE_COVERAGE.tsv) includes separate native and reference
columns. The [reference integration](REFERENCE_BACKEND.md) explains
witness source, reproduction and validation. Of the 828 additional
reference IDs, 689 have a term-changing observed step and 139 an
initial/unchanged-term step. We do not count the latter as proved
transformations, nor any reference mapping as a native handler.

| Area | Status | Evidence and limits |
|---|---|---|
| Sūtra catalogue | Complete for pinned transcription | Checksum-verified text, exact identifiers, versioned SQLite import. Edition variants and commentary collation remain open. |
| Declarative compiler | Partial | Eleven bounded definitions compile from JSON, covering vowel junctions, it-marker deletion, vowel designations and the supported stop rules 8.2.39, 8.4.40 and 8.4.55. Other rules remain procedural or unmapped. See [compiler format](DECLARATIVE_GRAMMAR.md). |
| It markers and grade blocking | Partial | Typed instruction forms apply 1.3.2–1.3.9 with explicit retention, and 1.1.4–1.1.6 block licensed grades in supported contexts. See [marker rules](IT_MARKER_RULES.md). |
| Augment placement | Partial | 1.1.46–47 place licensed ṭit, kit and mit augments. 1.1.64–65 select ṭi and upadhā spans. Nominal genitive and neuter plural paths use the placement engine. See [positions](AUGMENTS.md). |
| Reference execution | Partial, optional | 877 source-matched rule IDs verified through 461 stored requests; 828 new IDs compared with native coverage. Not independent philological proof. |
| Rule execution | Partial | Scoped scheduling, conflict detection, optional branches, insertions and deletions. Rule conditions and precedence require explicit curation. |
| Anuvṛtti and asiddha | Partial | Curated inheritance, versioned precedence, variable-width visibility. General exceptions remain open. |
| Sandhi | Partial | Five bounded vowel rules, external stop voicing and dental-to-palatal assimilation. Other consonant and visarga contexts remain open. |
| Morphology | Partial | Masculine and neuter a-stems, feminine āp-stems, class-1 parasmaipada laṭ for listed roots. Other stems, voices, tenses and derivations remain open. |
| Lexical analysis | Partial | Inverts supplied supported paradigms and retains ambiguity. Unknown lexemes are not inferred. |
| Segmentation | Partial | Bounded search over supplied lexicon and supported external junctions. |
| Kāraka and case | Partial | `karaka.py` maps explicit semantic judgments to roles, handles selected exceptions and causatives, selects ordinary and selected special cases, and realizes inflections. Semantic judgments and exception licensing remain caller-supplied. |
| Technical designations | Partial | `samjna.py` handles bounded laghu/guru, number, pada, aṅga and prātipadika designations. Other contexts remain open. |
| Syntax | Partial | Caller-supplied role frames and agreement, with case decisions connected to sentence roles. General semantic inference remains open. |
| Vedic grammar | Partial | Source-labelled accent annotation only. Vedic rule execution remains open. |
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

141 tests passed with the optional backend installed, including all
877 rule-step checks across 461 replayed witness inputs. Without the
dependency, 137 tests passed and 4 reference tests were skipped.
Existing NSU fixture comparison: 77 literal matches and one documented
citation-form spelling difference. See [benchmark and methodology](REFERENCE_BACKEND.md).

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
