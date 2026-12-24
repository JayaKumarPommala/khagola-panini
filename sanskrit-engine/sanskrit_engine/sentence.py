"""Bounded sentence hypothesis enumeration from explicit role frames.

Frames are caller-supplied evidence, not a complete Pāṇinian kāraka grammar.
Case alone never establishes a role. Distinct analyses are retained.
"""
from dataclasses import dataclass
from itertools import product
from .registry import FeatureBundle

@dataclass(frozen=True)
class Word:
    surface: str
    lemma: str
    features: FeatureBundle

@dataclass(frozen=True)
class Role:
    name: str
    cases: tuple[str, ...]
    required: bool = True

@dataclass(frozen=True)
class Frame:
    predicate: int
    roles: tuple[Role, ...]
    evidence: str

@dataclass(frozen=True)
class Edge:
    head: int
    dependent: int
    relation: str
    evidence: str

def analyze(words: tuple[Word, ...], frame: Frame, *, limit=1000):
    """Enumerate injective role assignments for a single supplied predicate."""
    if not 0 <= frame.predicate < len(words) or not frame.evidence.strip():
        raise ValueError("valid predicate and frame evidence required")
    if limit < 1 or len({r.name for r in frame.roles}) != len(frame.roles):
        raise ValueError("positive limit and unique roles required")
    choices = []
    for role in frame.roles:
        if not role.name or not role.cases:
            raise ValueError("role name and cases required")
        options = tuple(i for i,w in enumerate(words)
                        if i != frame.predicate and w.features.case in role.cases)
        choices.append(options if role.required else (None,) + options)
    results = []
    for assignment in product(*choices):
        used = [i for i in assignment if i is not None]
        if len(used) != len(set(used)):
            continue
        if len(results) == limit:
            raise OverflowError("hypothesis limit exceeded")
        results.append(tuple(Edge(frame.predicate,i,role.name,frame.evidence)
                             for role,i in zip(frame.roles,assignment) if i is not None))
    return tuple(results)

def agree(a: FeatureBundle, b: FeatureBundle, axes=("case","number","gender")):
    """Return True, False or None for compatible, conflicting or unknown."""
    if any(axis not in FeatureBundle.__dataclass_fields__ for axis in axes):
        raise ValueError("unknown feature axis")
    pairs = [(getattr(a,axis),getattr(b,axis)) for axis in axes]
    if any(x is not None and y is not None and x != y for x,y in pairs):
        return False
    return None if any(x is None or y is None for x,y in pairs) else True

def role_from_case(name, decision, *, required=True):
    """Build a sentence role from explicitly licensed case alternatives."""
    if decision.status != "assigned" or decision.role != name:
        raise ValueError("an assigned decision for the same role is required")
    return Role(name,tuple(dict.fromkeys(o.case for o in decision.options)),required)
