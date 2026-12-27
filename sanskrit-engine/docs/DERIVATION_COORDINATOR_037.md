# Run 7 · Participant, coordinate and scope integration · 0.37.0

No source research, reference execution or new sūtra mapping. The exact 289
query-only entries from Run 6 were the worklist.

| Category | Count |
|---|---:|
| Stage adapter IDs before | 3,694 |
| New participant/nominal stage IDs | 121 |
| New coordinate stage IDs | 22 |
| Stage adapter IDs after | 3,837 |
| Adhikāra owners integrated as plan guards | 53 |
| Typed query-only IDs remaining | 93 |
| Registered endpoints | 3,983 |

A scope owner is not a surface-changing stage. The 53 guards are tracked
separately from the 143 new state stages. No claim of autonomous parsing or
complete grammatical derivation is made.

## Actual execution

- Immutable participant-local Syntax holds native kāraka roles, case, linked
  particle (governor and relation), number, and prātipadika status. Case selection
  consumes committed role; mismatched roles or cases halt. Native alternatives
  need explicit selection. Genitive prohibitions defeat only their identified
  local target. Participant metadata survives affix selection but is invalidated
  on constituent phoneme edits; cross-constituent syntax remains out of scope.
- 4.1.2 uses the committed case and number/nominal qualifications to select the
  existing suP inventory. All 21 inventory cells are tested. Vocative still
  requires a distinct qualified path.
- Coordinate operations record state-bound designations/spans, apply licensed
  phoneme substitutions, accent and mora updates, and materialize a known
  instructional affix (1.3.9). Base edits invalidate old spans. ṛ-grade requires
  separate 1.1.51 composition; existing accent coordinates are not silently
  lost by these specialized substitutions.
- NativeScopePlan compiles 35 endpoint-bounded and 18 membership-bounded
  declarations as selectable reader guards. Evidence is required at each
  affected candidate, contradictions are unresolved, and trace records owner IDs.
  The caller selects source-qualified scope owners; automatic scope selection is
  not claimed.

## Composed example

```python
from sanskrit_engine.derivation_coordinator import (
    Coordinator, State, Stage, specialized_context)
from sanskrit_engine.karaka import Fact
facts = {
    '1.2.45': dict(meaningful=True,is_dhatu=False,is_affix=False),
    '1.4.49': dict(facts=(Fact('most_desired_object','object of action'),)),
    '1.4.22': dict(count=1,literal_number=True),
    '2.3.2': dict(expressed=False,construction='ordinary'),
    '4.1.2': {},
}
plan = Coordinator(tuple(Stage(r,(r,),'explicit participant',True) for r in facts))
result = plan.run(State.from_text('राम'),lambda s,r:
    specialized_context(s,evidence='qualified participant',**facts[r]))
assert result.completed and result.state.affix.name == 'अम्'
```

## Validation

246 discovered, 235 passed, 11 optional backend skips, zero failures. Existing
semantic fixtures were replayed through the coordinator for 121 exact IDs;
all 22 coordinate stages and all 53 native scope owners were verified. The
scope tests verify positive/negative guard eligibility for registered readers
and an actual sandhi gate with recorded provenance. The composition test
connects nominal designation, kāraka, number, case and suP selection.

## Next work

93 query-only entries include instruction/marker identities, grade blocks,
precedence, retained/deleted-term and visibility semantics, and multi-step
nominal, feminine, neuter and verbal derivation traces. Their results cannot be
committed wholesale as individual sūtra applications. Automatic prakriyā
construction, lexical exceptions and independent linguistic checks remain open.
