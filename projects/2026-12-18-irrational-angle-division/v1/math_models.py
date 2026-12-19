"""Shared mathematical engines, semantic palette (aligned with studio_style), and reusable ManimGX components.

Project: 《如果把一个角除以无理数，会发生什么？》
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Iterable, Sequence

import manimgx as m
import numpy as np

_MANIM_SCENES = next(p / "manim_scenes" for p in Path(__file__).resolve().parents if (p / "studio").is_file())
if str(_MANIM_SCENES) not in sys.path:
    sys.path.insert(0, str(_MANIM_SCENES))

import studio_style as ss  # noqa: E402

# =============================================================================
# 1. Semantic Palette (aligned with studio_style light cream / dark theme)
# =============================================================================
if ss.THEME == "dark":
    BG_COLOR = ss.BG
    BG_DARK = ss.BG
    SURFACE_DARK = ss.PAPER
    CARD_DARK = ss.SAND
    GRID_DARK = "#343331"
    INK = ss.INK
    INK_BRIGHT = "#F2F0E5"
    MUTED = ss.INK2
    AXIS_COLOR = "#6F6E69"

    ALPHA_YELLOW = ss.GOLD
    ALPHA_BRIGHT = "#ECCB60"
    BETA_TEAL = ss.TEAL
    Q1_SECTOR = ss.TEAL
    Q1_STROKE = "#5ABDAC"
    BRANCH_CUT = ss.CORAL
    BRANCH_BRIGHT = "#E46A5E"
    PROJ_LINE = "#B7B5AC"
    NEW_POINT_ORANGE = ss.TERRA

    LAYER_COLORS = [
        "#8B7EC8",  # k = -3
        "#5E409D",  # k = -2
        "#4E5BB5",  # k = -1
        "#205EA6",  # k =  0
        "#24837B",  # k = +1
        "#3AA99F",  # k = +2
        "#5CA9C7",  # k = +3
    ]
    COVERAGE_SCALE = [
        "#1C2B2D",
        "#205EA6",
        "#24837B",
        "#3AA99F",
        "#879A39",
        "#D0A215",
        "#F28D35",
    ]
else:
    # Local repo standard: Anthropic / Claude warm cream palette (#F5F0E8)
    BG_COLOR = ss.BG            # #F5F0E8
    BG_DARK = ss.BG             # compatibility alias
    SURFACE_DARK = ss.PAPER     # #FAF9F5 card surface
    CARD_DARK = ss.SAND         # #E3DACC
    GRID_DARK = "#CEC5B5"       # warm taupe card border & surface grid
    INK = ss.INK                # #141413
    INK_BRIGHT = ss.INK         # #141413
    MUTED = "#5A544B"           # crisp secondary text on cream
    AXIS_COLOR = ss.DIM         # #8A8478

    ALPHA_YELLOW = ss.GOLD      # #C8963E (original angle alpha)
    ALPHA_BRIGHT = "#9E6E14"    # deep gold for high-contrast text on paper
    BETA_TEAL = ss.TEAL         # #3F7F92 (divided angle beta)
    Q1_SECTOR = "#2D857E"       # rich teal for Q1 / projected sectors
    Q1_STROKE = "#236862"       # deep teal stroke & Q1 labels
    BRANCH_CUT = ss.BERRY       # #B4453A (+Re cut & punctured origin)
    BRANCH_BRIGHT = "#983228"   # deep berry for high-contrast cut labels
    PROJ_LINE = "#6B655B"       # medium-dark warm gray projection dashed line
    NEW_POINT_ORANGE = ss.TERRA # #C15F3C (warm terracotta/coral newest point)

    # Cool slate-indigo-blue sheet colors so Q1_SECTOR teal pops clearly on top
    LAYER_COLORS = [
        "#8D84BA",  # k = -3
        "#6B5CA5",  # k = -2
        "#4E659E",  # k = -1
        "#386E8C",  # k =  0
        "#4B8196",  # k = +1
        "#6495A6",  # k = +2
        "#7CA7B3",  # k = +3
    ]
    # 0 to 6+ coverage multiplicity scale on cream background
    COVERAGE_SCALE = [
        ss.SAND,    # 0: uncovered (#E3DACC)
        "#9BBCC4",  # 1
        ss.TEAL,    # 2 (#3F7F92)
        ss.SAGE,    # 3 (#5E7D4E)
        ss.GOLD,    # 4 (#C8963E)
        ss.CORAL,   # 5 (#D97757)
        ss.BERRY,   # 6+ (#B4453A)
    ]


def layer_color(k: int) -> str:
    """Deterministic color for covering sheet index k."""
    idx = (k + 3) % len(LAYER_COLORS)
    return LAYER_COLORS[idx]


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> np.ndarray:
    s = hex_color.lstrip("#")
    r, g, b = int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0
    return np.array([r, g, b, alpha], dtype=float)


# =============================================================================
# 2. Pure Mathematical Models (AngleCovering + Exact Geometry Evaluators)
# =============================================================================
class AngleCovering:
    """Exact mathematical model for coterminal angles, division, gaps, and coverage."""

    @staticmethod
    def coterminal_angles(alpha0: float, ks: Iterable[int]) -> list[float]:
        return [float(alpha0 + 2.0 * np.pi * k) for k in ks]

    @staticmethod
    def divided_angles(alpha0: float, lam: float, ks: Iterable[int]) -> list[float]:
        if lam <= 0:
            raise ValueError("Divisor lambda must be positive")
        return [float((alpha0 + 2.0 * np.pi * k) / lam) for k in ks]

    @staticmethod
    def projected_angles(alpha0: float, lam: float, ks: Iterable[int]) -> list[float]:
        tau = 2.0 * np.pi
        return [float(((alpha0 + tau * k) / lam) % tau) for k in ks]

    @staticmethod
    def divided_sector(alpha_lo: float, alpha_hi: float, lam: float, k: int) -> tuple[float, float]:
        tau = 2.0 * np.pi
        return ((alpha_lo + tau * k) / lam, (alpha_hi + tau * k) / lam)

    @staticmethod
    def max_circular_gap(angles_mod_2pi: Sequence[float]) -> tuple[float, float, float]:
        """Compute maximum circular gap (including wrap-around across 2*pi).

        Returns:
            (max_gap_rad, gap_start_rad, gap_end_rad) where gap_end_rad may exceed 2*pi
            for the wrap-around interval.
        """
        tau = 2.0 * np.pi
        if not angles_mod_2pi:
            return (tau, 0.0, tau)
        pts = np.sort(np.mod(np.asarray(angles_mod_2pi, dtype=float), tau))
        if len(pts) == 1:
            return (tau, float(pts[0]), float(pts[0] + tau))
        diffs = np.diff(pts)
        wrap_gap = (tau - pts[-1]) + pts[0]
        all_gaps = np.append(diffs, wrap_gap)
        idx = int(np.argmax(all_gaps))
        if idx < len(diffs):
            return (float(all_gaps[idx]), float(pts[idx]), float(pts[idx + 1]))
        return (float(wrap_gap), float(pts[-1]), float(pts[0] + tau))

    @staticmethod
    def pigeonhole_close_pair(rho: float, M: int) -> tuple[int, int, int, float, int]:
        """Find two multiples k1 < k2 in {0, ..., M} whose fractional parts fall in the same 1/M bin.

        Returns:
            (k1, k2, step_d, delta_frac, bin_idx)
            where delta_frac is the signed shortest displacement on R/Z, |delta_frac| < 1/M.
        """
        bins: dict[int, int] = {}
        for k in range(M + 1):
            frac = (k * rho) % 1.0
            b = min(M - 1, int(np.floor(frac * M)))
            if b in bins:
                k1 = bins[b]
                k2 = k
                d = k2 - k1
                raw = (d * rho) % 1.0
                delta = raw if raw <= 0.5 else raw - 1.0
                return (k1, k2, d, float(delta), b)
            bins[b] = k
        raise RuntimeError("Pigeonhole principle violated (unreachable)")

    @staticmethod
    def sector_coverage_bins(
        lam: float,
        ks: Iterable[int],
        n_bins: int = 360,
        alpha_lo: float = 0.0,
        alpha_hi: float = np.pi / 2.0,
    ) -> np.ndarray:
        """Exact integer multiplicity per angular bin for open sectors ((lo+2kpi)/lam, (hi+2kpi)/lam)."""
        tau = 2.0 * np.pi
        centers = (np.arange(n_bins, dtype=float) + 0.5) * (tau / n_bins)
        counts = np.zeros(n_bins, dtype=int)
        width = (alpha_hi - alpha_lo) / lam
        if width >= tau:
            full_wraps = int(width // tau)
            counts += full_wraps
            rem = width - full_wraps * tau
        else:
            rem = width
        for k in ks:
            a = ((alpha_lo + tau * k) / lam) % tau
            b = a + rem
            if b <= tau:
                mask = (centers > a) & (centers < b)
            else:
                mask = (centers > a) | (centers < (b - tau))
            counts[mask] += 1
        return counts

    @staticmethod
    def roots_of_unity(n: int) -> np.ndarray:
        ks = np.arange(n, dtype=float)
        return np.exp(1j * 2.0 * np.pi * ks / n)

    @staticmethod
    def complex_nth_roots(r: float, theta: float, n: int) -> np.ndarray:
        ks = np.arange(n, dtype=float)
        mag = r ** (1.0 / n)
        return mag * np.exp(1j * (theta + 2.0 * np.pi * ks) / n)


# =============================================================================
# 3. Pure Analytical Geometry Evaluators (Tested by test_math_models.py)
# =============================================================================
def slit_plane_point(
    r: float | np.ndarray,
    u: float | np.ndarray,
    k: int,
    h: float = 0.65,
    open_t: float = 0.0,
    glue_s: float = 0.0,
) -> np.ndarray:
    """Homotopy from flat slit sheet P_k(r, u) -> opened slit -> helicoid sheet H_k(r, u).

    At glue_s == 1.0:
      H_k(r, u) = (r cos u, r sin u, h * (k + u / (2*pi))),
      so H_k(r, 2*pi) == H_{k+1}(r, 0) identically.
    """
    tau = 2.0 * np.pi
    eps = 0.045 * open_t * (1.0 - glue_s)
    u_vis = eps + (tau - 2.0 * eps) * (u / tau)
    lip = 0.24 * h * open_t * (np.exp(-(tau - u) / 0.55) - np.exp(-u / 0.55))
    z_open = k * h + lip
    z_heli = h * (k + u / tau)
    z = (1.0 - glue_s) * z_open + glue_s * z_heli
    return np.stack([r * np.cos(u_vis), r * np.sin(u_vis), z], axis=-1)


def helicoid_point(
    r: float | np.ndarray,
    theta: float | np.ndarray,
    h: float = 0.65,
    lam: float = 1.0,
    origin: Sequence[float] = (0.0, 0.0, 0.0),
) -> np.ndarray:
    """X_lam(r, theta) = (r cos(theta/lam), r sin(theta/lam), c * (theta/lam)), c = h/(2*pi)."""
    c = h / (2.0 * np.pi)
    ang = theta / lam
    ox, oy, oz = origin
    return np.stack([ox + r * np.cos(ang), oy + r * np.sin(ang), oz + c * ang], axis=-1)


def root_surface_point(
    r: float | np.ndarray,
    theta: float | np.ndarray,
    n: int = 2,
    height_scale: float = 0.72,
    origin: Sequence[float] = (0.0, 0.0, 0.0),
) -> np.ndarray:
    """Closed n-sheeted Riemann surface of w = z^(1/n) embedded in R^3 via Re(w)."""
    ox, oy, oz = origin
    mag = np.power(np.maximum(r, 1e-6), 1.0 / n)
    z_val = height_scale * mag * np.cos(theta / n)
    return np.stack([ox + r * np.cos(theta), oy + r * np.sin(theta), oz + z_val], axis=-1)


def root_phase_rgba(phi: np.ndarray, opacity: float = 0.76) -> np.ndarray:
    """Smooth cyclic color encoding Im(w) and branch phase phi = theta/n."""
    # Blend smoothly across 4 semantic tones around the cycle phi in [0, 2*pi]
    c0 = hex_to_rgba(BETA_TEAL, opacity)[:3]    # phi = 0 (+real)
    c1 = hex_to_rgba("#385E99", opacity)[:3]    # phi = pi/2 (+imag)
    c2 = hex_to_rgba(BRANCH_CUT, opacity)[:3]   # phi = pi (-real)
    c3 = hex_to_rgba(ALPHA_YELLOW, opacity)[:3] # phi = 3pi/2 (-imag)
    palette = np.array([c0, c1, c2, c3, c0])
    t = np.mod(phi, 2.0 * np.pi) / (2.0 * np.pi) * 4.0
    idx = np.floor(t).astype(int) % 4
    frac = (t - np.floor(t))[..., None]
    rgb = palette[idx] * (1.0 - frac) + palette[idx + 1] * frac
    alpha = np.full(rgb.shape[:-1] + (1,), opacity, dtype=float)
    return np.concatenate([rgb, alpha], axis=-1)


# =============================================================================
# 4. Reusable 2D & 3D ManimGX Components
# =============================================================================
def make_unit_circle_2d(
    center: Sequence[float] = (0.0, 0.0, 0.0),
    radius: float = 1.9,
    show_q1: bool = False,
    show_pos_real: bool = True,
    show_axes_labels: bool = True,
    axis_labels: tuple[str, str] = ("x", "y"),
) -> m.VGroup:
    """Create a crisp dark-mode 2D unit circle with axes, optional Q1 tint, and +Re cut line."""
    cx, cy, cz = center
    cvec = np.array([cx, cy, cz], dtype=float)
    grp = m.VGroup()

    ext = radius * 1.28
    x_neg = m.Line(cvec + [-ext, 0, 0], cvec, color=AXIS_COLOR, stroke_width=2.0)
    y_axis = m.Line(cvec + [0, -ext, 0], cvec + [0, ext, 0], color=AXIS_COLOR, stroke_width=2.0)
    if show_pos_real:
        x_pos = m.Line(cvec, cvec + [ext, 0, 0], color=BRANCH_CUT, stroke_width=3.0)
    else:
        x_pos = m.Line(cvec, cvec + [ext, 0, 0], color=AXIS_COLOR, stroke_width=2.0)

    circle = m.Circle(radius=radius, color=INK, stroke_width=2.6).move_to(cvec)
    grp.add(x_neg, x_pos, y_axis, circle)

    if show_q1:
        q1 = m.Sector(
            radius=radius,
            start_angle=0.0,
            angle=np.pi / 2.0,
            fill_color=Q1_SECTOR,
            fill_opacity=0.14,
            stroke_width=0.0,
        ).move_arc_center_to(cvec)
        grp.add(q1)

    if show_axes_labels:
        lx = m.MathTex(axis_labels[0], font_size=34, color=MUTED).next_to(
            cvec + [ext, 0, 0], m.RIGHT, buff=0.22
        )
        ly = m.MathTex(axis_labels[1], font_size=34, color=MUTED).next_to(
            cvec + [0, ext, 0], m.UP, buff=0.22
        )
        grp.add(lx, ly)

    origin_dot = m.Dot(cvec, radius=0.045, color=INK)
    grp.add(origin_dot)
    return grp


def make_angle_ray_and_arc(
    center: Sequence[float],
    radius: float,
    angle: float,
    color: str,
    arc_radius: float = 0.55,
    stroke_width: float = 3.5,
    dot_radius: float = 0.08,
) -> tuple[m.Line, m.Arc, m.Dot]:
    cvec = np.array(center, dtype=float)
    end = cvec + radius * np.array([np.cos(angle), np.sin(angle), 0.0])
    ray = m.Line(cvec, end, color=color, stroke_width=stroke_width)
    arc = m.Arc(
        radius=arc_radius,
        start_angle=0.0,
        angle=angle,
        arc_center=cvec,
        color=color,
        stroke_width=max(2.2, stroke_width - 0.6),
    )
    dot = m.Dot(end, radius=dot_radius, color=color)
    return ray, arc, dot


def make_spiral_angle_arc(
    center: Sequence[float],
    theta_end: float,
    color: str = ALPHA_YELLOW,
    r0: float = 0.28,
    r_step: float = 0.14,
    stroke_width: float = 2.8,
) -> m.ParametricFunction:
    """2D spiral angle indicator inside the unit circle showing accumulated turns."""
    cvec = np.array(center, dtype=float)
    return m.ParametricFunction(
        lambda t: cvec
        + (r0 + r_step * (t / (2.0 * np.pi))) * np.array([np.cos(t), np.sin(t), 0.0]),
        t_range=[0.0, max(1e-3, theta_end)],
        color=color,
        stroke_width=stroke_width,
    )


class SlitPlane:
    """Stack of punctured planes P_k(r, u) with movable branch-cut edges theta=0+ and theta=2pi-."""

    def __init__(
        self,
        k_range: Sequence[int] = (-2, -1, 0, 1, 2),
        r_min: float = 0.24,
        r_max: float = 1.65,
        h: float = 0.68,
        resolution: tuple[int, int] = (3, 18),
        opacity: float = 0.64,
        origin: Sequence[float] = (0.0, 0.0, 0.0),
    ) -> None:
        self.k_range = list(k_range)
        self.r_min = r_min
        self.r_max = r_max
        self.h = h
        self.resolution = resolution
        self.opacity = opacity
        self.origin = np.array(origin, dtype=float)

        ur, vr = resolution
        u_vals = np.linspace(r_min, r_max, ur + 1)
        v_vals = np.linspace(0.0, 2.0 * np.pi, vr + 1)
        self.rr, self.uu = np.meshgrid(u_vals, v_vals, indexing="ij")
        self.r_line = np.linspace(r_min, r_max, 12)

        self.sheets: dict[int, m.Surface] = {}
        self.edges_zero: dict[int, m.VMobject] = {}
        self.edges_two_pi: dict[int, m.VMobject] = {}
        self.group = m.VGroup()

        for k in self.k_range:
            col = layer_color(k)
            op = opacity * (0.65 if abs(k) == max(abs(x) for x in self.k_range) and len(self.k_range) >= 5 else 1.0)
            surf = m.Surface(
                lambda r, u, kk=k: self.origin + slit_plane_point(r, u, kk, self.h, 0.0, 0.0),
                u_range=[r_min, r_max],
                v_range=[0.0, 2.0 * np.pi],
                resolution=resolution,
                fill_opacity=op,
                stroke_width=0.55,
                stroke_color=GRID_DARK,
                checkerboard_colors=[col, col],
            )
            e0 = m.Line(
                self.origin + np.array([r_min, 0.0, k * h]),
                self.origin + np.array([r_max, 0.0, k * h]),
                color=BRANCH_CUT,
                stroke_width=3.2,
            )
            e2 = m.Line(
                self.origin + np.array([r_min, 0.0, k * h]),
                self.origin + np.array([r_max, 0.0, k * h]),
                color=BRANCH_BRIGHT,
                stroke_width=3.2,
            )
            self.sheets[k] = surf
            self.edges_zero[k] = e0
            self.edges_two_pi[k] = e2
            self.group.add(surf, e0, e2)

    def apply_state(self, open_t: float = 0.0, glue_s: float = 0.0) -> None:
        """Update all sheet surfaces and branch-cut edge lines analytically."""
        tau = 2.0 * np.pi
        for k in self.k_range:
            pts = self.origin + slit_plane_point(self.rr, self.uu, k, self.h, open_t, glue_s)
            self.sheets[k].points = pts.reshape(-1, 3)

            p0_a = self.origin + slit_plane_point(self.r_min, 0.0, k, self.h, open_t, glue_s)
            p0_b = self.origin + slit_plane_point(self.r_max, 0.0, k, self.h, open_t, glue_s)
            p2_a = self.origin + slit_plane_point(self.r_min, tau, k, self.h, open_t, glue_s)
            p2_b = self.origin + slit_plane_point(self.r_max, tau, k, self.h, open_t, glue_s)
            self.edges_zero[k].become(m.Line(p0_a, p0_b, color=BRANCH_CUT, stroke_width=3.2))
            self.edges_two_pi[k].become(m.Line(p2_a, p2_b, color=BRANCH_BRIGHT, stroke_width=3.2))


class SheetGluing:
    """Animates slit-opening and gluing connectors from sheet k (2pi-) to sheet k+1 (0+)."""

    def __init__(self, slit_plane: SlitPlane) -> None:
        self.sp = slit_plane
        self.connectors = m.VGroup()
        self._pairs = [(k, k + 1) for k in self.sp.k_range if (k + 1) in self.sp.sheets]
        for _ in self._pairs:
            self.connectors.add(m.DashedLine(m.ORIGIN, m.RIGHT, color=ALPHA_YELLOW, stroke_width=2.6))
        self.update_connectors(open_t=1.0, glue_s=0.0)

    def update_connectors(self, open_t: float, glue_s: float) -> None:
        tau = 2.0 * np.pi
        r_mid = 0.78 * self.sp.r_max
        for line, (k1, k2) in zip(self.connectors, self._pairs):
            a = self.sp.origin + slit_plane_point(r_mid, tau, k1, self.sp.h, open_t, glue_s)
            b = self.sp.origin + slit_plane_point(r_mid, 0.0, k2, self.sp.h, open_t, glue_s)
            if np.linalg.norm(b - a) < 0.04:
                line.become(m.DashedLine(a, a + np.array([0.0, 0.0, 0.02]), color=ALPHA_YELLOW, stroke_width=2.6, stroke_opacity=0.0))
            else:
                line.become(m.DashedLine(a, b, color=ALPHA_YELLOW, stroke_width=2.6, dash_length=0.08))


class HelicoidSurface:
    """Reusable multi-layer helicoid X(r, theta) = (r cos(theta/lam), r sin(theta/lam), c theta/lam)."""

    def __init__(
        self,
        k_range: Sequence[int] = (-2, -1, 0, 1, 2),
        r_min: float = 0.22,
        r_max: float = 1.65,
        h: float = 0.65,
        lam: float = 1.0,
        resolution: tuple[int, int] = (3, 16),
        opacity: float = 0.62,
        origin: Sequence[float] = (0.0, 0.0, 0.0),
        fade_outer: bool = True,
    ) -> None:
        self.k_range = list(k_range)
        self.r_min = r_min
        self.r_max = r_max
        self.h = h
        self.lam = lam
        self.resolution = resolution
        self.opacity = opacity
        self.origin = np.array(origin, dtype=float)

        ur, vr = resolution
        u_vals = np.linspace(r_min, r_max, ur + 1)
        tau = 2.0 * np.pi
        max_abs_k = max((abs(k) for k in self.k_range), default=1)

        self.sheets: dict[int, m.Surface] = {}
        self.grids: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        self.group = m.VGroup()

        for k in self.k_range:
            th_vals = np.linspace(k * tau, (k + 1) * tau, vr + 1)
            rr, tt = np.meshgrid(u_vals, th_vals, indexing="ij")
            self.grids[k] = (rr, tt)
            col = layer_color(k)
            op = opacity * (0.68 if fade_outer and abs(k) == max_abs_k and len(self.k_range) >= 5 else 1.0)
            surf = m.Surface(
                lambda r, th: helicoid_point(r, th, self.h, self.lam, self.origin),
                u_range=[r_min, r_max],
                v_range=[k * tau, (k + 1) * tau],
                resolution=resolution,
                fill_opacity=op,
                stroke_width=0.55,
                stroke_color=GRID_DARK,
                checkerboard_colors=[col, col],
            )
            self.sheets[k] = surf
            self.group.add(surf)

    def set_divisor(self, lam: float) -> None:
        """Analytically rescale accumulated angle theta -> theta / lam while preserving radius r."""
        self.lam = lam
        for k, surf in self.sheets.items():
            rr, tt = self.grids[k]
            surf.points = helicoid_point(rr, tt, self.h, lam, self.origin).reshape(-1, 3)

    def point_at(self, r: float, theta: float) -> np.ndarray:
        return helicoid_point(r, theta, self.h, self.lam, self.origin)


class QuadrantSector:
    """First-quadrant helicoid patches (2kpi, 2kpi + pi/2) + 2D unit circle projections."""

    def __init__(
        self,
        k_range: Sequence[int] = (-2, -1, 0, 1, 2),
        r_min: float = 0.22,
        r_max: float = 1.65,
        h: float = 0.65,
        lam: float = 1.0,
        resolution: tuple[int, int] = (2, 6),
        opacity: float = 0.78,
        origin: Sequence[float] = (0.0, 0.0, 0.0),
        z_offset: float = 0.018,
    ) -> None:
        self.k_range = list(k_range)
        self.h = h
        self.lam = lam
        self.origin = np.array(origin, dtype=float) + np.array([0.0, 0.0, z_offset], dtype=float)
        ur, vr = resolution
        u_vals = np.linspace(r_min, r_max, ur + 1)
        tau = 2.0 * np.pi

        self.patches: dict[int, m.Surface] = {}
        self.grids: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        self.group = m.VGroup()

        for k in self.k_range:
            th_vals = np.linspace(k * tau + 0.01, k * tau + np.pi / 2.0 - 0.01, vr + 1)
            rr, tt = np.meshgrid(u_vals, th_vals, indexing="ij")
            self.grids[k] = (rr, tt)
            surf = m.Surface(
                lambda r, th: helicoid_point(r, th, self.h, self.lam, self.origin),
                u_range=[r_min, r_max],
                v_range=[k * tau + 0.01, k * tau + np.pi / 2.0 - 0.01],
                resolution=resolution,
                fill_opacity=opacity,
                stroke_width=1.4,
                stroke_color=layer_color(k),
                checkerboard_colors=[Q1_SECTOR, Q1_SECTOR],
            )
            self.patches[k] = surf
            self.group.add(surf)

    def set_divisor(self, lam: float) -> None:
        self.lam = lam
        for k, surf in self.patches.items():
            rr, tt = self.grids[k]
            surf.points = helicoid_point(rr, tt, self.h, lam, self.origin).reshape(-1, 3)

    @staticmethod
    def projected_2d_sectors(
        center: Sequence[float],
        radius: float,
        n: int,
        fill_opacity: float = 0.34,
    ) -> m.VGroup:
        """Build exact 2D projected sectors for integer divisor n (k = 0..n-1)."""
        cvec = np.array(center, dtype=float)
        grp = m.VGroup()
        width = (np.pi / 2.0) / n
        for k in range(n):
            start = (2.0 * np.pi * k) / n
            sec = m.Sector(
                radius=radius,
                start_angle=start,
                angle=width,
                fill_color=Q1_SECTOR,
                fill_opacity=fill_opacity,
                stroke_color=layer_color(k % len(LAYER_COLORS) - 2),
                stroke_width=2.2,
            ).move_arc_center_to(cvec)
            grp.add(sec)
        return grp


class AngularScaling:
    """Radius-preserving animation helper: (r, theta) -> (r, s * theta), s: 1 -> 1/lam."""

    @staticmethod
    def make_scale_animation(
        targets: Sequence[HelicoidSurface | QuadrantSector],
        lam_start: float,
        lam_end: float,
        run_time: float = 2.0,
    ) -> m.Animation:
        def _upd(mob, alpha):
            lam = lam_start + (lam_end - lam_start) * alpha
            for tgt in targets:
                tgt.set_divisor(lam)

        anchor = m.VMobject(stroke_opacity=0.0, fill_opacity=0.0)
        return m.UpdateFromAlphaFunc(anchor, _upd, run_time=run_time)


class PlaneProjection:
    """3D reference base plane z = z_base with unit circle, +Re cut, origin puncture, and projection guides."""

    def __init__(
        self,
        z_base: float = -2.1,
        radius: float = 1.65,
        origin_xy: Sequence[float] = (0.0, 0.0),
    ) -> None:
        self.z_base = z_base
        self.radius = radius
        self.ox, self.oy = origin_xy
        c = np.array([self.ox, self.oy, z_base], dtype=float)

        ext = radius * 1.25
        self.circle = m.Circle(radius=radius, color=INK, stroke_width=2.2).shift(c)
        self.x_neg = m.Line(c + [-ext, 0, 0], c, color=AXIS_COLOR, stroke_width=1.6)
        self.x_pos = m.Line(c, c + [ext, 0, 0], color=BRANCH_CUT, stroke_width=2.6)
        self.y_axis = m.Line(c + [0, -ext, 0], c + [0, ext, 0], color=AXIS_COLOR, stroke_width=1.6)
        self.puncture = m.Circle(radius=0.07, color=BRANCH_CUT, stroke_width=2.2, fill_color=BG_DARK, fill_opacity=1.0).shift(c)
        self.group = m.VGroup(self.x_neg, self.x_pos, self.y_axis, self.circle, self.puncture)

    def drop_guide(self, pt_3d: np.ndarray, dot_color: str = NEW_POINT_ORANGE) -> tuple[m.DashedLine, m.Dot3D]:
        base_pt = np.array([pt_3d[0], pt_3d[1], self.z_base], dtype=float)
        guide = m.DashedLine(pt_3d, base_pt, color=PROJ_LINE, stroke_width=2.0, stroke_opacity=0.55, dash_length=0.1)
        dot = m.Dot3D(base_pt, radius=0.075, resolution=(5, 5), color=dot_color)
        return guide, dot


class RootRiemannSurface:
    """True closed n-sheeted Riemann surface of w = z^(1/n) with phase-colored branches."""

    def __init__(
        self,
        n: int = 2,
        r_min: float = 0.20,
        r_max: float = 1.65,
        height_scale: float = 0.72,
        resolution: tuple[int, int] | None = None,
        opacity: float = 0.76,
        origin: Sequence[float] = (0.0, 0.0, 0.0),
    ) -> None:
        self.n = n
        self.r_min = r_min
        self.r_max = r_max
        self.height_scale = height_scale
        self.origin = np.array(origin, dtype=float)
        if resolution is None:
            resolution = (4, 18 * n)

        tau = 2.0 * np.pi
        self.surface = m.Surface(
            lambda r, th: root_surface_point(r, th, n, height_scale, self.origin),
            u_range=[r_min, r_max],
            v_range=[0.0, n * tau],
            resolution=resolution,
            fill_opacity=opacity,
            stroke_width=0.5,
            stroke_color=GRID_DARK,
            checkerboard_colors=[BETA_TEAL, BETA_TEAL],
        )
        uc, vc = self.surface.grid
        th_centers = (np.arange(vc) + 0.5) * (n * tau / vc)
        phi_centers = th_centers / n
        row_cols = root_phase_rgba(phi_centers, opacity=opacity)
        face_cols = np.tile(row_cols, (uc, 1))
        self.surface._paint_faces(face_cols, opacity)

    def point_at(self, r: float, theta: float) -> np.ndarray:
        return root_surface_point(r, theta, self.n, self.height_scale, self.origin)


class RootOfUnity:
    """2D unit circle roots e^(2kpi i / n) and regular n-gon (exact diameter for n=2)."""

    @staticmethod
    def build(
        center: Sequence[float],
        radius: float,
        n: int,
        dot_color: str = BETA_TEAL,
        poly_color: str = ALPHA_YELLOW,
    ) -> m.VGroup:
        cvec = np.array(center, dtype=float)
        roots = AngleCovering.roots_of_unity(n)
        pts = [cvec + radius * np.array([z.real, z.imag, 0.0]) for z in roots]
        grp = m.VGroup()
        if n == 2:
            grp.add(m.Line(pts[0], pts[1], color=poly_color, stroke_width=2.8))
        else:
            grp.add(m.Polygon(*pts, color=poly_color, stroke_width=2.6, fill_color=poly_color, fill_opacity=0.09))
        for k, pt in enumerate(pts):
            col = NEW_POINT_ORANGE if k == 0 else dot_color
            grp.add(m.Dot(pt, radius=0.085, color=col))
        return grp


class IrrationalRotation:
    """Exact irrational rotation point sequence beta_k = (alpha0 + 2kpi)/lam mod 2pi."""

    def __init__(self, alpha0: float, lam: float) -> None:
        self.alpha0 = alpha0
        self.lam = lam

    def points_up_to(self, count: int) -> list[float]:
        return AngleCovering.projected_angles(self.alpha0, self.lam, range(count))

    def max_gap(self, count: int) -> tuple[float, float, float]:
        return AngleCovering.max_circular_gap(self.points_up_to(count))


class CoverageVisualizer:
    """Exact projected Q1 sector coverage + outer multiplicity ring for irrational divisor lam."""

    def __init__(self, lam: float, n_bins: int = 180) -> None:
        self.lam = lam
        self.n_bins = n_bins

    def build_multiplicity_ring(
        self,
        center: Sequence[float],
        inner_r: float,
        outer_r: float,
        ks: Iterable[int],
    ) -> tuple[m.VGroup, np.ndarray]:
        cvec = np.array(center, dtype=float)
        counts = AngleCovering.sector_coverage_bins(self.lam, ks, n_bins=self.n_bins)
        ring = m.VGroup()
        dtheta = 2.0 * np.pi / self.n_bins
        for b, cnt in enumerate(counts):
            col = COVERAGE_SCALE[min(int(cnt), len(COVERAGE_SCALE) - 1)]
            arc = m.AnnularSector(
                inner_radius=inner_r,
                outer_radius=outer_r,
                angle=dtheta * 1.03,
                start_angle=b * dtheta,
                fill_color=col,
                fill_opacity=0.92 if cnt > 0 else 0.35,
                stroke_width=0.0,
            ).move_arc_center_to(cvec)
            ring.add(arc)
        return ring, counts
