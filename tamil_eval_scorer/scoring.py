"""Scoring one Tamil response.

Four dimensions, each 0 to 100, then a weighted overall score:

- purity (25%): share of words in Tamil script. Latin words, mixed
  script words and Tanglish all pull this down.
- register (25%): formal markers against colloquial markers, judged
  against the target register. With no markers at all the score is a
  neutral 60, because the text gives no evidence either way. Mixing
  polite and familiar address costs 25 points.
- fluency (30%): sentence length, connectives, repetition and word
  variety. These are surface markers of fluent prose, not a reading
  of the meaning.
- correctness (20%): invalid Tamil character sequences, mixed script
  words, missing final punctuation and spacing slips.

The formulas are deliberately simple and are written out in the
README. This is a screening tool. It flags responses worth a human
look; it does not replace a Tamil reader.
"""

from __future__ import annotations

import re
import statistics
from dataclasses import dataclass, field

from . import lexicon
from .text import (
    classify,
    invalid_sequences,
    normalise,
    repeated_phrases,
    repeated_words,
    script_counts,
    sentences,
    words,
)

REGISTERS = ("formal", "colloquial", "any")
WEIGHTS = {"purity": 0.25, "register": 0.25, "fluency": 0.30,
           "correctness": 0.20}
NEUTRAL_REGISTER_SCORE = 60.0


@dataclass
class Analysis:
    text: str
    target_register: str
    word_count: int
    sentence_count: int
    tamil_words: int
    latin_words: int
    mixed_words: int
    number_words: int
    tanglish_words: list[str]
    english_words: list[str]
    formal_markers: list[str]
    colloquial_markers: list[str]
    connectors: list[str]
    polite_words: list[str]
    familiar_words: list[str]
    avg_sentence_length: float
    sentence_length_std: float
    type_token_ratio: float
    repeated: list[str]
    repeated_phrase_list: list[str]
    invalid: list[str]
    purity: float
    register_score: float
    fluency: float
    correctness: float
    overall: float
    grade: str
    notes: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "target_register": self.target_register,
            "word_count": self.word_count,
            "sentence_count": self.sentence_count,
            "tamil_words": self.tamil_words,
            "latin_words": self.latin_words,
            "mixed_words": self.mixed_words,
            "number_words": self.number_words,
            "tanglish_words": self.tanglish_words,
            "english_words": self.english_words,
            "formal_markers": self.formal_markers,
            "colloquial_markers": self.colloquial_markers,
            "connectors": self.connectors,
            "avg_sentence_length": round(self.avg_sentence_length, 2),
            "sentence_length_std": round(self.sentence_length_std, 2),
            "type_token_ratio": round(self.type_token_ratio, 3),
            "repeated_words": self.repeated,
            "repeated_phrases": self.repeated_phrase_list,
            "invalid_sequences": self.invalid,
            "purity": round(self.purity, 1),
            "register": round(self.register_score, 1),
            "fluency": round(self.fluency, 1),
            "correctness": round(self.correctness, 1),
            "overall": round(self.overall, 1),
            "grade": self.grade,
            "notes": self.notes,
        }


def _markers(word_list: list[str], word_set: set, suffixes: tuple) -> list[str]:
    found = []
    for word in word_list:
        if classify(word) != "tamil":
            continue
        if word in word_set or word.endswith(suffixes):
            found.append(word)
    return found


def _grade(overall: float) -> str:
    if overall >= 85:
        return "strong"
    if overall >= 70:
        return "usable"
    if overall >= 50:
        return "weak"
    return "poor"


def analyse(text: str, target_register: str = "formal") -> Analysis:
    if target_register not in REGISTERS:
        raise ValueError(
            f"target_register must be one of {REGISTERS}, got {target_register!r}")
    text = normalise(text).strip()
    word_list = words(text)
    sentence_list = sentences(text)
    counts = script_counts(word_list)
    notes: list[str] = []

    tamil = counts.get("tamil", 0)
    latin = counts.get("latin", 0)
    mixed = counts.get("mixed", 0)
    numbers = counts.get("number", 0)

    latin_word_list = [w for w in word_list if classify(w) == "latin"]
    tanglish = [w for w in latin_word_list if w.lower() in lexicon.TANGLISH_WORDS]
    english = [w for w in latin_word_list if w.lower() not in lexicon.TANGLISH_WORDS]

    formal = _markers(word_list, lexicon.FORMAL_WORDS, lexicon.FORMAL_SUFFIXES)
    colloquial = _markers(word_list, lexicon.COLLOQUIAL_WORDS,
                          lexicon.COLLOQUIAL_SUFFIXES)
    connectors = [w for w in word_list if w in lexicon.CONNECTORS]
    polite = [w for w in word_list if w in lexicon.POLITE_WORDS]
    familiar = [w for w in word_list if w in lexicon.FAMILIAR_WORDS]

    lengths = [len(words(s)) for s in sentence_list]
    avg_len = statistics.mean(lengths) if lengths else 0.0
    std_len = statistics.pstdev(lengths) if len(lengths) > 1 else 0.0
    ttr = (len(set(word_list)) / len(word_list)) if word_list else 0.0
    repeated = repeated_words(word_list)
    phrases = repeated_phrases(word_list)
    invalid = invalid_sequences(text)

    # Purity: Tamil share of all scripted words. Numbers are neutral.
    scripted = tamil + latin + mixed
    purity = 100.0 * tamil / scripted if scripted else 0.0
    if tanglish:
        notes.append(f"{len(tanglish)} Tanglish word(s) in Latin letters: "
                     + ", ".join(sorted(set(tanglish))))
    if english:
        notes.append(f"{len(english)} English word(s): "
                     + ", ".join(sorted(set(english))[:8]))
    if mixed:
        notes.append(f"{mixed} word(s) mix Tamil and Latin letters in one word")

    # Register: share of markers on the target side.
    total_markers = len(formal) + len(colloquial)
    if tamil == 0 and scripted:
        register_score = 0.0
        notes.append("no Tamil words at all, register scored 0")
    elif total_markers == 0:
        register_score = NEUTRAL_REGISTER_SCORE
        notes.append("no formal or colloquial markers found, register scored "
                     "neutral at 60")
    else:
        formal_share = len(formal) / total_markers
        if target_register == "formal":
            register_score = 100.0 * formal_share
        elif target_register == "colloquial":
            register_score = 100.0 * (1.0 - formal_share)
        else:
            register_score = 100.0 * max(formal_share, 1.0 - formal_share)
    if polite and familiar:
        register_score = max(0.0, register_score - 25.0)
        notes.append("polite and familiar address mixed in one response "
                     "(நீங்கள் side and நீ side), register -25")

    # Fluency: start at 100, take off for surface problems.
    fluency = 100.0
    if not word_list:
        fluency = 0.0
        notes.append("empty response")
    else:
        if avg_len and avg_len < 4 and target_register != "colloquial":
            fluency -= 20.0
            notes.append(f"very short sentences, average {avg_len:.1f} words")
        elif avg_len > 30:
            fluency -= 20.0
            notes.append(f"very long sentences, average {avg_len:.1f} words")
        if (len(sentence_list) >= 3 and not connectors
                and target_register != "colloquial"):
            fluency -= 15.0
            notes.append("3 or more sentences and no connectives "
                         "(ஆனால், எனவே, மேலும் and friends)")
        if repeated:
            fluency -= min(30.0, 10.0 * len(repeated))
            notes.append("word repeated back to back: "
                         + ", ".join(sorted(set(repeated))))
        duplicate_sentences = len(sentence_list) - len(set(sentence_list))
        if duplicate_sentences:
            fluency -= min(30.0, 15.0 * duplicate_sentences)
            notes.append(f"{duplicate_sentences} sentence(s) repeated word "
                         "for word")
        if phrases:
            fluency -= min(30.0, 10.0 * len(phrases))
            notes.append(f"{len(phrases)} three-word phrase(s) repeated")
        if len(word_list) >= 30 and ttr < 0.45:
            fluency -= 15.0
            notes.append(f"low word variety, type-token ratio {ttr:.2f} "
                         f"over {len(word_list)} words")
        if len(sentence_list) >= 6 and std_len < 1.0:
            fluency -= 10.0
            notes.append("every sentence is almost the same length, "
                         "which reads mechanically")
    fluency = max(0.0, fluency)
    if tamil == 0 and scripted and fluency > 40.0:
        # Sentence shape alone is not Tamil fluency. With no Tamil
        # words there is nothing to judge, so cap the dimension.
        fluency = 40.0
        notes.append("fluency capped at 40: no Tamil words to judge")

    # Correctness: character level and punctuation slips.
    correctness = 100.0
    if invalid:
        correctness -= min(60.0, 15.0 * len(invalid))
        notes.append(f"{len(invalid)} invalid Tamil character sequence(s)")
    if mixed:
        correctness -= min(30.0, 10.0 * mixed)
    if word_list and not re.search(r"[.!?…]\s*$", text):
        correctness -= 10.0
        notes.append("no sentence-ending punctuation at the end")
    if re.search(r"\s[.,;:!?]", text):
        correctness -= 5.0
        notes.append("space before punctuation")
    if re.search(r"([.!?])\1", text):
        correctness -= 5.0
        notes.append("doubled sentence punctuation")
    correctness = max(0.0, correctness)

    overall = (WEIGHTS["purity"] * purity
               + WEIGHTS["register"] * register_score
               + WEIGHTS["fluency"] * fluency
               + WEIGHTS["correctness"] * correctness)

    return Analysis(
        text=text, target_register=target_register,
        word_count=len(word_list), sentence_count=len(sentence_list),
        tamil_words=tamil, latin_words=latin, mixed_words=mixed,
        number_words=numbers, tanglish_words=tanglish, english_words=english,
        formal_markers=formal, colloquial_markers=colloquial,
        connectors=connectors, polite_words=polite, familiar_words=familiar,
        avg_sentence_length=avg_len, sentence_length_std=std_len,
        type_token_ratio=ttr, repeated=repeated,
        repeated_phrase_list=phrases, invalid=invalid,
        purity=purity, register_score=register_score, fluency=fluency,
        correctness=correctness, overall=overall, grade=_grade(overall),
        notes=notes,
    )


def score_text(text: str, target_register: str = "formal") -> float:
    """Overall score out of 100 for one response."""
    return analyse(text, target_register).overall
