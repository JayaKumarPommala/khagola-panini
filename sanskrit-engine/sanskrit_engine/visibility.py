"""Rule-relative history with stable token identities and variable-width edits.

The caller supplies visibility policy. The default models the bounded
Tripādī ordering used by TripadiHistory, with all pre-Tripādī writes in base.
"""
from dataclasses import dataclass
from .tripadi import rule_key, is_tripadi

@dataclass(frozen=True)
class Token:
    id: int
    sound: str

@dataclass(frozen=True)
class Edit:
    rule: str
    left: int | None
    right: int | None
    removed: tuple[Token, ...]
    inserted: tuple[Token, ...]

@dataclass(frozen=True)
class Projection:
    tokens: tuple[Token, ...]
    visible: tuple[Edit, ...]
    hidden: tuple[Edit, ...]

def tripadi_visible(writer: str, reader: str) -> bool:
    return is_tripadi(reader) and rule_key(writer) < rule_key(reader)

class VisibilityError(ValueError):
    pass

class EditHistory:
    """Append-only history. Anchors are adjacent outside the replaced span.

    Replay rejects edits whose dependencies are hidden by the visibility policy.
    Same-rule writes are a single pass and cannot read their own changes.
    """
    def __init__(self, base: tuple[str, ...], visible=tripadi_visible):
        if any(not isinstance(s,str) or not s for s in base):
            raise ValueError("nonempty symbols required")
        self.base = tuple(Token(i,s) for i,s in enumerate(base))
        self._next = len(self.base)
        self._edits = []
        self.visible = visible

    @staticmethod
    def _replay(tokens, edit):
        ids = [t.id for t in tokens]
        try:
            start = 0 if edit.left is None else ids.index(edit.left) + 1
            stop = len(tokens) if edit.right is None else ids.index(edit.right)
        except ValueError as exc:
            raise VisibilityError("hidden edit dependency") from exc
        if stop < start or tuple(tokens[start:stop]) != edit.removed:
            raise VisibilityError("incompatible visible edits")
        return tokens[:start] + edit.inserted + tokens[stop:]

    def view(self, rule: str) -> Projection:
        rule_key(rule)
        tokens = self.base
        shown, hidden = [], []
        for edit in self._edits:
            if self.visible(edit.rule,rule):
                tokens = self._replay(tokens,edit)
                shown.append(edit)
            else:
                hidden.append(edit)
        return Projection(tokens,tuple(shown),tuple(hidden))

    def edit(self, rule: str, start: int, stop: int,
             replacement: tuple[str, ...]) -> Edit:
        if not is_tripadi(rule):
            raise ValueError("base must contain the completed pre-Tripādī state")
        if self._edits and rule_key(rule) < rule_key(self._edits[-1].rule):
            raise ValueError("writes must follow rule order")
        tokens = self.view(rule).tokens
        if not 0 <= start <= stop <= len(tokens):
            raise IndexError("invalid half-open span")
        if any(not isinstance(s,str) or not s for s in replacement):
            raise ValueError("nonempty symbols required")
        removed = tokens[start:stop]
        if tuple(t.sound for t in removed) == tuple(replacement):
            raise ValueError("no change")
        inserted = tuple(Token(self._next+i,s) for i,s in enumerate(replacement))
        edit = Edit(rule,tokens[start-1].id if start else None,
                    tokens[stop].id if stop < len(tokens) else None,removed,inserted)
        # Check compatibility with writes already made in the same rule pass.
        self._replay(self.surface(),edit)
        self._next += len(inserted)
        self._edits.append(edit)
        return edit

    def surface(self) -> tuple[Token, ...]:
        tokens = self.base
        for edit in self._edits:
            tokens = self._replay(tokens,edit)
        return tokens
