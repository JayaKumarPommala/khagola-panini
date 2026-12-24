# Augment placement and positional designations

`augments.attach` takes a target phoneme sequence, a typed augment and the
rule that licenses its use. It identifies and removes the augment's it
markers, then places the remaining sounds. The result records the
placement rule, position, payload and licensing rule.

| Rule | Supported operation |
|---|---|
| 1.1.46 | Place a ṭit augment at the beginning or a kit augment at the end. |
| 1.1.47 | Place a mit augment after the final vowel. |
| 1.1.64 | Select ṭi from the final vowel through the end. |
| 1.1.65 | Select upadhā, the penultimate phoneme. |

The genitive plural path uses ṭit nuṭ before the ending. The neuter
nominative and accusative plural path uses mit num in the stem before
subsequent lengthening. The caller establishes the licensing conditions.
The placement engine does not infer when an augment is required.

```python
from sanskrit_engine.affixes import instruction
from sanskrit_engine.augments import attach
from sanskrit_engine.phonology import parse, render

assert render(attach(parse("ām"), instruction("nuṭ"),
                     license_rule="7.1.54").output) == "nām"
assert render(attach(parse("payas"), instruction("num"),
                     license_rule="7.1.72").output) == "payans"
```

The second example shows placement only. Later phonological changes are
needed for the final form. Exceptional placement, including the treatment
of masj, remains outside this operation.

Sources include [1.1.46](https://vedicreader.com/v/s/1.1.46),
[1.1.47](https://vedicreader.com/v/s/1.1.47),
[1.1.64](https://vedicreader.com/v/s/1.1.64) and
[1.1.65](https://vedicreader.com/v/s/1.1.65), with commentary.
