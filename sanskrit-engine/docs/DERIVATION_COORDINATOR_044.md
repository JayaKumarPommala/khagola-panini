# Run 14 — 0.44.0: lexical qualification and exceptions

Branch: feature/sanskrit-engine. Checkpoint 2026-12-26.

## Scope and result

All 3,198 pinned root identities (including 3,147 with no native output at
the start) have an identity-specific assessment. A root assessment does not
imply that a valid stem, affix or surface exists for every cell.

* 2,225 primary records match the phonemic sequence of the external
  lexicon's upadeśa; their normalized root, source pada, general seṭ/aniṭ/veṭ,
  transitivity and tags are available.
* Four primary records have phonemic conflicts: 01.0648, 01.1048, 10.0037,
  10.0397. Source tags are retained in the data file but not licensed.
* 969 supplemental identities lack equal stable source IDs; their instruction
  structure, markers, gaṇa and candidate pada are recorded, not treated as
  independent lexical attestation. The source inventory has 30 non-root gaps.
* Two aligned entries (01.0208 and 02.0007) also carry an explicit
  nasal-marker collation warning. Two supplemental instructions contain a
  phoneme not represented by the native marker parser; they remain blocked.
* Candidate pada derived from it markers is not an unconditional semantic
  license. 497 candidate/source differences are recorded, not silently resolved.
  General iṭ flags do not determine sya, tāsi, or other affix-specific choices.

Source: [third-party credit and revision](THIRD_PARTY_ASHTADHYAYI.md).

## Native implementation

Added 52 thematic stem profiles, 18 isolated athematic profiles with
restricted third-singular present/imperfect cells and 19 affix-specific
future profiles; all new native roots are bound to source position and
checked against source lexical root/pada. Some athematic past cells are
intentionally withheld pending independent allomorph evidence.
The existing Vedic juṣ witness joṣiṣat (X0003) is now accessible through
the typed root 06.0008, with its narrowly attested active exception and
explicit Vedic register. Classical active juṣ remains unqualified.
The hṛ future exception separates hariṣyati (iṭ insertion) from hartā
(no iṭ) despite its general aniṭ source classification.

The native engine continues to build lakāra, tiṅ, stem, ending and
augmentation through the existing trace and historical state channels.
The Vedic witness reuses its earlier bounded native trace path. Neither
full-word snapshots nor automatic external fallback are used.
Unknown or disputed information fails closed rather than generating
conjectural conjugations. The per-root ledger records source status,
lexical gaps and actual completed request counts across each enum value.

## Validation and limitations

The audit runs every stable root × 11 lakāra enum values × 3 persons ×
3 numbers × 2 padas × 3 prayogas, a total of 1,899,612 requests. Leṭ uses
the Vedic register; the matrix does not enumerate every accent, optional
branch, semantic context, prefix or sanādi possibility. Unsupported
includes invalid grammatical cells as well as unfinished implementation.
315 unit tests, 304 passed and 11 optional-reference skips, zero failures.
The new fixtures include selected explicit surfaces in all ten gaṇas,
present/imperfect/future patterns, optionality and source conflicts,
Vedic licensing, negative checks and history replay. The audit verifies
execution/trace invariants, not external linguistic correctness of every
completed form. No live external reference was available or invoked.


| Lakāra | Roots with output | Completed cells |
| --- | ---: | ---: |
| Lat | 121 | 1,290 |
| Lit | 14 | 136 |
| Lut | 45 | 567 |
| Lrt | 46 | 576 |
| Let | 1 | 1 |
| Lot | 96 | 1,119 |
| Lan | 117 | 1,286 |
| VidhiLin | 96 | 1,119 |
| AshirLin | 1 | 1 |
| Lun | 14 | 113 |
| Lrn | 46 | 576 |
| **Total (distinct roots)** | **121** | **6,784** |

1,892,828 requests returned no native output.

See [native audit](LEXICAL_044_AUDIT.json) and [per-root ledger](LEXICAL_044_ROOT_COVERAGE.tsv).

Full implementation remains open: 3,077 roots still lack any finite native
output; the 121 roots with output are only partially qualified. Aorist,
perfect, additional moods, affix-specific iṭ, strong/weak allomorphs,
passive and semantic exceptions still require substantial work.
