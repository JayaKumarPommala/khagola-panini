# Pāṇini engine and corpus architecture v3.1 — assessment

## Update — 0.14.0

Local persistence and bounded execution infrastructure are now implemented.
See [implementation ledger](IMPLEMENTATION_LEDGER.md) for current evidence.
The external v3.1 schema remains unverified. The assessment below records
the earlier 0.13.1 checkpoint.

## Scope and evidence

Checkpoint 2026-12-22, engine 0.13.1. This is an assessment of the
existing engine against the requirements mentioned in the supplied architecture
guidance. The standalone v3.1 schema, migrations and acceptance tests were
not located in the available workspace or through the searches performed.
Consequently this is not a certification of the v3.1 database. Names below
are proposed integration targets, not verified existing tables.

## Evidence ledger

| Area | Engine evidence | Corpus assessment / next acceptance test |
|---|---|---|
| Source fidelity | `text_index.open_db`, `ingest`, `reconstruct` store source bytes, witness metadata and spans. | Partial. Test byte-exact restoration, duplicate ingest and distinct witnesses. Confirm actual corpus keys and edition provenance against schema. |
| Rule registry | Rule numbers appear in executable traces and curated scope/precedence records. | Partial. A versioned `panini_rules` registry with canonical text, edition and commentary locators is not implemented by the source index. Test composite references to a specific rule-set version. |
| Rule applications | `trace.Event` records rule, operation, before and after; nominal and verbal derivations emit bounded traces. | Partial. Verify ordered `analysis_rule_applications` round trips, including failed or blocked decisions if required, and references to exact registry versions. No corpus persistence established. |
| Anuvṛtti | `ScopeRegistry.resolve` tracks binding origin, local overrides, omissions and cycles; `VOWEL_SCOPE` is bounded. | Partial. Store explicit scope edges and provenance; test inherited, overridden, omitted, cyclic and ambiguous bindings. General source authentication remains open. |
| Asiddha | `TripadiHistory.view` projects visible and hidden substitutions by rule order. | Partial. Fixed-width substitutions only. Test persisted rule-relative views and source-backed cases involving insertion, deletion and exceptions before expanding. |
| Paribhāṣā | `ScopedPrecedence` records explicit grounds; unresolved conflicts remain errors. | Partial. Test a sourced exception, an unresolved conflict and caller-declared equal-strength pairs. General precedence inference is open. |
| Phoneme classes | `text_index.pratyahara` and `mask` support SLP1 IDs and optional vowel savarṇa expansion. | Partial. Confirm `phoneme_mask_u64_hex` encoding and inventory version in the actual schema. Test bit 0, top bit, overflow and class expansion. General consonant savarṇa is open. |
| Morphology | `inflect` and `conjugate` produce bounded paradigms and traces. | Partial. Test independent case, number, gender, person and tense axes without conflating them. General analysis and ambiguous candidate storage are unimplemented here. |
| Syntax | No general dependency parser or syntax table in this engine. | Unverified in corpus. Test `syntactic_relations` endpoint integrity, relation vocabulary and competing analyses. |
| Search | SQLite phoneme and segment indexes exist. | Partial. No FTS5 hex-token implementation in this engine. Verify token length limits, rebuild and binary equality if required by v3.1. |

## Verification

From `sanskrit-engine/`, `python3 -m unittest discover -s tests -q`
passed 64 tests. These cover bounded engine behavior and fixtures. They do
not verify the proposed v3.1 relational schema, full grammar or syntax.

## Next gate

Obtain the exact v3.1 schema and migration files. Compare every proposed table,
key, constraint, version field and trace representation to the implementation.
Run migration, integrity, round-trip and negative tests on a disposable database.
Record each result and its source before marking any corpus requirement complete.
