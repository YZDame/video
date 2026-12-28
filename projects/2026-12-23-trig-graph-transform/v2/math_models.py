"""Shared mathematical models, 3B1B semantic palette, and ManimGX builders (v2).

Project: 《为什么“左加右减”？》(v2 — visual-first + Linear Algebra finale)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys
from typing import Callable, Iterable, Sequence

import manimgx as m
import numpy as np

_MANIM_SCENES = next(p / "manim_scenes" for p in Path(__file__).resolve().parents if (p / "studio").is_file())
if str(_MANIM_SCENES) not in sys.path:
    sys.path.insert(0, str(_MANIM_SCENES))

import studio_style as ss  # noqa: E402

# =============================================================================
# 1. Classic 3Blue1Brown Semantic Palette (Pure #000000 canvas)
# =============================================================================
BG_COLOR = "#000000"
OLD_BLUE = "#58C4DD"       # 旧函数 / 旧坐标 / 基准曲线
NEW_YELLOW = "#F7D154"     # 新函数 / 目标高亮 / 取样箭头
SHIFT_TEAL = "#5CD0B3"     # 平移变换 / 青色标尺 t = x+1
SCALE_ORANGE = "#FF862F"   # 伸缩变换 / 橙色标尺 u = ax
RESULT_RED = "#FC6255"     # 最终重合结果 / 警示错误路径
VERT_GREEN = "#83C167"     # 纵向变换 / 验证通过
PURPLE_3B1B = "#9A72AC"    # 翻折 / 对称 / 矩阵变换辅助色
IHAT_GREEN = "#83C167"     # 基向量 î
JHAT_RED = "#FC6255"       # 基向量 ĵ
INK = "#ECECEC"            # 主文字
INK_BRIGHT = "#FFFFFF"     # 纯白强调
MUTED = "#9EA6B8"          # 次要文字
AXIS_COLOR = "#646B7A"     # 坐标轴 / 标尺底线
GRID_DARK = "#262C38"      # 暗网格线

SERIF_PREAMBLE = ss.SERIF_PREAMBLE


# =============================================================================
# 2. Pure Mathematical Functions (Unit-tested in test_math_models.py)
# =============================================================================
def inverse_x(u: float, a: float, b: float) -> float:
    """Solve u = a*x + b for x (a != 0)."""
    if a == 0:
        raise ValueError("Scale coefficient 'a' must be nonzero.")
    return (float(u) - float(b)) / float(a)


def inverse_y(v: float, lam: float, mu: float) -> float:
    """Solve v = (y - mu) / lam for y (lam != 0)."""
    if lam == 0:
        raise ValueError("Vertical scale coefficient 'lam' must be nonzero.")
    return float(lam) * float(v) + float(mu)


def forward_point(
    u: float,
    v: float,
    a: float,
    b: float,
    lam: float = 1.0,
    mu: float = 0.0,
) -> tuple[float, float]:
    """Map old curve point (u, v) on v = f(u) to (x, y) on y = lam*f(a*x + b) + mu."""
    return (inverse_x(u, a, b), inverse_y(v, lam, mu))


def affine_old_coords(
    x: float,
    y: float,
    a: float,
    b: float,
    lam: float = 1.0,
    mu: float = 0.0,
) -> tuple[float, float]:
    """Map new coordinates (x, y) back to old coordinates (u, v)."""
    if lam == 0:
        raise ValueError("Vertical scale coefficient 'lam' must be nonzero.")
    return (float(a) * float(x) + float(b), (float(y) - float(mu)) / float(lam))


def segment_transform_path_a(
    points: Sequence[tuple[float, float]] = ((-1.0, 0.0), (0.0, 1.0)),
    a: float = 2.0,
    b: float = 1.0,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Path A (Shift first, then Scale): f(x) -> f(x + b) -> f(a*x + b)."""
    if a == 0:
        raise ValueError("Scale coefficient 'a' must be nonzero.")
    shifted = [(float(x) - float(b), float(y)) for x, y in points]
    scaled = [(float(x) / float(a), float(y)) for x, y in shifted]
    return shifted, scaled


def segment_transform_path_b(
    points: Sequence[tuple[float, float]] = ((-1.0, 0.0), (0.0, 1.0)),
    a: float = 2.0,
    b: float = 1.0,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Path B (Scale first, then Shift): f(x) -> f(a*x) -> f(a*(x + b/a))."""
    if a == 0:
        raise ValueError("Scale coefficient 'a' must be nonzero.")
    scaled = [(float(x) / float(a), float(y)) for x, y in points]
    shifted = [(float(x) - float(b) / float(a), float(y)) for x, y in scaled]
    return scaled, shifted


def trig_five_points(
    A: float = 3.0,
    omega: float = 2.0,
    phi: float = math.pi / 2.0,
    b_shift: float = 1.0,
) -> list[tuple[float, float]]:
    """Return the five key points (x, y) over one cycle t = omega*x + phi in [0, 2*pi]."""
    if omega == 0:
        raise ValueError("Angular frequency 'omega' must be nonzero.")
    t_vals = (0.0, math.pi / 2.0, math.pi, 1.5 * math.pi, 2.0 * math.pi)
    return [((t - float(phi)) / float(omega), float(A) * math.sin(t) + float(b_shift)) for t in t_vals]


def trig_value(
    x: float,
    A: float = 3.0,
    omega: float = 2.0,
    phi: float = math.pi / 2.0,
    b_shift: float = 1.0,
) -> float:
    """Evaluate y = A * sin(omega * x + phi) + b_shift."""
    return float(A) * math.sin(float(omega) * float(x) + float(phi)) + float(b_shift)


# --- 2D Linear Algebra helpers ---
def shear_matrix(k: float = 1.0) -> np.ndarray:
    """Horizontal shear matrix [[1, k], [0, 1]]."""
    return np.array([[1.0, float(k)], [0.0, 1.0]], dtype=float)


def rot_matrix(deg: float = 35.0) -> np.ndarray:
    """Counter-clockwise 2D rotation matrix by `deg` degrees."""
    rad = math.radians(float(deg))
    c, s = math.cos(rad), math.sin(rad)
    return np.array([[c, -s], [s, c]], dtype=float)


def apply_mat_2d(M: Sequence[Sequence[float]] | np.ndarray, pt: Sequence[float]) -> tuple[float, float]:
    """Compute M @ pt for a 2x2 matrix and 2D point."""
    mat = np.asarray(M, dtype=float)
    vec = np.asarray(pt, dtype=float)
    res = mat @ vec
    return (float(res[0]), float(res[1]))


def inv_mat_2d(M: Sequence[Sequence[float]] | np.ndarray) -> np.ndarray:
    """Invert a non-singular 2x2 matrix explicitly."""
    mat = np.asarray(M, dtype=float)
    det = float(mat[0, 0] * mat[1, 1] - mat[0, 1] * mat[1, 0])
    if abs(det) < 1e-12:
        raise ValueError("Matrix is singular and cannot be inverted.")
    return np.array([[mat[1, 1], -mat[0, 1]], [-mat[1, 0], mat[0, 0]]], dtype=float) / det


def clip_segment_to_box(
    p0: Sequence[float],
    p1: Sequence[float],
    box: tuple[float, float, float, float],
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Liang-Barsky exact clipping of 2D segment p0->p1 to box=(xmin, ymin, xmax, ymax)."""
    xmin, ymin, xmax, ymax = (float(v) for v in box)
    x0, y0 = float(p0[0]), float(p0[1])
    x1, y1 = float(p1[0]), float(p1[1])
    dx, dy = x1 - x0, y1 - y0

    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - xmin), (dx, xmax - x0), (-dy, y0 - ymin), (dy, ymax - y0)):
        if abs(p) < 1e-12:
            if q < 0.0:
                return None
        else:
            r = q / p
            if p < 0.0:
                if r > t1:
                    return None
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return None
                if r < t1:
                    t1 = r
    if t1 < t0:
        return None
    return ((x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy))


def clipped_grid_lines(
    M: Sequence[Sequence[float]] | np.ndarray,
    shift: Sequence[float] = (0.0, 0.0),
    x_vals: Iterable[float] = range(-8, 9),
    y_vals: Iterable[float] = range(-6, 7),
    box: tuple[float, float, float, float] = (-6.6, -2.45, 6.6, 3.6),
    extent: float = 20.0,
) -> list[tuple[tuple[float, float], tuple[float, float], str, float]]:
    """Transform vertical/horizontal grid lines via p' = M @ p + shift and clip strictly to `box`.

    Returns list of (start_xy, end_xy, kind, coord_value) where kind in {'x', 'y'}.
    """
    mat = np.asarray(M, dtype=float)
    sh = np.asarray(shift, dtype=float)
    out: list[tuple[tuple[float, float], tuple[float, float], str, float]] = []

    for xv in x_vals:
        xf = float(xv)
        p0 = mat @ np.array([xf, -extent]) + sh
        p1 = mat @ np.array([xf, extent]) + sh
        seg = clip_segment_to_box(p0, p1, box)
        if seg is not None:
            out.append((seg[0], seg[1], "x", xf))

    for yv in y_vals:
        yf = float(yv)
        p0 = mat @ np.array([-extent, yf]) + sh
        p1 = mat @ np.array([extent, yf]) + sh
        seg = clip_segment_to_box(p0, p1, box)
        if seg is not None:
            out.append((seg[0], seg[1], "y", yf))

    return out


# =============================================================================
# 3. Reusable ManimGX Builders
# =============================================================================
def mt(tex: str, font_size: float = 34, color: str = INK) -> m.MathTex:
    """Serif MathTex helper using 3b1b New Computer Modern + Songti SC preamble."""
    return m.MathTex(tex, font_size=font_size, color=color, typst_preamble=SERIF_PREAMBLE)


def txt(text: str, font_size: float = 30, color: str = INK) -> m.Text:
    """Serif Text helper matching studio_style.py 3b1b theme."""
    return m.Text(text, font="Songti SC", font_size=font_size, color=color, typst_preamble=SERIF_PREAMBLE)


def make_ruler_strip(
    y_pos: float,
    x_center: float = -0.3,
    half_span: float = 3.2,
    unit_scale: float = 1.1,
    a: float = 1.0,
    b: float = 0.0,
    label_tex: str = r"x",
    line_color: str = AXIS_COLOR,
    tick_color: str | None = None,
    label_color: str = INK,
    values: Iterable[int | float] = (-2, -1, 0, 1, 2),
    font_size: float = 26,
    label_font_size: float = 30,
    highlight_zero: bool = True,
    zero_color: str | None = None,
    tick_height: float = 0.13,
    stroke_width: float = 2.6,
    show_values: bool = True,
    label_x_shift: float = 0.16,
    value_fmt: Callable[[float], str] | None = None,
) -> m.VGroup:
    """Build one horizontal number line representing u = a*x + b aligned against base x-axis."""
    tc = tick_color or line_color
    zc = zero_color or label_color
    x_left = x_center - half_span
    x_right = x_center + half_span

    arrow = m.Arrow(
        start=np.array([x_left, y_pos, 0.0]),
        end=np.array([x_right, y_pos, 0.0]),
        buff=0.0,
        color=line_color,
        stroke_width=stroke_width,
        tip_length=0.20,
        max_tip_length_to_length_ratio=0.08,
    )

    ticks = m.VGroup()
    labels = m.VGroup()
    zero_dot = m.VGroup()

    for val in values:
        bx = inverse_x(float(val), a, b)
        sx = x_center + unit_scale * bx
        if sx < x_left + 0.15 or sx > x_right - 0.30:
            continue
        is_zero = abs(float(val)) < 1e-9
        tick = m.Line(
            np.array([sx, y_pos - tick_height * 0.5, 0.0]),
            np.array([sx, y_pos + tick_height * 0.5, 0.0]),
            color=zc if is_zero and highlight_zero else tc,
            stroke_width=2.6 if is_zero else 1.9,
        )
        ticks.add(tick)
        if is_zero and highlight_zero:
            zero_dot.add(m.Dot(np.array([sx, y_pos, 0.0]), radius=0.075, color=zc))
        if show_values:
            if value_fmt is not None:
                v_str = value_fmt(float(val))
            elif abs(val - round(val)) < 1e-9:
                v_str = str(int(round(val)))
            else:
                v_str = f"{val:g}"
            lbl = mt(v_str, font_size=font_size, color=zc if is_zero and highlight_zero else label_color)
            lbl.next_to(tick, m.DOWN, buff=0.10)
            if abs(label_x_shift) > 1e-9:
                lbl.shift(np.array([label_x_shift, 0.0, 0.0]))
            labels.add(lbl)

    rhs_label = mt(label_tex, font_size=label_font_size, color=label_color)
    rhs_label.next_to(arrow.get_end(), m.RIGHT, buff=0.22)

    group = m.VGroup(arrow, ticks, zero_dot, labels, rhs_label)
    group.arrow = arrow
    group.ticks = ticks
    group.zero_dot = zero_dot
    group.labels = labels
    group.rhs_label = rhs_label
    return group


def make_clipped_grid_mobject(
    M: Sequence[Sequence[float]] | np.ndarray,
    shift: Sequence[float] = (0.0, 0.0),
    origin: Sequence[float] = (0.0, 0.45),
    scale: float = 1.0,
    x_vals: Iterable[float] = range(-8, 9),
    y_vals: Iterable[float] = range(-6, 7),
    box: tuple[float, float, float, float] = (-6.5, -2.40, 6.5, 3.55),
    line_color: str = OLD_BLUE,
    axis_color: str = INK_BRIGHT,
    line_width: float = 1.35,
    axis_width: float = 2.4,
    line_opacity: float = 0.42,
    axis_opacity: float = 0.85,
) -> m.VGroup:
    """Create a clipped 2D grid mobject transformed by p_world = origin + scale * (M @ p + shift)."""
    mat = np.asarray(M, dtype=float) * float(scale)
    sh = np.asarray(origin, dtype=float) + float(scale) * np.asarray(shift, dtype=float)
    segs = clipped_grid_lines(mat, sh, x_vals=x_vals, y_vals=y_vals, box=box, extent=22.0)

    minor = m.VGroup()
    axes = m.VGroup()
    for p0, p1, _kind, val in segs:
        is_axis = abs(val) < 1e-9
        ln = m.Line(
            np.array([p0[0], p0[1], 0.0]),
            np.array([p1[0], p1[1], 0.0]),
            color=axis_color if is_axis else line_color,
            stroke_width=axis_width if is_axis else line_width,
            stroke_opacity=axis_opacity if is_axis else line_opacity,
        )
        if is_axis:
            axes.add(ln)
        else:
            minor.add(ln)
    return m.VGroup(minor, axes)


def make_basis_vectors(
    M: Sequence[Sequence[float]] | np.ndarray = ((1.0, 0.0), (0.0, 1.0)),
    origin: Sequence[float] = (0.0, 0.45),
    scale: float = 1.0,
    stroke_width: float = 5.0,
    tip_length: float = 0.24,
    with_labels: bool = True,
    label_font_size: float = 30,
) -> m.VGroup:
    """Build glowing 3B1B basis vectors î (green) and ĵ (red) transformed by 2x2 matrix M."""
    org = np.array([float(origin[0]), float(origin[1]), 0.0])
    mat = np.asarray(M, dtype=float)
    e1 = np.array([mat[0, 0] * scale, mat[1, 0] * scale, 0.0])
    e2 = np.array([mat[0, 1] * scale, mat[1, 1] * scale, 0.0])

    i_vec = m.Arrow(
        org, org + e1, buff=0.0, color=IHAT_GREEN,
        stroke_width=stroke_width, tip_length=tip_length,
        max_tip_length_to_length_ratio=0.35,
    )
    j_vec = m.Arrow(
        org, org + e2, buff=0.0, color=JHAT_RED,
        stroke_width=stroke_width, tip_length=tip_length,
        max_tip_length_to_length_ratio=0.35,
    )
    grp = m.VGroup(i_vec, j_vec)
    grp.i_vec = i_vec
    grp.j_vec = j_vec

    if with_labels:
        n1 = e1 / max(1e-6, float(np.linalg.norm(e1)))
        n2 = e2 / max(1e-6, float(np.linalg.norm(e2)))
        # Offset perpendicular to each axis so labels never sit on the extended axis line
        p1 = np.array([n1[1], -n1[0], 0.0])
        p2 = np.array([-n2[1], n2[0], 0.0])
        i_lbl = mt(r"\hat{\imath}", font_size=label_font_size, color=IHAT_GREEN).move_to(
            org + 0.88 * e1 + 0.34 * p1
        )
        j_lbl = mt(r"\hat{\jmath}", font_size=label_font_size, color=JHAT_RED).move_to(
            org + 0.88 * e2 + 0.34 * p2
        )
        grp.add(i_lbl, j_lbl)
        grp.i_lbl = i_lbl
        grp.j_lbl = j_lbl

    return grp
