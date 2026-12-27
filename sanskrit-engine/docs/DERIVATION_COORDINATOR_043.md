# Run 13 — 0.43.0: native Kāla–Lakāra subsystem

Checkpoint 2026-12-26. Branch feature/sanskrit-engine. Native derivation remains
the default; no live external backend, snapshot lookup, or silent fallback.

## Eight priorities

1. **Kāla/Lakāra:** TemporalContext distinguishes present, general past/future,
   non-today scopes, direct apprehension, and unrealized past/future conditions.
   Ambiguous or unspecified facts stop; general intention may license general
   past/future even when a more specific temporal description exists.
2. **Laṭ:** all ten gaṇas now have a native representative, with 51 root
   identities generating present forms. Explicit lexical thematic bases and
   athematic strong/weak grades share tiṅ patterns.
3. **Past:** Laṅ, Liṭ, Luṅ now generate forms in each gaṇa. The perfect has
   bounded reduplicated stems and a curādi periphrastic path; aorist subtypes
   include root, a, s, iṣ and reduplicated patterns. Some profiles are limited
   to isolated cells. Correct āṭ plus vṛddhi (6.4.72 and 6.1.90) replaces
   erroneous ordinary guṇa for vowel-initial augmented formations.
4. **Future:** Lṛṭ / Luṭ share future iṭ qualification but retain separate
   affix context and stem allomorphs. Luṭ handles all numbers and persons,
   including qualified traditional middle patterns (rare in attested usage).
   Lṛṅ uses secondary endings and the augment, with 3.3.140 for past conditional.
5. **Seṭ/Aniṭ/Veṭ:** affix-specific decisions, not a universal immutable
   spelling heuristic. E.g. kṛ takes iṭ in kariṣyati, not kartā. The iṣ
   periphrastic branch eṣitā/eṣṭā requires explicit selection. All 3,198
   root identities expose gaṇa and upadeśa marker observations; unknown iṭ
   decisions stay unknown. Marker offsets index the original SLP1 string.
6. **Pada:** qualified active, middle and both-pada profiles. Unspecified
   pada resolves only if one admitted pada is known. The full semantic
   conditions for optional/beneficiary-driven middle remain open.
7. **Prayoga:** qualified present-system passive and third-singular
   impersonal patterns. Transitivity and impersonal eligibility are
   lexically scoped. Passive perfect/aorist/future not yet generated.
8. **Validation/history:** 60 source-qualified checks across all ten gaṇas,
   270 checks in full nine-cell rows, the āṭ error regression and persistent
   base/right/affix/grammar state history. Native patterns are recorded as
   qualified stem/ending stages, not represented as fully inferred individual
   sūtra derivations. Earlier bounded native paths retain their old traces.

All six primary tense categories have a tested representative in all ten
gaṇas, not universal execution across each gaṇa. Structural candidate plans
are available for all source root identities; missing lexical information
is explicit. The planner lists candidate stages, not accepted rule
applications or a proof that its requested cell has a native output.

## Coverage

Audit denominator: 3,198 non-gap root IDs × 7 lakāras (six core + conditional)
× 3 persons × 3 numbers × 2 padas × 3 prayogas = 1,208,844 requests.
No prefixes, sanādi, additional Vedic/register variation, unspecified pada,
or optional iṭ branch expansion is included. The audit actually calls the
native entry point for every cell. 2,640 returned outputs, 1,206,204 did not
complete, including grammatically inadmissible combinations. 51 distinct
root identities completed at least one cell. 3,147 have no native completion
in this audit. All 30 source gaps remain excluded. The two explicit veṭ
variant tests are outside the default Cartesian audit.

| Lakāra | Outputs | Distinct root IDs | Kartari | Karmani | Bhave |
| --- | ---: | ---: | ---: | ---: | ---: |
| Laṭ | 687 | 51 | 585 | 99 | 3 |
| Laṅ | 687 | 51 | 585 | 99 | 3 |
| Liṭ | 136 | 14 | 136 | 0 | 0 |
| Luṅ | 113 | 14 | 113 | 0 | 0 |
| Lṛṭ | 342 | 27 | 342 | 0 | 0 |
| Luṭ | 333 | 26 | 333 | 0 | 0 |
| Lṛṅ | 342 | 27 | 342 | 0 | 0 |

Comparable Kartari six-tense completions: v0.42 audit 374;
v0.43 = 2,094. The six-tense total including passive and impersonal is 2,298.
The 2640 count includes 342 conditional cells. Counts are executed outputs,
not independently authenticated correct forms; 330 direct source-fixture
checks overlap those counts. Other fixture checks may overlap.

Per-root detailed audit: TENSE_043_ROOT_COVERAGE.tsv.
The previous 0.42 all-lakāra audit remains an archival checkpoint. This run
does not change the 3,983-ID integration inventory.

## Evidence

- William Dwight Whitney, Sanskrit Grammar, ch. IX §§636, 647, 657, 684,
  692, 698, 706, 714, 718, 725 (strong/weak present and imperfect);
  ch. X §800 (perfect); XI §829 (root aorist); XII §§942–947 (future).
  https://en.wikisource.org/wiki/Sanskrit_Grammar/Chapter_IX
  https://en.wikisource.org/wiki/Sanskrit_Grammar/Chapter_X
  https://en.wikisource.org/wiki/Sanskrit_Grammar/Chapter_XI
  https://en.wikisource.org/wiki/Sanskrit_Grammar/Chapter_XII
- Laghu Siddhāntakaumudī (svādi and kryādi, including suṣāva/asāvīt and
  krīṇāti/cikrāya): https://avg-sanskrit.org/texts/लघुसिद्धान्तकौमुदी/
  https://www.ashtadhyayi.com/laghukaumudi/20
- Aṣṭādhyāyī 6.4.72 and Vasu on 6.1.90:
  https://ashtadhyayi.com/sutraani/lsk442
  https://ashtadhyayi.com/vasu_english/22?scroll=vasu_english-61002
- Root inventories and independently cited paradigms:
  https://www.ashtadhyayi.com/dhatu/2.2 (han)
  https://samskrtam.ru/whitney-roots/root_1_diiv.html (div)
  https://sanskrit.uohyd.ac.in/SKT/MW/109.html (tud)
  https://ashtadhyayi.com/dhatu/07.0007 (yuj)
  https://samskrtam.ru/whitney-roots/root_1_k_r.html (kṛ)
  https://vedavishtaram.in/sanskrit/s05_shabda_manjari.html (kṛ aorist)
  https://www.rkmveda.org/wp-content/uploads/2019/08/Shabda-and-Dhatu-Rupa8.pdf (krī)
  https://www.ashtadhyayi.com/dhatu/10.0001 (cur)
  https://sanskrit.github.io/people/i_narasimhaachaarya/shishupaalavadha/sarga-1/ (cur aorist)
  https://www.wilbourhall.org/pdfs/rootsverbformspr00whitrich.pdf (iṣ)
  https://learnsanskrit.org/guide/verbs-2/the-simple-future-tense/ (future stems)
- Remaining lexical profiles are bounded stem/affix patterns, not an
  independently authenticated full lexical census. The pinned corpus itself
  is unchanged and the optional Vidyut backend was not executed live.

Reproduce:

    python -m unittest discover -s tests
    PYTHONPATH=. python tools/audit_tense_043.py --ledger docs/TENSE_043_ROOT_COVERAGE.tsv

## Acceptance boundary

309 tests discovered; 298 passed; 11 optional skips; zero failures.
Full automatic native realization across the Dhātupāṭha is NOT complete:
3,147 root identities have no native form in this audit, and many admitted
roots still lack full tense, voice, prefix, optional and accent combinations.
No claim of universal contextual inference or exact all-rule historical
validation. The remaining work is source-identified lexical qualification,
morphological subtype and exception integration, and independent paradigms,
not more catalogue IDs.
