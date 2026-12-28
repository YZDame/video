"""Unit tests for pure mathematical helpers in v2/math_models.py."""
from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest

import numpy as np

PROJ = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJ))

import math_models as mm  # noqa: E402


class TestV2MathModels(unittest.TestCase):
    def assertPointsClose(self, got, expected, places=7):
        self.assertEqual(len(got), len(expected))
        for (gx, gy), (ex, ey) in zip(got, expected):
            self.assertAlmostEqual(gx, ex, places=places)
            self.assertAlmostEqual(gy, ey, places=places)

    def test_affine_inverse_round_trip(self):
        for a, b, lam, mu in (
            (1.0, 1.0, 1.0, 0.0),
            (2.0, math.pi / 2.0, 3.0, 1.0),
            (-1.0, 2.0, 0.5, -3.0),
        ):
            for u, v in ((-1.5, 0.0), (0.0, 1.0), (math.pi / 2.0, 1.0), (3.0, -1.0)):
                x, y = mm.forward_point(u, v, a, b, lam, mu)
                u2, v2 = mm.affine_old_coords(x, y, a, b, lam, mu)
                self.assertAlmostEqual(u2, u, places=9)
                self.assertAlmostEqual(v2, v, places=9)

    def test_two_path_identity(self):
        orig = ((-1.0, 0.0), (0.0, 1.0))
        mid_a, final_a = mm.segment_transform_path_a(orig, a=2.0, b=1.0)
        mid_b, final_b = mm.segment_transform_path_b(orig, a=2.0, b=1.0)
        self.assertPointsClose(mid_a, ((-2.0, 0.0), (-1.0, 1.0)))
        self.assertPointsClose(mid_b, ((-0.5, 0.0), (0.0, 1.0)))
        self.assertPointsClose(final_a, ((-1.0, 0.0), (-0.5, 1.0)))
        self.assertPointsClose(final_b, ((-1.0, 0.0), (-0.5, 1.0)))

    def test_matrix_inverse_identity(self):
        for M in (
            np.array([[2.0, 0.0], [0.0, 1.0 / 3.0]]),
            mm.shear_matrix(1.0),
            mm.rot_matrix(35.0),
            mm.rot_matrix(35.0) @ mm.shear_matrix(1.0),
        ):
            prod = M @ mm.inv_mat_2d(M)
            np.testing.assert_allclose(prod, np.eye(2), atol=1e-10)

    def test_singular_matrix_raises(self):
        with self.assertRaises(ValueError):
            mm.inv_mat_2d([[1.0, 2.0], [2.0, 4.0]])

    def test_curve_invariance_under_shear_and_rotation(self):
        # For unit circle F(u,v) = u^2 + v^2 - 1 = 0, transformed point x = M^{-1} u satisfies F(M x) = 0
        for M in (mm.shear_matrix(1.0), mm.rot_matrix(35.0), np.array([[2.0, 0.0], [0.0, 1.0 / 3.0]])):
            M_inv = mm.inv_mat_2d(M)
            for theta in np.linspace(0.0, 2.0 * math.pi, 13):
                u_pt = (math.cos(theta), math.sin(theta))
                x_pt = mm.apply_mat_2d(M_inv, u_pt)
                recovered = mm.apply_mat_2d(M, x_pt)
                self.assertAlmostEqual(recovered[0] ** 2 + recovered[1] ** 2, 1.0, places=9)

    def test_non_commutative_and_product_inverse(self):
        S = mm.shear_matrix(1.0)
        R = mm.rot_matrix(35.0)
        self.assertFalse(np.allclose(R @ S, S @ R))

        # (M1 @ M2)^{-1} == M2^{-1} @ M1^{-1}
        lhs = mm.inv_mat_2d(R @ S)
        rhs = mm.inv_mat_2d(S) @ mm.inv_mat_2d(R)
        np.testing.assert_allclose(lhs, rhs, atol=1e-10)

    def test_clip_segment_to_box_edge_cases(self):
        box = (-2.0, -1.0, 2.0, 1.0)
        # Crossing both horizontal sides
        seg = mm.clip_segment_to_box((-5.0, 0.0), (5.0, 0.0), box)
        self.assertIsNotNone(seg)
        self.assertPointsClose(seg, ((-2.0, 0.0), (2.0, 0.0)))
        # Diagonal clipping
        seg2 = mm.clip_segment_to_box((-4.0, -4.0), (4.0, 4.0), box)
        self.assertIsNotNone(seg2)
        self.assertPointsClose(seg2, ((-1.0, -1.0), (1.0, 1.0)))
        # Completely outside
        self.assertIsNone(mm.clip_segment_to_box((-5.0, 2.0), (5.0, 2.0), box))
        # Completely inside
        seg3 = mm.clip_segment_to_box((-1.0, -0.5), (0.5, 0.5), box)
        self.assertIsNotNone(seg3)
        self.assertPointsClose(seg3, ((-1.0, -0.5), (0.5, 0.5)))

    def test_clipped_grid_lines_stay_inside_box(self):
        box = (-6.5, -2.45, 6.5, 3.55)
        segs = mm.clipped_grid_lines(mm.rot_matrix(35.0) @ mm.shear_matrix(1.0), shift=(0.5, -0.3), box=box)
        self.assertGreater(len(segs), 10)
        for (x0, y0), (x1, y1), _, _ in segs:
            for x in (x0, x1):
                self.assertGreaterEqual(x, box[0] - 1e-9)
                self.assertLessEqual(x, box[2] + 1e-9)
            for y in (y0, y1):
                self.assertGreaterEqual(y, box[1] - 1e-9)
                self.assertLessEqual(y, box[3] + 1e-9)


if __name__ == "__main__":
    unittest.main()
