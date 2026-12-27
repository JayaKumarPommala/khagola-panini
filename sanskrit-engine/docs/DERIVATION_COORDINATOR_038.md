# Run 8 · local instruction and inflection projections · 0.38.0

Continues the 93 exact query-only IDs from Run 7. No new source mapping or
reference coverage is claimed. All 3,983 registered IDs are retained.

| Classification | Before | After |
|---|---:|---:|
| Stage adapters | 3,837 | 3,881 |
| Scope guards | 53 | 53 |
| Typed query-only | 93 | 49 |
| Total IDs | 3,983 | 3,983 |

The 44 additional registered adapters have positive fixture coverage and
bounded operand validation; 24 concern nominal/feminine/neuter projections,
7 record typed marker decisions, 3 are grade prohibitions, 2 are phoneme
relation designations, 2 are affix deletion modes, and 6 concern other local
substitution, verbal or designation operations. No claim of complete
independent sūtra semantics is made. Augment placement reuses the native
placement implementation, not a separately expanded coordinator trace.

- Marker indices are bound to an explicit instructional affix or root/augment,
  with separate decisions for retention and designation. They are audited
  state, not a replacement for all marker-driven grammar guards.
- Grade prohibitions require an independently supplied grade licence and a
  named local block binding; they defeat only that stage's designated target.
- Deletion is limited to realized affixes and preserves the original payload
  and mode. Full retained-feature and asiddha readers are not yet integrated.
- Local inflection preserves the original ending identity across
  substitutions, edits only the owned base/affix coordinates, and requires
  a declared paradigm/case/number. It does not import a composite surface
  trace. Complex or accented cases are deliberately not covered; the
  original source mapping is unchanged.
- Neuter nominative plural phala + jas is tested through 7.1.20, 7.1.72 and
  6.4.8 to phalāni. The other fixture stages are individually bounded.

## Validation

253 tests discovered: 242 passed, 11 optional-backend skips, zero failures.
The new suite exercises all 44 stage IDs and checks failed or mismatched
contexts for the main operation families. It does not establish correctness
of every possible derivation or independent textual authentication.

## Remaining

- Chapter 1: 36
- Chapter 2: 1
- Chapter 3: 4
- Chapter 4: 1
- Chapter 5: 1
- Chapter 6: 3
- Chapter 7: 0
- Chapter 8: 3

The exact 49 IDs are in [RUN038_PENDING.tsv](RUN038_PENDING.tsv).
Open areas include instruction target resolution, retained-feature and
visibility readers, semantic conventions, speech and ending designations,
and automatic plan construction. A complete linguistic execution claim is
not justified.
