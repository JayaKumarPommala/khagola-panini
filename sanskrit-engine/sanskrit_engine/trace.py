from dataclasses import dataclass

@dataclass(frozen=True)
class Event:
    rule: str
    operation: str
    before: str
    after: str
