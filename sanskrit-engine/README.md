# Sanskrit engine

A small, executable Sanskrit processing engine inspired by Pāṇini's
Aṣṭādhyāyī. Python 3.10+ and the standard library suffice for running it.

## Run

From this directory

```sh
python3 -m sanskrit_engine join deva indra
python3 -m sanskrit_engine join देव इन्द्र --script devanagari
python3 -m sanskrit_engine inflect राम nominative plural --script devanagari
python3 -m sanskrit_engine rules
python3 -m unittest discover -s tests -v
```

The first two commands produce devendra and देवेन्द्र respectively, with a
rule trace. The inflection example produces रामाः. Optional installation
with `python3 -m pip install .` provides the `sanskrit-engine` command.

## Implemented scope

| Operation | Coverage |
|---|---|
| Phonology | Strict word-local IAST and Devanagari conversion for the listed Sanskrit sounds |
| Vowel sandhi | 6.1.77, 6.1.87, 6.1.88, 6.1.101 at one explicitly supplied boundary |
| Nominals | Surface nominative, accusative and vocative, each in singular, dual and plural, for caller-declared regular masculine a-stems |
| Trace | Sandhi rule ID, input sounds, replacement and supporting 1.1.51 where relevant |

The caller supplies segmentation and the grammatical context. Sandhi does not
infer whether two words are in saṃhitā. Use `--protected` when the boundary
has already been determined to be protected. Unsupported junctions return an
explicit status and no proposed output. The CLI exits with status 1 for those
junctions and 2 for invalid arguments.

Nominal forms use a compiled surface paradigm. They do not execute the
complete suP derivation. A stem ending in a consonant plus a is a necessary
shape check, not proof of masculine regular-class membership. The caller
must establish that membership.

## Limits

No complete Aṣṭādhyāyī interpreter, automatic rule-conflict resolver, Vedic
accent processing, consonant or visarga sandhi, general morphology, parsing,
or semantic analysis is implemented. Vowel junctions involving ḷ and junctions
starting with e, ai, o or au are outside this subset. The engine does not
automatically infer exceptions, lexical restrictions, pluta or pragṛhya
status. The caller must establish eligible contexts before applying rules.

The research registry marks textual audits as incomplete. This independent
prototype does not promote the registry's proposed formalizations to
verified general rules.

## Layout

- `sanskrit_engine/phonology.py` handles sound tokens and scripts.
- `sanskrit_engine/sandhi.py` handles bounded junctions and traces.
- `sanskrit_engine/nominals.py` holds the surface paradigm.
- `tests/` contains example, vowel-pair, guard, script and CLI tests.
- `docs/SOURCES.md` records textual sources and scope.

## Python API

```python
from sanskrit_engine import join, inflect
assert join("deva", "indra").output == "devendra"
assert inflect("rāma", "accusative", "plural").output == "rāmān"
```
