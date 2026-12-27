"""Convert indexed input events to the grammar's explicit phoneme tokens."""
from . import text_index
from .sandhi import join_tokens

# The index preserves a wider alphabet than the current grammar supports.
_SLP = 'aiufxeoEOAIUF' + 'kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh' + 'MHL'
_IAST = (
    'a i u ṛ ḷ e o ai au ā ī ū ṝ '
    'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h '
    'ṃ ḥ ḻ'
).split()
assert len(_SLP) == len(_IAST)
_TO_IAST = dict(zip(_SLP, _IAST))


def tokens_from_text(text, *, profile):
    """Read one segment. Explicit ITRANS barriers delimit spelling only."""
    events = text_index.lex(text, profile)
    tokens = []
    for event in events:
        if event.kind == 'barrier':
            continue
        if event.kind != 'phoneme':
            raise ValueError(f'unsupported {event.kind} at byte {event.start}')
        for symbol in event.symbols:
            if symbol not in _TO_IAST:
                raise ValueError(f'phoneme {symbol!r} outside grammar scope at byte {event.start}')
            tokens.append(_TO_IAST[symbol])
    if not tokens:
        raise ValueError('empty segment')
    return tuple(tokens)


def join_text(left, right, *, profile, script='iast', **context):
    """Join segments in an indexed input profile using the bounded sandhi rules."""
    return join_tokens(tokens_from_text(left, profile=profile),
                       tokens_from_text(right, profile=profile),
                       left=left, right=right, script=script, **context)
