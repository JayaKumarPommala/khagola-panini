"""Bounded native grammatical metalanguage over explicit phonemes and terms.

The caller supplies already established morphology/semantic context. These
operations interpret instructions and designations; they do not infer a full
derivation, replace the compiler's precedence policy, or invent licenses.
"""
from dataclasses import dataclass
from .phonology import ALL, VOWELS, CONSONANTS
from .positions import checked
from .savarna import family, expand_families
from .pratyahara import expand
from .designations import grade
from .samjna import Tag

SHORT = frozenset(("a","i","u","ṛ","ḷ"))
DURATION = {s: 1 if s in SHORT else 2 for s in VOWELS}
IK = frozenset(("i","ī","u","ū","ṛ","ṝ","ḷ"))
YAN = {"y":"i","v":"u","r":"ṛ","l":"ḷ"}
EC_SHORT = {"e":"i","ai":"i","o":"u","au":"u"}


@dataclass(frozen=True)
class Operation:
    rule: str
    output: tuple
    reason: str


def _flag(*flags):
    if any(type(x) is not bool for x in flags):
        raise ValueError("explicit Boolean grammatical context required")


def _sound(sound):
    if sound not in ALL:
        raise ValueError("unknown phoneme")


def grade_ik(sound, operation, *, licensed):
    """1.1.3 on supported ik vowels, with the grade license supplied."""
    _flag(licensed)
    if not licensed:
        return None
    out = grade(sound, operation, licensed=True)
    # 1.1.51 augments the a/ā substitute of ṛ with r; not a license to grade.
    return (Operation("1.1.3",out,"licensed ik replacement"),) + (
        (Operation("1.1.51",out,"ṛ substitute has following r"),) if sound in ("ṛ","ṝ") else ())


def consonant_clusters(sounds):
    """1.1.7 maximal contiguous spans of two or more consonants."""
    sounds = checked(sounds)
    runs = []
    start = None
    for i,s in enumerate(sounds + (None,)):
        if s in CONSONANTS:
            if start is None:
                start = i
        elif start is not None:
            if i-start >= 2:
                runs.append((start,i,Tag("saṃyoga","1.1.7","uninterrupted consonants")))
            start = None
    return tuple(runs)


def nasal_designation(sound, *, oral, nasal):
    """1.1.8 designation from known simultaneous oral/nasal articulation."""
    _sound(sound); _flag(oral,nasal)
    return Tag("anunāsika","1.1.8","oral and nasal articulation") if oral and nasal else None


def savarna_pair(a,b):
    """1.1.9–10 for supported plain vowels and traditional stop rows.

    No cross vowel/consonant equivalence. This is an inventory-level test
    rather than nasalization, tone or pluta analysis.
    """
    _sound(a);_sound(b)
    jhal = frozenset(CONSONANTS) - frozenset(("y","v","r","l","ñ","m","ṅ","ṇ","n"))
    if (a in VOWELS and b in jhal) or (b in VOWELS and a in jhal):
        return False, "1.1.10"
    if a in ("ṃ","ḥ") or b in ("ṃ","ḥ"):
        raise ValueError("anusvāra/visarga articulation is outside this domain")
    return b in family(a), "1.1.9"


def optional_instruction(expression):
    """1.1.44 interprets explicit na vā, not inferred optionality."""
    if expression == ("na","vā"):
        return Tag("vibhāṣā","1.1.44","explicit na vā")
    return None


def samprasarana(sound, *, licensed):
    """1.1.45 designation of an ik replacement for a yaṇ."""
    _sound(sound);_flag(licensed)
    if licensed and sound in YAN:
        return Operation("1.1.45",(YAN[sound],),"licensed yaṇ-to-ik substitution")
    return None


def ec_shortening(sound, *, licensed):
    """1.1.48: ec has ik as its prescribed short replacement."""
    _sound(sound);_flag(licensed)
    if licensed and sound in EC_SHORT:
        return Operation("1.1.48",(EC_SHORT[sound],),"licensed ec short substitution")
    return None


def instruction_target(terms, index, case, *, explicit_relation=False):
    """1.1.49,66,67: substitution target under explicit instructional case.

    Genitive marks the term itself when no other syntactic relation is
    established. Locative selects the preceding term, ablative the next.
    There is no wraparound at a boundary.
    """
    terms=tuple(terms);_flag(explicit_relation)
    if not 0<=index<len(terms) or case not in ("genitive","locative","ablative"):
        raise ValueError("instruction index/case invalid")
    if explicit_relation:
        return None
    delta,rule={"genitive":(0,"1.1.49"),"locative":(-1,"1.1.66"),
                "ablative":(1,"1.1.67")}[case]
    target=index+delta
    return Operation(rule,(target,terms[target]),"instruction case selects locus") if 0<=target<len(terms) else None


def closest_substitute(sound,candidates):
    """1.1.50 in the unambiguous same-family versus other-family subdomain.

    More than one equally similar candidate is unresolved, not ordered by
    list position. No claim about all articulatory ranking criteria.
    """
    _sound(sound)
    candidates=tuple(dict.fromkeys(candidates))
    for x in candidates:_sound(x)
    same=[x for x in candidates if x in family(sound)]
    if len(same)!=1:
        return None
    return Operation("1.1.50",tuple(same),"unique candidate in the same phoneme family")


def replace_initial(following,replacement,*,licensed):
    """1.1.54 for a subsequent term, with an established substitute."""
    following=checked(following); replacement=checked(replacement);_flag(licensed)
    return Operation("1.1.54",replacement+following[1:],"initial of following term") if licensed else None


def retained_features(original, substitute, *, phoneme_dependent):
    """1.1.56: non-al grammatical properties follow the substituted locus."""
    _flag(phoneme_dependent)
    original,substitute=frozenset(original),frozenset(substitute)
    if phoneme_dependent:
        return None
    return Operation("1.1.56",tuple(sorted(original|substitute)),"non-phoneme rule sees source features")


@dataclass(frozen=True)
class DeletedTerm:
    original: tuple
    kind: str
    mode: str
    visible: tuple = ()


def lopa(sounds, *, kind, mode="ordinary"):
    """1.1.60 absence; 1.1.61 lu-class names only on affixes."""
    sounds=checked(sounds)
    if kind not in ("pratyaya","dhatu","stem","sound") or mode not in ("ordinary","luk","ślu","lup"):
        raise ValueError("unknown deletion kind/mode")
    if mode!="ordinary" and kind!="pratyaya":
        raise ValueError("lu-class deletion requires an affix")
    return DeletedTerm(sounds,kind,mode), ("1.1.60",) + (("1.1.61",) if mode!="ordinary" else ())


def affix_effect(deleted, *, anga_operation):
    """1.1.62–63: elided suffix conditions, with lu-class aṅga exclusion."""
    _flag(anga_operation)
    if not isinstance(deleted,DeletedTerm) or deleted.kind!="pratyaya":
        return None
    if deleted.mode!="ordinary" and anga_operation:
        return Operation("1.1.63",(),"lu-class affix blocks an aṅga operation")
    return Operation("1.1.62",deleted.original,"elided suffix remains grammatical condition")


def expression_matches(reference, actual, *, technical=False, technical_expansion=()):
    """1.1.68: ordinary words designate their own form, not their meanings."""
    _flag(technical)
    if not isinstance(reference,str) or not isinstance(actual,str):
        raise ValueError("forms required")
    if technical:
        return actual in technical_expansion, None
    return actual==reference, "1.1.68"


def eligible_savarna(sounds, *, term_kind, aṇ_or_udit):
    """1.1.69: aṇ/udit reference expansion except an affix reference."""
    sounds=checked(sounds);_flag(aṇ_or_udit)
    if term_kind not in ("reference","pratyaya"):
        raise ValueError("unknown reference kind")
    if aṇ_or_udit and term_kind!="pratyaya":
        return Operation("1.1.69",expand_families(sounds),"licensed savarṇa expansion")
    return None


def tapara(sound,candidates):
    """1.1.70: restrict a vowel reference to the specified duration."""
    _sound(sound)
    if sound not in VOWELS:
        raise ValueError("duration-bearing vowel required")
    candidates=checked(candidates)
    return Operation("1.1.70",tuple(x for x in candidates if x in VOWELS and DURATION[x]==DURATION[sound]),
                     "same total duration in the supported vowel inventory")


def pratyahara(start,marker,**occurrences):
    """1.1.71: payload through terminal it-marker, without markers."""
    return Operation("1.1.71",expand(start,marker,**occurrences).sounds,"start plus terminal it")


def ending_target(sequence,ending,*,licensed):
    """1.1.72 in the supported tadanta domain (not a universal suffix match)."""
    sequence=checked(sequence);ending=checked(ending);_flag(licensed)
    return Operation("1.1.72",sequence,"qualified term ends with referenced phonemes") if licensed and sequence[-len(ending):]==ending else None


def vowel_quantity(sound,*,matras):
    """1.2.27–28: one/two/three mātrās denote hrasva/dīrgha/pluta of vowels."""
    _sound(sound)
    if type(matras) is not int or matras not in (1,2,3):
        raise ValueError("explicit 1,2,3 mātrās required")
    if sound not in VOWELS:
        return ()
    return (Tag(("hrasva","dīrgha","pluta")[matras-1],"1.2.27","duration in u-units"),
            Tag("ac","1.2.28","vowel restriction"))


def accent_designation(sound, contour):
    """1.2.29–31 symbolic oral pitch, not calibrated Hz."""
    _sound(sound)
    if sound not in VOWELS:
        return None
    mapping={("high",):("udātta","1.2.29"),("low",):("anudātta","1.2.30"),
             ("high","low"):("svarita","1.2.31")}
    match=mapping.get(tuple(contour))
    return Tag(*match,"explicit symbolic pitch") if match else None


def svarita_initial(matras):
    """1.2.32 first half of a short-vowel mātrā is udātta in svarita."""
    from fractions import Fraction
    if type(matras) is not int or matras not in (1,2,3):
        raise ValueError("vowel duration required")
    return Operation("1.2.32",(Fraction(1,2),Fraction(matras)-Fraction(1,2)),
                     "udātta initial interval and remaining interval")


def aprkta(form):
    from .it_rules import Upadesa,delete_markers
    if not isinstance(form,Upadesa):
        raise ValueError("typed instruction required")
    if form.kind=="pratyaya" and len(delete_markers(form))==1:
        return Tag("apṛkta","1.2.41","one surviving affix phoneme")
    return None


def upasarjana(members, first_case_indices, *, compound_instruction):
    """1.2.43: nominative in the *prescribing rule*, not surface case."""
    _flag(compound_instruction)
    members=tuple(members); ids=tuple(first_case_indices)
    if any(type(i) is not int or not 0<=i<len(members) for i in ids):
        raise ValueError("instruction index invalid")
    if compound_instruction:
        return tuple((i,members[i],Tag("upasarjana","1.2.43","nominatively specified in compound rule")) for i in ids)
    return ()


def yathasamkhya(left,right):
    """1.3.10 positional correspondence of equally numbered lists."""
    left,right=tuple(left),tuple(right)
    if not left or len(left)!=len(right):
        return None
    return Operation("1.3.10",tuple(zip(left,right)),"pair by stated order")


TING = (
    ("tip","tas","jhi","sip","thas","tha","mip","vas","mas"),
    ("ta","ātām","jha","thās","āthām","dhvam","iḍ","vahi","mahiṅ"),
)
SUP = (
    ("su","au","jas"),("am","auṭ","śas"),("ṭā","bhyām","bhis"),
    ("ṅe","bhyām","bhyas"),("ṅasi","bhyām","bhyas"),
    ("ṅas","os","ām"),("ṅi","os","sup"),
)
NUMBERS=("ekavacana","dvivacana","bahuvacana")
PERSONS=("prathama","madhyama","uttama")


def ting_designations(pada,index):
    """1.4.101–102,104. Index in an actual ordered tiṅ inventory."""
    if pada not in ("parasmaipada","ātmanepada") or type(index) is not int or not 0<=index<9:
        raise ValueError("tiṅ inventory coordinates invalid")
    name=TING[pada=="ātmanepada"][index]
    return name,(Tag(PERSONS[index//3],"1.4.101","successive triplets"),
                 Tag(NUMBERS[index%3],"1.4.102","positions within triplet"),
                 Tag("vibhakti","1.4.104","tiṅ designation"))


def sup_designations(case_index,number_index):
    """1.4.103–104. Position retains syncretic ending identity."""
    if type(case_index) is not int or type(number_index) is not int or not 0<=case_index<7 or not 0<=number_index<3:
        raise ValueError("suP inventory coordinates invalid")
    return SUP[case_index][number_index],(Tag(NUMBERS[number_index],"1.4.103","suP triplet position"),
           Tag("vibhakti","1.4.104","suP designation"))


def verb_person(*, aligned_pronoun=None):
    """1.4.105,107,108: person of co-referential expressed/understood pronoun."""
    if aligned_pronoun not in (None,"yuṣmad","asmad","other"):
        raise ValueError("pronoun identity or other required")
    name,rule={"yuṣmad":("madhyama","1.4.105"),"asmad":("uttama","1.4.107")}.get(aligned_pronoun,("prathama","1.4.108"))
    return Tag(name,rule,"same-referent pronoun or remaining case")


def speech_boundary(left,right=None,*,intervening=()):
    """1.4.109–110: phoneme adjacency vs pause; no acoustic threshold assumed.

    Right is absent only when a real pause is explicitly represented; an
    intervening phoneme prevents direct adjacency.
    """
    _sound(left)
    if right is None:
        if intervening:
            raise ValueError("pause boundary has no intervening phoneme")
        return Tag("avasāna","1.4.110","pause")
    _sound(right)
    if intervening:
        checked(intervening)
        return None
    return Tag("saṃhitā","1.4.109","direct phoneme adjacency")
