# Source indexing and grammar input

The source index stores original UTF-8 bytes, witness and locator metadata,
byte spans, and phoneme occurrences in SQLite. Repeated ingestion of the
same source and metadata is idempotent. Restoration checks span coverage and
returns the original bytes. The index uses the versioned `sanskrit-ir-1`
SLP1-based symbol IDs. These IDs are separate from the grammar's IAST tokens.

The `devanagari` profile and bounded `itrans53-core` profile share the
index alphabet. The latter supports the aliases and explicit spelling
barriers implemented in `text_index.py`. This is not a complete ITRANS
implementation. Some signs and Vedic marks are retained as source events
without phoneme IDs. Unsupported letters and malformed signs raise errors.

```sh
python3 -m sanskrit_engine.index_cli ingest corpus.sqlite verse.txt \
  --work Aṣṭādhyāyī --witness edition --locator 1.1.1 --profile devanagari
python3 -m sanskrit_engine.index_cli class corpus.sqlite a 3 --savarna
python3 -m sanskrit_engine.index_cli restore corpus.sqlite 1 restored.txt
```

Class queries use zero-based Māheśvara row indices and SLP1 symbols.
The current class expansion covers payloads and optional vowel savarṇa
families. It does not infer consonant savarṇa or contextual grammar.

```python
from sanskrit_engine import join_text
assert join_text("देव", "इन्द्र", profile="devanagari").output == "devendra"
assert join_text("a{}i", "A", profile="itrans53-core").output == "ayā"
```

The adapter passes explicit tokens to the bounded vowel-junction engine,
avoiding a second spelling parse. It accepts one segment per argument and
rejects surface punctuation, accents, unsupported phonemes and other
non-phoneme events. ITRANS spelling barriers are accepted. It does not
infer word boundaries or expand sacred signs. Source indexing preserves a
wider range of material than the grammar can execute.
