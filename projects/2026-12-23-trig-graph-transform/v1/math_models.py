"""Shared mathematical models, 3Blue1Brown semantic palette, and reusable ManimGX builders.

Project: 《为什么“左加右减”？三角函数图象变换背后的原理》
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
NEW_YELLOW = "#F7D154"     # 新函数 / 强调点 / 目标结果高亮
SHIFT_TEAL = "#5CD0B3"     # 平移变换 / 中间状态 t = x+1
SCALE_ORANGE = "#FF862F"   # 伸缩变换 / 中间状态 u = 2x
RESULT_RED = "#FC6255"     # 最终重合结果 / 警示错误路径
VERT_GREEN = "#83C167"     # 纵向变换 / 验证通过
PURPLE_3B1B = "#9A72AC"    # 辅助紫调（如翻折/对称对比）
INK = "#ECECEC"            # 主文字
INK_BRIGHT = "#FFFFFF"     # 纯白强调
MUTED = "#9EA6B8"          # 次要说明文字
AXIS_COLOR = "#646B7A"     # 坐标轴与标尺底线
GRID_DARK = "#232833"      # 极淡网格线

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
    """Map an old curve point (u, v) on v = f(u) to (x, y) on y = lam*f(a*x + b) + mu."""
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
    """Path A (Shift first, then Scale): f(x) -> f(x + b) -> f(a*x + b).

    Returns (after_shift_points, final_points).
    """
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
    """Path B (Scale first, then Shift): f(x) -> f(a*x) -> f(a*(x + b/a)).

    Returns (after_scale_points, final_points).
    """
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
    """Return the five key points (x, y) over one standard cycle t = omega*x + phi in [0, 2*pi]."""
    if omega == 0:
        raise ValueError("Angular frequency 'omega' must be nonzero.")
    t_vals = (0.0, math.pi / 2.0, math.pi, 1.5 * math.pi, 2.0 * math.pi)
    pts: list[tuple[float, float]] = []
    for t in t_vals:
        x = (t - float(phi)) / float(omega)
        y = float(A) * math.sin(t) + float(b_shift)
        pts.append((float(x), float(y)))
    return pts


def trig_value(
    x: float,
    A: float = 3.0,
    omega: float = 2.0,
    phi: float = math.pi / 2.0,
    b_shift: float = 1.0,
) -> float:
    """Evaluate y = A * sin(omega * x + phi) + b_shift."""
    return float(A) * math.sin(float(omega) * float(x) + float(phi)) + float(b_shift)


# =============================================================================
# 3. Reusable ManimGX Builders (Axes, Parallel Number Lines, Rulers)
# =============================================================================
def mt(tex: str, font_size: float = 34, color: str = INK) -> m.MathTex:
    """Serif MathTex helper using 3b1b New Computer Modern + Songti SC preamble."""
    return m.MathTex(tex, font_size=font_size, color=color, typst_preamble=SERIF_PREAMBLE)


def txt(text: str, font_size: float = 30, color: str = INK) -> m.Text:
    """Serif Text helper matching studio_style.py 3b1b theme."""
    return m.Text(text, font="Songti SC", font_size=font_size, color=color, typst_preamble=SERIF_PREAMBLE)


def make_axes(
    x_range: Sequence[float] = (-4.0, 4.0, 1.0),
    y_range: Sequence[float] = (-2.0, 4.0, 1.0),
    x_length: float = 6.8,
    y_length: float = 4.2,
    color: str = AXIS_COLOR,
    stroke_width: float = 2.2,
    tips: bool = True,
) -> m.Axes:
    """Create a clean 3b1b-styled Axes with zero clutter."""
    return m.Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=x_length,
        y_length=y_length,
        tips=tips,
        axis_config={
            "color": color,
            "stroke_width": stroke_width,
            "include_ticks": True,
            "tick_size": 0.08,
            "tip_width": 0.18,
            "tip_height": 0.18,
        },
    )


def make_parallel_ruler(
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
    font_size: float = 28,
    label_font_size: float = 32,
    highlight_zero: bool = True,
    zero_color: str | None = None,
    tick_height: float = 0.13,
    stroke_width: float = 2.6,
    show_values: bool = True,
    value_fmt: Callable[[float], str] | None = None,
    label_x_shift: float = 0.0,
) -> m.VGroup:
    """Build one horizontal number line representing u = a*x + b aligned against base x-coordinate.

    A tick with label value `v` on this ruler is placed at base position x = (v - b) / a,
    i.e. screen X = x_center + unit_scale * (v - b) / a.
    """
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
            zero_dot.add(
                m.Dot(
                    np.array([sx, y_pos, 0.0]),
                    radius=0.075,
                    color=zc,
                )
            )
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


def make_alignment_guides(
    x_values: Sequence[float] = (-1.0, 0.0, 1.0),
    y_bot: float = -1.8,
    y_top: float = 2.0,
    x_center: float = -0.3,
    unit_scale: float = 1.1,
    zero_color: str = MUTED,
    side_color: str = AXIS_COLOR,
) -> m.VGroup:
    """Create vertical dashed guide at x=0 and dotted guides at non-zero reference x values."""
    guides = m.VGroup()
    for xv in x_values:
        sx = x_center + unit_scale * float(xv)
        is_zero = abs(xv) < 1e-9
        g = m.DashedLine(
            start=np.array([sx, y_bot, 0.0]),
            end=np.array([sx, y_top, 0.0]),
            dash_length=0.12 if is_zero else 0.05,
            dashed_ratio=0.55 if is_zero else 0.35,
            color=zero_color if is_zero else side_color,
            stroke_width=2.0 if is_zero else 1.5,
            stroke_opacity=0.80 if is_zero else 0.55,
        )
        guides.add(g)
    return guides


def make_subtle_grid(
    axes: m.Axes,
    x_vals: Iterable[float],
    y_vals: Iterable[float],
    color: str = GRID_DARK,
    stroke_width: float = 1.2,
    stroke_opacity: float = 0.7,
) -> m.VGroup:
    """Create a light, borderless background coordinate grid inside an Axes frame."""
    x_lo, x_hi = float(axes.x_range[0]), float(axes.x_range[1])
    y_lo, y_hi = float(axes.y_range[0]), float(axes.y_range[1])
    grid = m.VGroup()
    for xv in x_vals:
        grid.add(
            m.Line(
                axes.coords_to_point(xv, y_lo),
                axes.coords_to_point(xv, y_hi),
                color=color,
                stroke_width=stroke_width,
                stroke_opacity=stroke_opacity,
            )
        )
    for yv in y_vals:
        grid.add(
            m.Line(
                axes.coords_to_point(x_lo, yv),
                axes.coords_to_point(x_hi, yv),
                color=color,
                stroke_width=stroke_width,
                stroke_opacity=stroke_opacity,
            )
        )
    return grid
