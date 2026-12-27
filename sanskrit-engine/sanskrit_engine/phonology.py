"""Strict, word-local IAST/Devanagari phoneme conversion."""
import unicodedata

VOWELS = dict(zip(
    ("a","ā","i","ī","u","ū","ṛ","ṝ","ḷ","e","ai","o","au"),
    ("अ","आ","इ","ई","उ","ऊ","ऋ","ॠ","ऌ","ए","ऐ","ओ","औ")))
MATRAS = dict(zip(VOWELS, ("","ा","ि","ी","ु","ू","ृ","ॄ","ॢ","े","ै","ो","ौ")))
CONSONANTS = dict(zip(
    ("k","kh","g","gh","ṅ","c","ch","j","jh","ñ","ṭ","ṭh","ḍ","ḍh","ṇ",
     "t","th","d","dh","n","p","ph","b","bh","m","y","r","l","v","ś","ṣ","s","h"),
    ("क","ख","ग","घ","ङ","च","छ","ज","झ","ञ","ट","ठ","ड","ढ","ण",
     "त","थ","द","ध","न","प","फ","ब","भ","म","य","र","ल","व","श","ष","स","ह")))
CONSONANTS["ḻ"] = "ळ"  # Retroflex lateral, distinct from vocalic ḷ
MARKS = {"ṃ":"ं","ḥ":"ः"}
ALL = set(VOWELS) | set(CONSONANTS) | set(MARKS)
LONGEST = sorted(ALL, key=lambda x: (-len(x), x))

def parse(text: str, script: str = "iast") -> tuple[str, ...]:
    text = unicodedata.normalize("NFC", text.strip())
    if not text:
        raise ValueError("empty segment")
    if script == "iast":
        text = text.lower()
        result = []
        while text:
            token = next((t for t in LONGEST if text.startswith(t)), None)
            if token is None:
                raise ValueError(f"unsupported IAST sequence: {text!r}")
            result.append(token)
            text = text[len(token):]
        return tuple(result)
    if script != "devanagari":
        raise ValueError("script must be iast or devanagari")
    iv = {v:k for k,v in VOWELS.items()}
    ic = {v:k for k,v in CONSONANTS.items()}
    im = {v:k for k,v in MATRAS.items() if v}
    marks = {v:k for k,v in MARKS.items()}
    result = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in ic:
            result.append(ic[ch])
            i += 1
            if i < len(text) and text[i] == "्":
                i += 1
            elif i < len(text) and text[i] in im:
                result.append(im[text[i]])
                i += 1
            else:
                result.append("a")
        elif ch in iv or ch in marks:
            result.append(iv.get(ch, marks.get(ch)))
            i += 1
        else:
            raise ValueError(f"unsupported Devanagari character at {i}: {ch!r}")
    return tuple(result)

def render(tokens: tuple[str, ...], script: str = "iast") -> str:
    if any(t not in ALL for t in tokens):
        raise ValueError("unknown phoneme")
    if script == "iast":
        return "".join(tokens)
    if script != "devanagari":
        raise ValueError("script must be iast or devanagari")
    out = []
    pending = False
    for t in tokens:
        if t in CONSONANTS:
            if pending:
                out.append("्")
            out.append(CONSONANTS[t])
            pending = True
        elif t in VOWELS:
            out.append(MATRAS[t] if pending else VOWELS[t])
            pending = False
        else:
            if pending:
                out.append("्")
            out.append(MARKS[t])
            pending = False
    if pending:
        out.append("्")
    return "".join(out)
