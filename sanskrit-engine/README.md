# Sanskrit engine

An executable, bounded Sanskrit grammar prototype based on Pāṇini's
Aṣṭādhyāyī. Python 3.10+ and the standard library suffice for native execution.
An optional pinned reference backend provides wider traced derivations.

## Run

From this directory

```sh
python3 -m sanskrit_engine join deva indra
python3 -m sanskrit_engine join देव इन्द्र --script devanagari
python3 -m sanskrit_engine join ने अन --script devanagari --boundary internal
python3 -m sanskrit_engine inflect देव locative plural --script devanagari
python3 -m sanskrit_engine conjugate पठ् prathama plural --script devanagari
python3 -m sanskrit_engine rules
python3 -m unittest discover -s tests -v
```

The inflection and conjugation commands return IAST derivation traces even when the
requested output is Devanāgarī.

Optional installation with `python3 -m pip install .` provides the
`sanskrit-engine` command.

## Implemented scope

| Operation | Coverage |
|---|---|
| Phonology | Word-local IAST and Devanāgarī conversion for the listed sounds |
| Vowel sandhi | 6.1.77, 6.1.87, 6.1.88, 6.1.101 at one supplied boundary; 6.1.78 at explicitly internal boundaries |
| Nominals | Traced suP derivations for seven listed masculine a-stems; nominative, accusative and vocative also accept caller-declared regular a-stems |
| Verbs | Traced present active derivations for paṭh, likh, vad, cal, bhū, nī, ji |
| Māheśvara lists | Fourteen rows, explicit marker occurrences, payload expansion |
| Designation | Limited guṇa/vṛddhi classification and externally licensed grades |
| Rule execution | Guarded proposals, explicit override policies, visibility and option callbacks, trace, cycle and step limits |

The caller supplies segmentation and grammatical context. Sandhi does not
infer saṃhitā or lexical eligibility. Use `--protected` for a boundary already
determined to be protected. Unsupported junctions return an explicit status
and no proposed output. The CLI exits with status 1 for unsupported or
blocked junctions and 2 for invalid arguments.

The nominal module traces suP selection, marker handling, substitutions,
augments and selected sound changes in the supported domain. The verb module
executes a bounded sequence of tiṅ selection, śap insertion, it marking
and deletion, selected substitutions, vowel operations and pause visarga.
It covers only the listed roots and present active forms. Extended nominal
stems are deva, gaja, loka, bāla, aśva, megha, rāma. The caller must establish
class and gender. A stem-shape check alone cannot establish eligibility.

## Execution model

`engine.py` accepts explicitly supplied proposals and a scoped override
policy. It rejects unresolved overlaps and cyclic precedence. Optional rules
require an explicit choice. A visibility predicate can suppress proposals.
The sandhi module uses this infrastructure for its local conflict between
6.1.101 and 6.1.77. General Sanskrit visibility, inheritance and precedence
have yet to be encoded and authenticated.

```python
from sanskrit_engine import join, inflect, conjugate, expand
assert join("deva", "indra").output == "devendra"
assert inflect("deva", "locative", "plural").output == "deveṣu"
assert conjugate("paṭh", "prathama", "plural").output == "paṭhanti"
assert expand("i", "K").sounds == ("i", "u", "ṛ", "ḷ")
```

The [declarative compiler](docs/DECLARATIVE_GRAMMAR.md) loads bounded rule definitions from JSON. Validate them with `python3 -m sanskrit_engine.grammar_vm`.

## Source indexing

The SQLite source index preserves UTF-8 witnesses and exposes phoneme
class queries. The input adapter connects bounded ITRANS and Devanāgarī
segments to the vowel-junction engine. See [source indexing](docs/TEXT_INDEX.md)
for commands and limitations.

## Limits

The complete Aṣṭādhyāyī is not executable. Vedic accents, consonant and
visarga sandhi, general morphology, syntactic and semantic conditions,
anuvṛtti, rule-relative asiddha visibility and general conflict resolution
remain open. Māheśvara expansion returns list payload without automatic
savarṇa extension. Vowel junctions involving ḷ are excluded. External ec
junctions are excluded. The caller must establish exceptions and context.

See [source notes](docs/SOURCES.md) and [coverage](docs/COVERAGE.md).

## Status ledger

Track implementation, verification and next milestones in [ENGINE_LEDGER.md](docs/ENGINE_LEDGER.md).

## Version 0.14.0

See the [implementation ledger](docs/IMPLEMENTATION_LEDGER.md) for the new
corpus store, scheduling, variable-width visibility, bounded sentence analysis,
neuter inflection, accent annotations and FTS5 search. The complete grammar
and independent textual validation remain open.

## Version 0.15.0

External stop junctions and rule alternatives are available through the
Python API.

```python
from sanskrit_engine import join_stops
assert join_stops("tat", "ca", pada_boundary=True, samhita=True).output == "tacca"
```

See the [implementation ledger](docs/IMPLEMENTATION_LEDGER.md) for
scope, evidence and remaining limitations.

## Version 0.16.0

The engine includes a pinned 3,983-entry sūtra catalogue, a per-rule
coverage ledger, feminine āp-stem inflection, lexical analysis and bounded
segmentation. The complete grammar remains unimplemented.

See [implementation ledger](docs/IMPLEMENTATION_LEDGER.md) and
[per-sūtra coverage](docs/RULE_COVERAGE.tsv).

```sh
python3 -m sanskrit_engine.catalogue get 1.1.1
python3 -m sanskrit_engine.catalogue coverage
```

## Version 0.17.0

Bounded kāraka designation, case selection and technical designations are
available in `karaka.py` and `samjna.py`. Semantic facts and construction
licensing must be supplied explicitly. See the [implementation ledger](docs/IMPLEMENTATION_LEDGER.md)
and [per-sūtra ledger](docs/RULE_COVERAGE.tsv).

## It markers and grade blocking

Typed instruction forms retain marker information for subsequent rules.
See [it marker rules](docs/IT_MARKER_RULES.md) for supported conditions
and interpretations.

    from sanskrit_engine.it_rules import Upadesa, identify
    from sanskrit_engine.phonology import parse
    from sanskrit_engine.designations import grade_before

    suffix = Upadesa(parse("kta"), "pratyaya")
    assert identify(suffix).markers[0].sound == "k"
    decision = grade_before("ī", "guna", suffix, license_rule="7.3.84")
    assert decision.status == "blocked" and decision.rule == "1.1.5"

## Augments and positions

[Augment placement](docs/AUGMENTS.md) describes the supported ṭit, kit and
mit placements, along with the ṭi and upadhā selectors.

## Version 0.22.0 — first reference-mapping milestone (historical)

95 native bounded handler mappings plus 877 independently replayable
Vidyut reference rule witnesses, with 49 IDs in both sets: 923 unique
mapped IDs out of 3,983. 828 newly mapped reference IDs, including 689
showing an observable term change. 3,060 have neither mapping; 3,888
still lack native handlers. Reference execution is explicit and optional.

```sh
python -m pip install '.[reference]'
python -m sanskrit_engine.reference_backend verify --backend python
python -m sanskrit_engine.reference_backend rule 3.1.68
```

See [reference backend](docs/REFERENCE_BACKEND.md) for sources, replay,
benchmarks, and limitations. No claim of full Aṣṭādhyāyī execution.

## Version 0.23.0 — second large mapping run

834 additional distinct source-matched rule IDs through the optional
typed Rust Vidyut interface. All 834 replayed, including 707 with
visible term-list changes. Combined **1,757 / 3,983 (44.11%)**, with
2,226 IDs lacking either mapping. The 95 native mappings are unchanged.
The two reference interfaces now have 1,711 rule witnesses
across 1,174 requests, including 49 native overlaps.
146 local tests passed, and 3,096 upstream tests passed.

Read the [Rust reference setup and evidence](docs/RUST_REFERENCE_BACKEND.md)
and [remaining-rule audit](docs/REMAINING_RULES.tsv). Full verification uses
a locally built, pinned Rust replay executable in addition to the optional
Python reference wheel; no automatic fallback or native-handler claim.


## Version 0.24.0 — current Rust reference revision

273 further unique IDs replayed (228 exact-text, 45 explicitly collated
orthographic variants), giving **2,030 / 3,983 (50.97%)** combined
coverage. 1,953 remain pending; native bounded coverage stays at 95.
151 local tests passed. The 500-ID target was not met in this batch.
The new protocol-2 bridge is opt-in and separate from the tagged Rust
and Python backends. See [current reference report](docs/CURRENT_REFERENCE_BACKEND.md).


## Version 0.25.0 — metarules, contextual grammar and typed reference execution

127 newly mapped native IDs and 104 previously unmapped source-aligned
PaniniVM reference IDs produce **2,261 / 3,983 (56.77%)** combined
coverage, with 1,722 pending. Native bounded coverage is 222, reference
coverage 2,088, with 49 overlaps. The 500-ID target was not met. The new
contextual operations require explicit semantic/morphological facts;
the fourth reference interface replays pinned upstream JUnit tests
rather than accepting arbitrary generation requests.

See [implementation ledger](docs/IMPLEMENTATION_LEDGER.md),
[native evidence](sanskrit_engine/data/native_extension_025.tsv),
[PaniniVM reference setup and evidence](docs/PANINI_VM_REFERENCE.md),
and [per-sūtra ledger](docs/RULE_COVERAGE.tsv).


## Version 0.26.0 — native affix and compound-accent operations

569 new native bounded IDs (390 affix, 179 compound accent), meeting the
500-ID target. Combined **2,830 / 3,983 (71.05%)**, with 1,153 pending.
Native bounded mappings: 791; reference witnesses: 2,088; overlap: 49.
176 local tests passed with all four reference interfaces configured.
See [native extension report and benchmark](docs/NATIVE_ACCENT_AFFIX_026.md),
[per-rule source evidence](sanskrit_engine/data/native_extension_026.tsv),
and [implementation ledger](docs/IMPLEMENTATION_LEDGER.md). Full arbitrary
grammatical derivation and independent textual authentication remain open.


## Version 0.27.0 — typed native contextual proposals

525 new native bounded IDs across chapters 1–5 and 8, meeting the
500-ID target. Combined **3,355 / 3,983 (84.23%)**, with 628 pending.
Native bounded mappings: 1,316; reference witnesses: 2,088; overlap: 49.
180 local tests passed with all four reference interfaces configured.
See [native context proposal report and benchmark](docs/NATIVE_CONTEXT_PROPOSALS_027.md),
[rule-level source/fixture evidence](sanskrit_engine/data/context_proposals_027.tsv)
and [implementation ledger](docs/IMPLEMENTATION_LEDGER.md). Full arbitrary
derivation and independent textual authentication remain open.

## Version 0.28.0 — phonology, explicit scope and metarules

371 new native bounded IDs; combined **3,726 / 3,983 (93.55%)**, with
257 pending. Native bounded mappings: 1,687; reference witnesses: 2,088;
overlap: 49. 185 local tests passed with all four reference interfaces
configured. This run misses the 500-ID target rather than counting
unsupported candidates. See [execution and benchmark report](docs/NATIVE_CONTEXT_PROPOSALS_028.md),
[context source/fixture table](sanskrit_engine/data/context_proposals_028.tsv),
[scope source table](sanskrit_engine/data/scope_bindings_028.tsv),
[metarule source table](sanskrit_engine/data/meta_028.tsv),
and [implementation ledger](docs/IMPLEMENTATION_LEDGER.md).
Full arbitrary derivation and independent textual authentication remain open.


## Version 0.29.0 — final-stage bounded mapping

185 new native IDs; combined **3,911 / 3,983 (98.19%)**, with 72 pending.
Native bounded mappings: 1,872; reference witnesses: 2,088; overlap: 49.
190 tests passed with all four reference interfaces configured. The
previous checkpoint had only 257 unmapped IDs, so 500 new IDs is not
possible in this run. See [execution and benchmark report](docs/NATIVE_CONTEXT_PROPOSALS_029.md),
[per-sūtra ledger](docs/RULE_COVERAGE.tsv), [remaining-rule audit](docs/REMAINING_RULES.tsv),
and [implementation ledger](docs/IMPLEMENTATION_LEDGER.md). Full native
derivation and independent textual authentication remain incomplete.


## Version 0.30.0 — catalogue mapping milestone complete

The final 72 previously unmapped IDs have bounded native handlers:
59 contextual proposals and 13 grammatical reasoning operations.
**3,983 / 3,983 unique IDs mapped (100%); zero unmapped.** Native bounded
mappings: 1,944; reference witnesses: 2,088; overlap: 49; reference-only:
2,039. All 205 local tests passed with the four reference interfaces
configured. See [0.30 execution and benchmark report](docs/NATIVE_CONTEXT_PROPOSALS_030.md),
[implementation ledger](docs/IMPLEMENTATION_LEDGER.md),
[full rule ledger](docs/RULE_COVERAGE.tsv), and
[empty unmapped queue](docs/REMAINING_RULES.tsv).

This completes the ID mapping acceptance criterion, not complete native
execution of every grammatical context. The native handlers require
explicit contexts and are bounded; alternative readings are documented
but not silently substituted into the pinned catalogue. General
derivations, exception coverage, independent textual authentication
and contextual conflict resolution remain open.

## Native promotion 0.31.0

500 previously reference-only rules have independent bounded local proposals in
`native_031`. Native coverage is now 2,444/3,983; 1,539 remain reference-only.
These proposals reuse the saved E3 research, accept explicitly supplied
context, and do not imply complete derivations. See
[run 1 implementation notes](docs/NATIVE_REFERENCE_PROMOTION_031.md).

## Native promotion 0.32.0

Run 2 adds 500 distinct bounded native proposals and 90 additional guarded
branches. 2,944 of 3,983 IDs now have native handlers; 1,039 remain reference-only.
See [run 2 notes](docs/NATIVE_REFERENCE_PROMOTION_032.md). As previously,
local proposals are not complete context-independent derivations.

## Native promotion 0.33.0

Run 3 adds 500 distinct bounded native proposals and 34 additional guarded branches.
3,444 of 3,983 IDs now have native handlers; 539 remain reference-only.
See [run 3 notes](docs/NATIVE_REFERENCE_PROMOTION_033.md). Local instruction
coverage remains distinct from complete context-independent derivations.

## Native promotion 0.34.0

Run 4 adds the final 539 bounded mappings (2,039 promotions in four runs).
All 3,983 catalogue IDs now have at least one native local proposal or typed
instruction; zero remain reference-only. Complete derivation scheduling,
exception handling and independent linguistic verification remain separate.
See [run 4 notes](docs/NATIVE_REFERENCE_PROMOTION_034.md).

## Integration checkpoint 0.35.0

A conservative `Coordinator` now dispatches 3,680 distinct IDs from ten
explicit-context families. All 3,983 catalogue IDs retain native mappings.
303 specialized handlers still need coordinator adapters; automatically
composed arbitrary derivation remains incomplete. See
[coordinator notes](docs/DERIVATION_COORDINATOR_035.md) and
[per-rule dispatch ledger](docs/COORDINATOR_COVERAGE.tsv).

## Integration checkpoint 0.36.0

All 3,983 IDs now have a registered dispatch endpoint: 3,680 original row IDs, 14 new state projections and 289 typed specialized queries. These queries preserve native results without treating invocation as rule application. See [Run 6](docs/DERIVATION_COORDINATOR_036.md) and [audit](docs/SPECIALIZED_ADAPTER_AUDIT.tsv). Full automatic derivation remains open.

## Integration checkpoint 0.37.0

143 additional specialized stage adapters and 53 source-bound scope plan guards are integrated. 3,837 IDs have stage adapters; 53 scope owners operate as plan guards; 93 typed query-only IDs remain. See [Run 7](docs/DERIVATION_COORDINATOR_037.md) for limitations and tests.

### Run 8 · 0.38.0

44 additional bounded local stages. 3,881 stage IDs, 53 scope owners, 49 typed queries remain. See [Run 8](docs/DERIVATION_COORDINATOR_038.md). This is not automatic prakriyā or independently authenticated full grammar coverage.

### Run 9 · 0.39.0

All 3,983 catalogue IDs now have a bounded native execution role: 3,881 state stages, 53 scope guards, and 49 typed reader-bound instruction operators. No query-only integration IDs remain. Use `InstructionPlan` with the coordinator to bind source-qualified instruction decisions to a downstream stage. See [Run 9](docs/DERIVATION_COORDINATOR_039.md) and [49-ID closure ledger](docs/RUN039_INSTRUCTION_OPERATORS.tsv). Automatic plan construction, general historical edit rebasing, and full linguistic validation are not claimed.

### Run 10 · 0.40.0 — automatic prakriyā

Construct a derivation from grammatical features rather than a supplied rule plan:

```python
from sanskrit_engine import derive_prakriya, NominalRequest, VerbRequest, JunctionRequest
d = derive_prakriya(NominalRequest("rāma", "masculine_a", "instrumental", "singular"))
assert d.output == "rāmeṇa"
assert derive_prakriya(VerbRequest("bhū", "prathama", "plural")).output == "bhavanti"
assert derive_prakriya(JunctionRequest("tat", "ca", "external")).output == "tacca"
for step in d.steps:
    print(step.phase, step.rule, step.before, step.after)
```

`ParticipantRequest` extends this entry point to evidence-qualified kāraka
and case alternatives. `RuleHistory` exposes stable-token historical
reader views. Unsupported or ambiguous requests return no invented output.
The automatic scheduler covers the existing regular paradigms and junctions,
not all 3,983 sūtras. See [Run 10](docs/DERIVATION_COORDINATOR_040.md) and
[validation matrix](docs/PRAKRIYA_040_VALIDATION.tsv).

### Run 11 · 0.41.0 — expanded automatic formation

```python
from sanskrit_engine import derive_prakriya, KrtRequest, TaddhitaRequest, LakaraRequest

assert derive_prakriya(KrtRequest("kṛ", "agent", "declared agent sense", "tṛc")).output == "kartṛ"
assert derive_prakriya(TaddhitaRequest("nara", "descendant", "qualified descendant")).output == "nāri"
assert derive_prakriya(LakaraRequest("bhū", "lṛṭ", "prathama", "singular", "future")).output == "bhaviṣyati"
```

The new typed compound, kṛt, taddhita, lakāra and accent paths, catalogue-wide
discovery, and atomic multi-channel state history extend the earlier native
API. All ten lakāras have representative tested forms; full realization
over every root/person/number/pada is not claimed. Missing context and
unresolved alternatives remain explicit. See [Run 11](docs/DERIVATION_COORDINATOR_041.md)
and [validation matrix](docs/PRAKRIYA_041_VALIDATION.tsv).

### Run 12 · 0.42.0 — source-identity request inventory and native extensions

```python
from sanskrit_engine import RootRef, LexicalTinanta, Primary, compile_request, derive_prakriya
q = LexicalTinanta(RootRef("01.1130"), "Lat", "Prathama", "Eka", "Atmanepada")
assert derive_prakriya(q).output == "labhate"
request = compile_request(Primary(RootRef("01.0001"), "tumun"))
```

The typed compiler covers 3,198 pinned root identities and the pinned
suffix/compound/lakāra inventories. Root IDs preserve homonyms and gaṇa.
The complete finite request audit covers 1,899,612 cells; 744 native cells
completed. Compiling a request is not linguistic realization.
The optional FullReferenceEngine is explicitly invoked and requires the
pinned live Rust executable. Native execution never silently falls back.
See [Run 12](docs/DERIVATION_COORDINATOR_042.md),
[validation](docs/PRAKRIYA_042_VALIDATION.tsv) and
[per-root coverage](docs/DHATUPATHA_042_COVERAGE.tsv).

### Run 13 · 0.43.0 — Kāla–Lakāra

```python
from sanskrit_engine import TemporalContext, TemporalRequest, RootRef, derive_prakriya, plan_tense
q = TemporalRequest(RootRef("08.0010"), TemporalContext("future", outside_today=False),
                    "Prathama", "Eka", "Parasmaipada")
assert derive_prakriya(q).output == "kariṣyati"
assert plan_tense(q).gana == "Tanadi"
```

All ten gaṇas have source-qualified native examples in the six primary tense
categories. The exhaustive request audit executed 1,208,844 core/conditional
cells and returned 2,640 native forms across 51 root identities. Remaining
unknown lexical facts and unsupported combinations are not guessed. The
native engine has no automatic reference fallback. See
[Run 13](docs/DERIVATION_COORDINATOR_043.md),
[validation](docs/TENSE_043_VALIDATION.tsv) and
[per-root audit](docs/TENSE_043_ROOT_COVERAGE.tsv).

### Run 14 · 0.44.0 — lexical evidence and exceptions

```python
from sanskrit_engine import qualify_lexeme, qualify_root, RootRef, LexicalTinanta, derive_prakriya
e = qualify_lexeme("01.1046")
assert e.general_settva == "aniṭ"       # source-wide lexical label
assert qualify_root("01.1046").simple_future_it == "seṭ"  # affix-specific
q = LexicalTinanta(RootRef("01.1046"), "Lrt", "Prathama", "Eka", "Parasmaipada")
assert derive_prakriya(q).output == "hariṣyati"
```

All 3,198 identities have a source-position lexical assessment, including
explicit conflicts and supplemental cases. 2,225 primary identities have
aligned lexical metadata. Native forms are generated from qualified stems
and endings, not complete-word tables or external reference fallback.
121 identities have at least one native finite output; full lexical
exception handling and native realization remain incomplete.

See [Run 14](docs/DERIVATION_COORDINATOR_044.md), [source credit](docs/THIRD_PARTY_ASHTADHYAYI.md),
[per-root ledger](docs/LEXICAL_044_ROOT_COVERAGE.tsv) and [audit](docs/LEXICAL_044_AUDIT.json).

### Run 15 · 0.45.0 — reusable Gaṇa paths

```python
from sanskrit_engine import RootRef, LexicalTinanta, derive_prakriya, gana_profile
q = LexicalTinanta(RootRef("01.0004"), "Lat", "Prathama", "Eka", "Atmanepada")
assert derive_prakriya(q).output == "gādhate"
assert gana_profile("01.0004").source == "primary"
```

Native finite output now covers 2,554 of 3,198 identities. All 2,229
primary identities have an output in each classical lakāra category
across eligible prayogas. 325 supplemental identities have restricted
citation-backed cells, and 644 remain open. Vedic Leṭ remains limited to
one attested cell. The offline build uses ashtadhyayi.com and Vidyut
development data. Runtime derivation uses shared rules and principal parts.

See [Run 15 and provenance](docs/DERIVATION_COORDINATOR_045.md),
[per-root ledger](docs/GANA_045_ROOT_COVERAGE.tsv) and
[execution audit](docs/GANA_045_AUDIT.json).

### Run 16 · 0.46.0 — Sanskrit evidence and Leṭ

The native engine produces at least one form for 2,787 IDs including a
Vedic-only present. Of the 644 previously blocked supplemental IDs, 233
now execute and 411 remain blocked. All 2,229 primary IDs support at
least one nine-cell kartari row per classical category with explicit iṭ
selection for iṣ in Luṭ. Some paradigms are inferred.

```python
from dataclasses import replace
from sanskrit_engine import RootRef, LexicalTinanta, derive_prakriya

q = LexicalTinanta(RootRef("01.0001"), "Let", "Prathama", "Eka",
                   "Parasmaipada", chandasi=True)
assert derive_prakriya(q).output == "bhavāti"
assert derive_prakriya(replace(q, let_stem="Lun")).output == "bhuvat"
dual = replace(q, number="Dvi")
assert derive_prakriya(dual).output is None
assert derive_prakriya(replace(dual, let_stem="Lat")).output == "bhavātaḥ"
```

Omit the Leṭ stem to require a cited selection. An explicit Lat stem
enables modeled subjunctives on primary IDs. Check step evidence for
`modeled-present`. The [source report](docs/DERIVATION_COORDINATOR_046.md)
explains the [supplemental decisions](docs/SUPPLEMENT_046.tsv),
[per-ID results](docs/GANA_046_ROOT_COVERAGE.tsv) and
[validation totals](docs/GANA_046_AUDIT.json).

### Run 17 · 0.47.0 · Verse-specific accent and supplemental paradigms

The native API reaches 2,890 of 3,198 inventory IDs including verse
selection. Of the 411 positions reviewed, 103 gained output and 308
remain without a native reading. See the [review queue](docs/SUPPLEMENT_047.tsv)
and [source report](docs/DERIVATION_COORDINATOR_047.md).

```python
from sanskrit_engine import LexicalTinanta, RootRef, derive_at_verse

q = LexicalTinanta(RootRef("02.2018"), "Lat", "Prathama", "Eka",
                   "Parasmaipada", chandasi=True, svaras=True)
assert derive_at_verse(q, "1.173.6").output == "भर्ति॑"
assert derive_at_verse(q, "6.13.3").output == "भ॒र्ति॒"
```

Use `vedic_readings(q)` for the available stanzas and token IDs.
`let_variants` models optional Leṭ endings for a specified system and
voice. Its results carry modeled provenance. Vedic accent coverage
remains limited to selected verses and explicit modeling contexts.

### Run 18 · 0.48.0 · Finite accent prediction and Leṭ modeling

Native output reaches 3,011 of 3,198 IDs including Vedic selection.
The [304-entry review](docs/SUPPLEMENT_048.tsv) leaves 181 entries open.
See the [source report](docs/DERIVATION_COORDINATOR_048.md) for category
coverage, original Sanskrit witnesses, and the remaining restrictions.

```python
from sanskrit_engine import LexicalTinanta, RootRef, derive_vedic_clause

q = LexicalTinanta(RootRef('01.0001'), 'Let', 'Prathama', 'Eka',
                   'Parasmaipada', chandasi=True, svaras=True, let_stem='Lat')
predictions = derive_vedic_clause(q, before='kiyāti ā yat samayā')
assert predictions[0].output == 'भवा॑ति'
```

Supply unaccented IAST words in the same pāda. Omit the left context
only for a pāda-initial verb. The API returns modeled alternatives.
For recorded readings use `derive_at_verse`. The [accent audit](docs/ACCENT_048.json)
lists agreement and residual errors by lakāra.

### Run 19 · 0.49.0 · Leṭ paradigms and clause accent

The [181-ID review](docs/SUPPLEMENT_049.tsv) adds native readings for 48 IDs.
The [validation report](docs/DERIVATION_COORDINATOR_049.md) distinguishes
complete classical rows, partial rows, Vedic witnesses and open cases.

```python
from sanskrit_engine import (ClauseContext, LexicalTinanta, RootRef,
                             let_paradigm, review_vedic_accent)

q = LexicalTinanta(RootRef("01.0001"), "Let", "Prathama", "Eka",
                   None, chandasi=True, svaras=True)
grid = let_paradigm(q)
assert len(grid) == 54
assert grid["Parasmaipada", "Lat", "Prathama", "Eka"][0].output == "भवा॑ति"

past = LexicalTinanta(RootRef("01.0001"), "Lan", "Prathama", "Eka",
                      "Parasmaipada", chandasi=True, svaras=True)
review = review_vedic_accent(past, "1.190.2", "4537361", before="vibhvā",
    syntax=ClauseContext(continuation="bṛhaspatiḥ sa hi añjaḥ varāṃsi"))
assert review.agrees and review.attested.output == "अभ॑वत्"
```

An empty tuple in the grid marks an unavailable principal part. Use
`derive_vedic_clause` for predictions without a verse lookup. Use
`review_vedic_accent` to inspect both the prediction and an attested reading.

### Run 20 · 0.50.0 · Supplemental readings and accent retrieval

The [review register](docs/SUPPLEMENT_050.tsv) records 133 decisions. Of these,
52 IDs gained native output. Another 30 have a documented analysis under
a different inventory ID. Use `alternatives()` to inspect those choices.
The default request keeps its own Gaṇa and voice.

```python
from sanskrit_engine import (LexicalTinanta, RootRef, derive_alternative,
                             derive_vedic_clause, match_vedic_context)

q = LexicalTinanta(RootRef('01.2287'), 'Lat', 'Prathama', 'Eka', 'Parasmaipada')
assert derive_alternative(q, target='09.0044').output == 'badhnāti'

q = LexicalTinanta(RootRef('01.1159'), 'Lat', 'Prathama', 'Eka',
                   'Parasmaipada', chandasi=True, svaras=True)
predictions = derive_vedic_clause(q, before='praṣTiḥ', after='rohitaḥ')
readings = match_vedic_context(q, previous='yat eṣām pṛṣatīḥ rathe',
                               before='praṣTiḥ', after='rohitaḥ')
assert readings[0].output == 'वह॑ति'
```

The predictor uses unaccented grammar and clause information. The second
call identifies indexed readings from the two pādas and retrieves their
witnessed accents. Unknown or conflicting passages return an empty tuple.
See the [Run 20 validation report](docs/DERIVATION_COORDINATOR_050.md)
for assumptions, unresolved cases and reproduction commands.

### Run 21 · 0.51.0 · Classical paradigms and Vedic readings

Use `lakara_paradigm` for all ten classical categories. Each cell retains
its typed request and source. A missing voice selects both kartari voices
or the middle for nonagentive requests. Bhāve is third singular only.
The default preserves the native evidence boundary. The optional
`model_thematic=True` extrapolates the present system from a cited thematic
third singular and marks those cells separately.

```python
from sanskrit_engine import (LexicalTinanta, RootRef, lakara_paradigm,
                             let_paradigm, derive_vedic_passage)

q = LexicalTinanta(RootRef('04.2051'), 'Lat', 'Prathama', 'Eka', 'Atmanepada')
grid = lakara_paradigm(q)
assert len(grid) == 90
assert grid['Atmanepada', 'Lat', 'Prathama', 'Eka'].derivations[0].output == 'bhlāśyate'

q = LexicalTinanta(RootRef('08.0010'), 'Let', 'Prathama', 'Eka', None,
                   prayoga='Karmani', chandasi=True, let_stem='Lat')
assert len(let_paradigm(q)) == 9

q = LexicalTinanta(RootRef('01.1159'), 'Lat', 'Prathama', 'Eka',
                   'Parasmaipada', chandasi=True, svaras=True)
result = derive_vedic_passage(q, previous='yat eṣām pṛṣatīḥ rathe',
                              before='praṣTiḥ', after='rohitaḥ')
assert result.source == 'padapatha'
```

An unknown passage falls back to grammatical prediction when available.
Use `derive_vedic_clause` to bypass retrieval. See the [validation report](docs/DERIVATION_COORDINATOR_051.md)
and [81 source decisions](docs/SUPPLEMENT_051.tsv) for limits.
