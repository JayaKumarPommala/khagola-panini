# Run 12 — 0.42.0: full pinned grammatical request inventory

Branch: feature/sanskrit-engine. Checkpoint: 2026-12-26.
Native execution remains the default. No snapshot lookup or external fallback
is introduced into native derivation.

## Source inventory and scope

The pinned Vidyut Rust reference revision is
[b93b06f6e82f3205fa0ab7a3fc648171616a7fe6](https://github.com/ambuda-org/vidyut/tree/b93b06f6e82f3205fa0ab7a3fc648171616a7fe6).
The two upstream root tables are copied byte-for-byte under their MIT license.
Stable source positions, original upadeśa, meaning, gaṇa, antargaṇa and
prescribed prefixes are retained; homonyms are not silently conflated.

| Inventory | Records |
| --- | ---: |
| Primary root entries | 2,229 |
| Supplemental root entries | 969 |
| Explicit gaṇasūtra gaps (not roots) | 30 |
| Distinct root IDs | 3,198 |
| Base kṛt suffixes | 123 |
| Uṇādi suffixes (separate) | 312 |
| Taddhita suffixes | 181 |
| Samāsa types | 10 |
| Lakāra enum values (ten lakāras; two liṅ variants) | 11 |
| Sanādi qualifiers | 7 |

These counts describe the pinned corpus, not every recension or traditional
enumeration. See THIRD_PARTY_VIDYUT.md for provenance. The typed compiler
constructs protocol-2 finite, primary, secondary and recursive compound
requests from grammatical operands, not desired surface outputs. It validates
known identifiers and explicit Vedic/accent flags. A compiled request is not
a proof of grammatical admissibility.

## Native realization

Nineteen exact root identities have bounded native finite paths, including
edh, vand, sev and labh middle paradigms and likh, gam, yam and iṣ thematic
paths. The old IAST API and representative lakāra paths remain available.
New qualified nominal formations: four tumun infinitives, four matup
possessives and four case-qualified tatpuruṣa compounds. No unrestricted native
suffix or root realization is claimed.

The full root audit constructed 11 × 3 × 3 × 2 × 3 = 594 finite cells per root:
1,324,026 primary and 575,586 supplemental, or 1,899,612 total. The product
includes invalid combinations and is a coverage denominator, not an expected
number of grammatical outputs. For 19 identities the audit actually called
native derivation for 198 Kartari cells each: 744 completed, 3,018 unsupported.
The other 1,898,868 total cells have no completed native output in this audit
(including unattempted and unsupported cells). The exact per-entry results,
including the 30 excluded gaps, are in DHATUPATHA_042_COVERAGE.tsv.
Audit elapsed 11.37 s in this environment; this is not a derivation benchmark.

The explicitly instantiated FullReferenceEngine can submit the typed requests
to the already pinned Rust protocol-2 executable. It never substitutes
stored outputs or runs automatically. The executable was unavailable for
this validation; live derivation of the full request inventory is unverified.

## Autonomous scheduling and historical visibility

AutonomousSession discovers candidates from registered catalogue rows by
grammatical phase, action type and qualified facts rather than supplied
sūtra IDs. Unknown facts stay unknown, with missing qualification reported
instead of treated as false. Persistent StateHistory is shared between
reader stages, with rule/precedence and visibility checks, including marker
realization. The end-to-end selection fixture commits 3.2.123, 3.4.78,
1.3.3 and 1.3.9 in one history. This reaches an intermediate bhū + ti state,
not a completed inflected verb. Phase domains, scope and semantic facts are
still supplied; complete autonomous inference, optional branch enumeration,
non-row family integration and all-rule historical validation remain open.

VedicSequence supplies aligned lexical tone vectors for multiple words and
a declared saṃhitā or pause; dependent svarita and pause behavior are
validated through the existing 8.4.66/67 logic, with aligned historical
patches and Devanāgarī accent rendering. This does not infer lexical accent,
perform unrestricted Vedic sandhi or authenticate every recension.

## Validation and acceptance boundary

301 tests discovered; 290 passed, 11 optional-backend skips, zero failures.
12 new test methods cover source integrity, 626 suffix/compound request types,
all finite dimensions, nested protocol identity, failure handling, 91 direct
expected finite/nominal forms (including four overlapping stored-reference
nominal comparisons), scheduler/history and Vedic behavior. Stored witnesses
are validation inputs only. The 744 native completions are execution counts,
not 744 separately authenticated forms.

Reproduce from the engine directory:

    python3 -m unittest discover -s tests
    python3 tools/audit_inventory_042.py --ledger docs/DHATUPATHA_042_COVERAGE.tsv

Native full linguistic coverage remains incomplete: all remaining Samāsa,
Kṛt, Taddhita, Dhātupāṭha and lakāra realization, lexical and recensional
accent, unrestricted autonomous selection and all-rule historical
validation still require rule-specific implementations and independent
positive, negative, exception and precedence evidence. The prior
3,983-ID integration inventory is unchanged.
