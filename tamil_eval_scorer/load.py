"""Loading a batch of responses from CSV or JSON.

CSV columns: id, model, target_register, text. The id and model
columns are optional. JSON is a list of objects with the same keys.
Validation collects every problem with its line or item number
instead of stopping at the first one.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path

from .scoring import REGISTERS

REQUIRED = ("text",)
KNOWN = {"id", "model", "prompt", "target_register", "text"}


@dataclass
class Item:
    id: str
    model: str
    prompt: str
    target_register: str
    text: str


def _check_row(row: dict, where: str, problems: list[str]) -> Item | None:
    text = str(row.get("text") or "").strip()
    if not text:
        problems.append(f"{where}: text is empty")
        return None
    register = str(row.get("target_register") or "formal").strip().lower()
    if register not in REGISTERS:
        problems.append(
            f"{where}: target_register {register!r} is not one of {REGISTERS}")
        return None
    return Item(
        id=str(row.get("id") or where).strip(),
        model=str(row.get("model") or "unknown").strip() or "unknown",
        prompt=str(row.get("prompt") or "").strip(),
        target_register=register,
        text=text,
    )


def load_items(path: str | Path) -> tuple[list[Item], list[str]]:
    """Return (items, problems). Problems mean the file needs fixing."""
    path = Path(path)
    problems: list[str] = []
    items: list[Item] = []
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                return [], ["file is empty, no header row"]
            headers = {h.strip() for h in reader.fieldnames if h}
            if "text" not in headers:
                return [], [f"CSV needs a text column, found {sorted(headers)}"]
            unknown = headers - KNOWN
            if unknown:
                problems.append(f"unknown column(s) ignored: {sorted(unknown)}")
            for line_no, row in enumerate(reader, start=2):
                item = _check_row(row, f"line {line_no}", problems)
                if item:
                    items.append(item)
    elif suffix == ".json":
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return [], [f"invalid JSON: {exc}"]
        if not isinstance(data, list):
            return [], ["JSON must be a list of objects"]
        for index, row in enumerate(data, start=1):
            if not isinstance(row, dict):
                problems.append(f"item {index}: not an object")
                continue
            item = _check_row(row, f"item {index}", problems)
            if item:
                items.append(item)
    else:
        return [], [f"unsupported file type {suffix!r}, use .csv or .json"]
    seen: set[str] = set()
    for item in items:
        if item.id in seen:
            problems.append(f"duplicate id {item.id!r}")
        seen.add(item.id)
    return items, problems


TEMPLATE_CSV = """id,model,target_register,text
r1,model-a,formal,"உங்கள் கேள்விக்கு நன்றி. மேலும் விவரங்கள் தேவைப்பட்டால் கேளுங்கள்."
r2,model-a,colloquial,"சரி, நான் இப்போ வரேன். கொஞ்சம் இருங்க."
"""
