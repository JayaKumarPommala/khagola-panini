# Pāṇini implementation ledger

Checkpoint 2026-12-23, version 0.15.0. Branch `feature/sanskrit-engine`.

## Completion criteria and current evidence

| Gap | Implementation | Status and acceptance boundary |
|---|---|---|
| Versioned sūtra registry | `registry.py`, `corpus.py`, `seed.py` | Partial. Composite version/rule keys, immutable API, edition/locator/evidence fields. Fifteen digital reference readings seeded. Full critical edition and commentary collation remain open. |
| Pratyāhāra / savarṇa | `pratyahara.py`, `savarna.py` | Partial. Explicit marker occurrences and opt-in vowel/stop families. Contextual licensing, pluta and full phonetic exceptions remain open. |
| Anuvṛtti | `rule_scope.py`, `corpus.add_scope`, `scheduler.py` | Partial. Curated inheritance, overrides, omissions and cycle detection. No complete source-derived scope graph. |
| Asiddha / Tripādī | `tripadi.py`, `visibility.py` | Partial. Fixed-width history plus stable-ID variable-width insertion/deletion and rule-relative replay. Default visibility is bounded Tripādī ordering. General asiddhavat and exceptions require sourced policies. |
| Paribhāṣā / scheduling | `paribhasha.py`, `scheduler.py`, `engine.py` | Partial. Explicit precedence grounds, optional branch enumeration, insertion/deletion, conflict and loop detection. Callers supply applicability and grounds. No general inference of strength or exceptions. |
| Morphology | `nominals.py`, `neuter.py`, `verbs.py` | Partial. Existing bounded masculine and class-1 present-active paths plus regular neuter a-stem paradigms. Other stems, genders, tenses, voices and derivations remain open. |
| Syntax | `sentence.py`, `corpus.add_relation` | Partial. Enumerates role assignments from supplied frames, retains ambiguity, checks agreement and rejects cyclic stored edges. No general kāraka or semantic inference. |
| Corpus integration | `corpus.py`, `bridge.py` | Partial. SQLite versioned rules, ordered traces, feature axes, masks and sentence edges. End-to-end vowel and stop traces tested. Curated scope and precedence can be loaded from the store; used versions are frozen through the API. External v3.1 schema and migrations remain unverified. |
| External stop sandhi | `stop_sandhi.py` | Partial. Explicit pada/saṃhitā context, stop voicing and dental-to-palatal assimilation. Cross-boundary retroflexion, other finals and exceptions excluded. |
| Vedic accent | `accent.py` | Partial. Explicit source-labelled vowel-position annotations and validation/storage. No Vedic accent derivation. |
| Search | `token_search.py` | Implemented for caller-segmented tokens. Hex FTS5 index, byte limit, binary verification, triggers and rebuild. Requires SQLite with FTS5. |
| Textual validation | `NSU_PDF_AUDIT.md`, `seed.py` | Partial. Prior NSU comparison retained. New digital sūtra references are unreviewed against manuscripts. |

## Verification

Run `python3 -m unittest discover -s tests -q` from `sanskrit-engine/`.
89 tests passed, including 24 neuter case/number fixture forms, transactional
trace failures, version and scope constraints, variable-width visibility,
ambiguous role assignment, FTS rebuild and limits, accent validation and
sandhi-to-corpus persistence, insertion and deletion, optional paths and policy version freezing. The neuter fixture is a regression check, not
independent textual authentication.

## Remaining work

The complete Aṣṭādhyāyī cannot be marked implemented. Completion requires a
source-backed rule inventory and independent examples for each rule domain,
including exceptions, optionality, contextual scope and Vedic usage. Full
syntax also requires lexical valency and semantic evidence. Obtain the actual
v3.1 schema before claiming compatibility. Record source witnesses and
review decisions for each expanded domain.

## Usage

```sh
python3 -m sanskrit_engine inflect-neuter phala nominative plural
python3 -m unittest discover -s tests -q
```

```python
from sanskrit_engine import join, corpus, bridge
db = corpus.connect(":memory:")
run = bridge.save_sandhi(db, join("deva", "indra"))
trace = corpus.read_trace(db, run, 0)
db.close()
```

The bridge supports the seeded vowel rules. Register a reviewed rule version
before persisting other derivations. One analysis run represents one sentence
hypothesis. Store alternatives as separate runs.

The optional scheduler branches once per rule, not per occurrence. Source
policies are curated and versioned. The database API freezes a grammar
version after its first analysis run. Direct SQL writers must enforce the
same policy.
