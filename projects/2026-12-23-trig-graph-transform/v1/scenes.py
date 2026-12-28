"""ManimGX 3Blue1Brown-style scenes for 《为什么“左加右减”？三角函数图象变换背后的原理》.

Design principles:
- Pure #000000 background with classic 3B1B semantic palette from math_models.py
- Zero top-left chapter tags (replaced by full-width bottom chapter ribbon bar)
- Zero rounded-rectangle boxes around text or formulas; clean floating serif typography
- Single-state-variable ValueTracker + always_redraw for smooth affine & trig morphs
- Explicit FadeOut of superseded objects (zero ghost objects)
- All visible content strictly inside x in [-6.4, 6.4], y in [-2.5, 3.6] (SAFE_BOTTOM = -2.6)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_style import *  # noqa: E402,F403
import math_models as mm  # noqa: E402


# ===========================================================================
# Shared tiny helpers
# ===========================================================================
def _f_ruler(u: float) -> float:
    """Clean single-period sine wave on [-4, 4]: peak +1.15 at u=2, trough -1.15 at u=-2, zeros at 0, ±4."""
    return 1.15 * math.sin(0.25 * math.pi * u)


def _clip_seg_2d(
    p0: np.ndarray,
    p1: np.ndarray,
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
) -> tuple[np.ndarray, np.ndarray] | None:
    """Liang-Barsky 2D segment clipper against axis-aligned screen box."""
    dx = float(p1[0] - p0[0])
    dy = float(p1[1] - p0[1])
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, float(p0[0]) - xmin),
        (dx, xmax - float(p0[0])),
        (-dy, float(p0[1]) - ymin),
        (dy, ymax - float(p0[1])),
    ):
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
    return (
        np.array([p0[0] + t0 * dx, p0[1] + t0 * dy, 0.0]),
        np.array([p0[0] + t1 * dx, p0[1] + t1 * dy, 0.0]),
    )


def _make_grid_from_affine(
    base_axes: m.Axes,
    a: float,
    b: float,
    lam: float,
    mu: float,
    x_ticks: list[int],
    y_ticks: list[int],
    line_color: str = mm.SHIFT_TEAL,
    axis_color: str = mm.NEW_YELLOW,
    stroke_opacity: float = 0.45,
) -> m.VGroup:
    """Draw the passive (new x, y) coordinate grid in the fixed old (u, v) base_axes frame.

    Relations: u = a*x + b, v = (y - mu) / lam.
    """
    u_lo, u_hi = float(base_axes.x_range[0]), float(base_axes.x_range[1])
    v_lo, v_hi = float(base_axes.y_range[0]), float(base_axes.y_range[1])
    grp = m.VGroup()
    for xv in x_ticks:
        u = a * xv + b
        if u_lo - 0.05 <= u <= u_hi + 0.05:
            is_ax = xv == 0
            grp.add(
                m.Line(
                    base_axes.c2p(u, v_lo),
                    base_axes.c2p(u, v_hi),
                    color=axis_color if is_ax else line_color,
                    stroke_width=2.6 if is_ax else 1.2,
                    stroke_opacity=0.95 if is_ax else stroke_opacity,
                )
            )
    for yv in y_ticks:
        v = (yv - mu) / lam
        if v_lo - 0.05 <= v <= v_hi + 0.05:
            is_ax = yv == 0
            grp.add(
                m.Line(
                    base_axes.c2p(u_lo, v),
                    base_axes.c2p(u_hi, v),
                    color=axis_color if is_ax else line_color,
                    stroke_width=2.6 if is_ax else 1.2,
                    stroke_opacity=0.95 if is_ax else stroke_opacity,
                )
            )
    return grp


def _make_pi_ticks(axes: m.Axes, ticks: list[tuple[float, str]], color: str = mm.MUTED, size: float = 28, below_grid: bool = False) -> m.VGroup:
    """Place crisp serif π-fraction tick labels along an Axes x-axis (or below grid floor)."""
    grp = m.VGroup()
    y_floor = float(axes.y_range[0])
    for xv, tex in ticks:
        pt = axes.c2p(xv, y_floor if below_grid else 0.0)
        tick = m.Line(pt + m.UP * 0.07, pt + m.DOWN * 0.07, color=mm.AXIS_COLOR, stroke_width=1.8)
        lbl = M(tex, size=size, color=color).next_to(tick, m.DOWN, buff=0.10)
        grp.add(tick, lbl)
    return grp


def _make_y_ticks(axes: m.Axes, ys: list[int], color: str = mm.MUTED, size: float = 28, left_of_grid: bool = False) -> m.VGroup:
    grp = m.VGroup()
    x_left = float(axes.x_range[0])
    for yv in ys:
        pt = axes.c2p(x_left if left_of_grid else 0.0, float(yv))
        tick = m.Line(pt + m.LEFT * 0.07, pt + m.RIGHT * 0.07, color=mm.AXIS_COLOR, stroke_width=1.8)
        lbl = M(str(yv), size=size, color=color).next_to(tick, m.LEFT, buff=0.10)
        grp.add(tick, lbl)
    return grp


# ===========================================================================
# Chapter 01 — 反直觉的口诀 (16 lines: 0..15)
# ===========================================================================
class Ch01Paradox(TimedScene):
    def construct(self) -> None:
        # --- Lines 0-3: Opening proverb ---
        intro_top = T("高中数学经典口诀", size=26, color=mm.MUTED).move_to([0.0, 1.35, 0.0])
        proverb = T("左加右减，上加下减", size=52, color=mm.NEW_YELLOW).move_to([0.0, 0.35, 0.0])
        underline = m.Line(m.LEFT * 3.1, m.RIGHT * 3.1, color=mm.OLD_BLUE, stroke_width=2.4).next_to(proverb, m.DOWN, buff=0.28)
        q_sub = T("都在做加法，为什么方向相反？", size=30, color=mm.INK).move_to([0.0, -0.95, 0.0])

        self.play_line(0, m.FadeIn(intro_top), frac=0.75, max_dur=1.1)
        self.play_line(1, m.Write(proverb), m.Create(underline), frac=0.80, max_dur=1.5)
        self.play_line(2, m.FadeIn(q_sub), frac=0.80, max_dur=1.3)
        self.wait_until(self.line(3).start)
        self.play(m.FadeOut(intro_top), m.FadeOut(proverb), m.FadeOut(underline), m.FadeOut(q_sub), run_time=0.65)

        # --- Lines 4-8: sin x -> sin(x + pi/2) vs sin x + 1 ---
        ax = mm.make_axes(
            x_range=(-math.pi, 2.0 * math.pi, math.pi / 2.0),
            y_range=(-1.6, 2.5, 1.0),
            x_length=7.4,
            y_length=3.6,
        ).move_to([-1.55, 0.45, 0.0])
        grid = mm.make_subtle_grid(
            ax,
            [-math.pi, -0.5 * math.pi, 0.5 * math.pi, math.pi, 1.5 * math.pi],
            [-1.0, 1.0, 2.0],
        )
        x_lbl = M("x", size=34, color=mm.MUTED).next_to(ax.x_axis.get_end(), m.RIGHT, buff=0.12)
        y_lbl = M("y", size=34, color=mm.MUTED).next_to(ax.y_axis.get_end(), m.UP, buff=0.10)
        pi_ticks = _make_pi_ticks(
            ax,
            [(-math.pi, r"-\pi"), (-0.5 * math.pi, r"-\frac{\pi}{2}"), (0.5 * math.pi, r"\frac{\pi}{2}"), (math.pi, r"\pi"), (1.5 * math.pi, r"\frac{3\pi}{2}")],
            size=34,
            below_grid=True,
        )
        y_ticks = _make_y_ticks(ax, [-1, 1, 2], size=28, left_of_grid=True)
        base_curve = ax.plot(lambda x: math.sin(x), x_range=(-math.pi, 2.0 * math.pi), color=mm.OLD_BLUE, stroke_width=3.2)
        base_lbl = M(r"y = \sin x", size=30, color=mm.OLD_BLUE).move_to([4.35, 2.05, 0.0])

        phi_tr = m.ValueTracker(0.0)
        shifted_h = m.always_redraw(
            lambda: ax.plot(
                lambda x: math.sin(x + phi_tr.get_value()),
                x_range=(-math.pi, 2.0 * math.pi),
                color=mm.NEW_YELLOW,
                stroke_width=3.4,
            )
        )
        peak_h = m.always_redraw(
            lambda: m.Dot(ax.c2p(0.5 * math.pi - phi_tr.get_value(), 1.0), radius=0.085, color=mm.NEW_YELLOW)
        )
        eq_h = M(r"y = \sin\!\left(x + \frac{\pi}{2}\right) = \cos x", size=27, color=mm.NEW_YELLOW).move_to([4.35, 1.15, 0.0])
        note_h = T("左移 π/2（反直觉）", size=24, color=mm.SHIFT_TEAL).move_to([4.35, 0.45, 0.0])
        arrow_h = m.Arrow(ax.c2p(0.5 * math.pi, 1.32), ax.c2p(0.0, 1.32), buff=0.05, color=mm.SHIFT_TEAL, stroke_width=2.8, tip_length=0.18)
        arrow_h_lbl = M(r"-\frac{\pi}{2}", size=24, color=mm.SHIFT_TEAL).move_to(ax.c2p(0.25 * math.pi, 1.62))

        self.play_line(
            4,
            m.Create(grid), m.Create(ax), m.FadeIn(x_lbl), m.FadeIn(y_lbl), m.FadeIn(pi_ticks), m.FadeIn(y_ticks),
            m.Create(base_curve), m.FadeIn(base_lbl),
            frac=0.45, max_dur=2.4,
        )
        self.add(shifted_h, peak_h)
        self.play(phi_tr.animate.set_value(0.5 * math.pi), m.FadeIn(eq_h), run_time=2.4)
        self.play_line(5, m.Create(arrow_h), m.FadeIn(arrow_h_lbl), m.FadeIn(note_h), frac=0.60, max_dur=1.8)

        # Vertical shift example
        self.wait_until(self.line(6).start)
        self.remove(shifted_h, peak_h)
        shifted_h_static = ax.plot(lambda x: math.cos(x), x_range=(-math.pi, 2.0 * math.pi), color=mm.NEW_YELLOW, stroke_width=2.0, stroke_opacity=0.25)
        self.add(shifted_h_static)
        self.play(m.FadeOut(arrow_h), m.FadeOut(arrow_h_lbl), m.FadeOut(eq_h), m.FadeOut(note_h), m.FadeOut(shifted_h_static), run_time=0.55)

        mu_tr = m.ValueTracker(0.0)
        shifted_v = m.always_redraw(
            lambda: ax.plot(
                lambda x: math.sin(x) + mu_tr.get_value(),
                x_range=(-math.pi, 2.0 * math.pi),
                color=mm.VERT_GREEN,
                stroke_width=3.4,
            )
        )
        peak_v = m.always_redraw(
            lambda: m.Dot(ax.c2p(0.5 * math.pi, 1.0 + mu_tr.get_value()), radius=0.085, color=mm.VERT_GREEN)
        )
        eq_v = M(r"y = \sin x + 1", size=30, color=mm.VERT_GREEN).move_to([4.25, 1.15, 0.0])
        note_v = T("上移 1（符合直觉）", size=24, color=mm.VERT_GREEN).move_to([4.25, 0.45, 0.0])
        arrow_v = m.Arrow(ax.c2p(0.5 * math.pi, 1.0), ax.c2p(0.5 * math.pi, 2.0), buff=0.06, color=mm.VERT_GREEN, stroke_width=2.8, tip_length=0.18)
        arrow_v_lbl = M("+1", size=22, color=mm.VERT_GREEN).next_to(arrow_v, m.RIGHT, buff=0.08)

        self.add(shifted_v, peak_v)
        self.play(m.FadeIn(eq_v), run_time=0.6)
        self.play_line(7, mu_tr.animate.set_value(1.0), m.Create(arrow_v), m.FadeIn(arrow_v_lbl), m.FadeIn(note_v), frac=0.75, max_dur=2.1)

        # Line 8: Side-by-side puzzle summary
        cmp_h = M(r"x + \frac{\pi}{2} \;\longrightarrow\; \text{左移（反）}", size=24, color=mm.SHIFT_TEAL).move_to([4.25, -0.55, 0.0])
        cmp_v = M(r"\sin x + 1 \;\longrightarrow\; \text{上移（正）}", size=24, color=mm.VERT_GREEN).move_to([4.25, -1.20, 0.0])
        self.play_line(8, m.FadeIn(cmp_h), m.FadeIn(cmp_v), frac=0.70, max_dur=1.9)

        # --- Lines 9-13: Classic order trap ---
        self.wait_until(self.line(9).start)
        self.remove(shifted_v, peak_v)
        self.play(
            m.FadeOut(grid), m.FadeOut(ax), m.FadeOut(x_lbl), m.FadeOut(y_lbl),
            m.FadeOut(pi_ticks), m.FadeOut(y_ticks), m.FadeOut(base_curve), m.FadeOut(base_lbl),
            m.FadeOut(eq_v), m.FadeOut(note_v), m.FadeOut(arrow_v), m.FadeOut(arrow_v_lbl),
            m.FadeOut(cmp_h), m.FadeOut(cmp_v),
            run_time=0.65,
        )

        trap_hdr = T("平移与伸缩混合时，顺序怎么算？", size=28, color=mm.MUTED).move_to([0.0, 2.25, 0.0])
        trap_eq = M(r"y = \sin\!\left(2x + \frac{\pi}{2}\right)", size=50, color=mm.NEW_YELLOW).move_to([0.0, 1.25, 0.0])
        self.play_line(9, m.FadeIn(trap_hdr), frac=0.75, max_dur=1.5)
        self.play_line(10, m.Write(trap_eq), frac=0.75, max_dur=1.6)

        guess_a = m.VGroup(
            T("说法 A", size=28, color=mm.SHIFT_TEAL),
            M(r"\text{先左移 } \frac{\pi}{2}", size=30, color=mm.INK),
            M(r"\downarrow", size=30, color=mm.MUTED),
            M(r"\text{再横坐标缩为 } \frac{1}{2}", size=30, color=mm.INK),
        ).arrange(m.DOWN, buff=0.18).move_to([-3.3, -0.55, 0.0])

        guess_b = m.VGroup(
            T("说法 B", size=28, color=mm.SCALE_ORANGE),
            M(r"\text{先横坐标缩为 } \frac{1}{2}", size=30, color=mm.INK),
            M(r"\downarrow", size=30, color=mm.MUTED),
            M(r"\text{再左移 } \frac{\pi}{4}", size=30, color=mm.INK),
        ).arrange(m.DOWN, buff=0.18).move_to([3.3, -0.55, 0.0])

        vs_mark = M(r"\text{vs}", size=36, color=mm.RESULT_RED).move_to([0.0, -0.55, 0.0])
        self.play_line(11, m.FadeIn(guess_a), frac=0.70, max_dur=1.8)
        self.play_line(12, m.FadeIn(guess_b), frac=0.70, max_dur=1.8)
        self.play_line(13, m.FadeIn(vs_mark), m.Indicate(vs_mark, color=mm.RESULT_RED), frac=0.70, max_dur=1.6)

        # --- Lines 14-15: Preview roadmap with 3 mini parallel rulers ---
        self.wait_until(self.line(14).start)
        self.play(m.FadeOut(trap_hdr), m.FadeOut(trap_eq), m.FadeOut(guess_a), m.FadeOut(guess_b), m.FadeOut(vs_mark), run_time=0.6)

        r_top = mm.make_parallel_ruler(1.55, x_center=-0.2, half_span=2.8, unit_scale=1.1, a=1.0, b=1.0, label_tex=r"t = x + 1", line_color=mm.SHIFT_TEAL, label_color=mm.SHIFT_TEAL, values=(0, 1, 2), label_x_shift=0.34)
        r_mid = mm.make_parallel_ruler(0.55, x_center=-0.2, half_span=2.8, unit_scale=1.1, a=1.0, b=0.0, label_tex=r"x", line_color=mm.INK_BRIGHT, label_color=mm.INK_BRIGHT, values=(-1, 0, 1), label_x_shift=0.34)
        r_bot = mm.make_parallel_ruler(-0.45, x_center=-0.2, half_span=2.8, unit_scale=1.1, a=2.0, b=0.0, label_tex=r"u = 2x", line_color=mm.SCALE_ORANGE, label_color=mm.SCALE_ORANGE, values=(-2, 0, 2), label_x_shift=0.34)
        g_mini = mm.make_alignment_guides((-1.0, 0.0, 1.0), y_bot=-0.95, y_top=2.05, x_center=-0.2, unit_scale=1.1)

        roadmap = m.VGroup(
            T("① 标尺原理", size=26, color=mm.SHIFT_TEAL),
            T("|", size=26, color=mm.AXIS_COLOR),
            T("② 变换顺序", size=26, color=mm.SCALE_ORANGE),
            T("|", size=26, color=mm.AXIS_COLOR),
            T("③ 横纵统一", size=26, color=mm.VERT_GREEN),
            T("|", size=26, color=mm.AXIS_COLOR),
            T("④ 动静对偶", size=26, color=mm.OLD_BLUE),
        ).arrange(m.RIGHT, buff=0.22).move_to([0.0, -1.70, 0.0])

        self.play_line(14, m.Create(g_mini), m.Create(r_mid), m.FadeIn(r_top), m.FadeIn(r_bot), frac=0.75, max_dur=2.2)
        self.play_line(15, m.FadeIn(roadmap), frac=0.75, max_dur=2.0)
        self.finish()


# ===========================================================================
# Chapter 02 — 平行数轴与标尺 (26 lines: 0..25) — Reference Image 1 (p1 + p2)
# ===========================================================================
class Ch02Ruler(TimedScene):
    def construct(self) -> None:
        # --- Lines 0-10: 3-axis parallel alignment diagram (Image 1) + p1 align animations ---
        xc = -1.45
        hs = 2.95
        us = 1.22
        y_top, y_mid, y_bot = 1.65, 0.25, -1.15

        r_x = mm.make_parallel_ruler(
            y_mid, x_center=xc, half_span=hs, unit_scale=us, a=1.0, b=0.0,
            label_tex=r"x", line_color=mm.INK_BRIGHT, label_color=mm.INK_BRIGHT,
            values=(-1, 0, 1), font_size=26, label_font_size=36, label_x_shift=0.26,
        )
        r_t = mm.make_parallel_ruler(
            y_top, x_center=xc, half_span=hs, unit_scale=us, a=1.0, b=1.0,
            label_tex=r"t = x + 1", line_color=mm.SHIFT_TEAL, label_color=mm.SHIFT_TEAL,
            values=(0, 1, 2), font_size=26, label_font_size=30, label_x_shift=0.26,
        )
        r_u = mm.make_parallel_ruler(
            y_bot, x_center=xc, half_span=hs, unit_scale=us, a=2.0, b=0.0,
            label_tex=r"u = 2x", line_color=mm.SCALE_ORANGE, label_color=mm.SCALE_ORANGE,
            values=(-2, 0, 2), font_size=26, label_font_size=30, label_x_shift=0.26,
        )
        guides = mm.make_alignment_guides(
            (-1.0, 0.0, 1.0), y_bot=-1.75, y_top=2.25, x_center=xc, unit_scale=us,
        )

        self.play_line(0, m.Create(r_x.arrow), frac=0.75, max_dur=1.4)
        self.play_line(1, m.Create(r_x.ticks), m.FadeIn(r_x.zero_dot), m.FadeIn(r_x.labels), m.FadeIn(r_x.rhs_label), frac=0.75, max_dur=2.0)
        self.play_line(2, m.FadeIn(r_t), frac=0.75, max_dur=2.0)
        self.play_line(3, m.FadeIn(r_u), frac=0.75, max_dur=2.0)
        self.play_line(4, m.Create(guides), frac=0.75, max_dur=2.4)

        # p1 Animation 1: Slide clone of x-axis LEFT by 1, then snap UP onto t = x + 1
        hl_t_1 = m.Dot(np.array([xc + us * 0.0, y_top, 0.0]), radius=0.095, color=mm.NEW_YELLOW)
        tag_t1 = M(r"x=0 \Rightarrow t=1", size=24, color=mm.NEW_YELLOW).move_to([4.70, 2.15, 0.0])
        hl_t_0 = m.Dot(np.array([xc + us * (-1.0), y_top, 0.0]), radius=0.095, color=mm.SHIFT_TEAL)
        shift_arr = m.Arrow(
            np.array([xc, y_top + 0.34, 0.0]),
            np.array([xc - us, y_top + 0.34, 0.0]),
            buff=0.05, color=mm.SHIFT_TEAL, stroke_width=2.8, tip_length=0.18,
        )
        shift_lbl = T("左移 1", size=22, color=mm.SHIFT_TEAL).next_to(shift_arr, m.UP, buff=0.06)
        tag_t0 = M(r"t=0 \Rightarrow x=-1", size=24, color=mm.SHIFT_TEAL).move_to([4.70, 1.35, 0.0])

        b_anim = m.ValueTracker(0.0)
        y_anim_t = m.ValueTracker(y_mid)
        clone_t = m.always_redraw(
            lambda: mm.make_parallel_ruler(
                y_anim_t.get_value(), x_center=xc, half_span=hs, unit_scale=us,
                a=1.0, b=b_anim.get_value(), label_tex="",
                line_color=mm.SHIFT_TEAL, label_color=mm.SHIFT_TEAL,
                values=(-1, 0, 1, 2), font_size=24, zero_color=mm.NEW_YELLOW,
                stroke_width=3.6, show_values=False,
            )
        )

        self.play_line(5, m.Indicate(r_t.arrow, color=mm.SHIFT_TEAL), frac=0.70, max_dur=1.2)
        self.add(clone_t)
        self.play_line(
            6,
            y_anim_t.animate.set_value(y_mid + 0.62),
            b_anim.animate.set_value(1.0),
            m.GrowFromCenter(hl_t_1), m.FadeIn(tag_t1),
            m.Create(shift_arr), m.FadeIn(shift_lbl),
            frac=0.80, max_dur=2.2,
        )
        self.play_line(
            7,
            y_anim_t.animate.set_value(y_top),
            m.GrowFromCenter(hl_t_0), m.FadeIn(tag_t0),
            frac=0.75, max_dur=2.0,
        )
        self.remove(clone_t)
        self.play(m.Indicate(r_t.ticks, color=mm.NEW_YELLOW), run_time=0.45)

        # p1 Animation 2: Squeeze clone of x-axis inward toward x=0, then snap DOWN onto u = 2x
        hl_u_2 = m.Dot(np.array([xc + us * 1.0, y_bot, 0.0]), radius=0.095, color=mm.SCALE_ORANGE)
        hl_u_m2 = m.Dot(np.array([xc + us * (-1.0), y_bot, 0.0]), radius=0.095, color=mm.SCALE_ORANGE)
        tag_u2 = M(r"x=1 \Rightarrow u=2", size=24, color=mm.SCALE_ORANGE).move_to([4.70, -0.80, 0.0])
        tag_um2 = M(r"x=-1 \Rightarrow u=-2", size=24, color=mm.SCALE_ORANGE).move_to([4.70, -1.55, 0.0])

        sq_arr_l = m.Arrow(
            np.array([xc - 2.0 * us, y_bot - 0.56, 0.0]),
            np.array([xc - 1.0 * us, y_bot - 0.56, 0.0]),
            buff=0.05, color=mm.SCALE_ORANGE, stroke_width=2.6, tip_length=0.16,
        )
        sq_arr_r = m.Arrow(
            np.array([xc + 2.0 * us, y_bot - 0.56, 0.0]),
            np.array([xc + 1.0 * us, y_bot - 0.56, 0.0]),
            buff=0.05, color=mm.SCALE_ORANGE, stroke_width=2.6, tip_length=0.16,
        )
        sq_lbl = T("向里挤成 1/2", size=20, color=mm.SCALE_ORANGE).move_to([xc, y_bot - 0.96, 0.0])

        a_anim = m.ValueTracker(1.0)
        y_anim_u = m.ValueTracker(y_mid)
        clone_u = m.always_redraw(
            lambda: mm.make_parallel_ruler(
                y_anim_u.get_value(), x_center=xc, half_span=hs, unit_scale=us,
                a=a_anim.get_value(), b=0.0, label_tex="",
                line_color=mm.SCALE_ORANGE, label_color=mm.SCALE_ORANGE,
                values=(-2, -1, 0, 1, 2), font_size=24, zero_color=mm.NEW_YELLOW,
                stroke_width=3.6, show_values=False,
            )
        )

        self.play_line(8, m.Indicate(r_u.arrow, color=mm.SCALE_ORANGE), frac=0.70, max_dur=1.2)
        self.add(clone_u)
        self.play_line(
            9,
            y_anim_u.animate.set_value(y_mid - 0.62),
            a_anim.animate.set_value(2.0),
            m.Create(sq_arr_l), m.Create(sq_arr_r), m.FadeIn(sq_lbl),
            m.GrowFromCenter(hl_u_2), m.FadeIn(tag_u2),
            frac=0.80, max_dur=2.2,
        )
        self.play_line(
            10,
            y_anim_u.animate.set_value(y_bot),
            m.FadeOut(sq_arr_l), m.FadeOut(sq_arr_r), m.FadeOut(sq_lbl),
            m.GrowFromCenter(hl_u_m2), m.FadeIn(tag_um2),
            frac=0.75, max_dur=2.0,
        )
        self.remove(clone_u)
        self.play(m.Indicate(r_u.ticks, color=mm.NEW_YELLOW), run_time=0.45)

        # --- Lines 11-19: Dynamic sliding ruler + clean sine curve (p2 fix!) ---
        self.wait_until(self.line(11).start)
        self.play(
            m.FadeOut(r_x), m.FadeOut(r_t), m.FadeOut(r_u), m.FadeOut(guides),
            m.FadeOut(hl_t_1), m.FadeOut(hl_t_0), m.FadeOut(shift_arr), m.FadeOut(shift_lbl),
            m.FadeOut(tag_t1), m.FadeOut(tag_t0),
            m.FadeOut(hl_u_2), m.FadeOut(hl_u_m2), m.FadeOut(tag_u2), m.FadeOut(tag_um2),
            run_time=0.65,
        )

        ax_d = mm.make_axes(
            x_range=(-4.0, 4.0, 1.0),
            y_range=(-1.6, 1.6, 1.0),
            x_length=8.6,
            y_length=2.7,
        ).move_to([-0.8, -0.60, 0.0])
        grid_d = mm.make_subtle_grid(ax_d, range(-3, 4), [-1, 1])
        x_int_ticks = _make_pi_ticks(
            ax_d,
            [(-3, "-3"), (-2, "-2"), (-1, "-1"), (1, "1"), (2, "2"), (3, "3")],
            color=mm.MUTED, size=24, below_grid=True,
        )
        base_f = ax_d.plot(_f_ruler, x_range=(-3.9, 3.9), color=mm.OLD_BLUE, stroke_width=2.6, stroke_opacity=0.62)
        f_tag = M(r"y = f(x)", size=26, color=mm.OLD_BLUE).move_to([4.65, 0.15, 0.0])

        concept_lbl = T("标尺“提前到达”", size=28, color=mm.NEW_YELLOW).move_to([4.65, 2.75, 0.0])
        b_tr = m.ValueTracker(0.0)
        dyn_ruler_b = m.always_redraw(
            lambda: mm.make_parallel_ruler(
                1.92, x_center=-0.8, half_span=4.1, unit_scale=8.6 / 8.0,
                a=1.0, b=b_tr.get_value(), label_tex=r"t = x + b",
                line_color=mm.SHIFT_TEAL, label_color=mm.SHIFT_TEAL,
                values=(-3, -2, -1, 0, 1, 2, 3), font_size=22, label_font_size=26,
                zero_color=mm.NEW_YELLOW,
            )
        )
        dyn_curve_b = m.always_redraw(
            lambda: ax_d.plot(
                lambda x: _f_ruler(x + b_tr.get_value()),
                x_range=(-3.9, 3.9), color=mm.SHIFT_TEAL, stroke_width=3.5,
            )
        )
        dyn_dot_b = m.always_redraw(
            lambda: m.Dot(
                ax_d.c2p(-b_tr.get_value(), _f_ruler(0.0)),
                radius=0.085, color=mm.NEW_YELLOW,
            )
        )
        b_readout = m.always_redraw(
            lambda: M(rf"b = {b_tr.get_value():.2f}", size=28, color=mm.SHIFT_TEAL).move_to([4.65, 1.35, 0.0])
        )
        drop_b = m.always_redraw(
            lambda: m.DashedLine(
                np.array([-0.8 + (8.6 / 8.0) * (-b_tr.get_value()), 1.38, 0.0]),
                ax_d.c2p(-b_tr.get_value(), _f_ruler(0.0)),
                color=mm.NEW_YELLOW, stroke_width=1.8, dash_length=0.09, stroke_opacity=0.65,
            )
        )

        self.play_line(11, m.FadeIn(concept_lbl), frac=0.75, max_dur=1.2)
        self.play_line(12, m.Create(grid_d), m.Create(ax_d), m.FadeIn(x_int_ticks), m.Create(base_f), m.FadeIn(f_tag), frac=0.70, max_dur=2.2)
        self.add(dyn_ruler_b, dyn_curve_b, dyn_dot_b, drop_b, b_readout)
        self.play_line(13, m.Indicate(concept_lbl, color=mm.SHIFT_TEAL), frac=0.60, max_dur=1.5)
        self.play_line(14, b_tr.animate.set_value(1.5), frac=0.80, max_dur=3.2)

        # Lines 15-19: Scaling coefficient a (a = 2, a = 0.5, and reflection a = -1)
        self.wait_until(self.line(15).start)
        self.remove(dyn_ruler_b, dyn_curve_b, dyn_dot_b, drop_b, b_readout)

        a_tr = m.ValueTracker(1.0)
        dyn_ruler_a = m.always_redraw(
            lambda: mm.make_parallel_ruler(
                1.92, x_center=-0.8, half_span=4.1, unit_scale=8.6 / 8.0,
                a=a_tr.get_value(), b=0.0, label_tex=r"u = a x",
                line_color=mm.SCALE_ORANGE, label_color=mm.SCALE_ORANGE,
                values=(-3, -2, -1, 0, 1, 2, 3), font_size=24, label_font_size=32,
                zero_color=mm.NEW_YELLOW,
            )
        )
        dyn_curve_a = m.always_redraw(
            lambda: ax_d.plot(
                lambda x: _f_ruler(a_tr.get_value() * x),
                x_range=(-3.9, 3.9), color=mm.SCALE_ORANGE, stroke_width=3.6,
            )
        )
        a_readout = m.always_redraw(
            lambda: M(rf"a = {a_tr.get_value():.2f}", size=28, color=mm.SCALE_ORANGE).move_to([4.65, 1.35, 0.0])
        )
        fax_tag = M(r"y = f(ax)", size=26, color=mm.SCALE_ORANGE).move_to([4.65, -0.45, 0.0])
        scale_note = T("横向压缩为 1/2", size=24, color=mm.SCALE_ORANGE).move_to([4.65, -1.20, 0.0])

        # Exact visual correspondence for a = 2: peak (2, 1.15) -> (1, 1.15) directly under u=2 on orange ruler
        dot_old_pk = m.Dot(ax_d.c2p(2.0, 1.15), radius=0.085, color=mm.OLD_BLUE)
        dot_new_pk = m.Dot(ax_d.c2p(1.0, 1.15), radius=0.095, color=mm.NEW_YELLOW)
        pk_arrow = m.Arrow(ax_d.c2p(2.0, 1.15), ax_d.c2p(1.0, 1.15), buff=0.10, color=mm.NEW_YELLOW, stroke_width=2.8, tip_length=0.18)
        u2_guide = m.DashedLine(
            np.array([-0.8 + (8.6 / 8.0) * 1.0, 1.38, 0.0]),
            ax_d.c2p(1.0, 1.15),
            color=mm.NEW_YELLOW, stroke_width=2.0, dash_length=0.09, stroke_opacity=0.80,
        )

        self.add(dyn_ruler_a, dyn_curve_a, a_readout)
        self.play_line(15, m.FadeIn(fax_tag), m.Indicate(a_readout, color=mm.SCALE_ORANGE), frac=0.75, max_dur=1.2)
        self.play_line(16, a_tr.animate.set_value(2.0), frac=0.65, max_dur=2.6)
        self.play_line(
            17,
            m.GrowFromCenter(dot_old_pk), m.GrowFromCenter(dot_new_pk),
            m.Create(pk_arrow), m.Create(u2_guide), m.FadeIn(scale_note),
            frac=0.75, max_dur=1.9,
        )

        stretch_note = T("横向拉宽为 2 倍", size=24, color=mm.SCALE_ORANGE).move_to([4.65, -1.20, 0.0])
        self.play_line(
            18,
            m.FadeOut(dot_old_pk), m.FadeOut(dot_new_pk), m.FadeOut(pk_arrow), m.FadeOut(u2_guide),
            a_tr.animate.set_value(0.5), m.Transform(scale_note, stretch_note),
            frac=0.75, max_dur=2.4,
        )

        # Reflection a = -1
        self.wait_until(self.line(19).start)
        self.remove(dyn_ruler_a, dyn_curve_a, a_readout)
        flip_tr = m.ValueTracker(0.5)
        flip_curve = m.always_redraw(
            lambda: ax_d.plot(
                lambda x: _f_ruler(flip_tr.get_value() * x),
                x_range=(-3.9, 3.9), color=mm.PURPLE_3B1B, stroke_width=3.6,
            )
        )
        ruler_neg = mm.make_parallel_ruler(
            1.92, x_center=-0.8, half_span=4.1, unit_scale=8.6 / 8.0,
            a=-1.0, b=0.0, label_tex=r"u = -x",
            line_color=mm.PURPLE_3B1B, label_color=mm.PURPLE_3B1B,
            values=(-3, -2, -1, 0, 1, 2, 3), font_size=24, label_font_size=32,
            zero_color=mm.NEW_YELLOW,
        )
        a_neg_readout = M(r"a = -1", size=28, color=mm.PURPLE_3B1B).move_to([4.65, 1.35, 0.0])
        flip_note = T("关于 y 轴翻折", size=24, color=mm.PURPLE_3B1B).move_to([4.65, -1.20, 0.0])
        self.add(flip_curve)
        self.play(
            flip_tr.animate.set_value(-1.0),
            m.FadeIn(ruler_neg), m.FadeIn(a_neg_readout),
            m.Transform(scale_note, flip_note),
            run_time=2.4,
        )

        # --- Lines 20-25: Inverse formula climax ---
        self.wait_until(self.line(20).start)
        self.remove(flip_curve)
        self.play(
            m.FadeOut(grid_d), m.FadeOut(ax_d), m.FadeOut(x_int_ticks), m.FadeOut(base_f), m.FadeOut(f_tag), m.FadeOut(fax_tag),
            m.FadeOut(concept_lbl), m.FadeOut(ruler_neg), m.FadeOut(a_neg_readout), m.FadeOut(scale_note),
            run_time=0.65,
        )

        hdr_inv = T("把标尺写成一行代数式", size=28, color=mm.MUTED).move_to([0.0, 2.25, 0.0])
        eq_fwd = M(r"u = a x + b \qquad (a \neq 0)", size=48, color=mm.OLD_BLUE).move_to([0.0, 1.25, 0.0])
        down_arr = M(r"\Updownarrow", size=44, color=mm.MUTED).move_to([0.0, 0.35, 0.0])
        eq_inv = M(r"x = \frac{u - b}{a}", size=58, color=mm.NEW_YELLOW).move_to([0.0, -0.60, 0.0])
        note_fwd = T("解析式：从新坐标 x 算出旧坐标 u", size=26, color=mm.OLD_BLUE).move_to([0.0, -1.65, 0.0])
        note_inv = T("画图象：从旧坐标 u 反解新坐标 x", size=26, color=mm.NEW_YELLOW).move_to([0.0, -2.20, 0.0])

        self.play_line(20, m.FadeIn(hdr_inv), frac=0.75, max_dur=1.4)
        self.play_line(21, m.Write(eq_fwd), frac=0.70, max_dur=2.2)
        self.play_line(22, m.FadeIn(down_arr), frac=0.75, max_dur=1.2)
        self.play_line(23, m.Write(eq_inv), frac=0.75, max_dur=1.8)
        self.play_line(24, m.FadeIn(note_fwd), frac=0.75, max_dur=1.8)
        self.play_line(25, m.FadeIn(note_inv), m.Indicate(eq_inv, color=mm.NEW_YELLOW), frac=0.75, max_dur=1.8)
        self.finish()


# ===========================================================================
# Chapter 03 — 先平移还是先伸缩 (28 lines: 0..27) — Reference Images 2 & 3
# ===========================================================================
class Ch03Order(TimedScene):
    def construct(self) -> None:
        # --- Lines 0-8: 5-axis parallel alignment diagram (Image 2) ---
        xc = -0.85
        hs = 3.25
        us = 1.65
        ys = [2.35, 1.35, 0.35, -0.65, -1.65]

        r_s = mm.make_parallel_ruler(
            ys[0], x_center=xc, half_span=hs, unit_scale=us, a=2.0, b=1.0,
            label_tex=r"s = 2x + 1", line_color=mm.RESULT_RED, label_color=mm.RESULT_RED,
            values=(0, 1), font_size=24, label_font_size=27, zero_color=mm.NEW_YELLOW, label_x_shift=0.18,
        )
        r_t = mm.make_parallel_ruler(
            ys[1], x_center=xc, half_span=hs, unit_scale=us, a=1.0, b=1.0,
            label_tex=r"t = x + 1", line_color=mm.SHIFT_TEAL, label_color=mm.SHIFT_TEAL,
            values=(0, 1, 2), font_size=24, label_font_size=27, label_x_shift=0.18,
        )
        r_x = mm.make_parallel_ruler(
            ys[2], x_center=xc, half_span=hs, unit_scale=us, a=1.0, b=0.0,
            label_tex=r"x", line_color=mm.INK_BRIGHT, label_color=mm.INK_BRIGHT,
            values=(-1, 0, 1), font_size=24, label_font_size=36, label_x_shift=0.20,
        )
        r_u = mm.make_parallel_ruler(
            ys[3], x_center=xc, half_span=hs, unit_scale=us, a=2.0, b=0.0,
            label_tex=r"u = 2x", line_color=mm.SCALE_ORANGE, label_color=mm.SCALE_ORANGE,
            values=(-2, 0, 2), font_size=24, label_font_size=27, label_x_shift=0.18,
        )
        r_v = mm.make_parallel_ruler(
            ys[4], x_center=xc, half_span=hs, unit_scale=us, a=2.0, b=1.0,
            label_tex=r"v = 2\!\left(x + \frac{1}{2}\right)", line_color=mm.RESULT_RED, label_color=mm.RESULT_RED,
            values=(0, 1), font_size=24, label_font_size=25, zero_color=mm.NEW_YELLOW, label_x_shift=0.18,
        )
        guides = mm.make_alignment_guides(
            (-1.0, 0.0, 1.0), y_bot=-2.15, y_top=2.85, x_center=xc, unit_scale=us,
        )
        align_half = m.DashedLine(
            np.array([xc - 0.5 * us, -2.15, 0.0]),
            np.array([xc - 0.5 * us, 2.85, 0.0]),
            dash_length=0.10, dashed_ratio=0.55, color=mm.NEW_YELLOW, stroke_width=2.6,
        )
        half_lbl = M(r"x = -\frac{1}{2}", size=24, color=mm.NEW_YELLOW).next_to(align_half, m.UP, buff=0.06)

        self.play_line(0, m.FadeIn(r_t), m.FadeIn(r_x), m.FadeIn(r_u), frac=0.70, max_dur=1.8)
        self.play_line(1, m.Create(guides), frac=0.75, max_dur=1.4)
        self.play_line(2, m.FadeIn(r_s), m.FadeIn(r_v), frac=0.70, max_dur=2.0)

        # Highlight Path A (x -> t -> s) & Path B (x -> u -> v) with live animated ruler morphs (p3!)
        d_x0 = m.Dot(np.array([xc, ys[2], 0.0]), radius=0.085, color=mm.INK_BRIGHT)
        d_t0 = m.Dot(np.array([xc - us, ys[1], 0.0]), radius=0.09, color=mm.SHIFT_TEAL)
        d_s0 = m.Dot(np.array([xc - 0.5 * us, ys[0], 0.0]), radius=0.10, color=mm.NEW_YELLOW)
        d_u0 = m.Dot(np.array([xc, ys[3], 0.0]), radius=0.09, color=mm.SCALE_ORANGE)
        d_v0 = m.Dot(np.array([xc - 0.5 * us, ys[4], 0.0]), radius=0.10, color=mm.NEW_YELLOW)

        # Dim target rulers subtly before each animated clone snaps onto them
        r_t.set_opacity(0.32)
        r_u.set_opacity(0.32)
        r_s.set_opacity(0.32)
        r_v.set_opacity(0.32)

        a_up = m.ValueTracker(1.0)
        b_up = m.ValueTracker(0.0)
        y_up = m.ValueTracker(ys[2])
        clone_up = m.always_redraw(
            lambda: mm.make_parallel_ruler(
                y_up.get_value(), x_center=xc, half_span=hs, unit_scale=us,
                a=a_up.get_value(), b=b_up.get_value(), label_tex="",
                line_color=mm.SHIFT_TEAL if a_up.get_value() < 1.05 else mm.RESULT_RED,
                label_color=mm.SHIFT_TEAL if a_up.get_value() < 1.05 else mm.RESULT_RED,
                values=(-1, 0, 1, 2), font_size=24, zero_color=mm.NEW_YELLOW,
                stroke_width=3.8, show_values=False,
            )
        )

        a_dn = m.ValueTracker(1.0)
        b_dn = m.ValueTracker(0.0)
        y_dn = m.ValueTracker(ys[2])
        clone_dn = m.always_redraw(
            lambda: mm.make_parallel_ruler(
                y_dn.get_value(), x_center=xc, half_span=hs, unit_scale=us,
                a=a_dn.get_value(), b=b_dn.get_value(), label_tex="",
                line_color=mm.SCALE_ORANGE if b_dn.get_value() < 0.05 else mm.RESULT_RED,
                label_color=mm.SCALE_ORANGE if b_dn.get_value() < 0.05 else mm.RESULT_RED,
                values=(-2, -1, 0, 1, 2), font_size=24, zero_color=mm.NEW_YELLOW,
                stroke_width=3.8, show_values=False,
            )
        )

        self.play_line(3, m.GrowFromCenter(d_x0), frac=0.75, max_dur=1.0)
        # Path A: x -> t (shift left 1, rise to ys[1])
        self.add(clone_up)
        self.play_line(
            4,
            b_up.animate.set_value(1.0),
            y_up.animate.set_value(ys[1]),
            r_t.animate.set_opacity(1.0),
            m.GrowFromCenter(d_t0),
            frac=0.80, max_dur=2.1,
        )
        # Path A: t -> s (squeeze a: 1 -> 2, rise to ys[0])
        self.play_line(
            5,
            a_up.animate.set_value(2.0),
            y_up.animate.set_value(ys[0]),
            r_s.animate.set_opacity(1.0),
            m.GrowFromCenter(d_s0),
            frac=0.80, max_dur=2.2,
        )
        self.remove(clone_up)
        self.play(m.Indicate(r_s.rhs_label, color=mm.RESULT_RED), run_time=0.45)

        # Path B: x -> u (squeeze a: 1 -> 2, drop to ys[3])
        self.add(clone_dn)
        self.play_line(
            6,
            a_dn.animate.set_value(2.0),
            y_dn.animate.set_value(ys[3]),
            r_u.animate.set_opacity(1.0),
            m.GrowFromCenter(d_u0),
            frac=0.80, max_dur=2.1,
        )
        # Path B: u -> v (shift b: 0 -> 1 i.e. left 1/2, drop to ys[4])
        self.play_line(
            7,
            b_dn.animate.set_value(1.0),
            y_dn.animate.set_value(ys[4]),
            r_v.animate.set_opacity(1.0),
            m.GrowFromCenter(d_v0),
            frac=0.80, max_dur=2.2,
        )
        self.remove(clone_dn)
        self.play(m.Indicate(r_v.rhs_label, color=mm.RESULT_RED), run_time=0.45)

        self.play_line(8, m.Create(align_half), m.FadeIn(half_lbl), m.Indicate(d_s0, color=mm.NEW_YELLOW), m.Indicate(d_v0, color=mm.NEW_YELLOW), frac=0.70, max_dur=2.2)

        # --- Lines 9-18: Side-by-side 2D segment comparison (Image 3) ---
        self.wait_until(self.line(9).start)
        self.play(
            m.FadeOut(r_s), m.FadeOut(r_t), m.FadeOut(r_x), m.FadeOut(r_u), m.FadeOut(r_v),
            m.FadeOut(guides), m.FadeOut(align_half), m.FadeOut(half_lbl),
            m.FadeOut(d_x0), m.FadeOut(d_t0), m.FadeOut(d_s0), m.FadeOut(d_u0), m.FadeOut(d_v0),
            run_time=0.65,
        )

        ax_l = mm.make_axes(x_range=(-2.5, 0.8, 1.0), y_range=(-0.3, 1.5, 1.0), x_length=5.1, y_length=3.1).move_to([-3.35, 0.52, 0.0])
        ax_r = mm.make_axes(x_range=(-2.5, 0.8, 1.0), y_range=(-0.3, 1.5, 1.0), x_length=5.1, y_length=3.1).move_to([3.35, 0.52, 0.0])
        grid_l = mm.make_subtle_grid(ax_l, [-2.0, -1.5, -1.0, -0.5, 0.5], [0.5, 1.0])
        grid_r = mm.make_subtle_grid(ax_r, [-2.0, -1.5, -1.0, -0.5, 0.5], [0.5, 1.0])

        def _ax_labels(ax_obj: m.Axes) -> m.VGroup:
            return m.VGroup(
                M("x", size=32, color=mm.MUTED).next_to(ax_obj.x_axis.get_end(), m.RIGHT, buff=0.08),
                M("y", size=32, color=mm.MUTED).next_to(ax_obj.y_axis.get_end(), m.UP, buff=0.08),
                M("O", size=24, color=mm.MUTED).next_to(ax_obj.c2p(0, 0), m.DR, buff=0.12),
                M("-1", size=26, color=mm.MUTED).next_to(ax_obj.c2p(-1, -0.3), m.DOWN, buff=0.10),
                M("-2", size=26, color=mm.MUTED).next_to(ax_obj.c2p(-2, -0.3), m.DOWN, buff=0.10),
                M("1", size=26, color=mm.MUTED).next_to(ax_obj.c2p(0.8, 1.0), m.RIGHT, buff=0.10),
            )

        lbls_l = _ax_labels(ax_l)
        lbls_r = _ax_labels(ax_r)

        def _seg(ax_obj: m.Axes, pts: list[tuple[float, float]], col: str, width: float = 3.6, dashed: bool = False):
            p0, p1 = ax_obj.c2p(*pts[0]), ax_obj.c2p(*pts[1])
            if dashed:
                return m.DashedLine(p0, p1, dash_length=0.08, dashed_ratio=0.55, color=col, stroke_width=width)
            return m.Line(p0, p1, color=col, stroke_width=width)

        base_pts = [(-1.0, 0.0), (0.0, 1.0)]
        path_a_mid, path_a_end = mm.segment_transform_path_a(base_pts, a=2.0, b=1.0)
        path_b_mid, path_b_end = mm.segment_transform_path_b(base_pts, a=2.0, b=1.0)

        seg_l_base = _seg(ax_l, base_pts, mm.INK_BRIGHT, 3.2)
        seg_r_base = _seg(ax_r, base_pts, mm.INK_BRIGHT, 3.2)
        seg_l_mid = _seg(ax_l, path_a_mid, mm.SHIFT_TEAL, 3.0, dashed=True)
        seg_l_end = _seg(ax_l, path_a_end, mm.RESULT_RED, 4.2)
        seg_r_mid = _seg(ax_r, path_b_mid, mm.SCALE_ORANGE, 3.0, dashed=True)
        seg_r_end = _seg(ax_r, path_b_end, mm.RESULT_RED, 4.2)

        title_l = M(r"y = f(2x + 1)", size=30, color=mm.RESULT_RED).move_to([-3.35, 2.60, 0.0])
        title_r = M(r"y = f\!\left[2\!\left(x + \frac{1}{2}\right)\right]", size=28, color=mm.RESULT_RED).move_to([3.35, 2.60, 0.0])
        step_l1 = T("① 左移 1 → [-2, -1]", size=22, color=mm.SHIFT_TEAL).move_to([-3.35, -1.75, 0.0])
        step_l2 = T("② 横压 1/2 → [-1, -1/2]", size=22, color=mm.RESULT_RED).move_to([-3.35, -2.20, 0.0])
        step_r1 = T("① 横压 1/2 → [-1/2, 0]", size=22, color=mm.SCALE_ORANGE).move_to([3.35, -1.75, 0.0])
        step_r2 = T("② 左移 1/2 → [-1, -1/2]", size=22, color=mm.RESULT_RED).move_to([3.35, -2.20, 0.0])

        f_tag_l = M(r"f(x)", size=24, color=mm.INK_BRIGHT).move_to(ax_l.c2p(-0.22, 1.25))
        f_tag_r = M(r"f(x)", size=24, color=mm.INK_BRIGHT).move_to(ax_r.c2p(-0.22, 1.25))

        self.play_line(9, m.Create(grid_l), m.Create(ax_l), m.FadeIn(lbls_l), m.Create(grid_r), m.Create(ax_r), m.FadeIn(lbls_r), frac=0.70, max_dur=2.0)
        self.play_line(10, m.Create(seg_l_base), m.FadeIn(f_tag_l), frac=0.65, max_dur=1.6)
        self.play_line(11, m.Create(seg_r_base), m.FadeIn(f_tag_r), frac=0.65, max_dur=1.4)
        self.play_line(12, m.Write(title_l), frac=0.70, max_dur=1.5)
        self.play_line(13, m.Create(seg_l_mid), m.FadeIn(step_l1), frac=0.70, max_dur=1.8)
        self.play_line(14, m.Create(seg_l_end), m.FadeIn(step_l2), frac=0.70, max_dur=2.0)
        self.play_line(15, m.Write(title_r), frac=0.70, max_dur=1.6)
        self.play_line(16, m.Create(seg_r_mid), m.FadeIn(step_r1), frac=0.70, max_dur=1.8)
        self.play_line(17, m.Create(seg_r_end), m.FadeIn(step_r2), frac=0.70, max_dur=2.0)
        self.play_line(18, m.Indicate(seg_l_end, color=mm.NEW_YELLOW), m.Indicate(seg_r_end, color=mm.NEW_YELLOW), frac=0.75, max_dur=2.0)

        # --- Lines 19-27: Substitution rule + sock/shoe + f(2x+2) debunk ---
        self.wait_until(self.line(19).start)
        self.play(
            m.FadeOut(grid_l), m.FadeOut(ax_l), m.FadeOut(lbls_l), m.FadeOut(seg_l_base), m.FadeOut(seg_l_mid), m.FadeOut(seg_l_end), m.FadeOut(title_l), m.FadeOut(step_l1), m.FadeOut(step_l2), m.FadeOut(f_tag_l),
            m.FadeOut(grid_r), m.FadeOut(ax_r), m.FadeOut(lbls_r), m.FadeOut(seg_r_base), m.FadeOut(seg_r_mid), m.FadeOut(seg_r_end), m.FadeOut(title_r), m.FadeOut(step_r1), m.FadeOut(step_r2), m.FadeOut(f_tag_r),
            run_time=0.65,
        )

        rule_hdr = T("替换铁律", size=28, color=mm.MUTED).move_to([0.0, 2.55, 0.0])
        rule_txt = T("每次变换只替换字母 x 本身，不连着系数一起换", size=34, color=mm.NEW_YELLOW).move_to([0.0, 1.85, 0.0])
        rule_line = m.Line(m.LEFT * 4.4, m.RIGHT * 4.4, color=mm.AXIS_COLOR, stroke_width=1.6).move_to([0.0, 1.35, 0.0])

        sock_row1 = M(r"\text{数值运算：}\quad x \;\xrightarrow{\;\times 2\;}\; 2x \;\xrightarrow{\;+1\;}\; 2x + 1", size=30, color=mm.OLD_BLUE).move_to([0.0, 0.65, 0.0])
        sock_row2 = M(r"\text{图象变换：}\quad f(x) \;\xrightarrow{\;\text{左移 } 1\;}\; f(x+1) \;\xrightarrow{\;\text{横压 } \frac{1}{2}\;}\; f(2x+1)", size=28, color=mm.SHIFT_TEAL).move_to([0.0, -0.05, 0.0])
        factor_row = M(r"\text{先压再移：}\quad f(2x+1) = f\!\left[2\!\left(x+\frac{1}{2}\right)\right]", size=28, color=mm.SCALE_ORANGE).move_to([0.0, -0.75, 0.0])

        self.play_line(19, m.FadeIn(rule_hdr), frac=0.75, max_dur=1.2)
        self.play_line(20, m.Write(rule_txt), m.Create(rule_line), frac=0.75, max_dur=2.0)
        self.play_line(21, m.FadeIn(sock_row1), frac=0.70, max_dur=1.8)
        self.play_line(22, m.Indicate(sock_row1, color=mm.OLD_BLUE), frac=0.70, max_dur=1.5)
        self.play_line(23, m.FadeIn(sock_row2), frac=0.75, max_dur=2.2)
        self.play_line(24, m.FadeIn(factor_row), frac=0.75, max_dur=2.2)

        # Debunk f(2x+2)
        deb_hdr = M(r"\text{常见雷区：} f(2x + 2)", size=30, color=mm.INK_BRIGHT).move_to([0.0, 0.35, 0.0])
        ok1 = M(r"\checkmark\quad f(x) \xrightarrow{\text{左移 } 2} f(x+2) \xrightarrow{\text{横压 } \frac{1}{2}} f(2x+2)", size=27, color=mm.VERT_GREEN).move_to([0.0, -0.45, 0.0])
        ok2 = M(r"\checkmark\quad f(x) \xrightarrow{\text{横压 } \frac{1}{2}} f(2x) \xrightarrow{\text{左移 } 1} f[2(x+1)] = f(2x+2)", size=27, color=mm.VERT_GREEN).move_to([0.0, -1.20, 0.0])
        bad = M(r"\times\quad f(x) \xrightarrow{\text{左移 } 1} f(x+1) \xrightarrow{\text{横压 } \frac{1}{2}} f(2x+1) \neq f(2x+2)", size=27, color=mm.RESULT_RED).move_to([0.0, -1.95, 0.0])

        self.wait_until(self.line(25).start)
        self.play(m.FadeOut(sock_row1), m.FadeOut(sock_row2), m.FadeOut(factor_row), m.FadeIn(deb_hdr), run_time=0.7)
        self.play_line(26, m.FadeIn(ok1), m.FadeIn(ok2), frac=0.75, max_dur=2.4)
        self.play_line(27, m.FadeIn(bad), m.Indicate(bad, color=mm.RESULT_RED), frac=0.75, max_dur=2.4)
        self.finish()


# ===========================================================================
# Chapter 04 — 横向与纵向的统一 (21 lines: ch4_mystery 0..7, ch4_sym 8..15, ch4_point 16..20)
# ===========================================================================
class Ch04Symmetry(TimedScene):
    def construct(self) -> None:
        # --- Lines 0-5: Live vertical demo y = 2f(x) + 2 before p4/p5 ---
        ax_v = mm.make_axes(
            x_range=(-3.2, 3.2, 1.0), y_range=(-2.2, 4.6, 1.0),
            x_length=5.8, y_length=4.2,
        ).move_to([-2.65, 0.25, 0.0])
        grid_v = mm.make_subtle_grid(ax_v, [-3, -2, -1, 1, 2, 3], [-2, -1, 1, 2, 3, 4])
        v_lbls = m.VGroup(
            M("x", size=32, color=mm.MUTED).next_to(ax_v.x_axis.get_end(), m.RIGHT, buff=0.08),
            M("y", size=32, color=mm.MUTED).next_to(ax_v.y_axis.get_end(), m.UP, buff=0.08),
            M("O", size=24, color=mm.MUTED).next_to(ax_v.c2p(0, 0), m.DR, buff=0.08),
        )
        v_yticks = _make_y_ticks(ax_v, [-2, 1, 2, 4], color=mm.MUTED, size=24, left_of_grid=True)
        base_sin = ax_v.plot(lambda x: math.sin(x), x_range=(-3.1, 3.1), color=mm.OLD_BLUE, stroke_width=2.8, stroke_opacity=0.65)

        recap_h = M(r"\text{横向：} f(ax+b) \;\; \checkmark", size=26, color=mm.SHIFT_TEAL).move_to([3.45, 2.35, 0.0])
        intro_v = M(r"y = \lambda f(x) + \mu", size=34, color=mm.VERT_GREEN).move_to([3.45, 1.40, 0.0])
        ex_v = M(r"y = 2f(x) + 2", size=36, color=mm.NEW_YELLOW).move_to([3.45, 0.50, 0.0])

        lam_tr = m.ValueTracker(1.0)
        mu_tr = m.ValueTracker(0.0)
        live_v = m.always_redraw(
            lambda: ax_v.plot(
                lambda x: lam_tr.get_value() * math.sin(x) + mu_tr.get_value(),
                x_range=(-3.1, 3.1), color=mm.VERT_GREEN, stroke_width=3.6,
            )
        )

        # Stretch arrows at x = ±pi/2 (1 -> 2 and -1 -> -2)
        str_up = m.Arrow(ax_v.c2p(0.5 * math.pi, 1.0), ax_v.c2p(0.5 * math.pi, 2.0), buff=0.05, color=mm.VERT_GREEN, stroke_width=2.6, tip_length=0.16)
        str_dn = m.Arrow(ax_v.c2p(-0.5 * math.pi, -1.0), ax_v.c2p(-0.5 * math.pi, -2.0), buff=0.05, color=mm.VERT_GREEN, stroke_width=2.6, tip_length=0.16)
        step_v1 = T("×2：纵坐标伸长 2 倍", size=24, color=mm.VERT_GREEN).move_to([3.45, -0.45, 0.0])

        # Shift arrows (+2 upward)
        shf_1 = m.Arrow(ax_v.c2p(0.5 * math.pi, 2.0), ax_v.c2p(0.5 * math.pi, 4.0), buff=0.05, color=mm.NEW_YELLOW, stroke_width=2.6, tip_length=0.16)
        shf_2 = m.Arrow(ax_v.c2p(-0.5 * math.pi, -2.0), ax_v.c2p(-0.5 * math.pi, 0.0), buff=0.05, color=mm.NEW_YELLOW, stroke_width=2.6, tip_length=0.16)
        step_v2 = T("+2：整体上移 2", size=24, color=mm.NEW_YELLOW).move_to([3.45, -1.05, 0.0])

        cmp_box = m.VGroup(
            M(r"\text{横向：}+b\text{ 左移，}\times a\text{ 压扁}", size=22, color=mm.SHIFT_TEAL),
            M(r"\text{纵向：}+\mu\text{ 上移，}\times \lambda\text{ 伸长}", size=22, color=mm.VERT_GREEN),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16).move_to([3.45, -1.90, 0.0])

        self.play_line(0, m.FadeIn(recap_h), m.Create(grid_v), m.Create(ax_v), m.FadeIn(v_lbls), m.FadeIn(v_yticks), m.Create(base_sin), frac=0.70, max_dur=2.2)
        self.play_line(1, m.Write(intro_v), frac=0.75, max_dur=1.8)
        self.add(live_v)
        self.play_line(2, m.Write(ex_v), m.Indicate(ex_v, color=mm.NEW_YELLOW), frac=0.75, max_dur=1.8)
        self.play_line(3, lam_tr.animate.set_value(2.0), m.Create(str_up), m.Create(str_dn), m.FadeIn(step_v1), frac=0.80, max_dur=2.5)
        self.play_line(4, m.FadeOut(str_up), m.FadeOut(str_dn), mu_tr.animate.set_value(2.0), m.Create(shf_1), m.Create(shf_2), m.FadeIn(step_v2), frac=0.80, max_dur=2.5)
        self.play_line(5, m.FadeOut(shf_1), m.FadeOut(shf_2), m.FadeIn(cmp_box), frac=0.75, max_dur=2.2)

        # --- Lines 6-7: Full equation question (p4) ---
        self.wait_until(self.line(6).start)
        self.remove(live_v)
        self.play(
            m.FadeOut(grid_v), m.FadeOut(ax_v), m.FadeOut(v_lbls), m.FadeOut(v_yticks), m.FadeOut(base_sin),
            m.FadeOut(recap_h), m.FadeOut(intro_v), m.FadeOut(ex_v), m.FadeOut(step_v1), m.FadeOut(step_v2), m.FadeOut(cmp_box),
            run_time=0.6,
        )

        eq_top = M(r"y = \lambda f(a x + b) + \mu", size=54, color=mm.INK_BRIGHT).move_to([0.0, 1.35, 0.0])
        hint_b = T("括号里 +b：往左走", size=28, color=mm.SHIFT_TEAL).move_to([-3.0, -0.05, 0.0])
        hint_mu = T("外面 +μ：往上走", size=28, color=mm.VERT_GREEN).move_to([3.0, -0.05, 0.0])
        q_mark = T("横纵不满足同一规律？", size=30, color=mm.NEW_YELLOW).move_to([0.0, -1.25, 0.0])

        self.play_line(6, m.Write(eq_top), m.FadeIn(hint_b), m.FadeIn(hint_mu), m.FadeIn(q_mark), frac=0.75, max_dur=2.4)
        self.play_line(7, m.FadeOut(q_mark), frac=0.65, max_dur=1.1)

        # --- Lines 8-15: Symmetric form (p5) ---
        eq_mid = M(r"y - \mu = \lambda f(a x + b)", size=48, color=mm.INK_BRIGHT).move_to([0.0, 1.65, 0.0])
        eq_sym = M(r"\frac{y - \mu}{\lambda} = f(a x + b)", size=54, color=mm.NEW_YELLOW).move_to([0.0, 1.65, 0.0])

        col_l = m.VGroup(
            T("纵向（y）", size=28, color=mm.VERT_GREEN),
            M(r"v = \frac{y - \mu}{\lambda}", size=34, color=mm.VERT_GREEN),
            M(r"\Downarrow", size=30, color=mm.MUTED),
            M(r"y = \lambda v + \mu", size=34, color=mm.INK_BRIGHT),
        ).arrange(m.DOWN, buff=0.22).move_to([-3.25, -0.35, 0.0])

        col_r = m.VGroup(
            T("横向（x）", size=28, color=mm.SHIFT_TEAL),
            M(r"u = a x + b", size=34, color=mm.SHIFT_TEAL),
            M(r"\Downarrow", size=30, color=mm.MUTED),
            M(r"x = \frac{u - b}{a}", size=34, color=mm.INK_BRIGHT),
        ).arrange(m.DOWN, buff=0.22).move_to([3.25, -0.35, 0.0])

        rule_same = T("同一条规律：减往正，加往负", size=30, color=mm.NEW_YELLOW).move_to([0.0, -2.10, 0.0])

        self.play_line(8, m.FadeOut(hint_b), m.FadeOut(hint_mu), m.ReplacementTransform(eq_top, eq_mid), frac=0.75, max_dur=1.8)
        self.play_line(9, m.ReplacementTransform(eq_mid, eq_sym), frac=0.75, max_dur=1.8)
        self.play_line(10, m.Indicate(eq_sym, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.4)
        self.play_line(11, m.FadeIn(col_r), frac=0.75, max_dur=2.0)
        self.play_line(12, m.FadeIn(col_l), frac=0.75, max_dur=2.0)
        self.play_line(13, m.Indicate(col_l[1], color=mm.VERT_GREEN), frac=0.75, max_dur=1.5)
        self.play_line(14, m.FadeIn(rule_same), frac=0.75, max_dur=1.8)
        self.play_line(15, m.Indicate(rule_same, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.6)

        # --- Lines 16-20: Point tracking on y = 2f(2x + 2) + 2 ---
        self.wait_until(self.line(16).start)
        self.play(m.FadeOut(eq_sym), m.FadeOut(col_l), m.FadeOut(col_r), m.FadeOut(rule_same), run_time=0.65)

        ax_p = mm.make_axes(x_range=(-3.2, 2.8, 1.0), y_range=(-1.2, 5.0, 1.0), x_length=5.8, y_length=4.3).move_to([-2.75, 0.15, 0.0])
        grid_p = mm.make_subtle_grid(ax_p, [-3, -2, -1, 1, 2], [-1, 1, 2, 3, 4])
        lbl_p = m.VGroup(
            M("x", size=34, color=mm.MUTED).next_to(ax_p.x_axis.get_end(), m.RIGHT, buff=0.08),
            M("y", size=34, color=mm.MUTED).next_to(ax_p.y_axis.get_end(), m.UP, buff=0.08),
            M("O", size=24, color=mm.MUTED).next_to(ax_p.c2p(0, 0), m.DR, buff=0.08),
        )
        old_pts = [(-2.0, 0.0), (0.0, 1.0), (2.0, 0.0)]
        new_pts = [mm.forward_point(u, v, a=2.0, b=2.0, lam=2.0, mu=2.0) for u, v in old_pts]

        old_poly = m.VMobject(color=mm.OLD_BLUE, stroke_width=3.2).set_points_as_corners([ax_p.c2p(*p) for p in old_pts])
        new_poly = m.VMobject(color=mm.RESULT_RED, stroke_width=3.8).set_points_as_corners([ax_p.c2p(*p) for p in new_pts])
        old_dots = m.VGroup(*(m.Dot(ax_p.c2p(*p), radius=0.08, color=mm.OLD_BLUE) for p in old_pts))
        new_dots = m.VGroup(*(m.Dot(ax_p.c2p(*p), radius=0.09, color=mm.NEW_YELLOW) for p in new_pts))
        track_arrows = m.VGroup(*(
            m.Arrow(ax_p.c2p(*op), ax_p.c2p(*np_), buff=0.10, color=mm.SHIFT_TEAL, stroke_width=2.0, tip_length=0.15)
            for op, np_ in zip(old_pts, new_pts)
        ))

        rhs_hdr = M(r"y = 2f(2x + 2) + 2", size=34, color=mm.RESULT_RED).move_to([3.55, 1.95, 0.0])
        rhs_map = M(r"(u, v) \;\longmapsto\; \left(\frac{u - 2}{2},\; 2v + 2\right)", size=28, color=mm.NEW_YELLOW).move_to([3.55, 1.00, 0.0])
        pt_rows = m.VGroup(
            M(r"(-2, 0) \;\mapsto\; (-2, 2)", size=25, color=mm.INK),
            M(r"(0, 1) \;\mapsto\; (-1, 4)", size=25, color=mm.NEW_YELLOW),
            M(r"(2, 0) \;\mapsto\; (0, 2)", size=25, color=mm.INK),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.22).move_to([3.55, -0.45, 0.0])

        self.play_line(16, m.Create(grid_p), m.Create(ax_p), m.FadeIn(lbl_p), m.Create(old_poly), m.FadeIn(old_dots), frac=0.70, max_dur=2.0)
        self.play_line(17, m.Write(rhs_hdr), frac=0.75, max_dur=1.6)
        self.play_line(18, m.Write(rhs_map), frac=0.75, max_dur=2.0)
        self.play_line(19, m.Create(track_arrows), m.FadeIn(pt_rows), frac=0.75, max_dur=2.2)
        self.play_line(20, m.Create(new_poly), m.FadeIn(new_dots), frac=0.75, max_dur=2.0)
        self.finish()


# ===========================================================================
# Chapter 05 — 动点还是动坐标系 (18 lines: 0..17)
# ===========================================================================
class Ch05Duality(TimedScene):
    def construct(self) -> None:
        # Shared main Axes
        ax = mm.make_axes(x_range=(-3.6, 3.6, 1.0), y_range=(-1.8, 4.4, 1.0), x_length=7.2, y_length=4.1).move_to([-1.45, -0.05, 0.0])
        old_grid = mm.make_subtle_grid(ax, range(-3, 4), [-1, 1, 2, 3, 4], color=mm.AXIS_COLOR, stroke_opacity=0.35)
        ax_lbls = m.VGroup(
            M("u", size=34, color=mm.MUTED).next_to(ax.x_axis.get_end(), m.RIGHT, buff=0.10),
            M("v", size=34, color=mm.MUTED).next_to(ax.y_axis.get_end(), m.UP, buff=0.08),
        )
        frozen_curve = ax.plot(lambda u: math.sin(u), x_range=(-3.5, 3.5), color=mm.OLD_BLUE, stroke_width=3.2)

        # --- Lines 0-3: Active view (moving curve, fixed grid) ---
        view_hdr = T("观点一：动点视角", size=28, color=mm.NEW_YELLOW).move_to([4.50, 2.55, 0.0])
        view_sub = T("网格不动 · 曲线在变", size=23, color=mm.MUTED).move_to([4.50, 1.95, 0.0])

        s_act = m.ValueTracker(0.0)
        act_curve = m.always_redraw(
            lambda: ax.plot(
                lambda x: (1.0 + s_act.get_value()) * math.sin((1.0 + s_act.get_value()) * x + s_act.get_value()) + 2.0 * s_act.get_value(),
                x_range=(-3.5, 3.5),
                color=mm.NEW_YELLOW,
                stroke_width=3.6,
            )
        )
        eq_act = M(r"y = 2\sin(2x + 1) + 2", size=24, color=mm.NEW_YELLOW).move_to([4.55, 0.55, 0.0])

        self.play_line(0, m.Create(old_grid), m.Create(ax), m.FadeIn(ax_lbls), m.Create(frozen_curve), frac=0.70, max_dur=2.2)
        self.play_line(1, m.FadeIn(view_hdr), m.FadeIn(view_sub), frac=0.75, max_dur=1.5)
        self.add(act_curve)
        self.play_line(2, s_act.animate.set_value(1.0), m.FadeIn(eq_act), frac=0.80, max_dur=3.2)
        self.play_line(3, m.Indicate(eq_act, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.4)

        # --- Lines 4-12: Passive view (frozen curve, moving/scaling axes & grid) ---
        self.wait_until(self.line(4).start)
        self.remove(act_curve)

        view2_hdr = T("观点二：动坐标系视角", size=26, color=mm.SHIFT_TEAL).move_to([4.50, 2.55, 0.0])
        view2_sub = T("曲线冻住 · 网格在变", size=23, color=mm.MUTED).move_to([4.50, 1.95, 0.0])
        rel_eq = M(r"u = a x + b,\quad v = \frac{y - \mu}{\lambda}", size=24, color=mm.INK).move_to([4.50, 0.90, 0.0])
        demo_eq = M(r"u = 2x + 1,\;\; v = \frac{y - 2}{2}", size=24, color=mm.SHIFT_TEAL).move_to([4.50, 0.05, 0.0])

        s_pas = m.ValueTracker(0.0)
        new_grid = m.always_redraw(
            lambda: _make_grid_from_affine(
                ax,
                a=1.0 + s_pas.get_value(),          # 1 -> 2
                b=s_pas.get_value(),                # 0 -> 1
                lam=1.0 + s_pas.get_value(),        # 1 -> 2
                mu=2.0 * s_pas.get_value(),         # 0 -> 2
                x_ticks=[-2, -1, 0, 1, 2],
                y_ticks=[-1, 0, 1, 2, 3, 4, 5, 6],
                line_color=mm.SHIFT_TEAL,
                axis_color=mm.NEW_YELLOW,
                stroke_opacity=0.55,
            )
        )
        final_pas_eq = M(r"y = \lambda f(ax+b) + \mu", size=24, color=mm.NEW_YELLOW).move_to([4.55, -1.05, 0.0])

        self.play_line(
            4,
            m.Transform(view_hdr, view2_hdr),
            m.Transform(view_sub, view2_sub),
            m.FadeOut(eq_act),
            frac=0.70, max_dur=1.8,
        )
        self.play_line(5, m.FadeIn(rel_eq), m.FadeIn(demo_eq), frac=0.75, max_dur=2.2)
        self.play_line(6, old_grid.animate.set_stroke(opacity=0.14), ax.animate.set_stroke(opacity=0.35), frac=0.75, max_dur=1.6)
        self.add(new_grid)
        # Bring frozen curve visually to front via re-adding
        self.add(frozen_curve)
        self.play_line(7, s_pas.animate.set_value(0.4), frac=0.75, max_dur=2.0)
        self.play_line(8, s_pas.animate.set_value(0.7), frac=0.75, max_dur=2.0)
        self.play_line(9, s_pas.animate.set_value(0.9), frac=0.75, max_dur=2.0)
        self.play_line(10, s_pas.animate.set_value(1.0), frac=0.75, max_dur=1.8)
        self.play_line(11, m.Indicate(frozen_curve, color=mm.OLD_BLUE), frac=0.70, max_dur=1.6)
        self.play_line(12, m.FadeIn(final_pas_eq), frac=0.75, max_dur=2.0)

        # --- Lines 13-14: p6 — Pull new (x, y) grid back to unit length so curve morphs back to active view ---
        self.wait_until(self.line(13).start)
        self.remove(new_grid, frozen_curve)
        t_norm = m.ValueTracker(0.0)
        norm_badge = T("拉回单位长度 → 还原为动点视角", size=21, color=mm.NEW_YELLOW).move_to([4.50, -1.78, 0.0])

        def _norm_grid():
            tv = t_norm.get_value()
            a_c = 2.0 - tv
            b_c = 1.0 - tv
            lam_c = 2.0 - tv
            mu_c = 2.0 * (1.0 - tv)
            return _make_grid_from_affine(
                ax, a=a_c, b=b_c, lam=lam_c, mu=mu_c,
                x_ticks=[-3, -2, -1, 0, 1, 2, 3],
                y_ticks=[-1, 0, 1, 2, 3, 4, 5, 6],
                line_color=mm.SHIFT_TEAL,
                axis_color=mm.NEW_YELLOW,
                stroke_opacity=0.55 - 0.15 * tv,
            )

        def _norm_curve():
            tv = t_norm.get_value()
            a_c = 2.0 - tv
            b_c = 1.0 - tv
            lam_c = 2.0 - tv
            mu_c = 2.0 * (1.0 - tv)
            x_lo = max(-3.5, (-3.5 - b_c) / a_c)
            x_hi = min(3.5, (3.5 - b_c) / a_c)
            col = m.interpolate_color(m.ManimColor(mm.OLD_BLUE), m.ManimColor(mm.NEW_YELLOW), tv)
            return m.ParametricFunction(
                lambda x: ax.c2p(a_c * x + b_c, (2.0 * math.sin(2.0 * x + 1.0) + 2.0 - mu_c) / lam_c),
                t_range=(x_lo, x_hi, 0.04),
                color=col,
                stroke_width=3.5,
            )

        norm_grid_mob = m.always_redraw(_norm_grid)
        norm_curve_mob = m.always_redraw(_norm_curve)
        self.add(norm_grid_mob, norm_curve_mob)
        self.play_line(13, t_norm.animate.set_value(0.55), m.FadeIn(norm_badge), frac=0.80, max_dur=2.8)
        self.play_line(14, t_norm.animate.set_value(1.0), frac=0.80, max_dur=2.8)
        self.play(m.Indicate(norm_curve_mob, color=mm.NEW_YELLOW), run_time=0.45)

        # --- Lines 15-19: Side-by-side bridge ---
        self.wait_until(self.line(15).start)
        self.remove(norm_grid_mob, norm_curve_mob)
        self.play(
            m.FadeOut(old_grid), m.FadeOut(ax), m.FadeOut(ax_lbls),
            m.FadeOut(view_hdr), m.FadeOut(view_sub), m.FadeOut(rel_eq), m.FadeOut(demo_eq), m.FadeOut(final_pas_eq), m.FadeOut(norm_badge),
            run_time=0.65,
        )

        mini_l = mm.make_axes(x_range=(-3.2, 3.2, 1.0), y_range=(-1.6, 4.2, 1.0), x_length=4.9, y_length=3.3).move_to([-3.35, 0.35, 0.0])
        mini_gl = mm.make_subtle_grid(mini_l, range(-3, 4), [-1, 1, 2, 3, 4])
        mini_cl_old = mini_l.plot(lambda u: math.sin(u), x_range=(-3.1, 3.1), color=mm.OLD_BLUE, stroke_width=2.0, stroke_opacity=0.4)
        mini_cl_new = mini_l.plot(lambda x: 2.0 * math.sin(2.0 * x + 1.0) + 2.0, x_range=(-3.1, 3.1), color=mm.NEW_YELLOW, stroke_width=3.2)
        cap_l = T("动点：网格不动，曲线变", size=24, color=mm.NEW_YELLOW).move_to([-3.35, 2.35, 0.0])
        use_l = T("草稿纸快速描图", size=24, color=mm.INK).move_to([-3.35, -1.65, 0.0])

        mini_r = mm.make_axes(x_range=(-3.2, 3.2, 1.0), y_range=(-1.6, 4.2, 1.0), x_length=4.9, y_length=3.3).move_to([3.35, 0.35, 0.0])
        mini_gr = _make_grid_from_affine(
            mini_r, a=2.0, b=1.0, lam=2.0, mu=2.0,
            x_ticks=[-2, -1, 0, 1], y_ticks=[0, 2, 4, 6],
            line_color=mm.SHIFT_TEAL, axis_color=mm.NEW_YELLOW, stroke_opacity=0.55,
        )
        mini_cr_fix = mini_r.plot(lambda u: math.sin(u), x_range=(-3.1, 3.1), color=mm.OLD_BLUE, stroke_width=3.2)
        cap_r = T("动坐标系：曲线不动，网格变", size=24, color=mm.SHIFT_TEAL).move_to([3.35, 2.35, 0.0])
        use_r = T("理解口诀 · 衔接线性代数", size=24, color=mm.INK).move_to([3.35, -1.65, 0.0])

        eq_mid_sign = M(r"\Longleftrightarrow", size=40, color=mm.MUTED).move_to([0.0, 0.35, 0.0])
        bridge_note = T("相对位置与坐标数值完全一致", size=26, color=mm.VERT_GREEN).move_to([0.0, -2.20, 0.0])

        self.play_line(
            15,
            m.Create(mini_gl), m.Create(mini_l), m.Create(mini_cl_old), m.Create(mini_cl_new),
            m.FadeIn(mini_gr), m.Create(mini_r), m.Create(mini_cr_fix),
            frac=0.75, max_dur=2.0,
        )
        self.play_line(16, m.FadeIn(cap_l), m.FadeIn(cap_r), frac=0.75, max_dur=1.8)
        self.play_line(17, m.FadeIn(eq_mid_sign), m.FadeIn(bridge_note), frac=0.75, max_dur=1.8)
        self.play_line(18, m.FadeIn(use_l), frac=0.75, max_dur=1.5)
        self.play_line(19, m.FadeIn(use_r), m.Indicate(use_r, color=mm.SHIFT_TEAL), frac=0.75, max_dur=1.8)
        self.finish()


# ===========================================================================
# Chapter 06 — 五点法实战与总结 (30 lines: 0..9, 10..17, 18..23, 24..29) — p7
# ===========================================================================
class Ch06TrigDemo(TimedScene):
    def construct(self) -> None:
        # --- Lines 0-9: Five-point method on y = 3 sin(2x + pi/2) + 1 ---
        ax = mm.make_axes(
            x_range=(-0.65 * math.pi, 2.1 * math.pi, math.pi / 4.0),
            y_range=(-3.15, 4.7, 1.0),
            x_length=7.3,
            y_length=4.1,
        ).move_to([-1.85, 0.25, 0.0])
        grid = mm.make_subtle_grid(
            ax,
            [-0.5 * math.pi, 0.5 * math.pi, math.pi, 1.5 * math.pi, 2.0 * math.pi],
            [-3, -2, -1, 1, 2, 3, 4],
        )
        x_lbl = M("x", size=34, color=mm.MUTED).next_to(ax.x_axis.get_end(), m.RIGHT, buff=0.08)
        y_lbl = M("y", size=34, color=mm.MUTED).next_to(ax.y_axis.get_end(), m.LEFT, buff=0.18)
        pi_ticks = _make_pi_ticks(
            ax,
            [
                (-0.25 * math.pi, r"-\frac{\pi}{4}"),
                (0.25 * math.pi, r"\frac{\pi}{4}"),
                (0.75 * math.pi, r"\frac{3\pi}{4}"),
                (math.pi, r"\pi"),
                (1.5 * math.pi, r"\frac{3\pi}{2}"),
                (2.0 * math.pi, r"2\pi"),
            ],
            size=34,
            below_grid=True,
        )
        y_ticks = _make_y_ticks(ax, [-2, 1, 4], size=30, left_of_grid=True)

        eq_title = M(r"y = 3\sin\!\left(2x + \frac{\pi}{2}\right) + 1", size=29, color=mm.NEW_YELLOW).move_to([4.35, 2.75, 0.0])
        t_def = M(r"t = 2x + \frac{\pi}{2}", size=24, color=mm.SHIFT_TEAL).move_to([4.35, 2.08, 0.0])

        # Clean borderless 3-column 5-point table on the right (generous vertical spacing for stacked fractions)
        col_xs = [3.25, 4.35, 5.45]
        hdr_row = m.VGroup(
            M("t", size=32, color=mm.MUTED).move_to([col_xs[0], 1.46, 0.0]),
            M("x", size=32, color=mm.MUTED).move_to([col_xs[1], 1.46, 0.0]),
            M("y", size=32, color=mm.MUTED).move_to([col_xs[2], 1.46, 0.0]),
        )
        hdr_rule = m.Line(np.array([2.75, 1.12, 0.0]), np.array([5.90, 1.12, 0.0]), color=mm.AXIS_COLOR, stroke_width=1.4)
        table_data = [
            (r"0", r"-\frac{\pi}{4}", r"1"),
            (r"\frac{\pi}{2}", r"0", r"4"),
            (r"\pi", r"\frac{\pi}{4}", r"1"),
            (r"\frac{3\pi}{2}", r"\frac{\pi}{2}", r"-2"),
            (r"2\pi", r"\frac{3\pi}{4}", r"1"),
        ]
        row_ys = [0.68, 0.06, -0.56, -1.18, -1.80]
        rows = m.VGroup(*(
            m.VGroup(
                M(t_s, size=24 if "frac" in t_s else 34 if t_s == r"\pi" else 24, color=mm.INK).move_to([col_xs[0], ry, 0.0]),
                M(x_s, size=24, color=mm.INK).move_to([col_xs[1], ry, 0.0]),
                M(y_s, size=24, color=mm.INK).move_to([col_xs[2], ry, 0.0]),
            )
            for (t_s, x_s, y_s), ry in zip(table_data, row_ys)
        ))

        # Five exact target points from math_models.trig_five_points
        five_pts = mm.trig_five_points(3.0, 2.0, math.pi / 2.0, 1.0)
        target_rings = m.VGroup(*(
            m.Circle(radius=0.125, color=mm.NEW_YELLOW, stroke_width=2.8).move_to(ax.c2p(px, py))
            for px, py in five_pts
        ))

        midline = m.DashedLine(ax.c2p(-0.55 * math.pi, 1.0), ax.c2p(2.05 * math.pi, 1.0), dash_length=0.10, dashed_ratio=0.5, color=mm.MUTED, stroke_width=1.8)
        mid_lbl = M(r"y=1", size=24, color=mm.MUTED).next_to(ax.c2p(2.1 * math.pi, 1.0), m.RIGHT, buff=0.18)
        amp_arrow = m.DoubleArrow(ax.c2p(0.5 * math.pi, 1.0), ax.c2p(0.5 * math.pi, -2.0), buff=0.0, color=mm.VERT_GREEN, stroke_width=2.2, tip_length=0.14)
        amp_lbl = M(r"A=3", size=26, color=mm.VERT_GREEN).move_to(ax.c2p(0.82 * math.pi, -2.25))
        per_arrow = m.DoubleArrow(ax.c2p(-0.25 * math.pi, 5.15), ax.c2p(0.75 * math.pi, 5.15), buff=0.0, color=mm.SHIFT_TEAL, stroke_width=2.2, tip_length=0.14)
        per_lbl = M(r"T = \pi", size=26, color=mm.SHIFT_TEAL).next_to(per_arrow, m.UP, buff=0.06)

        self.play_line(0, m.Create(grid), m.Create(ax), m.FadeIn(x_lbl), m.FadeIn(y_lbl), m.FadeIn(pi_ticks), m.FadeIn(y_ticks), frac=0.70, max_dur=2.2)
        self.play_line(1, m.Write(eq_title), frac=0.75, max_dur=2.0)
        self.play_line(2, m.FadeIn(hdr_row), m.Create(hdr_rule), frac=0.75, max_dur=1.4)
        self.play_line(3, m.FadeIn(t_def), frac=0.75, max_dur=1.6)
        self.play_line(4, m.FadeIn(rows), frac=0.70, max_dur=2.2)
        self.play_line(5, m.Indicate(t_def, color=mm.SHIFT_TEAL), frac=0.70, max_dur=1.8)
        self.play_line(6, m.FadeIn(target_rings[0]), frac=0.75, max_dur=1.0)
        self.play_line(7, m.FadeIn(target_rings[1]), m.FadeIn(target_rings[2]), m.Indicate(rows[:3], color=mm.NEW_YELLOW), frac=0.75, max_dur=2.0)
        self.play_line(8, m.FadeIn(target_rings[3]), m.FadeIn(target_rings[4]), m.Indicate(rows[3:], color=mm.NEW_YELLOW), frac=0.75, max_dur=2.0)
        self.play_line(9, m.Create(midline), m.FadeIn(mid_lbl), m.Create(amp_arrow), m.FadeIn(amp_lbl), m.Create(per_arrow), m.FadeIn(per_lbl), frac=0.75, max_dur=2.4)

        # --- Lines 10-17: 4-step morph from sin x landing bullseye in the 5 rings ---
        phi_tr = m.ValueTracker(0.0)
        omg_tr = m.ValueTracker(1.0)
        amp_tr = m.ValueTracker(1.0)
        mu_tr = m.ValueTracker(0.0)

        t_keys = (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi, 2.0 * math.pi)
        live_curve = m.always_redraw(
            lambda: ax.plot(
                lambda x: amp_tr.get_value() * math.sin(omg_tr.get_value() * x + phi_tr.get_value()) + mu_tr.get_value(),
                x_range=(-0.60 * math.pi, 2.05 * math.pi),
                color=mm.OLD_BLUE,
                stroke_width=3.5,
            )
        )
        live_dots = m.always_redraw(
            lambda: m.VGroup(*(
                m.Dot(
                    ax.c2p((tk - phi_tr.get_value()) / omg_tr.get_value(), amp_tr.get_value() * math.sin(tk) + mu_tr.get_value()),
                    radius=0.075,
                    color=mm.RESULT_RED,
                )
                for tk in t_keys
            ))
        )

        step_badge = T("起点：y = sin x", size=23, color=mm.OLD_BLUE).move_to([4.35, -2.35, 0.0])

        self.wait_until(self.line(10).start)
        self.add(live_curve, live_dots)
        self.play(m.FadeIn(step_badge), run_time=1.0)

        self.play_line(11, phi_tr.animate.set_value(0.5 * math.pi), m.Transform(step_badge, T("① 左移 π/2", size=23, color=mm.SHIFT_TEAL).move_to([4.35, -2.35, 0.0])), frac=0.75, max_dur=2.6)
        self.play_line(12, omg_tr.animate.set_value(2.0), m.Transform(step_badge, T("② 横压 1/2", size=23, color=mm.SCALE_ORANGE).move_to([4.35, -2.35, 0.0])), frac=0.75, max_dur=2.6)
        self.play_line(13, amp_tr.animate.set_value(3.0), m.Transform(step_badge, T("③ 纵伸 3 倍", size=23, color=mm.VERT_GREEN).move_to([4.35, -2.35, 0.0])), frac=0.75, max_dur=2.5)
        self.play_line(14, mu_tr.animate.set_value(1.0), m.Transform(step_badge, T("④ 上移 1 个单位", size=23, color=mm.NEW_YELLOW).move_to([4.35, -2.35, 0.0])), frac=0.75, max_dur=2.2)

        self.play_line(15, m.Indicate(live_dots, color=mm.RESULT_RED), frac=0.70, max_dur=1.4)
        self.play_line(16, m.Indicate(target_rings, color=mm.NEW_YELLOW), frac=0.75, max_dur=2.0)

        alt_note = T("先横压 1/2 再左移 π/4：同样重合", size=21, color=mm.SHIFT_TEAL).move_to([4.35, -2.35, 0.0])
        self.play_line(17, m.Transform(step_badge, alt_note), frac=0.75, max_dur=2.0)

        # --- Lines 18-23: p7 — Passive coordinate-system view on y = 3sin(2x+pi/2)+1 ---
        self.wait_until(self.line(18).start)
        self.remove(live_curve, live_dots)
        self.play(
            m.FadeOut(grid), m.FadeOut(ax), m.FadeOut(x_lbl), m.FadeOut(y_lbl), m.FadeOut(pi_ticks), m.FadeOut(y_ticks),
            m.FadeOut(target_rings), m.FadeOut(midline), m.FadeOut(mid_lbl),
            m.FadeOut(amp_arrow), m.FadeOut(amp_lbl), m.FadeOut(per_arrow), m.FadeOut(per_lbl),
            m.FadeOut(t_def), m.FadeOut(step_badge),
            run_time=0.65,
        )

        # Old (u, v) coordinate frame on the left for frozen v = sin u
        ax_c = mm.make_axes(
            x_range=(-0.65 * math.pi, 2.25 * math.pi, math.pi / 2.0),
            y_range=(-1.9, 2.1, 1.0),
            x_length=7.3,
            y_length=4.0,
        ).move_to([-1.85, 0.25, 0.0])
        grid_c_old = mm.make_subtle_grid(
            ax_c,
            [-0.5 * math.pi, 0.5 * math.pi, math.pi, 1.5 * math.pi, 2.0 * math.pi],
            [-1, 1, 2],
            color=mm.AXIS_COLOR,
            stroke_opacity=0.28,
        )
        uv_lbls = m.VGroup(
            M("u", size=32, color=mm.MUTED).next_to(ax_c.x_axis.get_end(), m.RIGHT, buff=0.08),
            M("v", size=32, color=mm.MUTED).next_to(ax_c.y_axis.get_end(), m.UP, buff=0.06),
        )
        coord_rel = M(r"u = 2x + \frac{\pi}{2},\;\; v = \frac{y - 1}{3}", size=22, color=mm.SHIFT_TEAL).move_to([4.35, 2.08, 0.0])
        coord_badge = T("动坐标系视角：曲线不动", size=22, color=mm.SHIFT_TEAL).move_to([4.35, -2.35, 0.0])

        frozen_sin = ax_c.plot(lambda u: math.sin(u), x_range=(-0.55 * math.pi, 2.15 * math.pi), color=mm.OLD_BLUE, stroke_width=3.5)
        old_key_uv = [(0.0, 0.0), (0.5 * math.pi, 1.0), (math.pi, 0.0), (1.5 * math.pi, -1.0), (2.0 * math.pi, 0.0)]
        frozen_red_dots = m.VGroup(*(m.Dot(ax_c.c2p(u, v), radius=0.085, color=mm.RESULT_RED) for u, v in old_key_uv))

        a_c = m.ValueTracker(1.0)
        b_c = m.ValueTracker(0.0)
        lam_c = m.ValueTracker(1.0)
        mu_c = m.ValueTracker(0.0)

        x_ticks_c = [-0.5 * math.pi, -0.25 * math.pi, 0.0, 0.25 * math.pi, 0.5 * math.pi, 0.75 * math.pi, math.pi]
        y_ticks_c = [-3, -2, -1, 0, 1, 2, 3, 4, 5]
        passive_grid_c = m.always_redraw(
            lambda: _make_grid_from_affine(
                ax_c, a=a_c.get_value(), b=b_c.get_value(), lam=lam_c.get_value(), mu=mu_c.get_value(),
                x_ticks=x_ticks_c, y_ticks=y_ticks_c,
                line_color=mm.SHIFT_TEAL, axis_color=mm.NEW_YELLOW, stroke_opacity=0.52,
            )
        )

        # Crisp tick readouts outside the grid floor/left edge so zero grid lines cross any text
        new_x_readouts = _make_pi_ticks(
            ax_c,
            [
                (0.0, r"-\frac{\pi}{4}"),
                (0.5 * math.pi, r"0"),
                (math.pi, r"\frac{\pi}{4}"),
                (1.5 * math.pi, r"\frac{\pi}{2}"),
                (2.0 * math.pi, r"\frac{3\pi}{4}"),
            ],
            color=mm.NEW_YELLOW, size=24, below_grid=True,
        )
        new_y_readouts = _make_y_ticks(
            ax_c,
            [-1, 0, 1],
            color=mm.NEW_YELLOW, size=24, left_of_grid=True,
        )
        # Replace left y labels (-1, 0, 1) with actual new y-values (-2, 1, 4)
        new_y_readouts = m.VGroup()
        x_left_c = float(ax_c.x_range[0])
        for v_old, y_lab in ((-1.0, "-2"), (0.0, "1"), (1.0, "4")):
            pt_y = ax_c.c2p(x_left_c, v_old)
            tk = m.Line(pt_y + m.LEFT * 0.07, pt_y + m.RIGHT * 0.07, color=mm.NEW_YELLOW, stroke_width=2.0)
            lb = M(y_lab, size=24, color=mm.NEW_YELLOW).next_to(tk, m.LEFT, buff=0.10)
            new_y_readouts.add(tk, lb)

        self.play_line(18, m.Create(grid_c_old), m.Create(ax_c), m.FadeIn(uv_lbls), m.FadeIn(coord_rel), m.FadeIn(coord_badge), frac=0.70, max_dur=2.0)
        self.play_line(19, m.Create(frozen_sin), m.FadeIn(frozen_red_dots), frac=0.75, max_dur=2.2)

        # Line 20: Shift y-axis right by pi/2, then stretch horizontal grid spacing x2
        self.add(passive_grid_c, frozen_sin, frozen_red_dots)
        self.wait_until(self.line(20).start)
        dur20 = max(1.0, (self.line(20).end - self.line(20).start) * 0.84)
        self.play(b_c.animate.set_value(0.5 * math.pi), run_time=dur20 * 0.5)
        self.play(a_c.animate.set_value(2.0), run_time=dur20 * 0.5)

        # Line 21: Shrink vertical grid spacing to 1/3, then shift x-axis down to v = -1/3
        self.wait_until(self.line(21).start)
        dur21 = max(1.0, (self.line(21).end - self.line(21).start) * 0.84)
        self.play(lam_c.animate.set_value(3.0), run_time=dur21 * 0.5)
        self.play(mu_c.animate.set_value(1.0), run_time=dur21 * 0.5)

        # Line 22: Read the 5 frozen red dots directly off the new yellow axes + link to table
        self.play_line(
            22,
            m.FadeIn(new_x_readouts), m.FadeIn(new_y_readouts),
            m.Indicate(frozen_red_dots, color=mm.RESULT_RED),
            m.Indicate(rows, color=mm.NEW_YELLOW),
            frac=0.75, max_dur=2.2,
        )

        # Line 23: Smoothly normalize the new (x, y) grid back to standard ax unit squares
        # carrying curve + 5 red dots directly into the 5 yellow target rings!
        self.wait_until(self.line(23).start)
        self.remove(passive_grid_c, frozen_sin, frozen_red_dots)
        self.play(
            m.FadeOut(grid_c_old), m.FadeOut(ax_c), m.FadeOut(uv_lbls),
            m.FadeOut(new_x_readouts), m.FadeOut(new_y_readouts),
            m.Transform(coord_badge, T("拉回单位长度 → 落回五个圆圈", size=21, color=mm.NEW_YELLOW).move_to([4.35, -2.35, 0.0])),
            run_time=0.55,
        )

        # Clipping viewport matching the left plot area strictly above SAFE_BOTTOM
        vp_xmin = float(ax.c2p(-0.65 * math.pi, 0.0)[0])
        vp_xmax = float(ax.c2p(2.10 * math.pi, 0.0)[0])
        vp_ymin = float(ax.c2p(0.0, -3.15)[1])
        vp_ymax = float(ax.c2p(0.0, 4.70)[1])
        t_norm_c = m.ValueTracker(0.0)

        def _interp_pt(x_val: float, y_val: float, tv: float) -> np.ndarray:
            p_start = ax_c.c2p(2.0 * x_val + 0.5 * math.pi, (y_val - 1.0) / 3.0)
            p_end = ax.c2p(x_val, y_val)
            return (1.0 - tv) * p_start + tv * p_end

        def _norm_grid_c() -> m.VGroup:
            tv = t_norm_c.get_value()
            grp = m.VGroup()
            for xv in [-0.5 * math.pi, -0.25 * math.pi, 0.0, 0.25 * math.pi, 0.5 * math.pi, 0.75 * math.pi, math.pi, 1.5 * math.pi, 2.0 * math.pi]:
                seg = _clip_seg_2d(_interp_pt(xv, -6.0, tv), _interp_pt(xv, 8.0, tv), vp_xmin, vp_xmax, vp_ymin, vp_ymax)
                if seg is not None:
                    is_ax = abs(xv) < 1e-9
                    grp.add(m.Line(seg[0], seg[1], color=mm.NEW_YELLOW if is_ax else mm.SHIFT_TEAL, stroke_width=2.6 if is_ax else 1.2, stroke_opacity=0.95 if is_ax else 0.42))
            for yv in [-3, -2, -1, 0, 1, 2, 3, 4, 5]:
                seg = _clip_seg_2d(_interp_pt(-4.0 * math.pi, float(yv), tv), _interp_pt(4.0 * math.pi, float(yv), tv), vp_xmin, vp_xmax, vp_ymin, vp_ymax)
                if seg is not None:
                    is_ax = yv == 0
                    grp.add(m.Line(seg[0], seg[1], color=mm.NEW_YELLOW if is_ax else mm.SHIFT_TEAL, stroke_width=2.6 if is_ax else 1.2, stroke_opacity=0.95 if is_ax else 0.42))
            return grp

        def _norm_curve_c() -> m.ParametricFunction:
            tv = t_norm_c.get_value()
            col = m.interpolate_color(m.ManimColor(mm.OLD_BLUE), m.ManimColor(mm.NEW_YELLOW), tv)
            return m.ParametricFunction(
                lambda x: _interp_pt(x, 3.0 * math.sin(2.0 * x + 0.5 * math.pi) + 1.0, tv),
                t_range=(-0.55 * math.pi, 2.00 * math.pi, 0.04),
                color=col, stroke_width=3.5,
            )

        def _norm_dots_c() -> m.VGroup:
            tv = t_norm_c.get_value()
            return m.VGroup(*(m.Dot(_interp_pt(px, py, tv), radius=0.085, color=mm.RESULT_RED) for px, py in five_pts))

        nc_grid = m.always_redraw(_norm_grid_c)
        nc_curve = m.always_redraw(_norm_curve_c)
        nc_dots = m.always_redraw(_norm_dots_c)
        self.add(nc_grid, nc_curve, nc_dots, target_rings)
        target_rings.set_stroke(opacity=0.0)
        rem23 = max(1.2, (self.line(23).end - self.now()) * 0.85)
        self.play(t_norm_c.animate.set_value(1.0), target_rings.animate.set_stroke(opacity=1.0), run_time=rem23)
        self.play(m.Indicate(target_rings, color=mm.NEW_YELLOW), run_time=0.45)

        # --- Lines 24-29: 3-point synthesis & sign-off ---
        self.wait_until(self.line(24).start)
        self.remove(nc_grid, nc_curve, nc_dots)
        self.play(
            m.FadeOut(target_rings),
            m.FadeOut(eq_title), m.FadeOut(coord_rel), m.FadeOut(hdr_row), m.FadeOut(hdr_rule), m.FadeOut(rows), m.FadeOut(coord_badge),
            run_time=0.7,
        )

        sum_hdr = T("三句话总结", size=34, color=mm.NEW_YELLOW).move_to([0.0, 2.35, 0.0])
        sum_rule = m.Line(m.LEFT * 3.8, m.RIGHT * 3.8, color=mm.AXIS_COLOR, stroke_width=1.6).move_to([0.0, 1.82, 0.0])
        s1 = M(r"1.\quad \text{标尺提前到达} \;\Longrightarrow\; x = \frac{u - b}{a}", size=30, color=mm.OLD_BLUE).move_to([0.0, 1.00, 0.0])
        s2 = M(r"2.\quad \text{只替换字母 } x \text{；}\; \frac{y - \mu}{\lambda} = f(ax + b) \text{ 横纵对称}", size=28, color=mm.SHIFT_TEAL).move_to([0.0, 0.10, 0.0])
        s3 = T("3.  动点与动坐标系一体两面 · 五点法互相校验", size=28, color=mm.VERT_GREEN).move_to([0.0, -0.80, 0.0])
        outro_line = T("下次遇到复杂解析式，拉起那几条平行数轴。", size=28, color=mm.INK).move_to([0.0, -1.75, 0.0])

        self.play_line(24, m.FadeIn(sum_hdr), m.Create(sum_rule), frac=0.75, max_dur=1.4)
        self.play_line(25, m.FadeIn(s1), frac=0.75, max_dur=2.2)
        self.play_line(26, m.FadeIn(s2), frac=0.75, max_dur=2.2)
        self.play_line(27, m.FadeIn(s3), frac=0.75, max_dur=2.2)
        self.play_line(28, m.FadeIn(outro_line), frac=0.75, max_dur=2.0)
        self.play_line(29, m.Indicate(sum_hdr, color=mm.NEW_YELLOW), frac=0.75, max_dur=1.6)
        self.finish()
