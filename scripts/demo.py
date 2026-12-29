"""Demo: score the sample responses and compare the two models.

Run from the repo root:
    python3 scripts/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tamil_eval_scorer.load import load_items
from tamil_eval_scorer.report import batch_report, compare_report, score_items


def main() -> int:
    sample = (Path(__file__).resolve().parent.parent
              / "data" / "sample_responses.csv")
    items, problems = load_items(sample)
    if problems:
        print("sample file problems:", problems)
        return 2
    scored = score_items(items)
    print("Per-response scores")
    print("-------------------")
    print(batch_report(scored, "text"))
    print()
    print("Model comparison")
    print("----------------")
    print(compare_report(scored, "text"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
