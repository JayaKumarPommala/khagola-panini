# Run 6 · Specialized native integration · 0.36.0

Uses the exact 303 IDs from the prior run; no new textual research and no
reference-backend traces. The 3,983 bounded native mappings are unchanged.

| Integration category | IDs |
|---|---:|
| Existing explicit-context row dispatch | 3,680 |
| Newly projected state operations | 14 |
| Newly registered specialized typed queries | 289 |
| Total registered dispatch endpoints | 3,983 |
| IDs without registered endpoints | 0 |
| Typed query endpoints still requiring specialized state/decision integration | 289 |

4,107 registered definitions include 124 earlier guarded variants. There are
304 specialized method paths because 7.1.54 has nominal and feminine paths.
3,694 IDs have a stage adapter, not necessarily a complete or autonomous
derivation. Query-only IDs must not silently satisfy a required stage.

## Actual native integration

- Explicit typed native invocation for every previously unregistered ID.
- Native output and rule citation are preserved separately; a successful call
  does not show that the requested rule applied. The raw result can include
  additional rules or blocked decisions. Scope owners return declared and
  inherited bindings separately.
- State-owned augment placement, vowel sandhi, stop sandhi, same-pada ṇatva
  and pause-final s/r operations are projected in 14 rule-specific stages.
  Stop sandhi preserves the boundary and rejects missing preceding edits;
  the pause rule requires explicit ru provenance. No whole-inflection path
  is committed as an individual sūtra. Affix ownership and accent/mora
  coordinates are conservative; unsupported situations halt.
- All 14 projections have dedicated single-rule fixtures. The stop-sandhi
  sequence tests separate 8.2.39 and 8.4.55 steps and missing-prerequisite failure.

## Verification

240 tests discovered, 229 passed, 11 optional reference-backend skips, zero
failures. Audit replays existing native regression inputs with the exact
registered method and compares original results: 206 paths returned the
requested native rule citation, 53 returned scope declarations and 45
returned equivalent native results without an exact citation (304 method
paths, 303 unique IDs). A citation may represent a prohibition or decision.
This is not 303 independent positive semantic tests.
Run audit: `PYTHONPATH=. python tools/audit_specialized.py`.

## API

```python
from sanskrit_engine.derivation_coordinator import (
    State, Stage, Coordinator, invoke_specialized, specialized_context)
answer = invoke_specialized("1.1.64", ("a", "t"),
                            source_evidence="explicit phoneme sequence")
assert answer.rule_reported
initial = State.from_text("अ", right="इ")
plan = Coordinator((Stage("vowel", ("6.1.87",), "explicit boundary", True),))
result = plan.run(initial, lambda state, rid: specialized_context(
    state, evidence="explicit adjacent vowels", boundary="external",
    samhita=True, protected=False))
assert result.completed and result.state.surface == "ए"
```

## Remaining work

289 query-only entries still require safe decision/coordinate application
and source-backed dependencies, including semantic case choices, visibility
and composite nominal/verb traces. Row-based proposals likewise still need
automatic plan construction, lexical and Vedic exception coverage and
independent linguistic verification. Do not confuse 100% endpoint coverage
with 100% Sanskrit derivation. [Per-rule ledger](COORDINATOR_COVERAGE.tsv);
[method replay](SPECIALIZED_ADAPTER_AUDIT.tsv).
