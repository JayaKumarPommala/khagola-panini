"""Localized metarule execution; no global grammar conflict solver."""
from .phonology import ALL,VOWELS
from .meta_028 import single_edges
from .visibility import tripadi_visible

EXCEPTIONS=frozenset({"pada_final","reduplication","varac","ya_elision","accent",
                      "savarna","anusvara","lengthen","jas","car"})
def previous_vowel_view(original,replacement,*,caused_by_following,operation,
                        operates_before=False,trigger=()):
    """1.1.57–59: retain original vowel for specified readers and exceptions.

    The caller supplies which operation is reading the vowel and its relation
    to the substitution. Recopying the original is limited to reduplication
    caused by a vowel-initial affix; all other exceptions read the replacement.
    """
    if original not in VOWELS:raise ValueError("original must be vowel")
    repl=tuple(replacement)
    if not repl or not set(repl)<=ALL:raise ValueError("invalid replacement")
    if type(caused_by_following) is not bool or type(operates_before) is not bool:
        raise TypeError("explicit Boolean context required")
    if operation=="reduplication" and trigger and trigger[0] in VOWELS and caused_by_following:
        return (original,)
    if caused_by_following and operates_before and operation not in EXCEPTIONS:
        return (original,)
    return repl

def joint_edges(replacement):
    """6.1.85: the single substitute supplies both word-edge positions."""
    return single_edges(replacement)[::-1]

def joint_view(left,right,merged,*,operation):
    """6.1.86: original boundary protects ṣatva and tuk evaluation."""
    left,right,merged=map(tuple,(left,right,merged))
    if not all((left,right,merged)) or not set(left+right+merged)<=ALL:
        raise ValueError("invalid segments")
    return (left,right) if operation in {"satva","tuk"} else (merged,)

def final_n_view(original,*,reader,following_krt=False):
    """8.2.2: hide completed final-n loss from designated readers."""
    original=tuple(original)
    if not original or original[-1]!="n" or not set(original)<=ALL:
        raise ValueError("expected original n-final stem")
    if reader in {"sup","accent","designation"} or (reader=="tuk" and following_krt):
        return original
    return original[:-1]

def mu_visible(reader,*,following_affix):
    """8.2.3: mu is not asiddha in relation to the case-affix nā."""
    if following_affix=="ना":return True
    return tripadi_visible("8.2.80",reader)

def svarita_after_udatta(tones,*,school):
    """8.4.67: block dependent svarita before raised/svarita tone, except
    for the specified teachers; original accent sequence drives the decision."""
    tones=tuple(tones)
    allowed={"udatta","anudatta","svarita","independent_svarita"}
    if not set(tones)<=allowed:raise ValueError("invalid tones")
    except_school=school in {"गार्ग्य","काश्यप","गालव"}
    return tuple("svarita" if i>0 and t=="anudatta" and tones[i-1]=="udatta"
                 and (except_school or i+1==len(tones) or tones[i+1] not in
                      {"udatta","svarita","independent_svarita"}) else t
                 for i,t in enumerate(tones))
