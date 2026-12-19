"""ManimGX scenes for 《如果把一个角除以无理数，会发生什么？》.

All 9 scenes synchronize strictly with build/manim/<Scene>.timing.json via TimedScene / TimedThreeDScene,
share semantic colors (following studio_style) and exact math engines from math_models.py, and keep all
2D / fixed-in-frame elements strictly above SAFE_BOTTOM = -2.6.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_style import *  # noqa: E402
import math_models as mm    # noqa: E402


# ---------------------------------------------------------------------------
# Shared UI helpers (clean, restrained Flexoki Dark)
# ---------------------------------------------------------------------------
def chapter_tag(num_label: str, title: str) -> m.VGroup:
    bar = m.RoundedRectangle(
        width=0.07, height=0.34, corner_radius=0.03,
        fill_color=mm.BETA_TEAL, fill_opacity=1.0, stroke_width=0.0,
    )
    txt = T(f"{num_label}  {title}", size=24, color=mm.INK_BRIGHT)
    txt.next_to(bar, m.RIGHT, buff=0.14)
    grp = m.VGroup(bar, txt)
    grp.to_corner(m.UL, buff=0.36)
    return grp


def dark_card(content: m.Mobject, buff: float = 0.22, border_color: str = mm.GRID_DARK) -> m.VGroup:
    bg = m.RoundedRectangle(
        width=content.width + 2 * buff,
        height=content.height + 2 * buff,
        corner_radius=0.14,
        fill_color=mm.SURFACE_DARK,
        fill_opacity=0.94,
        stroke_color=border_color,
        stroke_width=1.6,
    ).move_to(content.get_center())
    return m.VGroup(bg, content)


def q1_highlight(center: np.ndarray, radius: float, opacity: float = 0.22) -> m.VGroup:
    sec = m.Sector(
        radius=radius,
        start_angle=0.0,
        angle=np.pi / 2.0,
        fill_color=mm.Q1_SECTOR,
        fill_opacity=opacity,
        stroke_width=0.0,
    ).move_arc_center_to(center)
    b1 = m.DashedLine(center, center + np.array([radius, 0, 0]), color=mm.Q1_STROKE, stroke_width=1.8, dash_length=0.08)
    b2 = m.DashedLine(center, center + np.array([0, radius, 0]), color=mm.Q1_STROKE, stroke_width=1.8, dash_length=0.08)
    return m.VGroup(sec, b1, b2)


# ===========================================================================
# Chapter 01 — 一个看似普通的高中数学问题 (Shots 01–02, 9 lines)
# ===========================================================================
class Ch01HighSchoolProblem(TimedScene):
    def construct(self) -> None:
        tag = chapter_tag("01", "一个看似普通的高中数学问题")
        c_pos = np.array([-3.05, 0.35, 0.0])
        R = 1.85
        plane = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=True, show_pos_real=True, axis_labels=("x", "y"))

        # Initial alpha = 30 deg, alpha/2 = 15 deg
        a30 = math.radians(30.0)
        a15 = math.radians(15.0)
        ray_a, arc_a, dot_a = mm.make_angle_ray_and_arc(c_pos, R, a30, mm.ALPHA_YELLOW, arc_radius=0.65, stroke_width=4.0)
        ray_b, arc_b, dot_b = mm.make_angle_ray_and_arc(c_pos, R, a15, mm.BETA_TEAL, arc_radius=1.00, stroke_width=3.6)
        lbl_a = M(r"\alpha = 30^\circ", size=32, color=mm.ALPHA_YELLOW).next_to(dot_a, m.UR, buff=0.10)
        lbl_b = M(r"\frac{\alpha}{2} = 15^\circ", size=30, color=mm.BETA_TEAL).next_to(dot_b, m.RIGHT, buff=0.14)

        q_title = T("已知 α 是第一象限角，", size=30, color=mm.INK_BRIGHT)
        q_sub = M(r"\frac{\alpha}{2}\text{ 一定是第一象限角吗？}", size=34, color=mm.ALPHA_BRIGHT)
        q_grp = m.VGroup(q_title, q_sub).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.20).move_to([3.25, 1.40, 0.0])
        q_card = dark_card(q_grp, buff=0.26, border_color=mm.ALPHA_YELLOW)

        ans_yes = T("30° ÷ 2 = 15°  ∈  第一象限 ✓", size=26, color=mm.BETA_TEAL).move_to([3.25, -0.35, 0.0])

        # Line 0: introduce unit circle
        self.play_line(0, m.FadeIn(tag), m.Create(plane), frac=0.85)
        # Line 1: alpha in Q1
        self.play_line(1, m.Create(ray_a), m.Create(arc_a), m.GrowFromCenter(dot_a), m.Write(lbl_a), frac=0.85)
        # Line 2: question appears
        self.play_line(2, m.FadeIn(q_card), m.Create(ray_b), m.Create(arc_b), m.GrowFromCenter(dot_b), m.Write(lbl_b), frac=0.85)
        # Line 3: affirmative example
        self.play_line(3, m.FadeIn(ans_yes), frac=0.75)

        # Pause slightly for viewer thought, then prepare Shot 02 counterexamples
        self.wait_until(self.line(4).start - 0.15)

        # Cleanly transition right panel into correspondence rows
        row1 = M(r"30^\circ \;\longrightarrow\; 15^\circ \;\; (\text{I})", size=32, color=mm.BETA_TEAL)
        row2 = M(r"390^\circ \;\longrightarrow\; 195^\circ \;\; (\text{III})", size=32, color=mm.NEW_POINT_ORANGE)
        row3 = M(r"750^\circ \;\longrightarrow\; 375^\circ \;\; (\text{I})", size=32, color=mm.BETA_TEAL)
        rows = m.VGroup(row1, row2, row3).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.34).move_to([3.25, 1.05, 0.0])

        hdr_table = T("终边完全相同的角，除以 2 后：", size=26, color=mm.INK_BRIGHT).next_to(rows, m.UP, aligned_edge=m.LEFT, buff=0.30)

        # Two clean spiral segments (0->390, 390->750) instead of persistent always_redraw
        spiral_1 = m.ParametricFunction(
            lambda t: c_pos + (0.28 + 0.16 * (t / (2.0 * np.pi))) * np.array([np.cos(t), np.sin(t), 0.0]),
            t_range=[0.0, math.radians(390.0)], color=mm.ALPHA_YELLOW, stroke_width=2.8,
        )
        spiral_2 = m.ParametricFunction(
            lambda t: c_pos + (0.28 + 0.16 * (t / (2.0 * np.pi))) * np.array([np.cos(t), np.sin(t), 0.0]),
            t_range=[math.radians(390.0), math.radians(750.0)], color=mm.ALPHA_YELLOW, stroke_width=2.8,
        )
        alpha_390 = m.MathTex(r"\alpha = 390^\circ", font_size=32, color=mm.ALPHA_YELLOW).next_to(dot_a, m.UR, buff=0.10)

        self.play(
            m.FadeOut(q_card), m.FadeOut(ans_yes), m.FadeOut(arc_a),
            m.FadeIn(hdr_table), m.FadeIn(row1),
            run_time=0.55,
        )

        # Line 4: But what if alpha = 390?
        self.play_line(4, m.Create(spiral_1), m.Transform(lbl_a, alpha_390), frac=0.9)

        # Line 5: 390 / 2 = 195 (Q3)
        a195 = math.radians(195.0)
        q3_sec = m.Sector(
            radius=R, start_angle=np.pi, angle=np.pi / 2.0,
            fill_color=mm.NEW_POINT_ORANGE, fill_opacity=0.18, stroke_width=0.0,
        ).move_arc_center_to(c_pos)
        ray_195, arc_195, dot_195 = mm.make_angle_ray_and_arc(c_pos, R, a195, mm.NEW_POINT_ORANGE, arc_radius=0.86, stroke_width=3.6)
        lbl_195 = M(r"195^\circ", size=30, color=mm.NEW_POINT_ORANGE).next_to(dot_195, m.DL, buff=0.12)
        self.play_line(
            5,
            m.FadeIn(q3_sec),
            m.Create(ray_195), m.Create(arc_195), m.GrowFromCenter(dot_195), m.Write(lbl_195),
            m.FadeIn(row2),
            frac=0.85,
        )

        # Line 6: 750 / 2 = 375 (back to Q1)
        alpha_750 = m.MathTex(r"\alpha = 750^\circ", font_size=32, color=mm.ALPHA_YELLOW).next_to(dot_a, m.UR, buff=0.10)
        lbl_375 = M(r"15^\circ,\, 375^\circ", size=30, color=mm.BETA_TEAL).next_to(dot_b, m.RIGHT, buff=0.14)
        self.play_line(
            6,
            m.Create(spiral_2),
            m.Transform(lbl_a, alpha_750),
            m.Transform(lbl_b, lbl_375),
            m.Indicate(dot_b, color=mm.BETA_TEAL),
            m.FadeIn(row3),
            frac=0.85,
        )

        # Line 7: Why do coinciding rays split?
        why_box = dark_card(
            T("同一条终边，为何在除法后一分为二？", size=26, color=mm.ALPHA_BRIGHT),
            buff=0.20, border_color=mm.BETA_TEAL,
        ).move_to([3.25, -0.90, 0.0])
        self.play_line(7, m.FadeIn(why_box), frac=0.8)

        # Line 8: Richer geometric world
        self.play_line(8, m.Indicate(ray_a, color=mm.ALPHA_BRIGHT), m.Indicate(why_box[1], color=mm.BETA_TEAL), frac=0.75)
        self.finish()


# ===========================================================================
# Chapter 02 — 二维平面丢失的信息：圆周到螺旋线 (Shots 03–04, 8 lines)
# ===========================================================================
class Ch02HelixCovering(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=0.0, theta=-90.0 * m.DEGREES)
        R = 1.55
        z_base = -1.75
        c_pitch = 0.56 / (2.0 * np.pi)

        tag = chapter_tag("02", "二维平面丢失的信息")
        self.camera.add_fixed_in_frame_mobjects(tag)

        # Base xy unit circle at z = z_base
        base_plane = mm.PlaneProjection(z_base=z_base, radius=R, origin_xy=(0.0, 0.0))
        self.add(base_plane.group)

        # Fixed-in-frame telemetry panel on right (keep well above SAFE_BOTTOM)
        t_lbl = T("当前角度 θ", size=24, color=mm.MUTED)
        t_val_0 = M(r"0 \to 2\pi \to 4\pi \to 6\pi", size=28, color=mm.ALPHA_YELLOW)
        m_lbl = T("终边方向 θ mod 2π", size=24, color=mm.MUTED)
        m_val = M(r"\text{周期重复回到原点方向}", size=26, color=mm.BETA_TEAL)
        k_lbl = T("二维圆周丢失了旋转圈数 k", size=24, color=mm.BRANCH_BRIGHT)
        hud_col = m.VGroup(t_lbl, t_val_0, m_lbl, m_val, k_lbl).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16)
        hud_col.move_to([4.25, 1.35, 0.0])
        hud_card = dark_card(hud_col, buff=0.22)
        self.camera.add_fixed_in_frame_mobjects(hud_card)

        # Single reusable ray & Dot3D driven via UpdateFromAlphaFunc (zero persistent tick overhead)
        base_center = np.array([0.0, 0.0, z_base])
        p0 = np.array([R, 0.0, z_base])
        base_ray = m.Line(base_center, p0, color=mm.ALPHA_YELLOW, stroke_width=3.5)
        base_dot = m.Dot3D(p0, radius=0.075, resolution=(5, 5), color=mm.ALPHA_YELLOW)

        def sweep_anim(a0: float, a1: float, run_time: float):
            def _upd(mob, alpha):
                t = a0 + (a1 - a0) * alpha
                pt = np.array([R * np.cos(t), R * np.sin(t), z_base])
                base_dot.move_to(pt)
                base_ray.put_start_and_end_on(base_center, pt)

            return m.UpdateFromAlphaFunc(m.VMobject(stroke_opacity=0.0, fill_opacity=0.0), _upd, run_time=run_time, rate_func=m.linear)

        self.play_line(0, m.FadeIn(tag), m.FadeIn(hud_card), m.FadeIn(base_ray), m.FadeIn(base_dot), frac=0.35)
        dt0 = max(0.3, self.line(0).end - self.now())
        self.play(sweep_anim(0.0, 2.0 * np.pi + 0.52, dt0))

        # Line 1: Keep rotating to 6*pi + 30 deg, emphasize lost turn count
        self.wait_until(self.line(1).start)
        dt1 = max(0.3, (self.line(1).end - self.line(1).start) * 0.9)
        self.play(sweep_anim(2.0 * np.pi + 0.52, 6.0 * np.pi + 0.52, dt1), m.Indicate(k_lbl, color=mm.BRANCH_BRIGHT))

        # Prepare 3D helix gamma(t) = (R cos t, R sin t, z_start + c_pitch * t)
        z_start = -1.25
        helix = m.ParametricFunction(
            lambda t: np.array([R * np.cos(t), R * np.sin(t), z_start + c_pitch * t]),
            t_range=[0.0, 6.2 * np.pi],
            color=mm.BETA_TEAL,
            stroke_width=4.0,
        )
        eq_helix = dark_card(
            M(r"\gamma(t) = (\cos t,\, \sin t,\, c t)", size=30, color=mm.INK_BRIGHT),
            buff=0.20, border_color=mm.BETA_TEAL,
        ).move_to([4.15, 2.75, 0.0])
        self.camera.add_fixed_in_frame_mobjects(eq_helix)

        # Line 2: Borrow vertical height (tilt camera into 3D)
        self.wait_until(self.line(2).start)
        self.move_camera(
            phi=66.0 * m.DEGREES,
            theta=-55.0 * m.DEGREES,
            added_anims=[m.FadeOut(hud_card)],
            run_time=max(1.2, (self.line(2).end - self.line(2).start) * 0.9),
        )

        # Line 3: Grow helix upward
        self.play_line(3, m.Create(helix), m.FadeIn(eq_helix), frac=0.92)

        # Line 4: Highlight 3 coterminal points separated by 2*pi + vertical projection lines
        alpha0 = math.radians(30.0)
        pts_3d = [np.array([R * np.cos(alpha0), R * np.sin(alpha0), z_start + c_pitch * (alpha0 + 2.0 * np.pi * k)]) for k in range(3)]
        dots_3d = m.VGroup(*(m.Dot3D(p, radius=0.085, resolution=(5, 5), color=mm.ALPHA_YELLOW) for p in pts_3d))
        guide_line, proj_dot = base_plane.drop_guide(pts_3d[-1], dot_color=mm.NEW_POINT_ORANGE)
        proj_badge = dark_card(
            T("垂直投影：三点重合于同一终边", size=24, color=mm.NEW_POINT_ORANGE),
            buff=0.18,
        ).move_to([4.15, 1.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(proj_badge)

        self.play_line(4, m.FadeIn(dots_3d), m.Create(guide_line), m.FadeIn(proj_dot), m.FadeIn(proj_badge), frac=0.88)

        # Line 5: Top-down view -> all 3 points collapse into 1
        self.wait_until(self.line(5).start)
        self.move_camera(phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES, run_time=max(1.0, (self.line(5).end - self.line(5).start) * 0.85))

        # Line 6: Back to oblique side view
        self.wait_until(self.line(6).start)
        self.move_camera(phi=68.0 * m.DEGREES, theta=-35.0 * m.DEGREES, run_time=max(1.2, (self.line(6).end - self.line(6).start) * 0.9))

        # Line 7: Universal Covering Space of S^1
        uc_card = dark_card(
            m.VGroup(
                T("圆周的万有覆盖空间", size=28, color=mm.BETA_TEAL),
                M(r"\mathbb{R} \longrightarrow S^1, \quad t \longmapsto e^{it}", size=28, color=mm.INK),
            ).arrange(m.DOWN, buff=0.14),
            buff=0.22, border_color=mm.BETA_TEAL,
        ).move_to([-4.25, 1.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(uc_card)
        self.play_line(7, m.FadeIn(uc_card), frac=0.8)
        self.finish()


# ===========================================================================
# Chapter 03 — 剪开平面：构造黎曼面 (Shots 05–09, 15 lines)
# ===========================================================================
class Ch03RiemannSurface(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=66.0 * m.DEGREES, theta=-52.0 * m.DEGREES)
        h_pitch = 0.66
        r_min, r_max = 0.24, 1.55
        k_vals = (-2, -1, 0, 1, 2)

        tag = chapter_tag("03", "剪开平面：构造黎曼面")
        self.camera.add_fixed_in_frame_mobjects(tag)

        # Shot 05: Start with helix and expand radially into helicoid
        helix = m.ParametricFunction(
            lambda t: mm.helicoid_point(1.55, t, h=h_pitch),
            t_range=[-4.0 * np.pi, 6.0 * np.pi],
            color=mm.BETA_TEAL, stroke_width=3.6,
        )
        helicoid_intro = mm.HelicoidSurface(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 24), opacity=0.62)

        self.play_line(0, m.FadeIn(tag), m.Create(helix), frac=0.85, max_dur=1.6)
        self.play_line(1, m.FadeIn(helicoid_intro.group), m.FadeOut(helix), frac=0.9, max_dur=1.4)

        q_construct = dark_card(T("这张螺旋面，是如何从平面构造出来的？", size=26, color=mm.ALPHA_BRIGHT), buff=0.20).move_to([3.95, 2.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(q_construct)
        self.play_line(2, m.FadeIn(q_construct), frac=0.8, max_dur=1.0)

        # Shot 06: Transition to stacked punctured planes P_{-2} .. P_2 + ghost planes +-3
        slit_stack = mm.SlitPlane(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 24), opacity=0.64)
        ghost_top = m.Surface(
            lambda r, u: mm.slit_plane_point(r, u, 3, h_pitch, 0.0, 0.0),
            u_range=[r_min, r_max], v_range=[0, 2 * np.pi], resolution=(2, 12),
            fill_opacity=0.20, stroke_width=0.4, stroke_color=mm.GRID_DARK,
            checkerboard_colors=[mm.layer_color(3), mm.layer_color(3)],
        )
        ghost_bot = m.Surface(
            lambda r, u: mm.slit_plane_point(r, u, -3, h_pitch, 0.0, 0.0),
            u_range=[r_min, r_max], v_range=[0, 2 * np.pi], resolution=(2, 12),
            fill_opacity=0.20, stroke_width=0.4, stroke_color=mm.GRID_DARK,
            checkerboard_colors=[mm.layer_color(-3), mm.layer_color(-3)],
        )

        stack_note = dark_card(
            m.VGroup(
                M(r"\dots,\, P_{-2},\, P_{-1},\, P_0,\, P_1,\, P_2,\, \dots", size=26, color=mm.INK_BRIGHT),
                T("每层记录整数周期 k ∈ Z", size=22, color=mm.BETA_TEAL),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12),
            buff=0.20,
        ).move_to([-4.35, 1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(stack_note)

        self.play_line(
            3,
            m.FadeOut(helicoid_intro.group), m.FadeOut(q_construct),
            m.FadeIn(slit_stack.group), m.FadeIn(ghost_top), m.FadeIn(ghost_bot),
            frac=0.88,
            max_dur=1.3,
        )
        self.play_line(4, m.FadeIn(stack_note), frac=0.8, max_dur=1.0)

        # Line 5: Emphasize excluded origin z = 0
        puncture_rings = m.VGroup(*(
            m.Circle(radius=r_min, color=mm.BRANCH_CUT, stroke_width=2.5).shift([0, 0, k * h_pitch])
            for k in k_vals
        ))
        excl_card = dark_card(
            M(r"z = 0 \text{ 被挖去（} r > 0 \text{）}", size=26, color=mm.BRANCH_BRIGHT),
            buff=0.18, border_color=mm.BRANCH_CUT,
        ).move_to([4.35, 2.25, 0.0])
        self.camera.add_fixed_in_frame_mobjects(excl_card)
        self.play_line(5, m.Create(puncture_rings), m.FadeIn(excl_card), frac=0.85, max_dur=1.1)

        # Shot 07: Cut along positive real axis, separate 0+ and 2pi-
        gluing = mm.SheetGluing(slit_stack)
        cut_labels = dark_card(
            m.VGroup(
                T("沿正实轴剪开：", size=22, color=mm.INK_BRIGHT),
                M(r"\theta = 0^+ \quad \text{与} \quad \theta = 2\pi^-", size=26, color=mm.BRANCH_BRIGHT),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.10),
            buff=0.18, border_color=mm.BRANCH_CUT,
        ).move_to([4.35, 1.05, 0.0])
        self.camera.add_fixed_in_frame_mobjects(cut_labels)

        self.play_line(
            6,
            m.FadeOut(ghost_top), m.FadeOut(ghost_bot), m.FadeOut(puncture_rings),
            *(m.Indicate(slit_stack.edges_zero[k], color=mm.BRANCH_BRIGHT) for k in k_vals),
            frac=0.85,
            max_dur=1.1,
        )

        # Line 7: Open slit edges in 3D space (open_t: 0 -> 1)
        def _open_upd(mob, alpha):
            slit_stack.apply_state(open_t=alpha, glue_s=0.0)

        anchor_open = m.VMobject(stroke_opacity=0.0, fill_opacity=0.0)
        self.wait_until(self.line(7).start)
        self.play(
            m.UpdateFromAlphaFunc(anchor_open, _open_upd, run_time=min(2.6, max(0.8, (self.line(7).end - self.line(7).start) * 0.9))),
            m.FadeIn(cut_labels),
        )

        # Line 8: Connect k (2pi-) to k+1 (0+)
        gluing.update_connectors(open_t=1.0, glue_s=0.0)
        glue_note = dark_card(
            M(r"H_k(r, 2\pi^-) \;\longleftrightarrow\; H_{k+1}(r, 0^+)", size=26, color=mm.ALPHA_YELLOW),
            buff=0.18, border_color=mm.ALPHA_YELLOW,
        ).move_to([4.25, -0.25, 0.0])
        self.camera.add_fixed_in_frame_mobjects(glue_note)
        self.play_line(8, m.Create(gluing.connectors), m.FadeIn(glue_note), frac=0.85, max_dur=1.3)

        # Line 9: Continuous homotopy gluing (glue_s: 0 -> 1) + camera gentle orbit
        def _glue_upd(mob, alpha):
            slit_stack.apply_state(open_t=1.0, glue_s=alpha)
            gluing.update_connectors(open_t=1.0, glue_s=alpha)

        anchor_glue = m.VMobject(stroke_opacity=0.0, fill_opacity=0.0)
        eq_heli = dark_card(
            M(r"\mathbf{X}(r,\theta) = (r\cos\theta,\, r\sin\theta,\, c\theta), \;\; r>0", size=26, color=mm.INK_BRIGHT),
            buff=0.18, border_color=mm.BETA_TEAL,
        ).move_to([-4.05, -1.75, 0.0])
        self.camera.add_fixed_in_frame_mobjects(eq_heli)

        self.wait_until(self.line(9).start)
        dur_glue = min(3.4, max(2.0, (self.line(9).end - self.line(9).start) * 0.85))
        self.move_camera(
            phi=64.0 * m.DEGREES,
            theta=-32.0 * m.DEGREES,
            added_anims=[
                m.UpdateFromAlphaFunc(anchor_glue, _glue_upd, run_time=dur_glue),
                m.FadeIn(eq_heli),
            ],
            run_time=dur_glue,
        )
        self.play(m.FadeOut(gluing.connectors), m.FadeOut(cut_labels), m.FadeOut(glue_note), m.FadeOut(excl_card), run_time=0.5)

        # Shot 09: Orbit around origin on the glued helicoid + base C\{0} projection + log z
        base_proj = mm.PlaneProjection(z_base=-2.15, radius=r_max, origin_xy=(0.0, 0.0))
        c_pitch = h_pitch / (2.0 * np.pi)
        r_orb = 1.08

        def _orb_pt(t: float) -> np.ndarray:
            return np.array([r_orb * np.cos(t), r_orb * np.sin(t), c_pitch * t])

        p_init = _orb_pt(0.45)
        b_init = np.array([p_init[0], p_init[1], base_proj.z_base])
        orb_dot = m.Dot3D(p_init, radius=0.085, resolution=(5, 5), color=mm.ALPHA_YELLOW)
        proj_line = m.DashedLine(p_init, b_init, color=mm.PROJ_LINE, stroke_width=2.0, stroke_opacity=0.6, dash_length=0.09)
        proj_dot = m.Dot3D(b_init, radius=0.075, resolution=(5, 5), color=mm.NEW_POINT_ORANGE)

        def orbit_anim(t0: float, t1: float, run_time: float):
            def _upd(mob, alpha):
                t = t0 + (t1 - t0) * alpha
                pt = _orb_pt(t)
                bp = np.array([pt[0], pt[1], base_proj.z_base])
                orb_dot.move_to(pt)
                proj_dot.move_to(bp)
                proj_line.put_start_and_end_on(pt, bp)

            return m.UpdateFromAlphaFunc(m.VMobject(stroke_opacity=0.0, fill_opacity=0.0), _upd, run_time=run_time, rate_func=m.linear)

        step_eq = dark_card(M(r"\theta \longmapsto \theta + 2\pi", size=30, color=mm.ALPHA_YELLOW), buff=0.18).move_to([4.35, 2.25, 0.0])
        self.camera.add_fixed_in_frame_mobjects(step_eq)

        # Line 10: Orbit +1 turn up
        self.play_line(10, m.FadeIn(base_proj.group), m.FadeIn(orb_dot), m.FadeIn(proj_line), m.FadeIn(proj_dot), m.FadeIn(step_eq), frac=0.3, max_dur=0.9)
        dt10 = min(2.6, max(0.8, self.line(10).end - self.now()))
        self.play(orbit_anim(0.45, 0.45 + 2.0 * np.pi, dt10))

        # Line 11: Reverse -1 turn down
        step_back = dark_card(M(r"\theta \longmapsto \theta - 2\pi", size=30, color=mm.BETA_TEAL), buff=0.18).move_to([4.35, 2.25, 0.0])
        self.camera.add_fixed_in_frame_mobjects(step_back)
        self.wait_until(self.line(11).start)
        dt11 = min(2.2, max(0.8, (self.line(11).end - self.line(11).start) * 0.85))
        self.play(orbit_anim(0.45 + 2.0 * np.pi, 0.45, dt11), m.FadeOut(step_eq), m.FadeIn(step_back))

        # Line 12: Emphasize projection to ordinary complex plane
        self.play_line(12, m.Indicate(proj_dot, color=mm.NEW_POINT_ORANGE), m.Indicate(base_proj.circle, color=mm.INK_BRIGHT), frac=0.85, max_dur=1.0)

        # Lines 13-14: Universal cover of C\{0} and Riemann surface of log z
        log_card = dark_card(
            m.VGroup(
                T("去心复平面万有覆盖 · log z 黎曼面", size=20, color=mm.BETA_TEAL),
                M(r"\log z = \ln r + i(\theta + 2k\pi), \;\; z \neq 0", size=25, color=mm.INK_BRIGHT),
                M(r"\text{复结构由覆盖投影 } (r, \theta) \mapsto r e^{i\theta} \text{ 诱导}", size=19, color=mm.MUTED),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12),
            buff=0.20, border_color=mm.BETA_TEAL,
        ).move_to([4.15, 0.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(log_card)

        self.play_line(13, m.FadeIn(log_card), frac=0.85, max_dur=1.0)
        self.wait_until(self.line(14).start)
        dt14 = min(2.4, max(0.8, (self.line(14).end - self.line(14).start) * 0.85))
        self.play(orbit_anim(0.45, 0.45 + 2.0 * np.pi, dt14))
        self.finish()


# ===========================================================================
# Chapter 04 — 在黎曼面上进行分角 (Shots 10–12, 13 lines)
# ===========================================================================
class Ch04AngleDivision(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=66.0 * m.DEGREES, theta=-90.0 * m.DEGREES)
        tag = chapter_tag("04", "在黎曼面上进行分角")
        self.camera.add_fixed_in_frame_mobjects(tag)

        k_vals = (-2, -1, 0, 1, 2)
        h_pitch = 0.56
        r_min, r_max = 0.22, 1.45

        # Shot 10: Center helicoid with Q1 sectors highlighted across all layers
        heli_center = mm.HelicoidSurface(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 24), opacity=0.48)
        q1_center = mm.QuadrantSector(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 6), opacity=0.82)

        q1_eq = dark_card(
            M(r"2k\pi < \alpha < 2k\pi + \frac{\pi}{2}, \quad k \in \mathbb{Z}", size=28, color=mm.Q1_STROKE),
            buff=0.20, border_color=mm.Q1_SECTOR,
        ).move_to([3.95, 2.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(q1_eq)

        self.play_line(0, m.FadeIn(tag), m.FadeIn(heli_center.group), frac=0.85, max_dur=1.1)
        self.play_line(1, m.FadeIn(q1_center.patches[0]), frac=0.8, max_dur=1.1)
        self.play_line(2, *(m.FadeIn(q1_center.patches[k]) for k in k_vals if k != 0), m.FadeIn(q1_eq), frac=0.85, max_dur=1.1)

        # Line 3: Top-down view showing all layers project to Q1
        self.wait_until(self.line(3).start)
        self.move_camera(phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES, run_time=1.3)
        self.wait(0.8)
        self.move_camera(phi=66.0 * m.DEGREES, theta=-90.0 * m.DEGREES, run_time=1.2)

        # Shot 11: Transition to 3 linked views (Left: original, Center: scaled, Right: 2D unit circle)
        heli_left = mm.HelicoidSurface(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 24), opacity=0.44, origin=(-4.35, 0.0, -0.15))
        q1_left = mm.QuadrantSector(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 6), opacity=0.82, origin=(-4.35, 0.0, -0.15))

        heli_mid = mm.HelicoidSurface(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 24), opacity=0.44, origin=(-0.15, 0.0, -0.15))
        q1_mid = mm.QuadrantSector(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 6), opacity=0.82, origin=(-0.15, 0.0, -0.15))

        # Fixed-in-frame headers and right 2D circle
        lbl_v1 = T("1. 原螺旋面 (θ)", size=22, color=mm.ALPHA_YELLOW).move_to([-4.35, 2.55, 0.0])
        lbl_v2 = T("2. 角度压缩 (θ/n)", size=22, color=mm.BETA_TEAL).move_to([-0.15, 2.55, 0.0])
        lbl_v3 = T("3. 单位圆投影", size=22, color=mm.INK_BRIGHT).move_to([4.15, 2.55, 0.0])
        arr12 = M(r"\longrightarrow", size=34, color=mm.MUTED).move_to([-2.25, 0.0, 0.0])
        arr23 = M(r"\longrightarrow", size=34, color=mm.MUTED).move_to([1.95, 0.0, 0.0])

        c_right = np.array([4.15, 0.15, 0.0])
        circle_2d = mm.make_unit_circle_2d(c_right, radius=1.50, show_q1=False, show_pos_real=True, show_axes_labels=False)
        sec_n1 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=1, fill_opacity=0.38)
        n_badge = dark_card(M(r"n = 1 \;\; (0^\circ,\, 90^\circ)", size=26, color=mm.BETA_TEAL), buff=0.16).move_to([4.15, -1.95, 0.0])

        self.camera.add_fixed_in_frame_mobjects(lbl_v1, lbl_v2, lbl_v3, arr12, arr23, circle_2d, sec_n1, n_badge)

        self.play(
            m.FadeOut(heli_center.group), m.FadeOut(q1_center.group), m.FadeOut(q1_eq),
            m.FadeIn(heli_left.group), m.FadeIn(q1_left.group),
            m.FadeIn(heli_mid.group), m.FadeIn(q1_mid.group),
            m.FadeIn(lbl_v1), m.FadeIn(lbl_v2), m.FadeIn(lbl_v3), m.FadeIn(arr12), m.FadeIn(arr23),
            m.FadeIn(circle_2d), m.FadeIn(sec_n1), m.FadeIn(n_badge),
            run_time=0.9,
        )

        # Line 4: Scale to n = 2 (radius preserved!)
        sec_n2 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=2, fill_opacity=0.38)
        badge_n2 = dark_card(M(r"n = 2:\; (0^\circ, 45^\circ),\, (180^\circ, 225^\circ)", size=22, color=mm.BETA_TEAL), buff=0.16).move_to([4.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(sec_n2, badge_n2)

        self.play_line(
            4,
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 1.0, 2.0, run_time=2.4),
            m.ReplacementTransform(sec_n1, sec_n2),
            m.FadeOut(n_badge),
            m.FadeIn(badge_n2),
            frac=0.92,
            max_dur=2.4,
        )

        # Line 5: Emphasize (r, theta) -> (r, theta/n) preserves radius
        map_eq = dark_card(
            M(r"\mathbf{X}_n(r,\theta) = \left(r\cos\frac{\theta}{n},\, r\sin\frac{\theta}{n},\, c\frac{\theta}{n}\right)", size=23, color=mm.INK_BRIGHT),
            buff=0.16, border_color=mm.BETA_TEAL,
        ).move_to([-2.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(map_eq)
        self.play_line(5, m.FadeIn(map_eq), frac=0.8, max_dur=1.0)

        # Lines 6-7: Highlight 180 deg separation -> 2 sectors
        self.play_line(6, m.Indicate(sec_n2[0], color=mm.ALPHA_YELLOW), m.Indicate(sec_n2[1], color=mm.ALPHA_YELLOW), frac=0.85, max_dur=1.0)
        self.play_line(7, m.Indicate(badge_n2[1], color=mm.BETA_TEAL), frac=0.8, max_dur=1.0)

        # Line 8: n = 3 -> 3 sectors (0,30), (120,150), (240,270)
        sec_n3 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=3, fill_opacity=0.40)
        badge_n3 = dark_card(M(r"n = 3:\; (0^\circ,30^\circ),\, (120^\circ,150^\circ),\, (240^\circ,270^\circ)", size=20, color=mm.BETA_TEAL), buff=0.16).move_to([4.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(sec_n3, badge_n3)
        self.play_line(
            8,
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 2.0, 3.0, run_time=2.1),
            m.ReplacementTransform(sec_n2, sec_n3),
            m.FadeOut(badge_n2),
            m.FadeIn(badge_n3),
            frac=0.9,
            max_dur=2.1,
        )

        # Line 9: n = 4 then n = 6
        sec_n4 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=4, fill_opacity=0.42)
        badge_n4 = dark_card(M(r"n = 4:\; \text{4 个扇形，宽度 } 22.5^\circ", size=22, color=mm.BETA_TEAL), buff=0.16).move_to([4.15, -1.95, 0.0])
        sec_n6 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=6, fill_opacity=0.45)
        badge_n6 = dark_card(M(r"n = 6:\; \text{6 个扇形，宽度 } 15^\circ", size=22, color=mm.ALPHA_YELLOW), buff=0.16).move_to([4.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(sec_n4, badge_n4, sec_n6, badge_n6)

        self.wait_until(self.line(9).start)
        self.play(
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 3.0, 4.0, run_time=1.3),
            m.ReplacementTransform(sec_n3, sec_n4),
            m.FadeOut(badge_n3),
            m.FadeIn(badge_n4),
            run_time=1.3,
        )
        self.play(
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 4.0, 6.0, run_time=1.5),
            m.ReplacementTransform(sec_n4, sec_n6),
            m.FadeOut(badge_n4),
            m.FadeIn(badge_n6),
            run_time=1.5,
        )

        # Shot 12: General formula & note: n sectors != n quadrants
        gen_box = dark_card(
            m.VGroup(
                M(r"\frac{\alpha}{n} \in \bigcup_{k\in\mathbb{Z}} \left(\frac{2k\pi}{n},\, \frac{2k\pi}{n} + \frac{\pi}{2n}\right)", size=25, color=mm.INK_BRIGHT),
                M(r"k = 0, 1, \dots, n-1, \quad \text{扇形宽度 } = \frac{\pi}{2n}", size=23, color=mm.BETA_TEAL),
            ).arrange(m.DOWN, buff=0.14),
            buff=0.20, border_color=mm.BETA_TEAL,
        ).move_to([-2.15, 0.15, 0.0])
        quad_note = dark_card(T("注意：n = 6 得 6 个扇形，只占 4 个象限", size=22, color=mm.NEW_POINT_ORANGE), buff=0.16).move_to([4.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(gen_box, quad_note)

        self.play_line(
            10,
            m.FadeOut(heli_left.group), m.FadeOut(q1_left.group),
            m.FadeOut(heli_mid.group), m.FadeOut(q1_mid.group),
            m.FadeOut(lbl_v1), m.FadeOut(lbl_v2), m.FadeOut(arr12), m.FadeOut(arr23), m.FadeOut(map_eq),
            m.FadeIn(gen_box),
            frac=0.85,
            max_dur=1.1,
        )
        self.play_line(11, m.Indicate(gen_box[1], color=mm.BETA_TEAL), frac=0.75, max_dur=1.0)
        self.play_line(12, m.FadeOut(badge_n6), m.FadeIn(quad_note), m.Indicate(sec_n6, color=mm.NEW_POINT_ORANGE), frac=0.85, max_dur=1.1)
        self.finish()


# ===========================================================================
# Chapter 05 — 复数为什么有多个根 (Shots 13–15, 14 lines)
# ===========================================================================
class Ch05MultivaluedRoots(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES)
        tag = chapter_tag("05", "为什么复数的根式是多值的？")
        self.camera.add_fixed_in_frame_mobjects(tag)

        # Shot 13-14: Fixed-in-frame 2D complex plane on left, formulas on right
        c_left = np.array([-2.65, 0.35, 0.0])
        R = 1.90
        c_plane = mm.make_unit_circle_2d(c_left, radius=R, show_q1=False, show_pos_real=True, axis_labels=(r"\mathrm{Re}", r"\mathrm{Im}"))

        a_z = math.radians(48.0)
        ray_z, arc_z, dot_z = mm.make_angle_ray_and_arc(c_left, R * 0.85, a_z, mm.ALPHA_YELLOW, arc_radius=0.62)
        lbl_z = M(r"z = r e^{i\theta}", size=30, color=mm.ALPHA_YELLOW).next_to(dot_z, m.UR, buff=0.12)

        polar_card = dark_card(
            m.VGroup(
                M(r"z = r(\cos\theta + i\sin\theta) = r e^{i\theta}", size=28, color=mm.INK_BRIGHT),
                M(r"e^{i\theta} = e^{i(\theta + 2k\pi)} \;\; (z \neq 0)", size=28, color=mm.BETA_TEAL),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16),
            buff=0.22,
        ).move_to([3.05, 1.35, 0.0])

        self.camera.add_fixed_in_frame_mobjects(c_plane, ray_z, arc_z, dot_z, lbl_z, polar_card)

        self.play_line(0, m.FadeIn(tag), m.Create(c_plane), frac=0.85, max_dur=1.1)
        self.play_line(1, m.Create(ray_z), m.Create(arc_z), m.GrowFromCenter(dot_z), m.Write(lbl_z), m.FadeIn(polar_card), frac=0.88, max_dur=1.3)
        self.play_line(2, m.Indicate(polar_card[1], color=mm.BETA_TEAL), frac=0.8, max_dur=1.0)

        # Shot 14: Roots of unity x^n = 1
        eq_unity = dark_card(
            m.VGroup(
                M(r"x^n = 1", size=34, color=mm.ALPHA_YELLOW),
                M(r"x_k = e^{2k\pi i / n}, \quad k=0,\dots,n-1", size=26, color=mm.BETA_TEAL),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14),
            buff=0.22, border_color=mm.ALPHA_YELLOW,
        ).move_to([3.05, 1.45, 0.0])
        self.camera.add_fixed_in_frame_mobjects(eq_unity)

        self.play_line(3, m.FadeOut(ray_z), m.FadeOut(arc_z), m.FadeOut(dot_z), m.FadeOut(lbl_z), m.FadeOut(polar_card), m.FadeIn(eq_unity), frac=0.85, max_dur=1.1)

        dot_one = m.Dot(c_left + np.array([R, 0, 0]), radius=0.09, color=mm.NEW_POINT_ORANGE)
        lbl_one = M(r"1 = e^{2k\pi i}", size=28, color=mm.NEW_POINT_ORANGE).next_to(dot_one, m.UR, buff=0.12)
        self.camera.add_fixed_in_frame_mobjects(dot_one, lbl_one)
        self.play_line(4, m.GrowFromCenter(dot_one), frac=0.8, max_dur=1.1)
        self.play_line(5, m.Write(lbl_one), frac=0.8, max_dur=1.1)

        # n=2 antipodal pair
        u2 = mm.RootOfUnity.build(c_left, R, 2)
        n_tag2 = dark_card(M(r"n = 2:\; \{1,\, -1\}", size=28, color=mm.BETA_TEAL), buff=0.16).move_to([3.05, -0.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(u2, n_tag2)
        self.play_line(6, m.FadeOut(dot_one), m.FadeOut(lbl_one), m.FadeIn(u2), m.FadeIn(n_tag2), frac=0.85, max_dur=1.1)

        # n=3 equilateral triangle
        u3 = mm.RootOfUnity.build(c_left, R, 3)
        n_tag3 = dark_card(M(r"n = 3:\; \text{正三角形}", size=28, color=mm.BETA_TEAL), buff=0.16).move_to([3.05, -0.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(u3, n_tag3)
        self.play_line(7, m.ReplacementTransform(u2, u3), m.FadeOut(n_tag2), m.FadeIn(n_tag3), frac=0.85, max_dur=1.1)

        # n=4, 5, 6 polygons
        u4 = mm.RootOfUnity.build(c_left, R, 4)
        u5 = mm.RootOfUnity.build(c_left, R, 5)
        u6 = mm.RootOfUnity.build(c_left, R, 6)
        n_tag6 = dark_card(M(r"n = 4, 5, 6:\; \text{正 } n \text{ 边形}", size=28, color=mm.ALPHA_YELLOW), buff=0.16).move_to([3.05, -0.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(u4, u5, u6, n_tag6)
        self.wait_until(self.line(8).start)
        self.play(m.ReplacementTransform(u3, u4), m.FadeOut(n_tag3), m.FadeIn(n_tag6), run_time=1.0)
        self.play(m.ReplacementTransform(u4, u5), run_time=1.0)
        self.play(m.ReplacementTransform(u5, u6), run_time=1.0)

        # Shot 15: General w^n = z (z != 0) & True Closed Riemann Surface of z^(1/2) and z^(1/3)
        w_eq = dark_card(
            m.VGroup(
                M(r"w^n = z \;\; (z \neq 0)", size=26, color=mm.INK_BRIGHT),
                M(r"w_k = r^{1/n} e^{i(\theta + 2k\pi)/n}", size=23, color=mm.BETA_TEAL),
                T("实数主根式 ≠ 复数全部 n 个分支", size=18, color=mm.MUTED),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.10),
            buff=0.16, border_color=mm.BETA_TEAL,
        ).move_to([3.65, 2.75, 0.0])
        self.camera.add_fixed_in_frame_mobjects(w_eq)

        self.play_line(9, m.FadeOut(u6), m.FadeOut(c_plane), m.FadeOut(eq_unity), m.FadeOut(n_tag6), m.FadeIn(w_eq), frac=0.85, max_dur=1.1)

        # Tilt camera to 3D and show closed 2-sheeted sqrt Riemann surface on left + 2D w-plane on right
        rs2 = mm.RootRiemannSurface(n=2, r_min=0.22, r_max=1.55, height_scale=0.68, resolution=(3, 32), origin=(-1.85, 0.0, 0.0))
        w_center = np.array([3.65, -0.60, 0.0])
        w_r = 1.15
        w_plane = mm.make_unit_circle_2d(w_center, radius=w_r, show_q1=False, show_pos_real=True, axis_labels=(r"\mathrm{Re}\,w", r"\mathrm{Im}\,w"))
        w_lbl = T("输出 w 平面（分支切换）", size=22, color=mm.BETA_TEAL).move_to([3.65, 1.62, 0.0])
        rs_lbl = T("w² = z 双叶闭合黎曼面", size=22, color=mm.INK_BRIGHT).move_to([-2.35, 2.45, 0.0])
        self.camera.add_fixed_in_frame_mobjects(w_plane, w_lbl, rs_lbl)

        self.wait_until(self.line(10).start)
        self.move_camera(
            phi=62.0 * m.DEGREES, theta=-55.0 * m.DEGREES,
            added_anims=[m.FadeIn(rs2.surface), m.FadeIn(w_plane), m.FadeIn(w_lbl), m.FadeIn(rs_lbl)],
            run_time=1.4,
        )

        # Trace theta: 0 -> 2*pi (branch switch!) then 2*pi -> 4*pi (returns to start!)
        r_pt = 1.15
        p_s0 = rs2.point_at(r_pt, 0.0)
        w_p0 = w_center + np.array([w_r, 0.0, 0.0])
        surf_dot = m.Dot3D(p_s0, radius=0.095, resolution=(5, 5), color=mm.ALPHA_YELLOW)
        w_dot = m.Dot(w_p0, radius=0.09, color=mm.NEW_POINT_ORANGE)
        w_ray = m.Line(w_center, w_p0, color=mm.BETA_TEAL, stroke_width=3.2)
        self.camera.add_fixed_in_frame_mobjects(w_ray, w_dot)

        def root_anim(rs_obj, s_dot, r_line, r_dot, n_deg: int, t0: float, t1: float, run_time: float):
            def _upd(mob, alpha):
                t = t0 + (t1 - t0) * alpha
                s_dot.move_to(rs_obj.point_at(r_pt, t))
                wp = w_center + w_r * np.array([np.cos(t / n_deg), np.sin(t / n_deg), 0.0])
                r_dot.move_to(wp)
                r_line.put_start_and_end_on(w_center, wp)

            return m.UpdateFromAlphaFunc(m.VMobject(stroke_opacity=0.0, fill_opacity=0.0), _upd, run_time=run_time, rate_func=m.linear)

        # Line 11: 1st loop -> switches to opposite branch
        self.play_line(11, m.FadeIn(surf_dot), m.FadeIn(w_ray), m.FadeIn(w_dot), frac=0.25, max_dur=0.8)
        dt11 = min(2.4, max(0.8, self.line(11).end - self.now()))
        self.play(root_anim(rs2, surf_dot, w_ray, w_dot, 2, 0.0, 2.0 * np.pi, dt11))

        # Line 12: 2nd loop -> returns cleanly to initial point
        self.wait_until(self.line(12).start)
        dt12 = min(2.4, max(0.8, (self.line(12).end - self.line(12).start) * 0.9))
        self.play(root_anim(rs2, surf_dot, w_ray, w_dot, 2, 2.0 * np.pi, 4.0 * np.pi, dt12))

        # Line 13: Swap to 3-sheeted closed Riemann surface w^3 = z (3 turns to return)
        rs3 = mm.RootRiemannSurface(n=3, r_min=0.22, r_max=1.55, height_scale=0.68, resolution=(3, 48), origin=(-1.85, 0.0, 0.0))
        rs3_lbl = T("w³ = z 三叶有限重覆盖（绕 3 周闭合）", size=22, color=mm.INK_BRIGHT).move_to([-2.15, 2.45, 0.0])
        self.camera.add_fixed_in_frame_mobjects(rs3_lbl)
        surf_dot3 = m.Dot3D(rs3.point_at(r_pt, 0.0), radius=0.095, resolution=(5, 5), color=mm.ALPHA_YELLOW)
        w_dot3 = m.Dot(w_p0, radius=0.095, color=mm.NEW_POINT_ORANGE)
        w_ray3 = m.Line(w_center, w_p0, color=mm.BETA_TEAL, stroke_width=3.2)
        self.camera.add_fixed_in_frame_mobjects(w_ray3, w_dot3)

        self.wait_until(self.line(13).start)
        self.play(
            m.FadeOut(rs2.surface), m.FadeOut(surf_dot), m.FadeOut(w_ray), m.FadeOut(w_dot),
            m.FadeIn(rs3.surface), m.FadeIn(surf_dot3), m.FadeIn(w_ray3), m.FadeIn(w_dot3),
            m.FadeOut(rs_lbl), m.FadeIn(rs3_lbl),
            run_time=0.8,
        )
        dt13 = min(3.0, max(1.0, self.line(13).end - self.now()))
        self.play(root_anim(rs3, surf_dot3, w_ray3, w_dot3, 3, 0.0, 6.0 * np.pi, dt13))
        self.finish()


# ===========================================================================
# Chapter 06 — 如果除数是有理数 (Shots 16–17, 9 lines)
# ===========================================================================
class Ch06RationalDivision(TimedScene):
    def construct(self) -> None:
        tag = chapter_tag("06", "如果除数不是整数，而是有理数？")
        c_pos = np.array([-2.65, 0.30, 0.0])
        R = 1.95
        alpha0 = math.radians(30.0)
        circle_grp = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))

        # Original alpha_0 = 30 deg ray
        ray_a0, arc_a0, dot_a0 = mm.make_angle_ray_and_arc(c_pos, R, alpha0, mm.ALPHA_YELLOW, arc_radius=0.52, stroke_width=3.2)
        lbl_a0 = M(r"\alpha_0 = 30^\circ", size=28, color=mm.ALPHA_YELLOW).next_to(dot_a0, m.UR, buff=0.10)

        def build_rational_pts(lam: float, steps: int):
            angs = mm.AngleCovering.projected_angles(alpha0, lam, range(steps))
            dots, rays, chords = m.VGroup(), m.VGroup(), m.VGroup()
            pts = [c_pos + R * np.array([np.cos(a), np.sin(a), 0.0]) for a in angs]
            for idx, (ang, pt) in enumerate(zip(angs, pts)):
                col = mm.NEW_POINT_ORANGE if idx == len(pts) - 1 else mm.BETA_TEAL
                dots.add(m.Dot(pt, radius=0.088, color=col))
                rays.add(m.Line(c_pos, pt, color=mm.BETA_TEAL, stroke_width=2.4, stroke_opacity=0.65))
                if idx > 0:
                    chords.add(m.Line(pts[idx - 1], pt, color=mm.PROJ_LINE, stroke_width=1.8, stroke_opacity=0.45))
            return angs, pts, dots, rays, chords

        eq_gen = dark_card(
            m.VGroup(
                M(r"\alpha_k = \alpha_0 + 2k\pi", size=28, color=mm.ALPHA_YELLOW),
                M(r"\beta_k = \frac{\alpha_0 + 2k\pi}{\lambda}", size=30, color=mm.BETA_TEAL),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14),
            buff=0.22,
        ).move_to([3.05, 1.55, 0.0])

        self.play_line(0, m.FadeIn(tag), m.Create(circle_grp), frac=0.85)
        self.play_line(1, m.Create(ray_a0), m.Create(arc_a0), m.GrowFromCenter(dot_a0), m.Write(lbl_a0), m.FadeIn(eq_gen), frac=0.88)

        # Line 2: lambda = 3 (step 2pi/3, closes in 3 steps)
        _, _, d3, r3, c3 = build_rational_pts(3.0, 3)
        card_l3 = dark_card(M(r"\lambda = 3:\; \Delta\beta = \frac{2\pi}{3} \;\; (3\text{ 个点})", size=26, color=mm.BETA_TEAL), buff=0.18).move_to([3.05, -0.35, 0.0])
        self.play_line(2, m.Create(r3), m.FadeIn(d3), m.Create(c3), m.FadeIn(card_l3), frac=0.85)

        # Line 3: lambda = 3/2 (step 4pi/3, order reverses yet STILL 3 distinct points!)
        _, _, d32, r32, c32 = build_rational_pts(1.5, 3)
        card_l32 = dark_card(M(r"\lambda = \frac{3}{2}:\; \Delta\beta = \frac{4\pi}{3} \;\; (\text{顺序改变，仍为 } 3 \text{ 个点})", size=24, color=mm.NEW_POINT_ORANGE), buff=0.18).move_to([3.05, -0.35, 0.0])
        self.play_line(3, m.ReplacementTransform(r3, r32), m.ReplacementTransform(d3, d32), m.ReplacementTransform(c3, c32), m.FadeOut(card_l3), m.FadeIn(card_l32), frac=0.88)

        # Lines 4-6: General irreducible rational p/q (gcd(p,q)=1) -> minimal period p (NOT q!)
        pq_card = dark_card(
            m.VGroup(
                M(r"\lambda = \frac{p}{q}, \quad \gcd(p, q) = 1", size=28, color=mm.INK_BRIGHT),
                M(r"\beta_{k+1} - \beta_k = \frac{2q\pi}{p}", size=28, color=mm.BETA_TEAL),
                M(r"\text{经过 } p \text{ 步：累计 } +2q\pi \;\; (\text{最小周期 } = p)", size=24, color=mm.ALPHA_YELLOW),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14),
            buff=0.22, border_color=mm.ALPHA_YELLOW,
        ).move_to([3.05, 1.15, 0.0])

        self.play_line(4, m.FadeOut(eq_gen), m.FadeOut(card_l32), m.FadeIn(pq_card), frac=0.85)
        self.play_line(5, m.Indicate(pq_card[1], color=mm.BETA_TEAL), frac=0.8)
        self.play_line(6, m.FadeOut(r32), m.FadeOut(d32), m.FadeOut(c32), frac=0.7)

        # Line 7: lambda = 5/3 -> 5-star order, 5 distinct points, p = 5
        _, pts53, d53, r53, c53 = build_rational_pts(5.0 / 3.0, 5)
        star_close = m.Line(pts53[-1], pts53[0], color=mm.ALPHA_YELLOW, stroke_width=2.2)
        card_53 = dark_card(M(r"\lambda = \frac{5}{3} \;\Longrightarrow\; p = 5 \text{ 个终边（而非 } q=3\text{）}", size=24, color=mm.NEW_POINT_ORANGE), buff=0.18).move_to([3.05, -0.85, 0.0])

        self.wait_until(self.line(7).start)
        for idx in range(5):
            anims = [m.Create(r53[idx]), m.GrowFromCenter(d53[idx])]
            if idx > 0:
                anims.append(m.Create(c53[idx - 1]))
            self.play(*anims, run_time=0.62)
        self.play(m.Create(star_close), m.FadeIn(card_53), run_time=0.7)

        # Line 8: Rational guarantees closure
        self.play_line(8, m.Indicate(d53[0], color=mm.ALPHA_YELLOW), m.Indicate(card_53[1], color=mm.BETA_TEAL), frac=0.85)
        self.finish()


# ===========================================================================
# Chapter 07a — 无理数分角实验与无重复证明 (Shots 18–19, 11 lines)
# ===========================================================================
class Ch07aIrrationalPoints(TimedScene):
    def construct(self) -> None:
        tag = chapter_tag("07", "如果除数是无理数？")
        c_pos = np.array([-2.65, 0.30, 0.0])
        R = 1.95
        alpha0 = math.radians(30.0)
        lam = math.sqrt(2.0)

        circle_grp = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))
        irrot = mm.IrrationalRotation(alpha0, lam)
        pts_500 = irrot.points_up_to(500)

        info_top = dark_card(
            m.VGroup(
                M(r"\lambda = \sqrt{2} \notin \mathbb{Q}", size=30, color=mm.ALPHA_YELLOW),
                M(r"\Delta\theta = \frac{2\pi}{\sqrt{2}} \approx 254.56^\circ", size=26, color=mm.BETA_TEAL),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14),
            buff=0.20, border_color=mm.ALPHA_YELLOW,
        ).move_to([3.05, 1.75, 0.0])

        self.play_line(0, m.FadeIn(tag), m.Create(circle_grp), m.FadeIn(info_top), frac=0.85)
        self.play_line(1, m.Indicate(info_top[1], color=mm.BETA_TEAL), frac=0.8)

        # Lines 2-3: Step 1 -> 5 -> 10 slowly with bright orange newest point
        dot_group = m.VGroup()
        newest_ring = m.Circle(radius=0.15, color=mm.NEW_POINT_ORANGE, stroke_width=2.5)
        n_stat = dark_card(M(r"N = 1, \quad G_N = 360^\circ", size=26, color=mm.INK_BRIGHT), buff=0.18).move_to([3.05, 0.10, 0.0])

        def make_dot(ang: float, col: str = mm.BETA_TEAL, rad: float = 0.065) -> m.Dot:
            return m.Dot(c_pos + R * np.array([np.cos(ang), np.sin(ang), 0.0]), radius=rad, color=col)

        def make_gap_arc(count: int) -> tuple[m.Arc, float]:
            g, s, _ = mm.AngleCovering.max_circular_gap(pts_500[:count])
            arc = m.Arc(radius=R + 0.13, start_angle=s, angle=g, arc_center=c_pos, color=mm.ALPHA_YELLOW, stroke_width=4.0)
            return arc, math.degrees(g)

        d0 = make_dot(pts_500[0], mm.NEW_POINT_ORANGE, 0.08)
        dot_group.add(d0)
        newest_ring.move_to(d0.get_center())
        gap_arc, g_deg = make_gap_arc(1)

        self.play_line(2, m.GrowFromCenter(d0), m.FadeIn(newest_ring), m.FadeIn(n_stat), m.Create(gap_arc), frac=0.85)

        # Line 3: Reveal points 2..10 step-by-step
        self.wait_until(self.line(3).start)
        for k in range(1, 10):
            dot_group[-1].set_color(mm.BETA_TEAL)
            dot_group[-1].scale(0.82)
            dk = make_dot(pts_500[k], mm.NEW_POINT_ORANGE, 0.08)
            dot_group.add(dk)
            new_gap, new_g = make_gap_arc(k + 1)
            new_stat = dark_card(M(rf"N = {k+1}, \quad G_N = {new_g:.1f}^\circ", size=26, color=mm.INK_BRIGHT), buff=0.18).move_to([3.05, 0.10, 0.0])
            self.play(
                m.GrowFromCenter(dk),
                newest_ring.animate.move_to(dk.get_center()),
                m.ReplacementTransform(gap_arc, new_gap),
                m.FadeOut(n_stat),
                m.FadeIn(new_stat),
                run_time=0.38,
            )
            gap_arc, n_stat = new_gap, new_stat

        # Lines 4-5: Accelerate 10 -> 30 -> 100 -> 500 with shrinking max gap G_N
        def add_batch(start_i: int, end_i: int, rad: float = 0.042):
            batch = m.VGroup(*(make_dot(pts_500[i], mm.BETA_TEAL, rad) for i in range(start_i, end_i)))
            return batch

        b30 = add_batch(10, 30, 0.052)
        g30, d30 = make_gap_arc(30)
        s30 = dark_card(M(rf"N = 30, \quad G_N = {d30:.1f}^\circ", size=26, color=mm.INK_BRIGHT), buff=0.18).move_to([3.05, 0.10, 0.0])
        self.play_line(4, m.FadeIn(b30), m.ReplacementTransform(gap_arc, g30), m.FadeOut(n_stat), m.FadeIn(s30), frac=0.9)
        gap_arc, n_stat = g30, s30

        b100 = add_batch(30, 100, 0.042)
        g100, d100 = make_gap_arc(100)
        s100 = dark_card(M(rf"N = 100, \quad G_N = {d100:.1f}^\circ", size=26, color=mm.INK_BRIGHT), buff=0.18).move_to([3.05, 0.10, 0.0])

        b500 = add_batch(100, 500, 0.032)
        g500, d500 = make_gap_arc(500)
        s500 = dark_card(M(rf"N = 500, \quad G_N = {d500:.1f}^\circ \to 0", size=26, color=mm.ALPHA_YELLOW), buff=0.18).move_to([3.05, 0.10, 0.0])

        self.wait_until(self.line(5).start)
        self.play(m.FadeIn(b100), m.ReplacementTransform(gap_arc, g100), m.FadeOut(n_stat), m.FadeIn(s100), run_time=1.3)
        self.play(m.FadeIn(b500), m.ReplacementTransform(g100, g500), m.FadeOut(s100), m.FadeIn(s500), run_time=1.5)
        gap_arc, n_stat = g500, s500

        # Line 6: 3-irrational comparison (sqrt(2), pi, phi)
        self.wait_until(self.line(6).start)
        phi = (1.0 + math.sqrt(5.0)) / 2.0
        comp_items = [
            (r"\lambda = \sqrt{2}", math.sqrt(2.0), mm.BETA_TEAL, -4.15),
            (r"\lambda = \pi", math.pi, mm.ALPHA_YELLOW, 0.0),
            (r"\lambda = \varphi = \frac{1+\sqrt{5}}{2}", phi, mm.NEW_POINT_ORANGE, 4.15),
        ]
        comp_grp = m.VGroup()
        for tex, lv, col, cx in comp_items:
            ctr = np.array([cx, 0.25, 0.0])
            c_small = m.Circle(radius=1.30, color=mm.AXIS_COLOR, stroke_width=2.0).move_to(ctr)
            angs = mm.AngleCovering.projected_angles(alpha0, lv, range(120))
            pts = m.VGroup(*(m.Dot(ctr + 1.30 * np.array([np.cos(a), np.sin(a), 0.0]), radius=0.042, color=col) for a in angs))
            lbl = M(tex, size=26, color=col).next_to(c_small, m.DOWN, buff=0.22)
            comp_grp.add(c_small, pts, lbl)
        comp_title = T("不同无理数有限步分布各异，无限步下皆稠密（N = 120）", size=24, color=mm.INK_BRIGHT).move_to([0.0, 2.35, 0.0])

        self.play(
            m.FadeOut(circle_grp), m.FadeOut(info_top), m.FadeOut(dot_group), m.FadeOut(newest_ring),
            m.FadeOut(b30), m.FadeOut(b100), m.FadeOut(b500), m.FadeOut(gap_arc), m.FadeOut(n_stat),
            m.FadeIn(comp_title), m.FadeIn(comp_grp),
            run_time=1.0,
        )
        self.wait_until(self.line(7).start - 0.1)

        # Shot 19: Contradiction proof of non-repetition (Lines 7-10)
        c_p = np.array([-2.85, 0.25, 0.0])
        c2 = mm.make_unit_circle_2d(c_p, radius=1.80, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))
        a_k = math.radians(34.0)
        dk_dot = m.Dot(c_p + 1.80 * np.array([np.cos(a_k), np.sin(a_k), 0.0]), radius=0.10, color=mm.BETA_TEAL)
        dj_dot = m.Dot(c_p + 1.80 * np.array([np.cos(a_k + 0.42), np.sin(a_k + 0.42), 0.0]), radius=0.10, color=mm.NEW_POINT_ORANGE)
        lk = M(r"k\text{ 层}", size=24, color=mm.BETA_TEAL).next_to(dk_dot, m.RIGHT, buff=0.14)
        lj = M(r"j\text{ 层}", size=24, color=mm.NEW_POINT_ORANGE).next_to(dj_dot, m.UR, buff=0.12)

        p1 = dark_card(M(r"\text{若 } \beta_k \equiv \beta_j \pmod{2\pi}", size=28, color=mm.INK_BRIGHT), buff=0.18).move_to([2.85, 2.05, 0.0])
        p2 = dark_card(M(r"\frac{2(k - j)\pi}{\lambda} = 2m\pi \;\; (m \in \mathbb{Z}\setminus\{0\})", size=26, color=mm.ALPHA_YELLOW), buff=0.18).move_to([2.85, 0.85, 0.0])
        p3 = dark_card(M(r"\Longrightarrow\; \lambda = \frac{k - j}{m} \in \mathbb{Q} \quad \text{矛盾！}", size=28, color=mm.BRANCH_BRIGHT), buff=0.18, border_color=mm.BRANCH_CUT).move_to([2.85, -0.45, 0.0])

        self.play_line(
            7,
            m.FadeOut(comp_title), m.FadeOut(comp_grp),
            m.Create(c2), m.FadeIn(dk_dot), m.FadeIn(dj_dot), m.Write(lk), m.Write(lj), m.FadeIn(p1),
            frac=0.85,
        )
        self.play_line(
            8,
            dj_dot.animate.move_to(dk_dot.get_center()),
            m.FadeOut(lj),
            m.FadeIn(p2),
            frac=0.85,
        )
        self.play_line(9, m.FadeIn(p3), frac=0.85)
        self.play_line(10, m.Indicate(dk_dot, color=mm.BETA_TEAL), frac=0.75)
        self.finish()


# ===========================================================================
# Chapter 07b — 稠密性与扇形全覆盖 (Shots 20–21, 14 lines)
# ===========================================================================
class Ch07bDensityAndSectors(TimedScene):
    def construct(self) -> None:
        tag = chapter_tag("07", "稠密性与第一象限扇形覆盖")
        c_pos = np.array([-2.65, 0.30, 0.0])
        R = 1.95
        rho = 1.0 / math.sqrt(2.0)
        M_bins = 8

        # Line 0-1: Non-repetition != Density; need Pigeonhole Principle
        warn_card = dark_card(T("无重复性  ⇏  稠密性（需额外证明）", size=28, color=mm.BRANCH_BRIGHT), buff=0.20, border_color=mm.BRANCH_CUT).move_to([3.05, 2.15, 0.0])
        c_base = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))

        self.play_line(0, m.FadeIn(tag), m.Create(c_base), m.FadeIn(warn_card), frac=0.85)

        # Equal M = 8 bin dividers
        dividers = m.VGroup(*(
            m.Line(
                c_pos + (R - 0.14) * np.array([np.cos(2 * np.pi * b / M_bins), np.sin(2 * np.pi * b / M_bins), 0.0]),
                c_pos + (R + 0.14) * np.array([np.cos(2 * np.pi * b / M_bins), np.sin(2 * np.pi * b / M_bins), 0.0]),
                color=mm.MUTED, stroke_width=2.0,
            )
            for b in range(M_bins)
        ))
        pigeon_card = dark_card(
            m.VGroup(
                M(r"\rho = \frac{1}{\lambda}, \quad \text{将圆周等分为 } M = 8 \text{ 段}", size=24, color=mm.INK_BRIGHT),
                M(r"0,\; \rho,\; 2\rho,\; \dots,\; M\rho \pmod{1}", size=24, color=mm.BETA_TEAL),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12),
            buff=0.18,
        ).move_to([3.05, 0.85, 0.0])

        self.play_line(1, m.FadeOut(warn_card), m.Create(dividers), frac=0.8)
        self.play_line(2, m.FadeIn(pigeon_card), frac=0.85)

        # Line 3: Place M+1 = 9 points and highlight colliding bin
        k1, k2, d_step, delta_frac, bin_idx = mm.AngleCovering.pigeonhole_close_pair(rho, M_bins)
        p_dots = m.VGroup()
        for k in range(M_bins + 1):
            ang = 2.0 * np.pi * ((k * rho) % 1.0)
            col = mm.NEW_POINT_ORANGE if k in (k1, k2) else mm.BETA_TEAL
            p_dots.add(m.Dot(c_pos + R * np.array([np.cos(ang), np.sin(ang), 0.0]), radius=0.078, color=col))

        bin_arc = m.AnnularSector(
            inner_radius=R - 0.12, outer_radius=R + 0.12,
            start_angle=2.0 * np.pi * bin_idx / M_bins,
            angle=2.0 * np.pi / M_bins,
            fill_color=mm.ALPHA_YELLOW, fill_opacity=0.28, stroke_color=mm.ALPHA_YELLOW, stroke_width=2.0,
        ).move_arc_center_to(c_pos)

        self.play_line(3, m.FadeIn(p_dots), m.FadeIn(bin_arc), frac=0.85)

        # Line 4: Extract tiny effective rotation |delta| < 1/M
        delta_card = dark_card(
            M(rf"|({k2}-{k1})\rho \bmod 1| \approx {abs(delta_frac):.3f} < \frac{{1}}{{8}}", size=25, color=mm.ALPHA_YELLOW),
            buff=0.18, border_color=mm.ALPHA_YELLOW,
        ).move_to([3.05, -0.45, 0.0])
        self.play_line(4, m.FadeIn(delta_card), m.Indicate(p_dots[k1], color=mm.ALPHA_YELLOW), m.Indicate(p_dots[k2], color=mm.ALPHA_YELLOW), frac=0.85)

        # Line 5: Step tiny rotation repeatedly toward any target arc
        target_arc = m.AnnularSector(
            inner_radius=R - 0.12, outer_radius=R + 0.12,
            start_angle=math.radians(150.0), angle=math.radians(28.0),
            fill_color=mm.NEW_POINT_ORANGE, fill_opacity=0.35, stroke_color=mm.NEW_POINT_ORANGE, stroke_width=2.4,
        ).move_arc_center_to(c_pos)
        step_dots = m.VGroup()
        base_ang = 2.0 * np.pi * ((k1 * rho) % 1.0)
        d_rad = 2.0 * np.pi * delta_frac
        for s_i in range(1, 14):
            a_s = base_ang + s_i * d_rad
            step_dots.add(m.Dot(c_pos + R * np.array([np.cos(a_s), np.sin(a_s), 0.0]), radius=0.065, color=mm.ALPHA_BRIGHT))

        self.play_line(5, m.FadeIn(target_arc), m.Create(step_dots), frac=0.88)

        # Line 6: Labels: Irrational Rotation & Dense Set
        dense_badge = dark_card(
            m.VGroup(
                T("无理旋转  (Irrational Rotation)", size=24, color=mm.BETA_TEAL),
                T("稠密集  (Dense Set)", size=24, color=mm.ALPHA_YELLOW),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.10),
            buff=0.18, border_color=mm.BETA_TEAL,
        ).move_to([3.05, -1.65, 0.0])
        self.play_line(6, m.FadeIn(dense_badge), frac=0.85)

        # Shot 21 (Lines 7-13): Distinguish countable dense points != S^1, then full + infinite sector coverage
        self.wait_until(self.line(7).start)
        dist_card = dark_card(
            m.VGroup(
                T("可数稠密点集 ≠ 整个圆周 S¹", size=24, color=mm.BRANCH_BRIGHT),
                M(r"\alpha \in \bigcup_{k\in\mathbb{Z}} \left(2k\pi,\, 2k\pi + \frac{\pi}{2}\right)", size=24, color=mm.Q1_STROKE),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12),
            buff=0.20, border_color=mm.Q1_SECTOR,
        ).move_to([3.05, 1.70, 0.0])
        self.play(
            m.FadeOut(dividers), m.FadeOut(p_dots), m.FadeOut(bin_arc), m.FadeOut(delta_card),
            m.FadeOut(target_arc), m.FadeOut(step_dots), m.FadeOut(pigeon_card), m.FadeOut(dense_badge),
            m.FadeIn(dist_card),
            run_time=0.8,
        )

        # Line 8: Highlight open Q1 sector concept
        q1_demo = m.Sector(
            radius=R, start_angle=0.0, angle=np.pi / 2.0,
            fill_color=mm.Q1_SECTOR, fill_opacity=0.26, stroke_color=mm.Q1_STROKE, stroke_width=2.2,
        ).move_arc_center_to(c_pos)
        self.play_line(8, m.FadeIn(q1_demo), frac=0.8)

        # Line 9: Shrink to first projected sector for lam = sqrt(2), width = pi/(2 sqrt(2))
        lam1 = math.sqrt(2.0)
        w1 = (np.pi / 2.0) / lam1
        cov1 = mm.CoverageVisualizer(lam1, n_bins=120)

        sec0 = m.Sector(
            radius=R, start_angle=0.0, angle=w1,
            fill_color=mm.Q1_SECTOR, fill_opacity=0.28, stroke_color=mm.Q1_STROKE, stroke_width=1.8,
        ).move_arc_center_to(c_pos)
        w_card = dark_card(M(r"\lambda = \sqrt{2}, \;\; \text{扇形宽度 } = \frac{\pi}{2\sqrt{2}}", size=25, color=mm.BETA_TEAL), buff=0.18).move_to([3.05, 0.25, 0.0])
        self.play_line(9, m.ReplacementTransform(q1_demo, sec0), m.FadeIn(w_card), frac=0.85)

        # Line 10-11: Overlay layers k=1..22 + outer multiplicity ring
        ring_5, _ = cov1.build_multiplicity_ring(c_pos, R + 0.08, R + 0.28, range(5))
        ring_22, cnt22 = cov1.build_multiplicity_ring(c_pos, R + 0.08, R + 0.28, range(22))

        secs_22 = m.VGroup(*(
            m.Sector(
                radius=R, start_angle=(2.0 * np.pi * k / lam1) % (2.0 * np.pi), angle=w1,
                fill_color=mm.Q1_SECTOR, fill_opacity=0.14, stroke_color=mm.layer_color(k % 7 - 3), stroke_width=1.1,
            ).move_arc_center_to(c_pos)
            for k in range(1, 22)
        ))
        mult_card = dark_card(M(rf"\text{{前 }} 22 \text{{ 层：全圆最低覆盖 }} \geq {int(cnt22.min())} \text{{ 次}}", size=24, color=mm.ALPHA_YELLOW), buff=0.18).move_to([3.05, -0.95, 0.0])

        self.play_line(10, m.FadeIn(secs_22[:5]), m.FadeIn(ring_5), frac=0.85)
        self.play_line(11, m.FadeIn(secs_22[5:]), m.ReplacementTransform(ring_5, ring_22), m.FadeIn(mult_card), frac=0.88)

        # Line 12-13: Narrower divisor 5*sqrt(2) across 120 layers -> still covers entire circle with infinite multiplicity!
        lam2 = 5.0 * math.sqrt(2.0)
        w2 = (np.pi / 2.0) / lam2
        cov2 = mm.CoverageVisualizer(lam2, n_bins=120)
        ring_5sq, cnt_5sq = cov2.build_multiplicity_ring(c_pos, R + 0.08, R + 0.28, range(120))
        secs_5sq = m.VGroup(*(
            m.Sector(
                radius=R, start_angle=(2.0 * np.pi * k / lam2) % (2.0 * np.pi), angle=w2,
                fill_color=mm.NEW_POINT_ORANGE, fill_opacity=0.07, stroke_color=mm.NEW_POINT_ORANGE, stroke_width=0.5,
            ).move_arc_center_to(c_pos)
            for k in range(120)
        ))
        card_5sq = dark_card(
            m.VGroup(
                M(r"\lambda = 5\sqrt{2}, \;\; \text{宽度 } = \frac{\pi}{10\sqrt{2}}", size=24, color=mm.NEW_POINT_ORANGE),
                M(rf"\text{{120 层最低覆盖 }} \geq {int(cnt_5sq.min())} \text{{ 次 }} \to \infty", size=24, color=mm.ALPHA_YELLOW),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.10),
            buff=0.18, border_color=mm.NEW_POINT_ORANGE,
        ).move_to([3.05, 0.25, 0.0])

        self.play_line(
            12,
            m.FadeOut(sec0), m.FadeOut(secs_22), m.FadeOut(mult_card),
            m.FadeIn(secs_5sq), m.ReplacementTransform(ring_22, ring_5sq), m.FadeOut(w_card), m.FadeIn(card_5sq),
            frac=0.9,
        )
        final_conc = dark_card(T("每一个方向，都被覆盖无穷多次！", size=25, color=mm.BETA_TEAL), buff=0.18, border_color=mm.BETA_TEAL).move_to([3.05, -1.25, 0.0])
        self.play_line(13, m.FadeIn(final_conc), m.Indicate(ring_5sq, color=mm.BETA_TEAL), frac=0.85)
        self.finish()


# ===========================================================================
# Chapter 08 — 数学结构的统一与结尾 (Shots 22–24, 13 lines)
# ===========================================================================
class Ch08GrandSynthesis(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=65.0 * m.DEGREES, theta=-48.0 * m.DEGREES)
        tag = chapter_tag("08", "数学结构的统一")
        self.camera.add_fixed_in_frame_mobjects(tag)

        k_vals = (-2, -1, 0, 1, 2)
        h_pitch = 0.54
        heli = mm.HelicoidSurface(k_range=k_vals, r_min=0.24, r_max=1.45, h=h_pitch, resolution=(2, 24), opacity=0.62, origin=(-2.65, 0.0, 0.0))
        base = mm.PlaneProjection(z_base=-1.95, radius=1.45, origin_xy=(-2.65, 0.0))

        # Shot 22: Summary table on right
        r0 = T("除数         不同终边     性质", size=22, color=mm.INK_BRIGHT)
        r1 = M(r"n \in \mathbb{Z}_{>0} \quad\;\; n \quad\;\;\; \text{有限周期}", size=24, color=mm.BETA_TEAL)
        r2 = M(r"p/q \in \mathbb{Q}_{>0} \quad p \quad\;\;\; \text{有限周期}", size=24, color=mm.ALPHA_YELLOW)
        r3 = M(r"\text{无理数 } \lambda \quad\;\; \infty \quad\;\; \text{无周期且稠密}", size=24, color=mm.NEW_POINT_ORANGE)
        tbl_grp = m.VGroup(r0, m.Line(m.LEFT * 2.2, m.RIGHT * 2.2, color=mm.GRID_DARK, stroke_width=1.5), r1, r2, r3).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18)
        tbl_card = dark_card(tbl_grp, buff=0.24).move_to([3.35, 1.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(tbl_card)

        self.play_line(0, m.FadeIn(tag), m.FadeIn(heli.group), m.FadeIn(base.group), m.FadeIn(tbl_card), frac=0.85, max_dur=1.1)
        self.play_line(1, m.Indicate(r1, color=mm.BETA_TEAL), frac=0.8, max_dur=0.95)
        self.play_line(2, m.Indicate(r2, color=mm.ALPHA_YELLOW), frac=0.8, max_dur=0.95)
        self.play_line(3, m.Indicate(r3, color=mm.NEW_POINT_ORANGE), frac=0.85, max_dur=0.95)

        # Shot 23: Complex powers & covering projection summary
        pow_card = dark_card(
            m.VGroup(
                M(r"z^{1/\lambda} = r^{1/\lambda} e^{i(\theta + 2k\pi)/\lambda} \;\; (z \neq 0)", size=26, color=mm.INK_BRIGHT),
                M(r"\log z \;\text{(无穷多)} \;\cdot\; z^{1/n}\;\text{(}n\text{)} \;\cdot\; z^{q/p}\;\text{(}p\text{)} \;\cdot\; z^{1/\lambda}\;\text{(稠密)}", size=21, color=mm.BETA_TEAL),
                M(r"\text{覆盖投影：}\; (r, \theta) \longmapsto r e^{i\theta} \;\text{（全部分支）}", size=23, color=mm.ALPHA_YELLOW),
            ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16),
            buff=0.22, border_color=mm.BETA_TEAL,
        ).move_to([3.15, -0.85, 0.0])
        self.camera.add_fixed_in_frame_mobjects(pow_card)

        self.play_line(4, m.FadeIn(pow_card), frac=0.8, max_dur=0.95)
        self.play_line(5, m.Indicate(pow_card[1], color=mm.BETA_TEAL), frac=0.8, max_dur=0.95)
        self.play_line(6, m.Indicate(r3, color=mm.NEW_POINT_ORANGE), frac=0.8, max_dur=0.95)
        self.play_line(7, m.FadeOut(tbl_card), pow_card.animate.move_to([3.15, 0.85, 0.0]), frac=0.85, max_dur=0.95)

        # Shot 24: Glide camera smoothly from 3D oblique to top-down (phi -> 0), collapsing helicoid into unit circle!
        final_eq = dark_card(
            m.VGroup(
                M(r"\alpha \longmapsto \frac{\alpha}{n}", size=36, color=mm.ALPHA_YELLOW),
                T("从高中单位圆，到无限延伸的螺旋世界", size=24, color=mm.INK_BRIGHT),
            ).arrange(m.DOWN, buff=0.16),
            buff=0.24, border_color=mm.ALPHA_YELLOW,
        ).move_to([3.15, 0.65, 0.0])
        self.camera.add_fixed_in_frame_mobjects(final_eq)

        # First center helicoid horizontally before top-down transition
        self.wait_until(self.line(8).start)
        self.move_camera(
            phi=0.0 * m.DEGREES,
            theta=-90.0 * m.DEGREES,
            added_anims=[m.FadeOut(pow_card)],
            run_time=2.6,
        )

        # Lines 10-12: Show k in Z -> alpha -> alpha/n reflection
        kz_badge = dark_card(M(r"k \in \mathbb{Z}", size=38, color=mm.BETA_TEAL), buff=0.22).move_to([3.15, 2.15, 0.0])
        self.camera.add_fixed_in_frame_mobjects(kz_badge)
        self.play_line(10, m.FadeIn(kz_badge), frac=0.8, max_dur=1.0)
        self.play_line(11, m.FadeIn(final_eq), frac=0.85, max_dur=1.0)
        self.play_line(12, m.Indicate(final_eq[1], color=mm.ALPHA_YELLOW), frac=0.75, max_dur=1.0)
        self.finish()
