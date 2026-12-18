import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from cutcue.cli import load, save
from cutcue.evaluation import evaluate
from cutcue.retrieval import build_ranker
from cutcue.shotcut import extract, frames

XML = """<mlt><profile frame_rate_num="30" frame_rate_den="1"/>
<chain id="p"><property name="resource">folder/video.mp4</property>
<property name="shotcut:caption">01 مفتاح الدار</property></chain>
<playlist id="bin"><entry producer="p" in="0" out="3"/></playlist>
<playlist id="v"><property name="shotcut:video">1</property>
<blank length="00:00:01.000"/><entry producer="p" in="120" out="179"/>
<entry producer="p" in="0" out="0"/></playlist></mlt>"""


class CutCueTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.file = Path(directory.name) / "test.mlt"
        self.file.write_text(XML, encoding="utf-8")
        self.rows = extract(self.file)

    def test_frames_and_gap(self):
        a, b = self.rows
        self.assertEqual((a["source_in"], a["source_end"]), (120, 180))
        self.assertEqual((a["timeline_in"], b["timeline_in"], b["timeline_end"]), (30, 90, 91))
        self.assertEqual(a["asset"], "video.mp4")

    def test_fractional_rate(self):
        self.assertEqual(frames("00:00:01.001", Fraction(30000, 1001)), 30)

    def test_malformed_range(self):
        self.file.write_text(XML.replace('out="179"', 'out="1"'), encoding="utf-8")
        with self.assertRaises(ValueError):
            extract(self.file)

    def test_arabic_and_no_overlap(self):
        rank = build_ranker(self.rows)
        self.assertEqual(rank("مِفْتَاح")[0][1]["id"], "s001")
        self.assertEqual(rank("bicycle"), [])

    def test_multiple_acceptable(self):
        hits = evaluate(
            self.rows, build_ranker(self.rows), [{"acceptable": ["s002"], "query": "الدار"}]
        )
        self.assertEqual(hits[0]["first_relevant"], 2)

    def test_output_preserved(self):
        dest = self.file.with_suffix(".jsonl")
        save(dest, self.rows)
        self.assertEqual(load(dest), self.rows)
        with self.assertRaises(FileExistsError):
            save(dest, self.rows)


if __name__ == "__main__":
    unittest.main()
