"""Versioned grammatical sources and explicit rule metadata.

A registry records editorial assertions. It does not infer readings or certify
that an edition has been collated.
"""
from dataclasses import dataclass
from .tripadi import rule_key

@dataclass(frozen=True)
class Rule:
    version: str
    rule_id: str
    text: str
    edition: str
    locator: str
    commentary: str = ""
    evidence: str = "unreviewed"

    def __post_init__(self):
        rule_key(self.rule_id)
        if not all(x.strip() for x in (self.version,self.text,self.edition,self.locator)):
            raise ValueError("version, text, edition and locator are required")
        if self.evidence not in ("unreviewed","reviewed","disputed"):
            raise ValueError("invalid evidence status")

@dataclass(frozen=True)
class ScopeEdge:
    version: str
    child: str
    parent: str

@dataclass(frozen=True)
class FeatureBundle:
    """Independent axes. None means unspecified, never a default value."""
    case: str | None = None
    number: str | None = None
    gender: str | None = None
    person: str | None = None
    tense: str | None = None
    pada: str | None = None
    accent: str | None = None

    def __post_init__(self):
        allowed = {
            "case": ("nominative","accusative","instrumental","dative","ablative","genitive","locative","vocative"),
            "number": ("singular","dual","plural"),
            "gender": ("masculine","feminine","neuter"),
            "person": ("prathama","madhyama","uttama"),
            "tense": ("laṭ","liṭ","luṭ","lṛṭ","leṭ","loṭ","laṅ","liṅ","luṅ","lṛṅ"),
            "pada": ("parasmaipada","ātmanepada"),
            "accent": ("udātta","anudātta","svarita","independent-svarita"),
        }
        for name, values in allowed.items():
            value = getattr(self,name)
            if value is not None and value not in values:
                raise ValueError(f"invalid {name}: {value}")
