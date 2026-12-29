"""Command line interface.

Commands:
  check     score one response, from --text or a text file
  batch     score every response in a CSV or JSON file
  compare   per-model averages from a CSV or JSON file
  validate  check a batch file without scoring it
  template  print a starter CSV

Exit codes: 0 fine, 1 a score fell under --min-score, 2 bad input.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .load import TEMPLATE_CSV, load_items
from .report import batch_report, compare_report, score_items, single_report
from .scoring import REGISTERS, analyse

FORMATS = ("text", "md", "csv", "json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tamil-eval-scorer",
        description="Score Tamil responses for script purity, register, "
                    "fluency markers and correctness flags.")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="score one response")
    check.add_argument("--text", help="the response text")
    check.add_argument("--file", help="read the response from a text file")
    check.add_argument("--register", choices=REGISTERS, default="formal")
    check.add_argument("--format", choices=("text", "md", "json"),
                       default="text")
    check.add_argument("--min-score", type=float, default=None,
                       help="exit 1 if the overall score is under this")

    for name, help_text in (("batch", "score every response in a file"),
                            ("compare", "per-model averages from a file")):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("path", help="CSV or JSON batch file")
        cmd.add_argument("--format", choices=FORMATS, default="text")
        cmd.add_argument("--min-score", type=float, default=None,
                         help="exit 1 if any response scores under this")

    validate = sub.add_parser("validate", help="check a batch file")
    validate.add_argument("path", help="CSV or JSON batch file")

    sub.add_parser("template", help="print a starter CSV")
    return parser


def _load_or_report(path: str):
    try:
        items, problems = load_items(path)
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return None, 2
    for problem in problems:
        print(f"problem: {problem}", file=sys.stderr)
    if problems or not items:
        if not items and not problems:
            print("error: no responses found", file=sys.stderr)
        return None, 2
    return items, 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "template":
        print(TEMPLATE_CSV, end="")
        return 0

    if args.command == "check":
        if args.text:
            text = args.text
        elif args.file:
            try:
                text = Path(args.file).read_text(encoding="utf-8")
            except OSError as exc:
                print(f"error: cannot read {args.file}: {exc}",
                      file=sys.stderr)
                return 2
        else:
            print("error: give --text or --file", file=sys.stderr)
            return 2
        if not text.strip():
            print("error: response is empty", file=sys.stderr)
            return 2
        analysis = analyse(text, args.register)
        print(single_report(analysis, args.format))
        if args.min_score is not None and analysis.overall < args.min_score:
            return 1
        return 0

    items, code = _load_or_report(args.path)
    if items is None:
        return code
    if args.command == "validate":
        print(f"ok: {len(items)} response(s), no problems")
        return 0
    scored = score_items(items)
    if args.command == "batch":
        print(batch_report(scored, args.format))
    else:
        print(compare_report(scored, args.format))
    if args.min_score is not None and any(
            e.analysis.overall < args.min_score for e in scored):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
