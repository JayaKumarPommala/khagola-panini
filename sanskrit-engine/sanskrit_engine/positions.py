"""Positional designations over phoneme sequences, Aṣṭādhyāyī 1.1.64–65."""
from dataclasses import dataclass
from .phonology import ALL, VOWELS


@dataclass(frozen=True)
class Span:
    start: int
    stop: int
    rule: str

    def extract(self, sounds):
        return tuple(sounds)[self.start:self.stop]


def checked(sounds):
    sounds = tuple(sounds)
    if not sounds or any(s not in ALL for s in sounds):
        raise ValueError("nonempty phoneme sequence required")
    return sounds


def ti(sounds):
    """The final vowel and everything after it, under 1.1.64."""
    sounds = checked(sounds)
    for i in range(len(sounds)-1,-1,-1):
        if sounds[i] in VOWELS:
            return Span(i,len(sounds),"1.1.64")
    raise ValueError("ṭi requires a vowel")


def upadha(sounds):
    """The phoneme immediately before the final phoneme, under 1.1.65."""
    sounds = checked(sounds)
    if len(sounds) < 2:
        raise ValueError("upadhā requires at least two phonemes")
    return Span(len(sounds)-2,len(sounds)-1,"1.1.65")
