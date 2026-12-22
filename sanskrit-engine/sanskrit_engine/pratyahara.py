"""Māheśvara sound-list indexing. Markers are stored separately from sounds."""
from dataclasses import dataclass

# Each row consists of payload sounds and its final technical marker.
ROWS = (
    (("a","i","u"),"Ṇ"), (("ṛ","ḷ"),"K"), (("e","o"),"Ṅ"),
    (("ai","au"),"C"), (("h","y","v","r"),"Ṭ"), (("l",),"Ṇ"),
    (("ñ","m","ṅ","ṇ","n"),"M"), (("jh","bh"),"Ñ"),
    (("gh","ḍh","dh"),"Ṣ"), (("j","b","g","ḍ","d"),"Ś"),
    (("kh","ph","ch","ṭh","th","c","ṭ","t"),"V"),
    (("k","p"),"Y"), (("ś","ṣ","s"),"R"), (("h",),"L"),
)

@dataclass(frozen=True)
class Expansion:
    start: str
    marker: str
    start_row: int
    end_row: int
    sounds: tuple[str, ...]

def expand(start: str, marker: str, *, start_occurrence: int = 0,
           marker_occurrence: int = 0) -> Expansion:
    """Expand a start and terminal marker, with explicit zero-based occurrence
    selection for repeated sounds or markers. Row numbers in output are 1-based.
    This gives list payload only. It does not apply savarṇa extension.
    """
    if min(start_occurrence, marker_occurrence) < 0:
        raise ValueError("occurrences must be nonnegative")
    positions = [(i,j) for i,(sounds,_) in enumerate(ROWS)
                 for j,s in enumerate(sounds) if s == start]
    if start_occurrence >= len(positions):
        raise ValueError("start occurrence not found")
    i,j = positions[start_occurrence]
    ends = [k for k in range(i,len(ROWS)) if ROWS[k][1] == marker]
    if marker_occurrence >= len(ends):
        raise ValueError("terminal marker occurrence not found after start")
    end = ends[marker_occurrence]
    payload = ROWS[i][0][j:] + tuple(s for row,_ in ROWS[i+1:end+1] for s in row)
    return Expansion(start, marker, i+1, end+1, payload)
