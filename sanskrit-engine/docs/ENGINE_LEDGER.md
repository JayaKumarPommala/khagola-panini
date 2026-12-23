# Pāṇini engine status ledger

## Current checkpoint — 2026-12-22

Engine version 0.13.1. Branch `feature/sanskrit-engine`.
Status describes executable code and local tests. Textual authentication
remains a separate requirement.

| Component | Status | Evidence and limits |
|---|---|---|
| Māheśvara / pratyāhāra | Partial | Payload expansion with explicit marker occurrences; separate index supports optional vowel savarṇa expansion. General savarṇa designation remains open. |
| Saṃjñā | Partial | Limited vowel guṇa/vṛddhi designation and affix it handling. General contextual designation remains open. |
| Vowel sandhi | Partial | 6.1.77, 6.1.78, 6.1.87, 6.1.88, 6.1.101 at a supplied boundary. Internal ec handling requires explicit context. |
| SuP nominal derivation | Partial | All cases and address for deva, gaja, loka, bāla, aśva, megha, rāma. Supported stems use a bounded same-pada ṇatva scanner. Other caller-declared regular masculine a-stems cover nominative, accusative and address. |
| TiṄ verbal derivation | Partial | Class-1 parasmaipada laṭ for paṭh, likh, vad, cal, bhū, nī, ji. The last three trace guṇa and ec substitution. |
| Prakriyā | Partial | Supported nominal, verbal and sandhi operations have traces. General derivation scheduling remains open. |
| Rule conflict resolution | Partial | Evidence-bearing scoped precedence, exception trace and explicitly declared equal-strength pairs under 1.4.2. General paribhāṣā remains open. |
| Anuvṛtti / scope | Partial | Explicit scope graph with provenance, overrides, omissions and cycle checks; 6.1.72/77/78 bounded context. General inheritance remains open. |
| Asiddha / Tripādī | Partial | Fixed-width rule-relative history and bounded final-s to visarga path. General visibility and exceptions remain open. |
| Vedic accent and semantic conditions | Pending | Outside the current executable scope. |
| Source input | Supporting | Lossless SQLite source index and bounded Devanāgarī / ITRANS adapter. |

### Verification

- Command: `python3 -m unittest discover -s tests -v` from `sanskrit-engine/`.
- Result: 64 tests passed on this checkpoint.
- Tests verify supported fixtures and software behavior. They do not establish
  complete textual authentication or general Aṣṭādhyāyī correctness.
- See [coverage](COVERAGE.md), [source notes](SOURCES.md) and
  [input indexing](TEXT_INDEX.md) and [NSU PDF audit](NSU_PDF_AUDIT.md).

### Next milestones

| Order | Work | Acceptance evidence | Status |
|---|---|---|---|
| 1 | Anuvṛtti and rule scope | Source-located inherited terms with positive and negative scope tests | Partial; bounded 6.1.72/77/78 context |
| 2 | Rule-relative asiddha and Tripādī | Source-located visibility cases with traces showing visible and hidden changes | Partial; fixed-width history and 8.2.66/8.3.15 pause path |
| 3 | Paribhāṣā and conflict handling | Explicitly justified precedence cases and unresolved-conflict tests | Partial; bounded vowel exception and declared equal-strength fixture |
| 4 | Extend prakriyā | Additional derivations with intermediate states and independently checked examples | Partial; bhū, nī and ji laṭ, rāma suP traces |
| 5 | Classical validation | Witness and commentary locators, reviewed fixtures, and recorded discrepancies | Partial; NSU PDF: six verb paradigms and rāma table compared; manuscript collation pending |

### Corpus integration assessment

See [v3.1 gap ledger](CORPUS_V31_GAP_LEDGER.md). Engine evidence is
verified locally; the standalone corpus schema remains unlocated.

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
