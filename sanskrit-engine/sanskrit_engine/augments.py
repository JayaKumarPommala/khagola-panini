"""Place a licensed augment using its it markers, 1.1.46–47."""
from dataclasses import dataclass
from .it_rules import Upadesa, Marker, identify, delete_markers
from .positions import checked, ti
from .tripadi import rule_key


@dataclass(frozen=True)
class Attachment:
    output: tuple[str, ...]
    position: int
    placement_rule: str
    license_rule: str
    payload: tuple[str, ...]
    markers: tuple[Marker, ...]


def attach(target, augment: Upadesa, *, license_rule: str) -> Attachment:
    """Place a previously licensed augment on an explicit target.

    ṭit and kit select the beginning and end. Mit selects the position
    after the final vowel. Ambiguous placement markers require review.
    """
    target = checked(target)
    rule_key(license_rule)
    if augment.kind != "agama":
        raise ValueError("an explicitly typed augment is required")
    markers = identify(augment).markers
    placements = {m.sound for m in markers if m.sound in ("ṭ","k","m")}
    if len(placements) != 1:
        raise ValueError("augment must have exactly one placement marker type")
    marker = placements.pop()
    if marker == "ṭ":
        position, rule = 0, "1.1.46"
    elif marker == "k":
        position, rule = len(target), "1.1.46"
    else:
        position, rule = ti(target).start + 1, "1.1.47"
    payload = delete_markers(augment)
    if not payload:
        raise ValueError("augment has no remaining phonemes")
    return Attachment(target[:position]+payload+target[position:], position, rule,
                      license_rule, payload, markers)
