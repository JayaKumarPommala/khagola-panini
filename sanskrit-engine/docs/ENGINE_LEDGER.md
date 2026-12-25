# Pāṇini engine status ledger

## Current checkpoint — 2026-12-25

Engine version 0.30.0. Branch `feature/sanskrit-engine`.
Status describes executable code and local tests. Textual authentication
remains a separate requirement.

See [implementation ledger](IMPLEMENTATION_LEDGER.md) for the current
components, verification and remaining gaps. The historical checkpoint below
records the earlier bounded grammar work.

### Current mapping milestone

**Catalogue mapping completed: 3,983 of 3,983, zero unmapped IDs.**
1,944 native bounded mappings; 2,088 replayable reference IDs:
877 Python, 834 tagged Rust, 273 current Rust, 104 PaniniVM.
49 overlap with native; 2,039 reference-only. This run adds the final
72 native IDs (59 contextual proposals and 13 grammatical reasoning
operations); 500 was impossible with only 72 pending. 205 local tests
passed with all four reference interfaces configured. All eight adhyāyas
are mapped. The source tables distinguish normalized-exact headings and
reviewed variants. Full native execution, arbitrary derivations and
independent textual authentication remain incomplete.
See [0.30 report](NATIVE_CONTEXT_PROPOSALS_030.md) and
[remaining-rule audit](REMAINING_RULES.tsv).

### Previous checkpoint — 0.13.1

64 tests passed. Supported bounded vowel sandhi, masculine a-stem nominal
forms and class-1 present-active verbs. Source indexing, explicit scope,
fixed-width Tripādī history and scoped precedence were available.
See [NSU PDF audit](NSU_PDF_AUDIT.md) and [coverage](COVERAGE.md).

## Corpus integration assessment

See [v3.1 gap ledger](CORPUS_V31_GAP_LEDGER.md). The new local schema is
implemented in corpus.py. Compatibility with the standalone v3.1 schema
remains unverified.

## Update protocol

After each engine change, record the version or commit, actual test command
and result, newly supported rules and remaining limits. Keep implementation,
textual authentication and test status distinct. Mark a milestone complete
only when its acceptance evidence is recorded.

## History

| Checkpoint | Change |
|---|---|
| 0.4.0 | Expanded traced masculine a-stem suP derivations. |
| 0.5.0 | Added source indexing and explicit-token input to bounded sandhi; 35 tests passed. |
| 0.6.0 | Added explicit scope inheritance and saṃhitā gating for bounded vowel rules; 39 tests passed. |
| 0.7.0 | Added fixed-width Tripādī visibility and connected final-s pause derivations; 43 tests passed. |
| 0.8.0 | Added scoped precedence evidence and conflict traces; 48 tests passed. |
| 0.9.0 | Added bhū present-active derivations and source-located paradigm checks; 51 tests passed. |
| 0.10.0 | Added rāma ṇatva derivations and source-located nominal checks; 53 tests passed. |
| 0.11.0 | Added guarded 8.4.1–2 scanning, explicit num positions and 8.4.37 blocking to nominal traces; 57 tests passed. |
| 0.12.0 | Added nī laṭ derivations with guṇa and ay substitution; 60 tests passed. |
| 0.13.0 | Added ji laṭ derivations and nine-form Sanskrit University comparison; 62 tests passed. |
| 0.13.1 | Audited the 191-page NSU PDF for engine scope; added 78 form comparisons and recorded one citation-spelling difference; 64 tests passed. |
| 0.14.0 | Added corpus persistence, variable-width visibility, explicit scheduling, bounded syntax and neuter forms, search and accent storage. 79 tests passed. |
| 0.15.0 | Added bounded stop sandhi, insertion/deletion, optional paths, persisted scope and precedence policies and version freezing. 89 tests passed. |
| 0.16.0 | Pinned all 3,983 sūtra texts, added per-rule coverage ledger, feminine āp morphology, lexical analysis and bounded segmentation. 98 tests passed. |
| 0.17.0 | Added bounded kāraka/case selection, causative roles, technical designations and persisted role traces. 111 tests passed. |
| 0.18.0 | Added a shared declarative compiler for eight bounded rules and 117 passing tests. Full grammar execution remains incomplete. |
| 0.19.0 | Routed bounded stop rules 8.2.39, 8.4.40 and 8.4.55 through explicitly ordered compiler stages. 119 tests passed. |
| 0.20.0 | Added typed it identification, grade blocking, full suP and tiṅ instruction inventories and marker traces. 129 tests passed. |
| 0.21.0 | Added positional designations and augment placement in nominal derivations. 133 tests passed. Restored the complete repository tree after identifying missing files in earlier branch commits. |
| 0.22.0 | Added optional pinned Vidyut backend and 877 source-matched reference witnesses, 828 new mapped IDs, including 689 new term-changing trace events. 141 passing tests with the optional backend. Native count unchanged; 3,060 lack either mapping. |
| 0.23.0 | Added pinned Rust typed replay bridge and 834 new, source-matched rule IDs from passing integration-test traces; 707 term-changing. 146 local tests passed, 3,096 upstream tests passed. Union 1,757, 2,226 remaining. |
| 0.24.0 | New pinned Rust protocol-2 bridge, 273 net reference mappings, 218 visible term changes; 151 local tests and 3,456 upstream tests passed. Union 2,030, 1,953 remaining. |
| 0.25.0 | 127 new bounded native IDs and 104 exact-source live PaniniVM reference IDs; union 2,261 with 1,722 remaining. 170 local tests passed; 938 targeted upstream tests passed in each of two independent executions. |
| 0.26.0 | 569 new bounded native affix and compound-accent mappings; 499 normalized-exact source rows and 70 documented variants. 176 local tests passed. Union 2,830, 1,153 remaining. |
| 0.27.0 | 525 new bounded native verbal, compound and phonological proposals; 433 normalized-exact source rows and 92 documented variants. 180 local tests passed. Union 3,355, 628 remaining. |
| 0.28.0 | 371 new native IDs: 330 contextual proposals, 35 explicit commentary-located scope bindings, six metarule operations. 185 local tests passed; 257 pending. The 500-ID target was not met. |
| 0.29.0 | 185 new bounded native IDs: 158 contextual proposals, 18 source-listed scope instructions, nine metarules. 190 local tests passed; union 3,911, 72 pending. |
| 0.30.0 | Final 72 IDs: 59 bounded contextual proposals and 13 grammatical reasoning operations. 205 local tests passed; union 3,983, zero unmapped. 2,039 remain reference-only. |
