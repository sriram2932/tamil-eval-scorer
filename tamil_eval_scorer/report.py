"""Batch scoring, model comparison and report rendering."""

from __future__ import annotations

import csv
import io
import json
import statistics
from dataclasses import dataclass

from .load import Item
from .scoring import Analysis, analyse


@dataclass
class ScoredItem:
    item: Item
    analysis: Analysis


def score_items(items: list[Item]) -> list[ScoredItem]:
    return [ScoredItem(item, analyse(item.text, item.target_register))
            for item in items]


@dataclass
class ModelSummary:
    model: str
    count: int
    overall: float
    purity: float
    register: float
    fluency: float
    correctness: float
    worst_id: str
    worst_score: float
    tanglish_total: int
    english_total: int


def summarise(scored: list[ScoredItem]) -> list[ModelSummary]:
    """Per-model averages, best overall first."""
    by_model: dict[str, list[ScoredItem]] = {}
    for entry in scored:
        by_model.setdefault(entry.item.model, []).append(entry)
    summaries = []
    for model, entries in by_model.items():
        worst = min(entries, key=lambda e: e.analysis.overall)
        summaries.append(ModelSummary(
            model=model,
            count=len(entries),
            overall=statistics.mean(e.analysis.overall for e in entries),
            purity=statistics.mean(e.analysis.purity for e in entries),
            register=statistics.mean(e.analysis.register_score for e in entries),
            fluency=statistics.mean(e.analysis.fluency for e in entries),
            correctness=statistics.mean(e.analysis.correctness for e in entries),
            worst_id=worst.item.id,
            worst_score=worst.analysis.overall,
            tanglish_total=sum(len(e.analysis.tanglish_words) for e in entries),
            english_total=sum(len(e.analysis.english_words) for e in entries),
        ))
    return sorted(summaries, key=lambda s: -s.overall)


def single_report(analysis: Analysis, fmt: str = "text") -> str:
    if fmt == "json":
        return json.dumps(analysis.as_dict(), ensure_ascii=False, indent=2)
    lines = []
    if fmt == "md":
        lines.append("# Tamil response check")
        lines.append("")
    lines.append(f"Overall: {analysis.overall:.1f} / 100 ({analysis.grade})")
    lines.append(f"Target register: {analysis.target_register}")
    lines.append(f"Words: {analysis.word_count} "
                 f"(Tamil {analysis.tamil_words}, Latin {analysis.latin_words}, "
                 f"mixed {analysis.mixed_words}, numbers {analysis.number_words})")
    lines.append(f"Sentences: {analysis.sentence_count}, average length "
                 f"{analysis.avg_sentence_length:.1f} words")
    lines.append("")
    lines.append(f"Purity:      {analysis.purity:5.1f}  (Tamil script share)")
    lines.append(f"Register:    {analysis.register_score:5.1f}  "
                 f"({len(analysis.formal_markers)} formal marker(s), "
                 f"{len(analysis.colloquial_markers)} colloquial)")
    lines.append(f"Fluency:     {analysis.fluency:5.1f}  "
                 f"(connectives {len(analysis.connectors)}, "
                 f"word variety {analysis.type_token_ratio:.2f})")
    lines.append(f"Correctness: {analysis.correctness:5.1f}  "
                 f"({len(analysis.invalid)} invalid sequence(s))")
    if analysis.formal_markers:
        lines.append("")
        lines.append("Formal markers: " + ", ".join(analysis.formal_markers))
    if analysis.colloquial_markers:
        lines.append("Colloquial markers: "
                     + ", ".join(analysis.colloquial_markers))
    if analysis.notes:
        lines.append("")
        lines.append("Notes:")
        lines.extend(f"- {note}" for note in analysis.notes)
    return "\n".join(lines)


def batch_report(scored: list[ScoredItem], fmt: str = "text") -> str:
    if fmt == "json":
        payload = []
        for entry in scored:
            row = {"id": entry.item.id, "model": entry.item.model}
            row.update(entry.analysis.as_dict())
            payload.append(row)
        return json.dumps(payload, ensure_ascii=False, indent=2)
    if fmt == "csv":
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["id", "model", "target_register", "words",
                         "purity", "register", "fluency", "correctness",
                         "overall", "grade", "tanglish", "english"])
        for entry in scored:
            a = entry.analysis
            writer.writerow([entry.item.id, entry.item.model,
                             a.target_register, a.word_count,
                             f"{a.purity:.1f}", f"{a.register_score:.1f}",
                             f"{a.fluency:.1f}", f"{a.correctness:.1f}",
                             f"{a.overall:.1f}", a.grade,
                             len(a.tanglish_words), len(a.english_words)])
        return buffer.getvalue().rstrip("\n")
    lines = []
    if fmt == "md":
        lines.append("# Tamil batch scores")
        lines.append("")
        lines.append("| id | model | overall | purity | register | fluency "
                     "| correctness | grade |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for entry in scored:
            a = entry.analysis
            lines.append(f"| {entry.item.id} | {entry.item.model} | "
                         f"{a.overall:.1f} | {a.purity:.1f} | "
                         f"{a.register_score:.1f} | {a.fluency:.1f} | "
                         f"{a.correctness:.1f} | {a.grade} |")
        return "\n".join(lines)
    for entry in scored:
        a = entry.analysis
        lines.append(f"{entry.item.id} [{entry.item.model}] "
                     f"overall {a.overall:.1f} ({a.grade}) "
                     f"purity {a.purity:.1f} register {a.register_score:.1f} "
                     f"fluency {a.fluency:.1f} correctness {a.correctness:.1f}")
        for note in a.notes:
            lines.append(f"  - {note}")
    return "\n".join(lines)


def compare_report(scored: list[ScoredItem], fmt: str = "text") -> str:
    summaries = summarise(scored)
    if fmt == "json":
        return json.dumps([vars(s) for s in summaries],
                          ensure_ascii=False, indent=2)
    if fmt == "csv":
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["model", "responses", "overall", "purity",
                         "register", "fluency", "correctness", "worst_id",
                         "worst_score", "tanglish_words", "english_words"])
        for s in summaries:
            writer.writerow([s.model, s.count, f"{s.overall:.1f}",
                             f"{s.purity:.1f}", f"{s.register:.1f}",
                             f"{s.fluency:.1f}", f"{s.correctness:.1f}",
                             s.worst_id, f"{s.worst_score:.1f}",
                             s.tanglish_total, s.english_total])
        return buffer.getvalue().rstrip("\n")
    lines = []
    if fmt == "md":
        lines.append("# Model comparison")
        lines.append("")
        lines.append("| model | responses | overall | purity | register | "
                     "fluency | correctness | worst |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for s in summaries:
            lines.append(f"| {s.model} | {s.count} | {s.overall:.1f} | "
                         f"{s.purity:.1f} | {s.register:.1f} | "
                         f"{s.fluency:.1f} | {s.correctness:.1f} | "
                         f"{s.worst_id} ({s.worst_score:.1f}) |")
        return "\n".join(lines)
    for rank, s in enumerate(summaries, start=1):
        lines.append(f"{rank}. {s.model}: overall {s.overall:.1f} over "
                     f"{s.count} response(s), purity {s.purity:.1f}, "
                     f"register {s.register:.1f}, fluency {s.fluency:.1f}, "
                     f"correctness {s.correctness:.1f}, worst {s.worst_id} "
                     f"at {s.worst_score:.1f}, Tanglish words "
                     f"{s.tanglish_total}, English words {s.english_total}")
    return "\n".join(lines)
