# Run 9 · reader-bound instruction operators · 0.39.0

The exact 49 query-only IDs from Run 8 are now routed to an explicit
instruction-plan dispatch, separate from the surface stage registry.
No new text mapping or independent textual authentication is asserted.

| Execution class | Run 8 | Run 9 |
|---|---:|---:|
| State-stage IDs | 3,881 | 3,881 |
| Native scope owners | 53 | 53 |
| Reader-bound instruction operators | 0 | 49 |
| Query-only IDs | 49 | 0 |
| Distinct catalogue IDs | 3,983 | 3,983 |

The classifications are disjoint and verified against the specialized registry,
not obtained by blindly subtracting a target count. The old 49-ID worklist
is preserved as `RUN038_PENDING.tsv`.

## Execution contract

- `InstructionPlan` binds each metarule to an explicitly planned reader and
  source evidence. Evaluation precedes ordinary candidate matching. A failed
  condition prevents the reader from producing a proposal; unresolved required
  stages stop. The full instruction receipt trace includes rejected checks.
- Typed values can feed later instruction inputs through `Ref`; callers may
  construct reader contexts from the actual computed values through
  `instruction_context_for`. A value is not itself a surface rewrite.
- 1.1.44 can introduce a source-qualified optional choice for a named
  reader. 1.4.2 supplies precedence only for concurrently qualified candidates
  in the same stage when equal strength is explicitly established. No global
  last-rule-wins policy is introduced.
- Instruction case roles, correspondence, reference expansion, duration
  filtering and ending designation operate on explicit typed operands.
  Participant and suffix designations verify available live state identities.
- Retention, deleted-affix effects and original-vowel/boundary views consume
  actual committed writer snapshots or preserved deletion provenance.
  Stale and intervening edits are rejected. 1.1.63 prevents the specified
  aṅga reader. For 6.4.22 / 8.2.1 / 8.2.3 a committed hidden surface
  edit is fail-closed until the reader has a safe coordinate rebase; prospective
  visibility decisions are usable as reader conditions.
- Lexical and semantic operators use the same bounded source examples as the
  existing native functions. No new meaning, gender or root relation is guessed.

## Composed example

```python
from sanskrit_engine.derivation_coordinator import Coordinator, State, Stage, specialized_context
from sanskrit_engine.instruction_plan_039 import InstructionPlan, use

reader = '6.1.77'
plan = InstructionPlan((
    use('adjacency', '1.4.109', reader, evidence='explicit adjoining words',
        expected='saṃhitā'),
))
engine = Coordinator((Stage('sandhi', (reader,), 'qualified boundary', True),),
                     instruction_plan=plan)
result = engine.run(
    State.from_text('इ', right='अ'),
    lambda state, rule: specialized_context(state, evidence='qualified reader',
        samhita=True, boundary='external', protected=False),
    instruction_context_for=lambda state, rule, values: specialized_context(
        state, evidence='computed adjacency', samhita=values['adjacency']=='saṃhitā',
        boundary='external', protected=False))
assert result.completed
assert result.state.surface == 'य'
assert result.trace[0].instruction_receipts[0].rule == '1.4.109'
```

## Verification

261 tests discovered: 250 passed, 11 optional-backend skips, zero failures.
The new test suite iterates all exact 49 operators with positive contract
fixtures and mismatched expected values, with committed coordinator histories
for vowel changes, boundary substitutions, affix selection, deletion and
final-n deletion. Eight new tests cover the inventory, actual reader gating,
chained instruction values, optional selection, candidate precedence,
aṅga prohibition, hidden edits, and stale/unbound source rejection.
The specialized replay audit also completed: 303 IDs, 304 method rows;
217 native-rule-cited rows, 53 scope declarations, 34 native-result-equal rows,
and no unreplayed rows. This audits the native callable contract, not independent
linguistic correctness.

The equal-strength conflict test supplies synthetic equal-strength evidence
to exercise the mechanism; it is not an independent grammatical conclusion.

## Boundary of completion

The integration backlog is empty. This is **bounded explicit-context integration**,
not completion of a universal Pāṇinian derivation engine. Plans, lexical
facts, reader associations and applicable conditions are still explicit
inputs. General automatic prakriyā construction, cross-term syntax, safe
rebasing through hidden edits, comprehensive independent source review,
and end-to-end validation of all rules and exceptions remain open.
A reader-bound operation cannot be counted as a surface application merely
because it returned a matching typed value.
