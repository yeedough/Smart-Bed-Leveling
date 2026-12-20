import json
from pathlib import Path
import unittest

from level import analyze


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.mesh = json.loads(Path(__file__).with_name("example.json").read_text())

    def test_plane(self):
        report = analyze(self.mesh)
        self.assertAlmostEqual(report["x_slope"], .001)
        self.assertAlmostEqual(report["y_slope"], -.00125)
        self.assertAlmostEqual(report["tilt_span_mm"], .4)
        self.assertAlmostEqual(report["residual_span_mm"], 0)

    def test_hump(self):
        self.mesh["probed_matrix"] = [[1,1,1], [1,1.1,1], [1,1,1]]
        report = analyze(self.mesh)
        self.assertAlmostEqual(report["tilt_span_mm"], 0)
        self.assertAlmostEqual(report["residual_span_mm"], .1)

    def test_twist(self):
        self.mesh["probed_matrix"] = [[.1,0,-.1], [0,0,0], [-.1,0,.1]]
        report = analyze(self.mesh)
        self.assertAlmostEqual(report["tilt_span_mm"], 0)
        self.assertAlmostEqual(report["diagonal_twist_mm"], .2)

    def test_invalid(self):
        for bad in ([], [0,1], [None,0,0], [0,float("nan"),0]):
            self.mesh["probed_matrix"][1] = bad
            with self.assertRaises(ValueError):
                analyze(self.mesh)
