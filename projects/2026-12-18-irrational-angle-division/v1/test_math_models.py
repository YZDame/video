"""Independent mathematical verification tests for math_models.py."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math_models as mm


def test_gluing_homotopy() -> None:
    r_vals = np.linspace(0.25, 1.65, 9)
    for k in (-2, -1, 0, 1):
        for r in r_vals:
            p_end = mm.slit_plane_point(r, 2.0 * np.pi, k, h=0.68, open_t=1.0, glue_s=1.0)
            p_next = mm.slit_plane_point(r, 0.0, k + 1, h=0.68, open_t=1.0, glue_s=1.0)
            err = float(np.linalg.norm(p_end - p_next))
            assert err < 1e-12, f"Gluing mismatch at k={k}, r={r}: err={err}"
            # Also verify no origin inclusion
            assert np.hypot(p_end[0], p_end[1]) >= 0.249
    print("✓ test_gluing_homotopy passed")


def test_angular_scaling_preserves_radius() -> None:
    r = 1.37
    for lam in (1.0, 1.5, 2.0, 3.0, math.sqrt(2)):
        for th in np.linspace(-4 * np.pi, 6 * np.pi, 37):
            p = mm.helicoid_point(r, th, h=0.65, lam=lam)
            rad = float(np.hypot(p[0], p[1]))
            assert abs(rad - r) < 1e-12, f"Radius changed: got {rad}, expected {r}"
    print("✓ test_angular_scaling_preserves_radius passed")


def test_rational_minimal_period() -> None:
    alpha0 = math.radians(30.0)
    cases = [(3, 1, 3), (3, 2, 3), (5, 3, 5), (7, 4, 7)]
    for p, q, expected_distinct in cases:
        lam = p / q
        pts = mm.AngleCovering.projected_angles(alpha0, lam, range(3 * p))
        rounded = {round(x, 9) for x in pts}
        assert len(rounded) == expected_distinct, f"Expected {expected_distinct} distinct rays for {p}/{q}, got {len(rounded)}"
        # Exact closure at step p
        assert abs(((pts[p] - pts[0] + np.pi) % (2 * np.pi)) - np.pi) < 1e-11
        # Not closed before p
        for k in range(1, p):
            diff = abs(((pts[k] - pts[0] + np.pi) % (2 * np.pi)) - np.pi)
            assert diff > 1e-5, f"Premature repeat at k={k} for {p}/{q}"
    print("✓ test_rational_minimal_period passed")


def test_irrational_no_repeat_and_shrinking_gap() -> None:
    alpha0 = math.radians(30.0)
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    for lam in (math.sqrt(2.0), math.pi, phi, 5.0 * math.sqrt(2.0)):
        pts = mm.AngleCovering.projected_angles(alpha0, lam, range(500))
        rounded = {round(x, 10) for x in pts}
        assert len(rounded) == 500, f"Unexpected duplicate for irrational lam={lam}"
        g5 = mm.AngleCovering.max_circular_gap(pts[:5])[0]
        g30 = mm.AngleCovering.max_circular_gap(pts[:30])[0]
        g100 = mm.AngleCovering.max_circular_gap(pts[:100])[0]
        g500 = mm.AngleCovering.max_circular_gap(pts[:500])[0]
        assert g5 >= g30 >= g100 >= g500 > 0.0
        assert g500 < 0.06, f"Max gap after 500 steps should be tiny, got {g500}"
    # Verify wrap-around gap calculation explicitly
    g_wrap, s_wrap, e_wrap = mm.AngleCovering.max_circular_gap([0.2, 1.8, 3.5])
    # Wrap gap from 3.5 to 2*pi + 0.2 = 2.983185...
    assert abs(g_wrap - (2 * np.pi - 3.5 + 0.2)) < 1e-10
    assert abs(s_wrap - 3.5) < 1e-10 and abs(e_wrap - (2 * np.pi + 0.2)) < 1e-10
    print("✓ test_irrational_no_repeat_and_shrinking_gap passed")


def test_pigeonhole_close_pair() -> None:
    rho = 1.0 / math.sqrt(2.0)
    for M in (6, 8, 12, 20, 50):
        k1, k2, d, delta, _ = mm.AngleCovering.pigeonhole_close_pair(rho, M)
        assert 0 <= k1 < k2 <= M
        assert d == k2 - k1 >= 1
        assert 0.0 < abs(delta) < 1.0 / M + 1e-12
    print("✓ test_pigeonhole_close_pair passed")


def test_sector_full_and_infinite_coverage() -> None:
    c1 = mm.AngleCovering.sector_coverage_bins(math.sqrt(2.0), range(30), n_bins=360)
    assert int(c1.min()) >= 4, f"Expected >=4 coverage everywhere by k=30 for sqrt(2), got {c1.min()}"
    c2 = mm.AngleCovering.sector_coverage_bins(5.0 * math.sqrt(2.0), range(120), n_bins=360)
    assert int(c2.min()) >= 2, f"Expected >=2 coverage everywhere by k=120 for 5*sqrt(2), got {c2.min()}"
    c3 = mm.AngleCovering.sector_coverage_bins(5.0 * math.sqrt(2.0), range(300), n_bins=360)
    assert int(c3.min()) > int(c2.min()), "Minimum multiplicity should keep growing"
    print("✓ test_sector_full_and_infinite_coverage passed")


def test_root_riemann_surface_closure() -> None:
    for n in (2, 3):
        for r in (0.3, 1.0, 1.6):
            p0 = mm.root_surface_point(r, 0.0, n=n)
            p_end = mm.root_surface_point(r, 2.0 * np.pi * n, n=n)
            assert np.linalg.norm(p0 - p_end) < 1e-12
            # Halfway sheet (k=1) must differ from k=0
            p1 = mm.root_surface_point(r, 2.0 * np.pi, n=n)
            assert np.linalg.norm(p0 - p1) > 0.2
            c0 = mm.root_phase_rgba(np.array([0.0]))
            c_end = mm.root_phase_rgba(np.array([2.0 * np.pi]))
            assert np.linalg.norm(c0 - c_end) < 1e-12
    print("✓ test_root_riemann_surface_closure passed")


def test_roots_of_unity() -> None:
    for n in (2, 3, 4, 5, 6):
        rs = mm.AngleCovering.roots_of_unity(n)
        assert len(rs) == n
        assert np.max(np.abs(rs**n - 1.0)) < 1e-12
    print("✓ test_roots_of_unity passed")


if __name__ == "__main__":
    test_gluing_homotopy()
    test_angular_scaling_preserves_radius()
    test_rational_minimal_period()
    test_irrational_no_repeat_and_shrinking_gap()
    test_pigeonhole_close_pair()
    test_sector_full_and_infinite_coverage()
    test_root_riemann_surface_closure()
    test_roots_of_unity()
    print("\nALL MATHEMATICAL MODEL TESTS PASSED.")
