import unittest
from pathlib import Path
from cuecheck import check

SAMPLE = Path(__file__).with_name("example.srt").read_text(encoding="utf8")


class Checks(unittest.TestCase):
    def test_unicode(self):
        self.assertEqual(check("\ufeff" + SAMPLE.replace("\n", "\r\n"), 300), [])

    def test_gap(self):
        self.assertEqual(check(SAMPLE, 301), [dict(block=2, issue="short_gap", ms=300)])

    def test_overlap(self):
        self.assertEqual(check(SAMPLE.replace("01,500", "01,100")),
                         [dict(block=2, issue="overlap", ms=100)])

    def test_nested(self):
        extended = SAMPLE.replace("01,200", "05,000") + "\n3\n00:00:04,000 --> 00:00:06,000\nHi"
        self.assertEqual([x["ms"] for x in check(extended)], [3500, 1000])

    def test_bad_inputs(self):
        for text, expected in [
            ("", "empty_file"), ("1", "invalid_timing"),
            (SAMPLE.replace("01,500", "60,000"), "invalid_timing"),
            (SAMPLE.replace("01,500", "03,000"), "nonpositive_duration"),
            (SAMPLE.replace("\n\n", "\n"), "missing_separator"),
            (SAMPLE.split("Yes")[0], "missing_text"),
            (SAMPLE[2:], "unexpected_index"),
            (SAMPLE.replace("00,000", "01,000").replace("01,500", "00,100"), "out_of_order")
        ]:
            with self.subTest(expected=expected):
                self.assertEqual(check(text)[0]["issue"], expected)
