"""Tokenising and script checks for Tamil text.

Standard library only. A "word" here is a run of letters or digits with
no space or punctuation inside it. Each word is classed by its script:
Tamil, Latin, mixed (both scripts in one word), number or other.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

WORD_RE = re.compile(r"[^\s.,;:!?\"'()\[\]{}<>|/\\@#$%^&*_+=~`]+")
SENTENCE_SPLIT_RE = re.compile(r"[.!?।\n]+")

# Tamil block: U+0B80 to U+0BFF.
TAMIL_START = "\u0b80"
TAMIL_END = "\u0bff"

# Dependent vowel signs and the pulli. These cannot stand alone: each
# one must follow a Tamil consonant. Written as escapes because the
# bare signs are hard to read in source.
DEPENDENT_SIGNS = {
    "\u0bbe",  # aa sign
    "\u0bbf",  # i sign
    "\u0bc0",  # ii sign
    "\u0bc1",  # u sign
    "\u0bc2",  # uu sign
    "\u0bc6",  # e sign
    "\u0bc7",  # ee sign
    "\u0bc8",  # ai sign
    "\u0bca",  # o sign
    "\u0bcb",  # oo sign
    "\u0bcc",  # au sign
    "\u0bcd",  # pulli (virama)
}
PULLI = "\u0bcd"
AYTHAM = "\u0b83"  # ஃ


def normalise(text: str) -> str:
    """NFC-normalise so two-part vowel signs compare equal."""
    return unicodedata.normalize("NFC", text)


def words(text: str) -> list[str]:
    return WORD_RE.findall(normalise(text))


def sentences(text: str) -> list[str]:
    """Split on sentence-ending punctuation and new lines.

    A decimal point inside a number does not end a sentence because
    the split only happens where the punctuation is followed by a
    space, a new line or the end of the text. The simple approach:
    protect digit.digit first.
    """
    protected = re.sub(r"(\d)\.(\d)", r"\1<DECIMAL>\2", normalise(text))
    parts = []
    for chunk in SENTENCE_SPLIT_RE.split(protected):
        chunk = chunk.replace("<DECIMAL>", ".").strip()
        if WORD_RE.search(chunk):
            parts.append(chunk)
    return parts


def classify(word: str) -> str:
    """Class one word by script: tamil, latin, mixed, number, other."""
    has_tamil = any(TAMIL_START <= ch <= TAMIL_END for ch in word)
    has_latin = any(ch.isascii() and ch.isalpha() for ch in word)
    if has_tamil and has_latin:
        return "mixed"
    if has_tamil:
        return "tamil"
    if has_latin:
        return "latin"
    if any(ch.isdigit() for ch in word):
        return "number"
    return "other"


def script_counts(word_list: list[str]) -> Counter:
    return Counter(classify(w) for w in word_list)


def invalid_sequences(text: str) -> list[str]:
    """Find Tamil character sequences that cannot be right.

    Three checks: a dependent vowel sign or pulli with no consonant
    before it, a pulli followed straight by a vowel sign, and the
    aytham ஃ not followed by a Tamil letter. Each hit is returned as
    a short description with the nearby text, so a human can find it.
    """
    text = normalise(text)
    problems: list[str] = []
    for i, ch in enumerate(text):
        prev = text[i - 1] if i > 0 else ""
        nxt = text[i + 1] if i + 1 < len(text) else ""
        context = text[max(0, i - 6):i + 7].strip()
        if ch in DEPENDENT_SIGNS:
            if prev == PULLI:
                problems.append(f"vowel sign straight after a pulli near {context!r}")
            elif (not (TAMIL_START <= prev <= TAMIL_END)
                    or prev in DEPENDENT_SIGNS
                    or "\u0b85" <= prev <= "\u0b94"):
                problems.append(f"sign with no consonant before it near {context!r}")
        if ch == PULLI and nxt == PULLI:
            problems.append(f"double pulli near {context!r}")
        if ch == AYTHAM and not (TAMIL_START <= nxt <= TAMIL_END):
            problems.append(f"aytham not followed by a Tamil letter near {context!r}")
    return problems


def repeated_words(word_list: list[str]) -> list[str]:
    """Words repeated back to back, a common model stutter."""
    return [b for a, b in zip(word_list, word_list[1:]) if a == b]


def repeated_phrases(word_list: list[str], size: int = 3) -> list[str]:
    """Phrases of `size` words that appear more than once."""
    if len(word_list) < size * 2:
        return []
    counts = Counter(
        " ".join(word_list[i:i + size])
        for i in range(len(word_list) - size + 1)
    )
    return sorted(phrase for phrase, n in counts.items() if n > 1)
