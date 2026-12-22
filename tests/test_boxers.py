"""Regression tests for boxers.   python3 -m unittest discover tests -v"""
import csv
import re
import subprocess
import unittest
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
WET = 500                                                   # uL left behind, 10 drops


def left(*flags):
    out = subprocess.run([ROOT / "lastdrop", "--quiet", *map(str, flags)], capture_output=True, text=True, check=True).stdout
    return float(re.match(r"[\d.]+", out)[0]) * 1000


def column(name, col, **where):
    with open(ROOT / "data" / name) as f:
        return [float(r[col]) for r in csv.DictReader(f) if all(float(r[k]) == v for k, v in where.items())]


class Boxers(unittest.TestCase):
    """Runs the solver."""

    def test_shaking_does_not_fix_it(self):
        self.assertGreater(left("--shake", 100), .9 * left("--shake", 0))

    def test_two_sweeps_fix_it(self):
        self.assertLess(left("--sweep", 2, "--shake", 3), WET)

    def test_starting_too_far_forward_does_not(self):
        self.assertGreater(left("--sweep", 2, "--shake", 3, "--start", 0), 1500)

    def test_a_limp_finger_does_not(self):
        self.assertGreater(left("--sweep", 2, "--shake", 3, "--seal", .6), 1500)

    def test_the_bow_fixes_it(self):
        self.assertLess(left("--bow", 40, "--shake", 3), WET)

    def test_forty_strangers(self):
        before = [left("--man", i, "--shake", 8) for i in range(40)]
        after = [left("--man", i, "--shake", 3, "--sweep", 2) for i in range(40)]
        self.assertTrue(all(a < b for a, b in zip(after, before)), "a sweep made someone worse")
        self.assertLess(sum(a > WET for a in after), .6 * sum(b > WET for b in before))

    def test_archive_reproduces(self):
        for fix, flags in (("shake_8", ("--shake", 8)), ("sweep_2", ("--sweep", 2, "--shake", 3))):
            for man, old in enumerate(column("release.csv", fix)[:15]):
                self.assertAlmostEqual(left("--man", man, *flags), old, delta=max(25, .05 * old), msg=f"man {man}, {fix}")


class Postmortem(unittest.TestCase):
    """The study numbers in the README have to come out of data/."""

    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8") + (ROOT / "docs/MODEL.md").read_text(encoding="utf-8")

    def says(self, text):
        self.assertIn(text, self.readme)

    def test_release_table(self):
        for col in ("nothing", "wait_30s", "shake_8", "shake_20", "sweep_1", "sweep_2", "sweep_3", "bow_30"):
            v = column("release.csv", col)
            self.says(f"| {median(v) / 1000:.2f} mL | {median(v) / 50:.0f} | ")
            self.assertRegex(self.readme, rf"\*{{0,2}}{sum(x > WET for x in v)}\*{{0,2}} of 1,000")

    def test_nobody_got_worse(self):
        a, b = column("release.csv", "shake_8"), column("release.csv", "sweep_2")
        self.assertEqual(sum(y < x for x, y in zip(a, b)), 1000)
        self.assertEqual(sum(x > WET >= y for x, y in zip(a, b)), 520); self.says("520")

    def test_firm_fingers(self):
        s, v = column("release.csv", "seal"), column("release.csv", "sweep_2")
        firm = [x > WET for q, x in zip(s, v) if q >= .9]
        self.assertEqual((sum(firm), len(firm)), (11, 421)); self.says("11 of 421")

    def test_picture_numbers(self):
        drops = lambda f, **w: round(median(column(f, "left_ul", **w)) / 50)
        self.assertEqual([drops("shakes.csv", shakes=n) for n in (0, 100)], [22, 21]); self.says("still has 21 of his 22 drops")
        self.assertEqual([drops("start.csv", fingers_behind=n) for n in (3, 0)], [6, 21]); self.says("leaves 6 drops. Starting right behind the scrotum leaves 21")
        self.assertEqual(sum(v > WET for v in column("bow.csv", "left_ul", lean_deg=40)), 2); self.says("only 2 of 200 men")
        self.assertEqual(round(min(column("resonance.csv", "left_ul")) / 50), 13); self.says("13 of the reference man's 40 drops")

    def test_run_count(self):
        n = sum(len((ROOT / "data" / f).read_text().splitlines()) - 1 for f in ("shakes.csv", "start.csv", "resonance.csv", "bow.csv", "seal.csv", "grid.csv")) + 9 * 1000
        self.says(f"{n:,}")


if __name__ == "__main__":
    unittest.main()
