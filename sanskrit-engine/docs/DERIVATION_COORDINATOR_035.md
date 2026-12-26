# Prakriyā coordinator — v0.35.0

Run 5 (first integration checkpoint) preserves the completed 3,983 native bounded mappings and frozen E3 research corpus. No source research or reference trace replay was performed.

## Dispatch and integration accounting

The coordinator registers 3,680 distinct rule IDs and 3,804 definitions (including 124 guarded variants) from ten existing families:

| Family | IDs |
|---|---:|
| Context proposals 0.27–0.30 | 1,072 |
| Native promotions 0.31–0.34 | 2,039 |
| Dedicated affix licensing | 390 |
| Dedicated compound accent | 179 |
| **Dispatchable through coordinator** | **3,680** |
| Specialized native handlers still needing coordinator adapters | 303 |
| **Catalogue** | **3,983** |

This is 92.39% **dispatch integration**, not a measured percentage of complete derivations. Every registered ID has a tested positive dispatch contract using the previous fixtures; the 303 other handlers remain mapped and available through their original APIs, but are not registered with this coordinator. [Exact per-rule ledger](COORDINATOR_COVERAGE.tsv).

## Implemented architecture

- Immutable explicit state: base phonemes, following member, affix identity vs realization vs elision, member-specific vowel accents, mora coordinates and explicitly bound facts.
- A caller-provided stage plan dispatches the correct existing native rule family. A context provider recalculates facts against each current state; stale operand/affix contexts are rejected.
- Evidence-bearing scope, exception/precedence and prohibition bindings; no unconditional later-rule-wins policy. Unresolved simultaneous candidates require clarification/explicit ordering. Optional or composite results require explicit correlated event choices; overlapping state edits stop atomically.
- Local affix selection, marker-aware realization (existing 1.3.2–9), licensed augment placement (1.1.46–47), stem edits, boundary sandhi, member accents, selected structural operations (affix jh and initial niṣṭhā t). Unknown technical instructions remain unresolved rather than being printed as Sanskrit.
- Explicit designation-to-fact binding makes cross-family rule dependencies possible; carried facts are conservatively cleared on base/right/affix change. No automatic inference of new lexical class or semantic fact is claimed.
- Ordered single-rule Tripādī passes use stable-token EditHistory half-open edits for base phonemes; the public observer view excludes same/later Tripādī changes and pre-Tripādī readers see the completed pre-Tripādī state. General asiddhavat exceptions and full constituent history remain pending.
- Each accepted event stores the source ID, before/after state, context evidence, stage evidence and defeated candidates. Precedence grounds are retained with the step. The original specialized APIs remain unchanged.

## Example — designation flows into affix substitution
```python
from sanskrit_engine.derivation_coordinator import (
    Coordinator, State, Stage, AffixSlot, FactBinding,
)
plan = Coordinator(
    (Stage("designation", ("1.1.27",), "qualified sarvadi use", True),
     Stage("substitution", ("7.1.14",), "pronoun dative singular", True)),
    fact_bindings=(FactBinding("1.1.27", "designate", "sarvanāma",
                               "pronoun", "pronoun condition of 7.1.14"),),
)
initial = State.from_text("सर्व", affix=AffixSlot("ङे", ("e",)))
result = plan.run(initial, lambda s, rid: s.context(
    evidence="qualified sarvadi lexical use, dative singular",
    tag={"sarvadi_member", "qualified_pronominal_use"}))
assert result.completed
assert result.state.affix.name == "स्मै"
# The replacement is still instructional; surface stays None until its
# source-qualified marker/realization entry is supplied.
```

## Tests

The integration suite exercises all 3,680 registered IDs using pre-existing rule fixtures; representative stateful tests cover designation → affix, explicit marker deletion/augment placement, boundary preservation, compound accents, local guṇa/vṛddhi, prohibition and precedence, optional branch choices, scope, failed-stage atomicity and Tripādī visibility.

Full-suite result: 236 discovered, 225 passed, 11 optional-reference skips, zero failures.

## Explicit limits

- This is a stage coordinator, not an automatically synthesized plan for arbitrary Sanskrit. It intentionally halts on unbound structural operations, unclassified exceptions, ambiguous choices and unsupported instruction forms. A completed run means the supplied bounded plan finished, not a proof of linguistic correctness.
- Caller-provided grammatical/semantic classifications and lexical accents remain inputs. Dispatcher fixtures verify contracts, not independent linguistic gold standards.
- The 303 remaining specialized adapters, constituent-addressed edits, compound/affix provenance, automatic context derivation, wider instruction realization, full precedence/visibility graph and independent end-to-end validation remain pending.
- The existing 480 textual alignment flags and 11 optional-backend skips are unchanged.
