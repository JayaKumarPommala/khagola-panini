# Run 15 — 0.45.0 · Gaṇa derivation and lexical evidence

Branch `feature/sanskrit-engine`, 26 December 2026.

## Results

All 2,104 previously unimplemented source-aligned IDs now produce native
forms. Every one of the 2,229 primary IDs has at least one completed
request in each of the ten classical categories, counting both senses
of liṅ separately and combining the three prayogas. Three IDs (01.0150,
01.0248, 01.0946) rely exclusively on karmaṇi or bhāve because the lexical
and paradigm sources disagree on kartari pada. Leṭ has one bounded Vedic
witness, 06.0008. These counts do not establish every person, number,
prayoga, optional form, prefix, accent, sense or register.

Of the 973 exceptions, four have an explicit reading policy and 325
supplemental entries have at least one citation-supported cell. The
remaining 644 stay unsupported. The ledger flags 103 with no citation,
68 with no usable whole token after the exclusions and 473 with
citations requiring analysis of the stem, voice or context. The last
group includes material such as prefixed and derived forms. Without
further evidence a complete paradigm would be speculative.

## Native implementation

The runtime selects a root by stable ID. It checks pada and prayoga,
resolves the lexical family and applies phoneme-level operations,
principal-part selection, shared endings and augmentation. The runtime
ships no reference paradigms and never invokes an external generator.
The package exposes `gana_profile(code)` for inspection. The older
`qualify_lexeme` describes alignment to the original ashtadhyayi.com
lexical table. `qualify_root(code).profile` additionally reports this
run's evidence, flags, family licenses and supplemental citation masks.

| Gaṇa | Productive path or stem distinction |
| --- | --- |
| Bhvādi | Guṇa and vowel glide before the theme, exceptional stem where required |
| Adādi | Unthematic vowel and consonant junctions, strong and weak bases |
| Juhotyādi | Reduplication, strong, weak and prevocalic bases |
| Divādi | ya theme, vowel-length and suppletive exceptions |
| Svādi | nu/no and v/uv allomorphs |
| Tudādi | Unstrengthened theme and homorganic nasal insertion |
| Rudhādi | Infix and stop/sibilant junctions |
| Tanādi | u/o alternation, prevocalic v and kṛ exceptions |
| Kryādi | nā/nī/n and retroflex variants |
| Curādi | ay with grade selection and lexical alternatives |

The TSV columns p, a and k encode kartari parasmai, kartari ātmane and
the non-agentive paradigm. The latter requires a compatible karma tag.
Bhāve is restricted to third singular. A field holds the name of a shared
inflection pattern and one or more stem recipes. A leading ! marks a
stored principal part. @ restricts a supplemental recipe to cited cell
indices (0–8, third singular through first plural). The compiler uses
41,390 primary row licenses consisting entirely of operations and 8,593
requiring at least one lexical principal part. A row is one ID, voice
channel and lakāra. Actual execution applies additional grammatical guards.
Where multiple forms are possible the API returns one qualified branch.
The compact trace records the selected family and rule anchors. It does
not derive each exceptional principal part through individual sūtras.

## Source choices and reproducibility

Credit to [ashtadhyayi.com](https://ashtadhyayi.com) and
[Ambuda's Vidyut](https://github.com/ambuda-org/vidyut). See
[ashtadhyayi.com terms](THIRD_PARTY_ASHTADHYAYI.md) and
[the Vidyut MIT license](THIRD_PARTY_VIDYUT.md).

The offline compiler fits each primary family against all nine cells of
a pinned **machine-generated** paradigm. It retains a parameterization
only where each generated form is an allowed variant. The same corpus
is used for regression checks. Agreement measures implementation
consistency and cannot independently certify Sanskrit correctness.
The four disputed readings follow the pinned upadeśa and its compatible
paradigm, with SLP1 bases 01.0648 kziv, 01.1048 sUkzy, 10.0037 adw and
10.0397 raNg. Alternate lexical spellings remain in lexical_source_044.tsv.
No passive license is borrowed across those spelling conflicts.

The 969 supplementary rows join to the Monier-Williams diagnostic data
by gaṇa, proposed upadeśa and proposed artha. The last two are conjectural
in the upstream data. Two sarj entries share that key. Both retain both
dictionary IDs and admit only common evidence. Cross-root exclusions
are applied before accepting whole tokens. A missing voice can use a
cited voice only when a specific form also matches. The supplemental
compiler checks the class-specific present and other productive families
seen on at least two primary identities. Unresolved ambiguity is withheld.

Place these inputs in one directory, keeping the upstream names.

* [ashtadhyayi.com pinned directory](https://github.com/ashtadhyayi-com/data/tree/1ad4bfdf66bf73763e4be689d37382e46288bfe4/dhatu) —
  dhatuforms_vidyut_shuddha_kartari.txt and dhatuforms_vidyut_shuddha_karmani.txt
* [Vidyut pinned directory](https://github.com/ambuda-org/vidyut/tree/b93b06f6e82f3205fa0ab7a3fc648171616a7fe6/vidyut-prakriya/data) —
  extra-dhatu-specs.tsv and extra-dhatu-cross-root.tsv

The tools check SHA-256 for canonical JSON and raw TSV before use.

```sh
PYTHONPATH=. python tools/build_gana_045.py "$INPUT_DIRECTORY"
python -m unittest discover -s tests
PYTHONPATH=. python tools/audit_gana_045.py --out docs --reference "$INPUT_DIRECTORY"
```

For native-only verification without development data, omit --reference
and choose a different output folder. All supported calls must return a
nonempty output and trace. The audit replays the first new-path history
per root and lakāra and compares every covered output when given sources.

## Validation

326 tests ran, 315 passed, 11 optional reference tests skipped, zero failures.
Across 1,899,612 requests the API completed 398,229 and withheld 1,501,383.
The withheld count includes inadmissible requests. The audit found 397,876
primary matches, 343 exact supplemental citations, nine retained √as perfect
forms and one separately tested Vedic form. The comparator uses √bhū for
the perfect of √as. The engine retains āsa and its inflection as documented
in [Whitney, Sanskrit Grammar, scan 268](https://en.wikisource.org/wiki/Page:Sanskrit_Grammar_by_Whitney_p1.djvu/268)
and §800. It checks all nine expected strings explicitly.

The regression loop corrected the first singular imperative ṇ, the
augmented chid junction, the simple future and conditional of iṣ, and
active-only allomorphs leaking into 15 middle cells. Remaining differences
outside the explicitly documented perfect alternative were zero on the
compared set. The installed wheel reproduced the same request totals and comparison results.

[Machine-readable summary](GANA_045_AUDIT.json) · [Per-root ledger](GANA_045_ROOT_COVERAGE.tsv)
