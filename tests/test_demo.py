import subprocess
import sys
import unittest
from pathlib import Path

from cutcue.cli import load
from cutcue.evaluation import evaluate
from cutcue.retrieval import build_ranker

ROOT = Path(__file__).resolve().parents[1]


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.rows = load(ROOT / "examples/cuts.jsonl")
        self.queries = load(ROOT / "examples/queries.jsonl")
        self.rank = build_ranker(self.rows)

    def test_baseline(self):
        results = evaluate(self.rows, self.rank, self.queries)
        self.assertEqual([r["first_relevant"] for r in results], [1, None, 1, 1, 1, 1])

    def test_missing_label(self):
        with self.assertRaisesRegex(ValueError, "Invalid target"):
            evaluate(self.rows, self.rank, [{"query": "train", "acceptable": ["missing"]}])

    def test_duplicate_id(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            evaluate(self.rows + self.rows, self.rank, self.queries)

    def test_cli_search(self):
        result = subprocess.run(
            [sys.executable, "-m", "cutcue", "search", "examples/cuts.jsonl", "cargo ship"],
            cwd=ROOT,
            encoding="utf-8",
            capture_output=True,
            check=True,
        )
        self.assertIn("harbor.mp4  0.00–5.00s", result.stdout.splitlines()[0])
