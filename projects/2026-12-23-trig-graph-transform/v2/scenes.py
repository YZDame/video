"""ManimGX 3Blue1Brown visual-first scenes for 《为什么“左加右减”？》 (v2).

Strict Anti-Slide Rule:
- ZERO PowerPoint bullet slides, ZERO rounded boxes, ZERO top-left chapter tags
- Pure #000000 canvas with classic 3B1B palette & serif typography
- Every chapter keeps living geometry/waves/warped grids filling >=70% of the canvas above y > -2.45
- Warped grids in Ch03 & Ch04 use exact Liang-Barsky clipping via math_models.make_clipped_grid_mobject
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_style import *  # noqa: E402,F403
import math_models as mm  # noqa: E402


def _make_ax(
    x_range: tuple[float, float, float],
    y_range: tuple[float, float, float],
    x_length: float,
    y_length: float,
    color: str = mm.AXIS_COLOR,
    stroke_width: float = 2.1,
) -> m.Axes:
    return m.Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=x_length,
        y_length=y_length,
        tips=True,
        axis_config={
            "color": color,
            "stroke_width": stroke_width,
            "include_ticks": True,
            "tick_size": 0.08,
            "tip_width": 0.16,
            "tip_height": 0.16,
        },
    )


def _subtle_bg_grid(
    axes: m.Axes,
    x_vals,
    y_vals,
    color: str = mm.GRID_DARK,
    stroke_width: float = 1.1,
    stroke_opacity: float = 0.72,
) -> m.VGroup:
    x_lo, x_hi = float(axes.x_range[0]), float(axes.x_range[1])
    y_lo, y_hi = float(axes.y_range[0]), float(axes.y_range[1])
    grp = m.VGroup()
    for xv in x_vals:
        grp.add(m.Line(axes.c2p(xv, y_lo), axes.c2p(xv, y_hi), color=color, stroke_width=stroke_width, stroke_opacity=stroke_opacity))
    for yv in y_vals:
        grp.add(m.Line(axes.c2p(x_lo, yv), axes.c2p(x_hi, yv), color=color, stroke_width=stroke_width, stroke_opacity=stroke_opacity))
    return grp


def _transformed_poly(
    pts_2d: list[tuple[float, float]],
    M: np.ndarray,
    origin: np.ndarray,
    scale: float,
    color: str,
    fill_opacity: float = 0.18,
    stroke_width: float = 3.2,
) -> m.Polygon:
    world_pts = []
    for x, y in pts_2d:
        tx, ty = mm.apply_mat_2d(M, (x, y))
        world_pts.append(np.array([origin[0] + scale * tx, origin[1] + scale * ty, 0.0]))
    return m.Polygon(*world_pts, color=color, fill_color=color, fill_opacity=fill_opacity, stroke_width=stroke_width)


def _basis_with_halos(
    M: np.ndarray,
    origin: np.ndarray,
    scale: float,
    stroke_width: float = 5.2,
    label_font_size: float = 30,
) -> m.VGroup:
    """Wrap mm.make_basis_vectors(..., with_labels=True) with borderless #000000 knockout halos."""
    b = mm.make_basis_vectors(M, origin=origin, scale=scale, stroke_width=stroke_width, with_labels=True, label_font_size=label_font_size)
    i_halo = m.BackgroundRectangle(b.i_lbl, color=mm.BG_COLOR, fill_opacity=0.94, buff=0.04, stroke_width=0)
    j_halo = m.BackgroundRectangle(b.j_lbl, color=mm.BG_COLOR, fill_opacity=0.94, buff=0.04, stroke_width=0)
    # Keep arrows first, then halos, then crisp labels on top
    return m.VGroup(b.i_vec, b.j_vec, i_halo, b.i_lbl, j_halo, b.j_lbl)


def _transformed_curve(
    fn_param,
    t_range: tuple[float, float],
    M: np.ndarray,
    origin: np.ndarray,
    scale: float,
    color: str,
    stroke_width: float = 3.6,
) -> m.ParametricFunction:
    def _pt(t: float) -> np.ndarray:
        x, y = fn_param(t)
        tx, ty = mm.apply_mat_2d(M, (x, y))
        return np.array([origin[0] + scale * tx, origin[1] + scale * ty, 0.0])

    return m.ParametricFunction(_pt, t_range=t_range, color=color, stroke_width=stroke_width)


# ===========================================================================
# Chapter 01 — 为什么加反而往左 (18 lines: 0..17, dur 98.73s)
# ===========================================================================
class Ch01Illusion(TimedScene):
    def construct(self) -> None:
        # Full-width living axes with aligned bottom ruler track
        ax_center = np.array([0.0, 0.72, 0.0])
        x_lo, x_hi = -5.0, 5.0
        x_len = 11.4
        unit_s = x_len / (x_hi - x_lo)  # 1.14 world units per math unit

        ax = _make_ax((x_lo, x_hi, 1.0), (-1.45, 1.55, 1.0), x_len, 3.25).move_to(ax_center)
        grid = _subtle_bg_grid(ax, range(-4, 5), [-1.0, 1.0])
        base_sin = ax.plot(lambda x: math.sin(x), x_range=(x_lo + 0.1, x_hi - 0.1), color=mm.OLD_BLUE, stroke_width=2.6, stroke_opacity=0.55)

        # --- Lines 0-3: Live phase sweep y = sin(x + phi) ---
        phi_tr = m.ValueTracker(0.0)
        sweep_wave = m.always_redraw(
            lambda: ax.plot(
                lambda x: math.sin(x + phi_tr.get_value()),
                x_range=(x_lo + 0.1, x_hi - 0.1),
                color=mm.NEW_YELLOW,
                stroke_width=3.8,
            )
        )
        peak_dot = m.always_redraw(
            lambda: m.Dot(ax.c2p(0.5 * math.pi - phi_tr.get_value(), 1.0), radius=0.095, color=mm.NEW_YELLOW)
        )
        eq_live = m.always_redraw(
            lambda: M(rf"\varphi = {phi_tr.get_value():+.2f}", size=32, color=mm.NEW_YELLOW).move_to([4.55, 2.95, 0.0])
        )
        title_eq = M(r"y = \sin(x + \varphi)", size=36, color=mm.INK_BRIGHT).move_to([-4.25, 2.95, 0.0])

        arr_left = m.Arrow(ax.c2p(0.5 * math.pi, 1.28), ax.c2p(0.0, 1.28), buff=0.06, color=mm.SHIFT_TEAL, stroke_width=3.4, tip_length=0.20)
        arr_right = m.Arrow(ax.c2p(0.5 * math.pi, 1.28), ax.c2p(math.pi, 1.28), buff=0.06, color=mm.SCALE_ORANGE, stroke_width=3.4, tip_length=0.20)

        self.play_line(0, m.Create(grid), m.Create(ax), m.Create(base_sin), m.FadeIn(title_eq), frac=0.75, max_dur=2.2)
        self.add(sweep_wave, peak_dot, eq_live)
        self.play_line(1, phi_tr.animate.set_value(0.5 * math.pi), m.Create(arr_left), frac=0.78, max_dur=2.9)
        self.play_line(2, m.FadeOut(arr_left), phi_tr.animate.set_value(-0.5 * math.pi), m.Create(arr_right), frac=0.80, max_dur=2.3)
        self.play_line(3, m.FadeOut(arr_right), phi_tr.animate.set_value(0.0), frac=0.70, max_dur=2.4)

        # --- Lines 4-9: Vertical laser height-lookup scanner + sliding teal ruler t = x + 1 ---
        self.wait_until(self.line(4).start)
        self.remove(sweep_wave, peak_dot, eq_live)
        self.play(m.FadeOut(title_eq), run_time=0.45)

        b_tr = m.ValueTracker(0.0)
        scan_x = m.ValueTracker(-1.0)
        ruler_y = -1.55

        eq_ruler_b = M(r"t = x + 1", size=34, color=mm.SHIFT_TEAL).move_to([4.55, 2.95, 0.0])
        base_pin = m.Dot(ax.c2p(-1.0, 0.0), radius=0.095, color=mm.NEW_YELLOW)
        pin_lbl = M(r"x = -1", size=28, color=mm.NEW_YELLOW).move_to([-4.65, 2.95, 0.0])

        teal_ruler = m.always_redraw(
            lambda: mm.make_ruler_strip(
                ruler_y, x_center=0.0, half_span=5.55, unit_scale=unit_s,
                a=1.0, b=b_tr.get_value(), label_tex=r"t",
                line_color=mm.SHIFT_TEAL, label_color=mm.SHIFT_TEAL,
                values=(-4, -3, -2, -1, 0, 1, 2, 3, 4), font_size=26, label_font_size=34,
                zero_color=mm.NEW_YELLOW, label_x_shift=0.0,
            )
        )

        self.play_line(4, m.GrowFromCenter(base_pin), m.FadeIn(pin_lbl), frac=0.70, max_dur=1.6)
        self.add(teal_ruler)
        self.play_line(5, b_tr.animate.set_value(1.0), m.FadeIn(eq_ruler_b), frac=0.78, max_dur=2.6)

        # Line 6: spotlight t = 0 right beneath x = -1
        t0_ring = m.Circle(radius=0.11, color=mm.NEW_YELLOW, stroke_width=3.2).move_to(np.array([-1.0 * unit_s, ruler_y, 0.0]))
        v_link = m.DashedLine(np.array([-1.0 * unit_s, ruler_y + 0.11, 0.0]), ax.c2p(-1.0, 0.0), color=mm.NEW_YELLOW, stroke_width=2.4, dash_length=0.08)
        self.play_line(6, m.Create(v_link), m.Create(t0_ring), frac=0.75, max_dur=2.0)

        # Line 7: laser probe fetches from u = 0 back to x = -1
        probe_beam_0 = m.Arrow(ax.c2p(0.0, 0.0), ax.c2p(-1.0, 0.0), buff=0.09, color=mm.NEW_YELLOW, stroke_width=3.6, tip_length=0.20)
        u0_dot = m.Dot(ax.c2p(0.0, 0.0), radius=0.095, color=mm.OLD_BLUE)
        self.play_line(7, m.GrowFromCenter(u0_dot), m.Create(probe_beam_0), frac=0.75, max_dur=2.0)

        # Line 8: glide scanner to x = 0 -> ruler reads t = 1 -> tall laser fetch from u = 1 to x = 0
        self.wait_until(self.line(8).start)
        self.play(m.FadeOut(t0_ring), m.FadeOut(v_link), m.FadeOut(probe_beam_0), m.FadeOut(u0_dot), m.FadeOut(base_pin), m.FadeOut(pin_lbl), run_time=0.45)

        pin_0_lbl = M(r"x = 0 \Rightarrow t = 1", size=28, color=mm.NEW_YELLOW).move_to([-4.05, 2.95, 0.0])
        v_scan = m.DashedLine(np.array([0.0, ruler_y + 0.18, 0.0]), ax.c2p(0.0, math.sin(1.0)), color=mm.SHIFT_TEAL, stroke_width=2.4, dash_length=0.08)
        u1_v = m.DashedLine(ax.c2p(1.0, 0.0), ax.c2p(1.0, math.sin(1.0)), color=mm.OLD_BLUE, stroke_width=2.4, dash_length=0.08)
        u1_dot = m.Dot(ax.c2p(1.0, math.sin(1.0)), radius=0.095, color=mm.OLD_BLUE)
        fetch_1 = m.Arrow(ax.c2p(1.0, math.sin(1.0)), ax.c2p(0.0, math.sin(1.0)), buff=0.08, color=mm.NEW_YELLOW, stroke_width=3.8, tip_length=0.20)
        land_0 = m.Dot(ax.c2p(0.0, math.sin(1.0)), radius=0.10, color=mm.NEW_YELLOW)
        self.play(m.FadeIn(pin_0_lbl), m.Create(v_scan), m.Create(u1_v), m.GrowFromCenter(u1_dot), run_time=1.4)
        self.play(m.Create(fetch_1), m.GrowFromCenter(land_0), run_time=1.5)

        # Line 9: 15 simultaneous yellow arrows pulling the whole wave left by 1
        self.wait_until(self.line(9).start)
        self.play(m.FadeOut(v_scan), m.FadeOut(u1_v), m.FadeOut(u1_dot), m.FadeOut(fetch_1), m.FadeOut(land_0), m.FadeOut(pin_0_lbl), run_time=0.4)

        us_arr = np.linspace(-3.4, 4.4, 15)
        pull_arrows = m.VGroup(*(
            m.Arrow(
                ax.c2p(float(u), math.sin(float(u))),
                ax.c2p(float(u) - 1.0, math.sin(float(u))),
                buff=0.04, color=mm.NEW_YELLOW, stroke_width=2.5, tip_length=0.16,
            )
            for u in us_arr
        ))
        pull_tr = m.ValueTracker(0.0)
        pulled_wave = m.always_redraw(
            lambda: ax.plot(
                lambda x: math.sin(x + pull_tr.get_value()),
                x_range=(x_lo + 0.1, x_hi - 0.1),
                color=mm.NEW_YELLOW,
                stroke_width=3.8,
            )
        )
        self.add(pulled_wave)
        self.play(m.Create(pull_arrows), pull_tr.animate.set_value(1.0), run_time=2.8)

        # --- Lines 10-13: Orange scaling ruler u = ax (a: 1 -> 2 -> 0.5 -> -1) ---
        self.wait_until(self.line(10).start)
        self.remove(teal_ruler, pulled_wave)
        self.play(m.FadeOut(pull_arrows), m.FadeOut(eq_ruler_b), run_time=0.45)

        a_tr = m.ValueTracker(1.0)
        eq_ruler_a = M(r"u = a x", size=34, color=mm.SCALE_ORANGE).move_to([4.55, 2.95, 0.0])
        a_read = m.always_redraw(
            lambda: M(rf"a = {a_tr.get_value():.2f}", size=32, color=mm.SCALE_ORANGE).move_to([-4.45, 2.95, 0.0])
        )
        orange_ruler = m.always_redraw(
            lambda: mm.make_ruler_strip(
                ruler_y, x_center=0.0, half_span=5.55, unit_scale=unit_s,
                a=a_tr.get_value(), b=0.0, label_tex=r"u",
                line_color=mm.SCALE_ORANGE, label_color=mm.SCALE_ORANGE,
                values=(-4, -3, -2, -1, 0, 1, 2, 3, 4), font_size=26, label_font_size=34,
                zero_color=mm.NEW_YELLOW, label_x_shift=0.0,
            )
        )
        scaled_wave = m.always_redraw(
            lambda: ax.plot(
                lambda x: math.sin(a_tr.get_value() * x),
                x_range=(x_lo + 0.1, x_hi - 0.1),
                color=mm.SCALE_ORANGE,
                stroke_width=3.8,
            )
        )
        self.add(orange_ruler, scaled_wave, a_read)
        self.play_line(10, m.FadeIn(eq_ruler_a), frac=0.70, max_dur=1.4)
        self.play_line(11, a_tr.animate.set_value(2.0), frac=0.75, max_dur=2.8)
        self.play_line(12, a_tr.animate.set_value(0.5), frac=0.75, max_dur=2.8)

        # Flip sign smoothly to a = -1 without dividing by 0 inside ruler
        self.wait_until(self.line(13).start)
        self.remove(orange_ruler, scaled_wave, a_read)
        flip_tr = m.ValueTracker(0.5)
        flip_wave = m.always_redraw(
            lambda: ax.plot(
                lambda x: math.sin(flip_tr.get_value() * x),
                x_range=(x_lo + 0.1, x_hi - 0.1),
                color=mm.PURPLE_3B1B,
                stroke_width=3.8,
            )
        )
        neg_ruler = mm.make_ruler_strip(
            ruler_y, x_center=0.0, half_span=5.55, unit_scale=unit_s,
            a=-1.0, b=0.0, label_tex=r"u",
            line_color=mm.PURPLE_3B1B, label_color=mm.PURPLE_3B1B,
            values=(-4, -3, -2, -1, 0, 1, 2, 3, 4), font_size=26, label_font_size=34,
            zero_color=mm.NEW_YELLOW, label_x_shift=0.0,
        )
        a_neg_lbl = M(r"a = -1", size=32, color=mm.PURPLE_3B1B).move_to([-4.45, 2.95, 0.0])
        self.add(flip_wave)
        self.play(flip_tr.animate.set_value(-1.0), m.FadeIn(neg_ruler), m.FadeIn(a_neg_lbl), run_time=2.8)

        # --- Lines 14-17: One-line distillation anchored over live bottom ruler ---
        self.wait_until(self.line(14).start)
        self.remove(flip_wave)
        self.play(
            m.FadeOut(grid), m.FadeOut(ax), m.FadeOut(base_sin),
            m.FadeOut(eq_ruler_a), m.FadeOut(a_neg_lbl),
            run_time=0.65,
        )

        eq_law = M(r"u = a x + b \quad\Longleftrightarrow\quad x = \frac{u - b}{a}", size=52, color=mm.INK_BRIGHT).move_to([0.0, 0.90, 0.0])
        sub_l = T("决定探针去哪里取样", size=28, color=mm.OLD_BLUE).move_to([-2.85, -0.35, 0.0])
        sub_r = T("决定图象站在哪里", size=28, color=mm.NEW_YELLOW).move_to([2.85, -0.35, 0.0])

        self.play_line(14, m.Write(eq_law), frac=0.75, max_dur=2.2)
        self.play_line(15, m.Indicate(eq_law, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.8)
        self.play_line(16, m.FadeIn(sub_l), frac=0.75, max_dur=1.5)
        self.play_line(17, m.FadeIn(sub_r), frac=0.75, max_dur=1.8)
        self.finish()


# ===========================================================================
# Chapter 02 — 先移还是先缩 (15 lines: 0..14, dur 85.83s)
# ===========================================================================
class Ch02Order(TimedScene):
    def construct(self) -> None:
        # --- Lines 0-4: Live wave collision on y = sin(2x + pi/2) ---
        ax = _make_ax((-math.pi, 1.8 * math.pi, math.pi / 4.0), (-1.45, 1.55, 1.0), 11.4, 3.85).move_to([0.0, 0.25, 0.0])
        grid = _subtle_bg_grid(ax, [-math.pi, -0.5 * math.pi, 0.5 * math.pi, math.pi, 1.5 * math.pi], [-1.0, 1.0])
        target_dash = m.DashedVMobject(
            ax.plot(lambda x: math.sin(2.0 * x + 0.5 * math.pi), x_range=(-math.pi + 0.08, 1.72 * math.pi), color=mm.RESULT_RED, stroke_width=3.6),
            num_dashes=72,
        )
        tgt_lbl = M(r"y = \sin\!\left(2x + \frac{\pi}{2}\right)", size=32, color=mm.RESULT_RED).move_to([4.05, 2.85, 0.0])

        omg_tr = m.ValueTracker(1.0)
        sh_tr = m.ValueTracker(0.0)
        live_wave = m.always_redraw(
            lambda: ax.plot(
                lambda x: math.sin(omg_tr.get_value() * (x + sh_tr.get_value())),
                x_range=(-math.pi + 0.08, 1.72 * math.pi),
                color=mm.NEW_YELLOW,
                stroke_width=3.8,
            )
        )
        badge_l = T("先横压 1/2，再左移 π/2", size=28, color=mm.RESULT_RED).move_to([-3.85, 2.85, 0.0])

        self.play_line(0, m.Create(grid), m.Create(ax), m.Create(target_dash), m.FadeIn(tgt_lbl), frac=0.75, max_dur=2.4)
        self.add(live_wave)
        self.play(omg_tr.animate.set_value(2.0), run_time=1.3)
        self.play_line(1, m.FadeIn(badge_l), sh_tr.animate.set_value(0.5 * math.pi), frac=0.70, max_dur=2.6)

        miss_tag = T("错开", size=30, color=mm.RESULT_RED).move_to([-0.3, -1.95, 0.0])
        self.play(m.FadeIn(miss_tag), run_time=0.6)

        # Rewind and snap to pi/4!
        badge_ok = T("先横压 1/2，再左移 π/4", size=28, color=mm.VERT_GREEN).move_to([-3.85, 2.85, 0.0])
        snap_tag = T("完全重合", size=30, color=mm.VERT_GREEN).move_to([-0.3, -1.95, 0.0])
        self.play_line(2, m.Transform(badge_l, badge_ok), m.FadeOut(miss_tag), sh_tr.animate.set_value(0.25 * math.pi), frac=0.80, max_dur=2.6)
        self.play_line(3, m.FadeIn(snap_tag), m.Indicate(target_dash, color=mm.VERT_GREEN), frac=0.70, max_dur=1.8)
        self.play_line(4, m.Indicate(tgt_lbl, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.6)

        # --- Lines 5-9: Dual-panel synchronized proof (Images 2 & 3 fused!) ---
        self.wait_until(self.line(5).start)
        self.remove(live_wave)
        self.play(
            m.FadeOut(grid), m.FadeOut(ax), m.FadeOut(target_dash),
            m.FadeOut(tgt_lbl), m.FadeOut(badge_l), m.FadeOut(snap_tag),
            run_time=0.6,
        )

        ax_l = _make_ax((-2.45, 0.75, 1.0), (-0.3, 1.45, 1.0), 5.2, 2.75).move_to([-3.35, 0.95, 0.0])
        ax_r = _make_ax((-2.45, 0.75, 1.0), (-0.3, 1.45, 1.0), 5.2, 2.75).move_to([3.35, 0.95, 0.0])
        gl = _subtle_bg_grid(ax_l, [-2.0, -1.5, -1.0, -0.5, 0.5], [0.5, 1.0])
        gr = _subtle_bg_grid(ax_r, [-2.0, -1.5, -1.0, -0.5, 0.5], [0.5, 1.0])

        base_pts = [(-1.0, 0.0), (0.0, 1.0)]
        pa_mid, pa_end = mm.segment_transform_path_a(base_pts, a=2.0, b=1.0)
        pb_mid, pb_end = mm.segment_transform_path_b(base_pts, a=2.0, b=1.0)

        def _seg(ax_o, pts, col, w=3.8, dashed=False):
            p0, p1 = ax_o.c2p(*pts[0]), ax_o.c2p(*pts[1])
            return m.DashedLine(p0, p1, dash_length=0.08, color=col, stroke_width=w) if dashed else m.Line(p0, p1, color=col, stroke_width=w)

        seg_lb = _seg(ax_l, base_pts, mm.INK_BRIGHT, 3.2)
        seg_rb = _seg(ax_r, base_pts, mm.INK_BRIGHT, 3.2)
        seg_lm = _seg(ax_l, pa_mid, mm.SHIFT_TEAL, 3.0, dashed=True)
        seg_le = _seg(ax_l, pa_end, mm.RESULT_RED, 4.4)
        seg_rm = _seg(ax_r, pb_mid, mm.SCALE_ORANGE, 3.0, dashed=True)
        seg_re = _seg(ax_r, pb_end, mm.RESULT_RED, 4.4)

        tl = M(r"f(2x + 1)", size=30, color=mm.RESULT_RED).move_to([-3.35, 2.85, 0.0])
        tr = M(r"f\!\left[2\!\left(x + \frac{1}{2}\right)\right]", size=28, color=mm.RESULT_RED).move_to([3.35, 2.85, 0.0])

        # Mini aligned rulers directly under each panel clipped cleanly to panel width
        us_l = 5.2 / (0.75 - (-2.45))  # 1.625
        xc_l = ax_l.c2p(0.0, 0.0)[0]
        xc_r = ax_r.c2p(0.0, 0.0)[0]

        def _panel_ruler(y_p, xc_o, ax_o, a, b, tex, col, vals, zero_col=None):
            x_left = float(ax_o.get_left()[0])
            x_right = float(ax_o.get_right()[0]) - 0.25
            r = mm.make_ruler_strip(
                y_p, x_center=xc_o, half_span=2.8, unit_scale=us_l,
                a=a, b=b, label_tex=tex, line_color=col, label_color=col,
                values=vals, font_size=22, label_font_size=34,
                zero_color=zero_col or col, label_x_shift=0.0,
            )
            r.arrow.put_start_and_end_on(np.array([x_left, y_p, 0.0]), np.array([x_right, y_p, 0.0]))
            r.rhs_label.next_to(r.arrow.get_end(), m.RIGHT, buff=0.14)
            return r

        rl_1 = _panel_ruler(-0.98, xc_l, ax_l, 1.0, 1.0, r"t", mm.SHIFT_TEAL, (0, 1))
        rl_2 = _panel_ruler(-1.72, xc_l, ax_l, 2.0, 1.0, r"s", mm.RESULT_RED, (0, 1), zero_col=mm.NEW_YELLOW)
        rr_1 = _panel_ruler(-0.98, xc_r, ax_r, 2.0, 0.0, r"u", mm.SCALE_ORANGE, (-2, 0))
        rr_2 = _panel_ruler(-1.72, xc_r, ax_r, 2.0, 1.0, r"v", mm.RESULT_RED, (0, 1), zero_col=mm.NEW_YELLOW)

        align_l = m.DashedLine(np.array([ax_l.c2p(-0.5, 0.0)[0], -1.62, 0.0]), np.array([ax_l.c2p(-0.5, 0.0)[0], 2.25, 0.0]), color=mm.NEW_YELLOW, stroke_width=2.2, dash_length=0.09)
        align_r = m.DashedLine(np.array([ax_r.c2p(-0.5, 0.0)[0], -1.62, 0.0]), np.array([ax_r.c2p(-0.5, 0.0)[0], 2.25, 0.0]), color=mm.NEW_YELLOW, stroke_width=2.2, dash_length=0.09)
        lbl_half_l = M(r"x = -\frac{1}{2}", size=24, color=mm.NEW_YELLOW).next_to(rl_2.zero_dot, m.LEFT, buff=0.35).shift(m.DOWN * 0.52)
        lbl_half_r = M(r"x = -\frac{1}{2}", size=24, color=mm.NEW_YELLOW).next_to(rr_2.zero_dot, m.LEFT, buff=0.35).shift(m.DOWN * 0.52)

        self.play_line(5, m.Create(gl), m.Create(ax_l), m.Create(seg_lb), m.Create(gr), m.Create(ax_r), m.Create(seg_rb), frac=0.75, max_dur=2.2)
        self.play_line(6, m.FadeIn(tl), m.FadeIn(rl_1), m.Create(seg_lm), m.FadeIn(rl_2), m.Create(seg_le), frac=0.80, max_dur=2.8)
        self.play_line(7, m.FadeIn(tr), m.FadeIn(rr_1), m.Create(seg_rm), m.FadeIn(rr_2), m.Create(seg_re), frac=0.80, max_dur=2.8)
        self.play_line(8, m.Create(align_l), m.Create(align_r), m.FadeIn(lbl_half_l), m.FadeIn(lbl_half_r), frac=0.75, max_dur=1.8)
        self.play_line(9, m.Indicate(seg_le, color=mm.NEW_YELLOW), m.Indicate(seg_re, color=mm.NEW_YELLOW), frac=0.75, max_dur=2.0)

        # --- Lines 10-14: Bidirectional flipping arrow chain ---
        self.wait_until(self.line(10).start)
        self.play(
            m.FadeOut(gl), m.FadeOut(ax_l), m.FadeOut(seg_lb), m.FadeOut(seg_lm), m.FadeOut(seg_le),
            m.FadeOut(gr), m.FadeOut(ax_r), m.FadeOut(seg_rb), m.FadeOut(seg_rm), m.FadeOut(seg_re),
            m.FadeOut(tl), m.FadeOut(tr), m.FadeOut(rl_1), m.FadeOut(rl_2), m.FadeOut(rr_1), m.FadeOut(rr_2),
            m.FadeOut(align_l), m.FadeOut(align_r), m.FadeOut(lbl_half_l), m.FadeOut(lbl_half_r),
            run_time=0.6,
        )

        fwd_chain = m.VGroup(
            M("x", size=44, color=mm.OLD_BLUE),
            m.Arrow(m.LEFT * 0.7, m.RIGHT * 0.7, buff=0.05, color=mm.SCALE_ORANGE, stroke_width=3.6, tip_length=0.22),
            M("2x", size=44, color=mm.OLD_BLUE),
            m.Arrow(m.LEFT * 0.7, m.RIGHT * 0.7, buff=0.05, color=mm.SHIFT_TEAL, stroke_width=3.6, tip_length=0.22),
            M("2x+1 = u", size=44, color=mm.OLD_BLUE),
        ).arrange(m.RIGHT, buff=0.32).move_to([0.0, 0.95, 0.0])
        fwd_t1 = M(r"\times 2", size=28, color=mm.SCALE_ORANGE).next_to(fwd_chain[1], m.UP, buff=0.12)
        fwd_t2 = M(r"+ 1", size=28, color=mm.SHIFT_TEAL).next_to(fwd_chain[3], m.UP, buff=0.12)

        inv_chain = m.VGroup(
            M(r"x = \frac{u-1}{2}", size=44, color=mm.NEW_YELLOW),
            m.Arrow(m.RIGHT * 0.7, m.LEFT * 0.7, buff=0.05, color=mm.SCALE_ORANGE, stroke_width=3.6, tip_length=0.22),
            M("u-1", size=44, color=mm.NEW_YELLOW),
            m.Arrow(m.RIGHT * 0.7, m.LEFT * 0.7, buff=0.05, color=mm.SHIFT_TEAL, stroke_width=3.6, tip_length=0.22),
            M("u", size=44, color=mm.NEW_YELLOW),
        ).arrange(m.RIGHT, buff=0.32).move_to([0.0, -0.75, 0.0])
        inv_t1 = T("再横压 1/2", size=24, color=mm.SCALE_ORANGE).next_to(inv_chain[1], m.DOWN, buff=0.14)
        inv_t2 = T("先左移 1", size=24, color=mm.SHIFT_TEAL).next_to(inv_chain[3], m.DOWN, buff=0.14)

        self.play_line(10, m.FadeIn(fwd_chain[0]), frac=0.70, max_dur=1.0)
        self.play_line(11, m.Create(fwd_chain[1]), m.FadeIn(fwd_t1), m.FadeIn(fwd_chain[2]), m.Create(fwd_chain[3]), m.FadeIn(fwd_t2), m.FadeIn(fwd_chain[4]), frac=0.80, max_dur=2.4)
        self.play_line(12, m.FadeIn(inv_chain[4]), m.Create(inv_chain[3]), m.FadeIn(inv_t2), m.FadeIn(inv_chain[2]), m.Create(inv_chain[1]), m.FadeIn(inv_t1), m.FadeIn(inv_chain[0]), frac=0.80, max_dur=2.4)
        self.play_line(13, m.Indicate(inv_t2, color=mm.SHIFT_TEAL), m.Indicate(inv_t1, color=mm.SCALE_ORANGE), frac=0.75, max_dur=1.8)
        self.play_line(14, m.Indicate(inv_chain[0], color=mm.NEW_YELLOW), frac=0.70, max_dur=1.6)
        self.finish()


# ===========================================================================
# Chapter 03 — 其实曲线没动过 (15 lines: 0..14, dur 78.20s)
# ===========================================================================
class Ch03Camera(TimedScene):
    def construct(self) -> None:
        # Clean cinema-framed clipped viewport leaving pure black header & footer bands
        box = (-6.4, -1.62, 6.4, 2.38)
        origin_2d = (-1.15, -0.02)
        origin = np.array([origin_2d[0], origin_2d[1], 0.0])
        sc = 0.54

        bg_grid = mm.make_clipped_grid_mobject(
            np.eye(2), shift=(0.0, 0.0), origin=origin_2d, scale=sc,
            x_vals=range(-10, 14), y_vals=range(-4, 6), box=box,
            line_color=mm.GRID_DARK, axis_color=mm.AXIS_COLOR, line_opacity=0.65, axis_opacity=0.45,
        )

        # --- Lines 0-4: Animated symbol fly-across above a gentle living sine wave ---
        sym_wave = m.ParametricFunction(
            lambda u: np.array([origin[0] + sc * u, -1.45 + 0.38 * math.sin(u), 0.0]),
            t_range=(-8.5, 13.0), color=mm.OLD_BLUE, stroke_width=3.2, stroke_opacity=0.75,
        )
        eq_p1 = M(r"y = \lambda f(a x + b) + \mu", size=54, color=mm.INK_BRIGHT).move_to([0.0, 1.35, 0.0])
        eq_p2 = M(r"y - \mu = \lambda f(a x + b)", size=54, color=mm.INK_BRIGHT).move_to([0.0, 1.35, 0.0])
        eq_p3 = M(r"\frac{y - \mu}{\lambda} = f(a x + b)", size=58, color=mm.NEW_YELLOW).move_to([0.0, 1.35, 0.0])

        lbl_y = T("纵向反解", size=28, color=mm.VERT_GREEN).move_to([-2.45, -0.05, 0.0])
        lbl_x = T("横向反解", size=28, color=mm.SHIFT_TEAL).move_to([2.45, -0.05, 0.0])
        sym_eq = M(r"\Longleftrightarrow", size=38, color=mm.MUTED).move_to([0.0, -0.05, 0.0])

        self.play_line(0, m.Create(sym_wave), m.Write(eq_p1), frac=0.75, max_dur=2.0)
        self.play_line(1, m.ReplacementTransform(eq_p1, eq_p2), frac=0.75, max_dur=1.8)
        self.play_line(2, m.ReplacementTransform(eq_p2, eq_p3), frac=0.75, max_dur=2.0)
        self.play_line(3, m.FadeIn(lbl_y), m.FadeIn(lbl_x), m.FadeIn(sym_eq), frac=0.75, max_dur=1.8)
        self.play_line(4, m.Indicate(eq_p3, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.5)

        # --- Lines 5-14: Train-window Active vs Passive grid revelation ---
        self.wait_until(self.line(5).start)
        self.play(m.FadeOut(eq_p3), m.FadeOut(lbl_y), m.FadeOut(lbl_x), m.FadeOut(sym_eq), m.FadeOut(sym_wave), m.FadeIn(bg_grid), run_time=0.6)

        old_wave = m.ParametricFunction(
            lambda u: np.array([origin[0] + sc * u, origin[1] + sc * math.sin(u), 0.0]),
            t_range=(-8.8, 12.8), color=mm.OLD_BLUE, stroke_width=3.8,
        )
        eq_demo = M(r"y = 3\sin\!\left(2x + \frac{\pi}{2}\right) + 1", size=32, color=mm.NEW_YELLOW).move_to([3.55, 2.95, 0.0])
        mode_lbl = T("动点视角：网格不动，曲线变形", size=26, color=mm.NEW_YELLOW).move_to([-3.65, 2.95, 0.0])

        act_tr = m.ValueTracker(0.0)
        act_wave = m.always_redraw(
            lambda: m.ParametricFunction(
                lambda x: np.array([
                    origin[0] + sc * x,
                    origin[1] + sc * ((1.0 + 2.0 * act_tr.get_value()) * math.sin((1.0 + act_tr.get_value()) * x + 0.5 * math.pi * act_tr.get_value()) + act_tr.get_value()),
                    0.0,
                ]),
                t_range=(-8.8, 12.8), color=mm.NEW_YELLOW, stroke_width=3.6,
            )
        )
        self.play_line(5, m.Create(old_wave), m.FadeIn(eq_demo), frac=0.75, max_dur=2.2)
        self.add(act_wave)
        self.play_line(6, m.FadeIn(mode_lbl), act_tr.animate.set_value(1.0), frac=0.80, max_dur=2.8)

        # Switch to PASSIVE: freeze v = sin u in OLD_BLUE, move/stretch new coordinate grid!
        self.wait_until(self.line(7).start)
        self.remove(act_wave)
        mode_pas = T("动坐标系：曲线冻住，网格滑动", size=26, color=mm.SHIFT_TEAL).move_to([-3.65, 2.95, 0.0])
        self.play(m.Transform(mode_lbl, mode_pas), old_wave.animate.set_stroke(width=4.6), bg_grid.animate.set_opacity(0.22), run_time=0.8)

        # Relations: u = a*x + b, v = (y - mu)/lam -> new grid p_old = diag(a, 1/lam) @ p_new + (b, -mu/lam)
        a_tr = m.ValueTracker(1.0)
        b_tr = m.ValueTracker(0.0)
        ly_tr = m.ValueTracker(1.0)   # 1/lambda
        sy_tr = m.ValueTracker(0.0)   # -mu/lambda

        new_grid = m.always_redraw(
            lambda: mm.make_clipped_grid_mobject(
                np.array([[a_tr.get_value(), 0.0], [0.0, ly_tr.get_value()]]),
                shift=(b_tr.get_value(), sy_tr.get_value()),
                origin=origin_2d, scale=sc,
                x_vals=range(-5, 6), y_vals=range(-6, 10), box=box,
                line_color=mm.SHIFT_TEAL, axis_color=mm.NEW_YELLOW,
                line_width=1.45, axis_width=2.8, line_opacity=0.52, axis_opacity=0.95,
            )
        )
        self.add(new_grid, old_wave)
        self.play_line(8, m.Indicate(mode_lbl, color=mm.SHIFT_TEAL), frac=0.70, max_dur=1.2)
        self.play_line(9, b_tr.animate.set_value(0.5 * math.pi), a_tr.animate.set_value(2.0), frac=0.80, max_dur=3.0)
        self.play_line(10, sy_tr.animate.set_value(-1.0 / 3.0), ly_tr.animate.set_value(1.0 / 3.0), frac=0.80, max_dur=3.0)

        # Read 3 exact key points straight off the frozen blue curve & warped grid!
        key_uv_lbls = [
            (0.0, 0.0, r"\left(-\frac{\pi}{4},\, 1\right)"),
            (0.5 * math.pi, 1.0, r"(0,\, 4)"),
            (1.5 * math.pi, -1.0, r"\left(\frac{\pi}{2},\, -2\right)"),
        ]
        k_dots = m.VGroup()
        k_lbls = m.VGroup()
        for idx, (u, v, tex) in enumerate(key_uv_lbls):
            pt = np.array([origin[0] + sc * u, origin[1] + sc * v, 0.0])
            k_dots.add(m.Dot(pt, radius=0.105, color=mm.NEW_YELLOW))
            offset = m.DL if idx == 0 else m.UR if idx == 1 else m.DR
            lbl = M(tex, size=24, color=mm.NEW_YELLOW).next_to(pt, offset, buff=0.16)
            # Pure #000000 borderless knockout halo so dense teal grid lines never slice digits
            halo = m.BackgroundRectangle(lbl, color=mm.BG_COLOR, fill_opacity=0.96, buff=0.05, stroke_width=0)
            k_lbls.add(m.VGroup(halo, lbl))

        self.play_line(11, m.FadeIn(k_dots), m.FadeIn(k_lbls), frac=0.75, max_dur=2.6)
        self.play_line(12, m.Indicate(k_dots, color=mm.VERT_GREEN), frac=0.75, max_dur=1.8)

        # Train intuition arrows (cleanly inside bottom pure black footer band)
        tr_r = m.Arrow(np.array([-2.3, -2.08, 0.0]), np.array([-0.25, -2.08, 0.0]), buff=0.0, color=mm.SHIFT_TEAL, stroke_width=3.2, tip_length=0.20)
        tr_r_l = T("网格右滑 +b、拉宽 a", size=22, color=mm.SHIFT_TEAL).next_to(tr_r, m.LEFT, buff=0.14)
        tr_l = m.Arrow(np.array([2.3, -2.08, 0.0]), np.array([0.25, -2.08, 0.0]), buff=0.0, color=mm.NEW_YELLOW, stroke_width=3.2, tip_length=0.20)
        tr_l_l = T("曲线左滑、变窄", size=22, color=mm.NEW_YELLOW).next_to(tr_l, m.RIGHT, buff=0.14)

        self.play_line(13, m.Create(tr_r), m.FadeIn(tr_r_l), frac=0.75, max_dur=1.5)
        self.play_line(14, m.Create(tr_l), m.FadeIn(tr_l_l), frac=0.75, max_dur=2.2)
        self.finish()


# ===========================================================================
# Chapter 04 — 升华：线性代数与逆矩阵 (19 lines: 0..18, dur 107.13s)
# ===========================================================================
class Ch04LinearAlgebra(TimedScene):
    def construct(self) -> None:
        box = (-6.4, -1.48, 6.4, 2.15)
        origin_2d = (-0.55, 0.34)
        origin = np.array([origin_2d[0], origin_2d[1], 0.0])
        sc = 0.78

        bg_grid = mm.make_clipped_grid_mobject(
            np.eye(2), shift=(0.0, 0.0), origin=origin_2d, scale=sc,
            x_vals=range(-7, 9), y_vals=range(-4, 5), box=box,
            line_color=mm.GRID_DARK, axis_color=mm.AXIS_COLOR, line_opacity=0.70, axis_opacity=0.45,
        )

        # --- Lines 0-5: Diagonal scaling matrix M = diag(2, 1/3) & M^-1 = diag(1/2, 3) ---
        mat_s = m.ValueTracker(0.0)
        inv_s = m.ValueTracker(0.0)

        def _cur_diag():
            s = mat_s.get_value()
            return np.array([[1.0 + s * (2.0 - 1.0), 0.0], [0.0, 1.0 + s * (1.0 / 3.0 - 1.0)]])

        def _cur_inv_diag():
            s = inv_s.get_value()
            return np.array([[1.0 + s * (0.5 - 1.0), 0.0], [0.0, 1.0 + s * (3.0 - 1.0)]])

        warped_diag = m.always_redraw(
            lambda: mm.make_clipped_grid_mobject(
                _cur_diag(), shift=(0.0, 0.0), origin=origin_2d, scale=sc,
                x_vals=range(-5, 6), y_vals=range(-7, 8), box=box,
                line_color=mm.OLD_BLUE, axis_color=mm.INK_BRIGHT, line_opacity=0.48, axis_opacity=0.85,
            )
        )
        # Keep basis vectors clean with attached haloed î/ĵ labels right on the origin arrows
        basis_diag = m.always_redraw(lambda: _basis_with_halos(_cur_diag(), origin=origin, scale=sc, stroke_width=5.2))
        wave_diag = m.always_redraw(
            lambda: _transformed_curve(
                lambda t: (t, 0.56 * math.sin(t)), (-5.2, 5.2),
                _cur_inv_diag(), origin=origin, scale=sc, color=mm.NEW_YELLOW, stroke_width=3.8,
            )
        )
        m_lbl = M(r"M = \begin{pmatrix} 2 & 0 \\ 0 & 1/3 \end{pmatrix}", size=28, color=mm.OLD_BLUE).move_to([4.15, 2.86, 0.0])
        mi_lbl = M(r"M^{-1} = \begin{pmatrix} 1/2 & 0 \\ 0 & 3 \end{pmatrix}", size=28, color=mm.NEW_YELLOW).move_to([4.15, 2.86, 0.0])

        self.add(bg_grid)
        self.play_line(0, m.FadeIn(warped_diag), frac=0.75, max_dur=1.8)
        self.add(wave_diag)
        self.play_line(1, m.FadeIn(m_lbl), frac=0.75, max_dur=1.6)
        self.add(basis_diag)
        self.play_line(2, m.Indicate(basis_diag, color=mm.IHAT_GREEN), frac=0.70, max_dur=1.6)
        self.play_line(3, mat_s.animate.set_value(1.0), frac=0.80, max_dur=3.0)
        self.play_line(4, mat_s.animate.set_value(0.0), m.ReplacementTransform(m_lbl, mi_lbl), inv_s.animate.set_value(1.0), frac=0.82, max_dur=3.4)
        self.play_line(5, m.Indicate(mi_lbl, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.6)

        # --- Lines 6-12: Non-diagonal SHEAR & ROTATION ---
        self.wait_until(self.line(6).start)
        self.remove(warped_diag, basis_diag, wave_diag)
        self.play(m.FadeOut(mi_lbl), run_time=0.5)

        sh_tr = m.ValueTracker(0.0)
        sh_inv = m.ValueTracker(0.0)

        shear_grid = m.always_redraw(
            lambda: mm.make_clipped_grid_mobject(
                mm.shear_matrix(sh_tr.get_value()), shift=(0.0, 0.0), origin=origin_2d, scale=sc,
                x_vals=range(-6, 7), y_vals=range(-4, 5), box=box,
                line_color=mm.SHIFT_TEAL, axis_color=mm.INK_BRIGHT, line_opacity=0.48, axis_opacity=0.85,
            )
        )
        shear_basis = m.always_redraw(lambda: _basis_with_halos(mm.shear_matrix(sh_tr.get_value()), origin=origin, scale=sc, stroke_width=5.2))
        shear_circle = m.always_redraw(
            lambda: _transformed_curve(
                lambda t: (1.45 * math.cos(t), 1.45 * math.sin(t)), (0.0, 2.0 * math.pi),
                mm.shear_matrix(-sh_inv.get_value()), origin=origin, scale=sc, color=mm.OLD_BLUE, stroke_width=4.0,
            )
        )
        sh_lbl = M(r"M = \begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}", size=28, color=mm.SHIFT_TEAL).move_to([4.15, 2.86, 0.0])
        shi_lbl = M(r"M^{-1} = \begin{pmatrix} 1 & -1 \\ 0 & 1 \end{pmatrix}", size=28, color=mm.NEW_YELLOW).move_to([4.15, 2.86, 0.0])

        self.add(shear_grid, shear_basis, shear_circle)
        self.play_line(6, m.FadeIn(sh_lbl), frac=0.75, max_dur=1.6)
        self.play_line(7, m.Indicate(shear_circle, color=mm.OLD_BLUE), frac=0.70, max_dur=1.6)
        self.play_line(8, sh_tr.animate.set_value(1.0), frac=0.80, max_dur=2.6)
        self.play_line(9, sh_tr.animate.set_value(0.0), sh_inv.animate.set_value(1.0), m.ReplacementTransform(sh_lbl, shi_lbl), frac=0.82, max_dur=3.0)

        # Rotation R(35 deg) on an unmistakable asymmetric flag polygon
        self.wait_until(self.line(10).start)
        self.remove(shear_grid, shear_basis, shear_circle)
        self.play(m.FadeOut(shi_lbl), run_time=0.45)

        flag_pts = [(0.0, 0.0), (1.8, 0.0), (1.8, 0.8), (0.8, 0.8), (0.8, 1.8), (0.0, 1.8)]
        rot_g = m.ValueTracker(0.0)
        rot_c = m.ValueTracker(0.0)

        rot_grid = m.always_redraw(
            lambda: mm.make_clipped_grid_mobject(
                mm.rot_matrix(rot_g.get_value()), shift=(0.0, 0.0), origin=origin_2d, scale=sc,
                x_vals=range(-6, 7), y_vals=range(-5, 6), box=box,
                line_color=mm.PURPLE_3B1B, axis_color=mm.INK_BRIGHT, line_opacity=0.48, axis_opacity=0.85,
            )
        )
        rot_basis = m.always_redraw(lambda: _basis_with_halos(mm.rot_matrix(rot_g.get_value()), origin=origin, scale=sc, stroke_width=5.2))
        rot_shape = m.always_redraw(
            lambda: _transformed_poly(
                flag_pts, mm.rot_matrix(-rot_c.get_value()), origin=origin, scale=sc,
                color=mm.NEW_YELLOW, fill_opacity=0.22, stroke_width=3.6,
            )
        )
        rot_lbl = M(r"R(35^\circ) \;\Longleftrightarrow\; R(-35^\circ)", size=28, color="#C9A7DC").move_to([3.85, 2.86, 0.0])

        self.add(rot_grid, rot_basis, rot_shape)
        self.play_line(10, m.FadeIn(rot_lbl), rot_g.animate.set_value(35.0), frac=0.80, max_dur=2.8)
        self.play_line(11, rot_g.animate.set_value(0.0), rot_c.animate.set_value(35.0), frac=0.80, max_dur=2.8)

        law_eq = M(r"F(M\mathbf{x}) = 0 \quad\Longleftrightarrow\quad \text{图象按 } M^{-1} \text{ 变换}", size=38, color=mm.NEW_YELLOW).move_to([0.0, -1.96, 0.0])
        self.play_line(12, m.Write(law_eq), frac=0.75, max_dur=2.4)

        # --- Lines 13-18: Side-by-side non-commutativity + serene sine outro ---
        self.wait_until(self.line(13).start)
        self.remove(rot_grid, rot_basis, rot_shape)
        self.play(m.FadeOut(rot_lbl), m.FadeOut(law_eq), m.FadeOut(bg_grid), run_time=0.55)

        org_l_2d = (-3.25, 0.45)
        org_r_2d = (3.25, 0.45)
        org_l = np.array([org_l_2d[0], org_l_2d[1], 0.0])
        org_r = np.array([org_r_2d[0], org_r_2d[1], 0.0])
        sc_m = 0.85
        box_l = (-6.15, -1.55, -0.35, 2.55)
        box_r = (0.35, -1.55, 6.15, 2.55)
        sq = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]

        S = mm.shear_matrix(1.0)
        R = mm.rot_matrix(35.0)
        # Left: Shear THEN Rotate (R @ S)
        # Right: Rotate THEN Shear (S @ R)
        gl_m = mm.make_clipped_grid_mobject(R @ S, origin=org_l_2d, scale=sc_m, x_vals=range(-4, 5), y_vals=range(-4, 5), box=box_l, line_color=mm.SHIFT_TEAL, line_opacity=0.42)
        gr_m = mm.make_clipped_grid_mobject(S @ R, origin=org_r_2d, scale=sc_m, x_vals=range(-4, 5), y_vals=range(-4, 5), box=box_r, line_color=mm.SCALE_ORANGE, line_opacity=0.42)
        pl_m = _transformed_poly(sq, R @ S, org_l, sc_m, mm.SHIFT_TEAL, fill_opacity=0.28, stroke_width=3.6)
        pr_m = _transformed_poly(sq, S @ R, org_r, sc_m, mm.SCALE_ORANGE, fill_opacity=0.28, stroke_width=3.6)
        bl_m = mm.make_basis_vectors(R @ S, origin=org_l, scale=sc_m, stroke_width=4.4, with_labels=False)
        br_m = mm.make_basis_vectors(S @ R, origin=org_r, scale=sc_m, stroke_width=4.4, with_labels=False)

        cap_l = T("先剪切，再旋转 (RS)", size=26, color=mm.SHIFT_TEAL).move_to([-3.25, 2.88, 0.0])
        cap_r = T("先旋转，再剪切 (SR)", size=26, color=mm.SCALE_ORANGE).move_to([3.25, 2.88, 0.0])
        neq_sign = M(r"\neq", size=46, color=mm.RESULT_RED).move_to([0.0, 0.45, 0.0])
        inv_law = M(r"(M_1 M_2)^{-1} = M_2^{-1} M_1^{-1}", size=40, color=mm.NEW_YELLOW).move_to([0.0, -2.02, 0.0])

        self.play_line(13, m.FadeIn(gl_m), m.FadeIn(gr_m), frac=0.75, max_dur=1.6)
        self.play_line(14, m.Create(pl_m), m.FadeIn(bl_m), m.FadeIn(cap_l), m.Create(pr_m), m.FadeIn(br_m), m.FadeIn(cap_r), m.FadeIn(neq_sign), frac=0.80, max_dur=2.8)
        self.play_line(15, m.Write(inv_law), frac=0.75, max_dur=2.0)
        self.play_line(16, m.Indicate(inv_law, color=mm.NEW_YELLOW), frac=0.70, max_dur=1.8)

        # Serene closing beat returning to standard dark grid + glowing blue sin x
        self.wait_until(self.line(17).start)
        final_grid = mm.make_clipped_grid_mobject(
            np.eye(2), origin=(0.0, 0.45), scale=0.95,
            x_vals=range(-7, 8), y_vals=range(-4, 4), box=box,
            line_color=mm.GRID_DARK, axis_color=mm.AXIS_COLOR, line_opacity=0.80, axis_opacity=0.55,
        )
        final_wave = m.ParametricFunction(
            lambda x: np.array([x, 0.45 + 1.25 * math.sin(x * 0.95), 0.0]),
            t_range=(-6.2, 6.2), color=mm.OLD_BLUE, stroke_width=4.4,
        )
        self.play(
            m.FadeOut(gl_m), m.FadeOut(gr_m), m.FadeOut(pl_m), m.FadeOut(pr_m),
            m.FadeOut(bl_m), m.FadeOut(br_m), m.FadeOut(cap_l), m.FadeOut(cap_r),
            m.FadeOut(neq_sign), m.FadeOut(inv_law),
            m.FadeIn(final_grid), m.Create(final_wave),
            run_time=2.4,
        )
        self.play_line(18, m.Indicate(final_wave, color=mm.NEW_YELLOW), frac=0.70, max_dur=2.2)
        self.finish()
