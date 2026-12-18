"""Search Shotcut clip labels locally or evaluate ranked results."""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

from .evaluation import evaluate, report
from .retrieval import build_ranker
from .shotcut import extract


def load(path):
    return [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def save(path, rows):
    with Path(path).open("x", encoding="utf-8") as f:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False), file=f)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    importer = sub.add_parser("import-mlt", help="Extract cuts from a Shotcut video playlist")
    importer.add_argument("project")
    importer.add_argument("output")
    importer.add_argument("--track")
    search = sub.add_parser("search", help="Show up to three matches with source timestamps")
    search.add_argument("catalog")
    search.add_argument("query")
    bench = sub.add_parser("eval", help="Measure Hit@3 and mean reciprocal rank")
    bench.add_argument("catalog")
    bench.add_argument("queries")
    bench.add_argument("--details")
    args = parser.parse_args()
    if args.action == "import-mlt":
        rows = extract(args.project, args.track)
        save(args.output, rows)
        print(f"Indexed {len(rows)} cuts")
        return
    rows = load(args.catalog)
    if not rows:
        raise ValueError("Empty catalog")
    rank = build_ranker(rows)
    if args.action == "search":
        hits = rank(args.query)[:3]
        for score, r in hits:
            fps = float(Fraction(r["fps"]))
            print(
                f"{r['id']}  {score:.3f}  {r['asset']}  "
                f"{r['source_in'] / fps:.2f}–{r['source_end'] / fps:.2f}s  {r['caption']}"
            )
        if not hits:
            print("No matching terms in clip labels.")
    else:
        results = evaluate(rows, rank, load(args.queries))
        report(results)
        if args.details:
            save(args.details, results)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        run()
    except (KeyError, TypeError, OSError, ValueError, ET.ParseError, ZeroDivisionError) as e:
        sys.exit(f"CutCue error: {e}")
