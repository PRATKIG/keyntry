"""Tokens, light stemming and search intent."""

from __future__ import annotations

import re

STOP = set("a an and are at be by can do does for from i in into is it my of on or our the to with you your".split())
TRANSACTIONAL = set("buy cheap coupon deal deals discount download hire order price prices pricing quote sale".split())
COMMERCIAL = set("alternative alternatives best compare comparison review reviews top versus vs".split())
NAVIGATIONAL = set("login signin website app support".split())
QUESTION = set("how what when where which who why guide tutorial ideas examples meaning tips".split())
PHRASES = {"near me": "transactional", "for sale": "transactional", "sign in": "navigational", "log in": "navigational"}
YEAR = re.compile(r"20\d\d")


def tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower().replace("'", "").replace("\u2019", ""))


def stem(word: str) -> str:
    """Fold plurals, -ing and -ed. Crude, but both sides of a match get the same treatment."""
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    elif len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        word = word[:-1]
    for ending in ("ing", "ed"):
        root = word.removesuffix(ending)
        if root != word and len(root) >= 3 and re.search("[aeiouy]", root):
            word = root[:-1] if root[-1] == root[-2] and root[-1] not in "lsz" else root
            break
    return word.removesuffix("e") if len(word) > 3 else word


def intent(text: str) -> str:
    """Buying words beat comparison words, which beat question words."""
    lowered = " ".join(tokens(text))
    for phrase, kind in PHRASES.items():
        if phrase in lowered:
            return kind
    words = set(lowered.split())
    for group, kind in ((TRANSACTIONAL, "transactional"), (COMMERCIAL, "commercial"), (NAVIGATIONAL, "navigational")):
        if words & group:
            return kind
    return "informational"


def topic_terms(text: str) -> set[str]:
    """What a phrase is about, without the words that only signal intent."""
    words = tokens(text)
    signals = STOP | TRANSACTIONAL | COMMERCIAL | NAVIGATIONAL | QUESTION | {"near", "me"}
    core = [w for w in words if w not in signals and not YEAR.fullmatch(w)]
    return {stem(w) for w in core or words}
