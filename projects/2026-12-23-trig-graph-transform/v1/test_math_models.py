"""Unit tests for pure mathematical helpers in math_models.py."""
from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest

PROJ = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJ))

import math_models as mm  # noqa: E402


class TestTrigTransformMathModels(unittest.TestCase):
    def assertPointsClose(self, got, expected, places=7):
        self.assertEqual(len(got), len(expected))
        for (gx, gy), (ex, ey) in zip(got, expected):
            self.assertAlmostEqual(gx, ex, places=places)
            self.assertAlmostEqual(gy, ey, places=places)

    def test_inverse_x_round_trip(self):
        for a, b in ((1.0, 1.0), (2.0, 1.0), (2.0, 2.0), (-1.0, 3.0), (0.5, -math.pi / 4.0)):
            for x in (-2.5, -0.5, 0.0, 1.25, 3.0):
                u = a * x + b
                self.assertAlmostEqual(mm.inverse_x(u, a, b), x, places=9)

    def test_inverse_x_rejects_zero_a(self):
        with self.assertRaises(ValueError):
            mm.inverse_x(1.0, 0.0, 2.0)

    def test_forward_and_affine_round_trip(self):
        params = (2.0, 2.0, 2.0, 2.0)  # y = 2f(2x+2)+2
        for u, v in ((-2.0, -1.0), (0.0, 0.0), (1.0, 3.0), (2.0, 0.5)):
            x, y = mm.forward_point(u, v, *params)
            u2, v2 = mm.affine_old_coords(x, y, *params)
            self.assertAlmostEqual(u2, u, places=9)
            self.assertAlmostEqual(v2, v, places=9)

    def test_segment_paths_f_2x_plus_1_match(self):
        orig = ((-1.0, 0.0), (0.0, 1.0))
        mid_a, final_a = mm.segment_transform_path_a(orig, a=2.0, b=1.0)
        mid_b, final_b = mm.segment_transform_path_b(orig, a=2.0, b=1.0)

        # Intermediate steps match Image 3
        self.assertPointsClose(mid_a, ((-2.0, 0.0), (-1.0, 1.0)))
        self.assertPointsClose(mid_b, ((-0.5, 0.0), (0.0, 1.0)))

        # Both final segments are identical: (-1, 0) -> (-0.5, 1)
        expected_final = ((-1.0, 0.0), (-0.5, 1.0))
        self.assertPointsClose(final_a, expected_final)
        self.assertPointsClose(final_b, expected_final)

    def test_segment_paths_f_2x_plus_2_match(self):
        orig = ((0.0, 0.0), (2.0, 1.0))
        mid_a, final_a = mm.segment_transform_path_a(orig, a=2.0, b=2.0)
        mid_b, final_b = mm.segment_transform_path_b(orig, a=2.0, b=2.0)

        # Path A: shift left 2 -> (-2,0),(0,1), then compress 1/2 -> (-1,0),(0,1)
        self.assertPointsClose(mid_a, ((-2.0, 0.0), (0.0, 1.0)))
        # Path B: compress 1/2 -> (0,0),(1,1), then shift left 1 -> (-1,0),(0,1)
        self.assertPointsClose(mid_b, ((0.0, 0.0), (1.0, 1.0)))

        expected_final = ((-1.0, 0.0), (0.0, 1.0))
        self.assertPointsClose(final_a, expected_final)
        self.assertPointsClose(final_b, expected_final)

        # Debunk common error: shift left 1 then compress 1/2 gives f(2x+1), NOT f(2x+2)
        _, wrong_final = mm.segment_transform_path_a(orig, a=2.0, b=1.0)
        self.assertNotAlmostEqual(wrong_final[0][0], final_a[0][0], places=3)

    def test_trig_five_points_exact(self):
        pts = mm.trig_five_points(A=3.0, omega=2.0, phi=math.pi / 2.0, b_shift=1.0)
        expected = [
            (-math.pi / 4.0, 1.0),
            (0.0, 4.0),
            (math.pi / 4.0, 1.0),
            (math.pi / 2.0, -2.0),
            (3.0 * math.pi / 4.0, 1.0),
        ]
        self.assertPointsClose(pts, expected, places=9)

        # Every point lies on y = 3*sin(2x + pi/2) + 1
        for x, y in pts:
            self.assertAlmostEqual(mm.trig_value(x, 3.0, 2.0, math.pi / 2.0, 1.0), y, places=9)

    def test_negative_reflection_scale(self):
        orig = ((0.0, 0.0), (1.0, 2.0))
        _, final_a = mm.segment_transform_path_a(orig, a=-1.0, b=2.0)
        _, final_b = mm.segment_transform_path_b(orig, a=-1.0, b=2.0)
        self.assertPointsClose(final_a, ((2.0, 0.0), (1.0, 2.0)))
        self.assertPointsClose(final_b, ((2.0, 0.0), (1.0, 2.0)))


if __name__ == "__main__":
    unittest.main()
