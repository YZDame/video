"""ManimGX 3Blue1Brown-style scenes for 《如果把一个角除以无理数，会发生什么？》 (v2).

Design principles:
- Pure #000000 background with classic 3b1b palette (#58C4DD, #F7D154, #5CD0B3, #FC6255, #FF862F, #83C167)
- Zero top-left chapter tags (replaced by full-width bottom chapter ribbon bar)
- Zero rounded-rectangle boxes around text or formulas; clean floating serif typography (New Computer Modern + Songti SC)
- Chapter 1 opens with the traditional high-school inequality + 八卦图法 (n=2 and n=3) before motivating 3D covering
- All 2D and fixed-in-frame elements strictly above SAFE_BOTTOM = -2.5
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_style import *  # noqa: E402
import math_models as mm    # noqa: E402


def make_bagua_diagram(center: np.ndarray, radius: float, n: int) -> tuple[m.VGroup, m.VGroup, m.VGroup]:
    """Build traditional Chinese high-school 八卦图法 diagram for divisor n (4n slices, labeled 1,2,3,4...).

    Returns:
        (slices_group, labels_group, q1_highlights_group)
    """
    total = 4 * n
    dtheta = (2.0 * np.pi) / total
    slices = m.VGroup()
    labels = m.VGroup()
    highlights = m.VGroup()
    lbl_size = 30 if n <= 2 else 27

    for idx in range(total):
        start_a = idx * dtheta
        mid_a = (idx + 0.5) * dtheta
        num = (idx % 4) + 1
        # Divider ray at start_a (axis lines handled by unit circle, draw internal sub-rays gently)
        if idx % n != 0:
            end_pt = center + radius * np.array([np.cos(start_a), np.sin(start_a), 0.0])
            slices.add(m.DashedLine(center, end_pt, color=mm.AXIS_COLOR, stroke_width=1.4, dash_length=0.07))

        if num == 1:
            sec = m.Sector(
                radius=radius,
                start_angle=start_a,
                angle=dtheta,
                fill_color=mm.Q1_SECTOR,
                fill_opacity=0.28,
                stroke_color=mm.Q1_STROKE,
                stroke_width=1.6,
            ).move_arc_center_to(center)
            highlights.add(sec)

        pos = center + (0.72 * radius) * np.array([np.cos(mid_a), np.sin(mid_a), 0.0])
        col = mm.Q1_STROKE if num == 1 else mm.MUTED
        lbl = M(str(num), size=lbl_size, color=col).move_to(pos)
        labels.add(lbl)

    return slices, labels, highlights


# ===========================================================================
# Chapter 01 — 八卦图法与它的边界 (14 lines: 0..13)
# ===========================================================================
class Ch01Hook(TimedScene):
    def construct(self) -> None:
        c_pos = np.array([-3.05, 0.25, 0.0])
        R = 1.90
        plane = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=True, show_pos_real=True, axis_labels=("x", "y"))

        a30 = math.radians(30.0)
        a15 = math.radians(15.0)
        ray_a, arc_a, dot_a = mm.make_angle_ray_and_arc(c_pos, R, a30, mm.ALPHA_YELLOW, arc_radius=0.62, stroke_width=3.8)
        ray_b, arc_b, dot_b = mm.make_angle_ray_and_arc(c_pos, R, a15, mm.BETA_TEAL, arc_radius=0.98, stroke_width=3.4)
        lbl_a = M(r"\alpha = 30^\circ", size=30, color=mm.ALPHA_YELLOW).next_to(dot_a, m.UR, buff=0.10)
        lbl_b = M(r"\frac{\alpha}{2} = 15^\circ", size=28, color=mm.BETA_TEAL).next_to(dot_b, m.RIGHT, buff=0.12)

        q_txt = M(r"\alpha \in \text{第一象限} \;\Longrightarrow\; \frac{\alpha}{2},\; \frac{\alpha}{3} \text{ 在哪？}", size=28, color=mm.INK_BRIGHT).move_to([2.85, 2.05, 0.0])

        # Line 0: Intro
        self.play_line(0, m.Create(plane), frac=0.85)
        # Line 1: Question
        self.play_line(1, m.Create(ray_a), m.Create(arc_a), m.GrowFromCenter(dot_a), m.Write(lbl_a), m.FadeIn(q_txt), frac=0.88)
        # Line 2: 30 deg -> 15 deg
        self.play_line(2, m.Create(ray_b), m.Create(arc_b), m.GrowFromCenter(dot_b), m.Write(lbl_b), frac=0.85)

        # Line 3: 390 deg -> 195 deg (Q3)
        spiral_1 = m.ParametricFunction(
            lambda t: c_pos + (0.26 + 0.16 * (t / (2.0 * np.pi))) * np.array([np.cos(t), np.sin(t), 0.0]),
            t_range=[0.0, math.radians(390.0)], color=mm.ALPHA_YELLOW, stroke_width=2.6,
        )
        alpha_390 = M(r"\alpha = 390^\circ", size=30, color=mm.ALPHA_YELLOW).next_to(dot_a, m.UR, buff=0.10)
        a195 = math.radians(195.0)
        ray_195, arc_195, dot_195 = mm.make_angle_ray_and_arc(c_pos, R, a195, mm.NEW_POINT_ORANGE, arc_radius=0.84, stroke_width=3.4)
        lbl_195 = M(r"195^\circ", size=28, color=mm.NEW_POINT_ORANGE).next_to(dot_195, m.DL, buff=0.10)
        self.play_line(
            3,
            m.FadeOut(arc_a), m.Create(spiral_1), m.Transform(lbl_a, alpha_390),
            m.Create(ray_195), m.Create(arc_195), m.GrowFromCenter(dot_195), m.Write(lbl_195),
            frac=0.90,
        )

        # Lines 4-5: Traditional inequality method
        ineq1 = M(r"2k\pi < \alpha < 2k\pi + \frac{\pi}{2} \quad (k \in \mathbb{Z})", size=28, color=mm.ALPHA_YELLOW).move_to([2.85, 1.10, 0.0])
        ineq2 = M(r"k\pi < \frac{\alpha}{2} < k\pi + \frac{\pi}{4} \;\; (\text{分 } k \text{ 奇偶讨论})", size=26, color=mm.BETA_TEAL).move_to([2.85, 0.30, 0.0])
        self.play_line(4, m.FadeIn(ineq1), frac=0.85)
        self.play_line(5, m.FadeIn(ineq2), frac=0.85)

        # Lines 6-8: Introduce 八卦图法 (n = 2)
        bg_title = T("八卦图法：n = 2（每个象限分 2 份）", size=26, color=mm.INK_BRIGHT).move_to([2.85, 2.05, 0.0])
        bg_rule = m.Line(m.LEFT * 2.2, m.RIGHT * 2.2, color=mm.AXIS_COLOR, stroke_width=1.4).next_to(bg_title, m.DOWN, buff=0.14)
        self.play_line(
            6,
            m.FadeOut(q_txt), m.FadeOut(ineq1), m.FadeOut(ineq2),
            m.FadeOut(ray_a), m.FadeOut(dot_a), m.FadeOut(lbl_a), m.FadeOut(spiral_1),
            m.FadeOut(ray_b), m.FadeOut(arc_b), m.FadeOut(dot_b), m.FadeOut(lbl_b),
            m.FadeOut(ray_195), m.FadeOut(arc_195), m.FadeOut(dot_195), m.FadeOut(lbl_195),
            m.FadeIn(bg_title), m.Create(bg_rule),
            frac=0.85,
        )

        # Replace plane Q1 tint with clean circle for Bagua n=2
        clean_circle = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=False, axis_labels=("x", "y"))
        slices2, labels2, hl2 = make_bagua_diagram(c_pos, R, 2)
        step_n2_desc = M(r"\text{共 } 8 \text{ 份，逆时针标 } 1, 2, 3, 4, 1, 2, 3, 4", size=25, color=mm.MUTED).move_to([2.85, 1.15, 0.0])
        ans_n2 = M(r"\frac{\alpha}{2} \text{ 标 } 1 \text{ 区域} \;\Longrightarrow\; \text{第 I、III 象限}", size=27, color=mm.Q1_STROKE).move_to([2.85, 0.35, 0.0])

        self.play_line(7, m.FadeOut(plane), m.FadeIn(clean_circle), m.Create(slices2), m.FadeIn(labels2), m.FadeIn(step_n2_desc), frac=0.88)
        self.play_line(8, m.FadeIn(hl2), m.FadeIn(ans_n2), frac=0.85)

        # Line 9: Bagua for n = 3 (12 slices -> Q1, Q2, Q3)
        bg_title3 = T("八卦图法：n = 3（每个象限分 3 份）", size=26, color=mm.INK_BRIGHT).move_to([2.85, 2.05, 0.0])
        slices3, labels3, hl3 = make_bagua_diagram(c_pos, R, 3)
        ans_n3 = M(r"\frac{\alpha}{3} \text{ 标 } 1 \text{ 区域} \;\Longrightarrow\; \text{第 I、II、III 象限}", size=27, color=mm.Q1_STROKE).move_to([2.85, 0.35, 0.0])
        self.play_line(
            9,
            m.Transform(bg_title, bg_title3),
            m.ReplacementTransform(slices2, slices3),
            m.ReplacementTransform(labels2, labels3),
            m.ReplacementTransform(hl2, hl3),
            m.FadeOut(step_n2_desc),
            m.Transform(ans_n2, ans_n3),
            frac=0.90,
        )

        # Lines 10-13: Two deep follow-up questions
        q_hdr = T("两个进一步的问题：", size=26, color=mm.ALPHA_YELLOW).move_to([2.85, -0.45, 0.0])
        q1_ask = T("1. 八卦图法背后的几何原理是什么？", size=24, color=mm.INK_BRIGHT).move_to([2.85, -1.05, 0.0])
        q2_ask = M(r"2.\;\text{若除数为 } \frac{5}{3} \text{ 或 } \sqrt{2}\text{，无法等分怎么办？}", size=24, color=mm.NEW_POINT_ORANGE).move_to([2.85, -1.65, 0.0])
        q_hdr.align_to(bg_rule, m.LEFT)
        q1_ask.align_to(bg_rule, m.LEFT)
        q2_ask.align_to(bg_rule, m.LEFT)

        self.play_line(10, m.FadeIn(q_hdr), frac=0.80)
        self.play_line(11, m.FadeIn(q1_ask), frac=0.85)
        self.play_line(12, m.FadeIn(q2_ask), frac=0.85)
        self.play_line(13, m.Indicate(q2_ask, color=mm.NEW_POINT_ORANGE), frac=0.80)
        self.finish()


# ===========================================================================
# Chapter 02 — 螺旋与黎曼面 (21 lines: 0..20)
# ===========================================================================
class Ch02HelixAndRiemann(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=0.0, theta=-90.0 * m.DEGREES)
        R = 1.55
        z_base = -1.75
        h_pitch = 0.62
        c_pitch = h_pitch / (2.0 * np.pi)

        base_plane = mm.PlaneProjection(z_base=z_base, radius=R, origin_xy=(0.0, 0.0))
        self.add(base_plane.group)

        t_lbl = T("终边方向 θ mod 2π 周期重复", size=26, color=mm.BETA_TEAL)
        k_lbl = T("平面圆周丢失了旋转圈数 k", size=26, color=mm.BRANCH_CUT)
        hud_col = m.VGroup(t_lbl, k_lbl).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.20).move_to([4.15, 1.50, 0.0])
        self.camera.add_fixed_in_frame_mobjects(hud_col)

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

        # Lines 0-3
        self.play_line(0, m.FadeIn(base_ray), m.FadeIn(base_dot), frac=0.35, max_dur=0.8)
        dt0 = max(0.3, self.line(0).end - self.now())
        self.play(sweep_anim(0.0, 2.0 * np.pi + 0.52, dt0))

        self.play_line(1, m.FadeIn(t_lbl), frac=0.65, max_dur=1.1)
        self.wait_until(self.line(2).start)
        dt2 = max(0.4, (self.line(2).end - self.line(2).start) * 0.9)
        self.play(sweep_anim(2.0 * np.pi + 0.52, 6.0 * np.pi + 0.52, dt2), m.FadeIn(k_lbl))

        self.play_line(3, m.Indicate(k_lbl, color=mm.ALPHA_YELLOW), frac=0.75, max_dur=1.0)

        # Lines 4-8: Lift into 3D helix
        z_start = -1.25
        helix = m.ParametricFunction(
            lambda t: np.array([R * np.cos(t), R * np.sin(t), z_start + c_pitch * t]),
            t_range=[0.0, 6.2 * np.pi],
            color=mm.BETA_TEAL,
            stroke_width=4.0,
        )
        eq_helix = M(r"\gamma(t) = (\cos t,\, \sin t,\, c t)", size=30, color=mm.INK_BRIGHT).move_to([4.15, 2.75, 0.0])
        self.camera.add_fixed_in_frame_mobjects(eq_helix)

        self.wait_until(self.line(4).start)
        self.move_camera(
            phi=66.0 * m.DEGREES, theta=-55.0 * m.DEGREES,
            added_anims=[m.FadeOut(hud_col)],
            run_time=max(1.1, (self.line(4).end - self.line(4).start) * 0.9),
        )
        self.play_line(5, m.Create(helix), m.FadeIn(eq_helix), frac=0.92)

        alpha0 = math.radians(30.0)
        pts_3d = [np.array([R * np.cos(alpha0), R * np.sin(alpha0), z_start + c_pitch * (alpha0 + 2.0 * np.pi * k)]) for k in range(3)]
        dots_3d = m.VGroup(*(m.Dot3D(p, radius=0.085, resolution=(5, 5), color=mm.ALPHA_YELLOW) for p in pts_3d))
        guide_line, proj_dot = base_plane.drop_guide(pts_3d[-1], dot_color=mm.NEW_POINT_ORANGE)
        proj_lbl = T("俯视重合于同一点", size=25, color=mm.NEW_POINT_ORANGE).move_to([4.15, 1.80, 0.0])
        self.camera.add_fixed_in_frame_mobjects(proj_lbl)

        self.play_line(6, m.FadeIn(dots_3d), m.Create(guide_line), m.FadeIn(proj_dot), frac=0.88)

        self.wait_until(self.line(7).start)
        self.move_camera(phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES, added_anims=[m.FadeIn(proj_lbl)], run_time=max(1.0, (self.line(7).end - self.line(7).start) * 0.85))

        self.wait_until(self.line(8).start)
        self.move_camera(phi=66.0 * m.DEGREES, theta=-48.0 * m.DEGREES, run_time=max(1.1, (self.line(8).end - self.line(8).start) * 0.88))

        # Lines 9-15: Helicoid + slit plane gluing
        r_min, r_max = 0.24, 1.55
        k_vals = (-2, -1, 0, 1, 2)
        helicoid_intro = mm.HelicoidSurface(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 24), opacity=0.56)

        self.play_line(
            9,
            m.FadeOut(base_plane.group), m.FadeOut(base_ray), m.FadeOut(base_dot),
            m.FadeOut(dots_3d), m.FadeOut(guide_line), m.FadeOut(proj_dot),
            m.FadeOut(helix), m.FadeOut(eq_helix), m.FadeOut(proj_lbl),
            m.FadeIn(helicoid_intro.group),
            frac=0.88, max_dur=1.4,
        )

        q_construct = T("螺旋面如何由复平面构造？", size=28, color=mm.ALPHA_YELLOW).move_to([4.05, 2.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(q_construct)
        self.play_line(10, m.FadeIn(q_construct), frac=0.80, max_dur=1.0)

        slit_stack = mm.SlitPlane(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 24), opacity=0.58)
        stack_note = m.VGroup(
            M(r"\dots,\, P_{-2},\, P_{-1},\, P_0,\, P_1,\, P_2,\, \dots", size=26, color=mm.INK_BRIGHT),
            T("用整数 k 为各层编号", size=24, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).move_to([-4.25, 1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(stack_note)

        self.play_line(11, m.FadeOut(helicoid_intro.group), m.FadeOut(q_construct), m.FadeIn(slit_stack.group), m.FadeIn(stack_note), frac=0.88, max_dur=1.3)

        puncture_rings = m.VGroup(*(
            m.Circle(radius=r_min, color=mm.BRANCH_CUT, stroke_width=2.6).shift([0, 0, k * h_pitch])
            for k in k_vals
        ))
        excl_lbl = M(r"z = 0 \text{ 被挖去（} r > 0 \text{）}", size=26, color=mm.BRANCH_BRIGHT).move_to([4.25, 2.25, 0.0])
        self.camera.add_fixed_in_frame_mobjects(excl_lbl)
        self.play_line(12, m.Create(puncture_rings), m.FadeIn(excl_lbl), frac=0.85, max_dur=1.1)

        gluing = mm.SheetGluing(slit_stack)
        cut_lbl = m.VGroup(
            T("沿正实轴剪开：", size=24, color=mm.INK_BRIGHT),
            M(r"\theta = 0^+ \;\; \text{与} \;\; \theta = 2\pi^-", size=26, color=mm.BRANCH_BRIGHT),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.10).move_to([4.25, 1.05, 0.0])
        self.camera.add_fixed_in_frame_mobjects(cut_lbl)

        def _open_upd(mob, alpha):
            slit_stack.apply_state(open_t=alpha, glue_s=0.0)

        self.wait_until(self.line(13).start)
        self.play(
            m.FadeOut(puncture_rings),
            m.UpdateFromAlphaFunc(m.VMobject(stroke_opacity=0.0, fill_opacity=0.0), _open_upd, run_time=min(2.2, max(0.8, (self.line(13).end - self.line(13).start) * 0.88))),
            m.FadeIn(cut_lbl),
        )

        gluing.update_connectors(open_t=1.0, glue_s=0.0)
        glue_lbl = M(r"H_k(r, 2\pi^-) \;\longleftrightarrow\; H_{k+1}(r, 0^+)", size=26, color=mm.ALPHA_YELLOW).move_to([4.15, -0.10, 0.0])
        self.camera.add_fixed_in_frame_mobjects(glue_lbl)
        self.play_line(14, m.Create(gluing.connectors), m.FadeIn(glue_lbl), frac=0.85, max_dur=1.2)

        def _glue_upd(mob, alpha):
            slit_stack.apply_state(open_t=1.0, glue_s=alpha)
            gluing.update_connectors(open_t=1.0, glue_s=alpha)

        eq_heli = M(r"\mathbf{X}(r,\theta) = (r\cos\theta,\, r\sin\theta,\, c\theta), \;\; r>0", size=26, color=mm.INK_BRIGHT).move_to([-3.95, -1.75, 0.0])
        self.camera.add_fixed_in_frame_mobjects(eq_heli)

        self.wait_until(self.line(15).start)
        dur_glue = min(3.0, max(1.6, (self.line(15).end - self.line(15).start) * 0.85))
        self.move_camera(
            phi=64.0 * m.DEGREES, theta=-32.0 * m.DEGREES,
            added_anims=[
                m.UpdateFromAlphaFunc(m.VMobject(stroke_opacity=0.0, fill_opacity=0.0), _glue_upd, run_time=dur_glue),
                m.FadeIn(eq_heli),
            ],
            run_time=dur_glue,
        )
        self.play(m.FadeOut(gluing.connectors), m.FadeOut(cut_lbl), m.FadeOut(glue_lbl), m.FadeOut(excl_lbl), run_time=0.45)

        # Lines 16-20: Orbit & log z Riemann surface
        base_proj = mm.PlaneProjection(z_base=-2.15, radius=r_max, origin_xy=(0.0, 0.0))
        r_orb = 1.08

        def _orb_pt(t: float) -> np.ndarray:
            return np.array([r_orb * np.cos(t), r_orb * np.sin(t), c_pitch * t])

        p_init = _orb_pt(0.45)
        b_init = np.array([p_init[0], p_init[1], base_proj.z_base])
        orb_dot = m.Dot3D(p_init, radius=0.085, resolution=(5, 5), color=mm.ALPHA_YELLOW)
        proj_line = m.DashedLine(p_init, b_init, color=mm.PROJ_LINE, stroke_width=2.0, stroke_opacity=0.65, dash_length=0.09)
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

        step_eq = M(r"\theta \longmapsto \theta + 2\pi", size=32, color=mm.ALPHA_YELLOW).move_to([4.20, 2.20, 0.0])
        self.camera.add_fixed_in_frame_mobjects(step_eq)

        self.play_line(16, m.FadeIn(base_proj.group), m.FadeIn(orb_dot), m.FadeIn(proj_line), m.FadeIn(proj_dot), m.FadeIn(step_eq), frac=0.28, max_dur=0.8)
        dt16 = min(2.4, max(0.8, self.line(16).end - self.now()))
        self.play(orbit_anim(0.45, 0.45 + 2.0 * np.pi, dt16))

        step_back = M(r"\theta \longmapsto \theta - 2\pi", size=32, color=mm.BETA_TEAL).move_to([4.20, 2.20, 0.0])
        self.camera.add_fixed_in_frame_mobjects(step_back)
        self.wait_until(self.line(17).start)
        dt17 = min(2.0, max(0.7, (self.line(17).end - self.line(17).start) * 0.85))
        self.play(orbit_anim(0.45 + 2.0 * np.pi, 0.45, dt17), m.FadeOut(step_eq), m.FadeIn(step_back))

        self.play_line(18, m.Indicate(proj_dot, color=mm.NEW_POINT_ORANGE), m.Indicate(base_proj.circle, color=mm.INK_BRIGHT), frac=0.85, max_dur=1.0)

        log_grp = m.VGroup(
            T("去心复平面万有覆盖 · log z 黎曼面", size=24, color=mm.BETA_TEAL),
            M(r"\log z = \ln r + i(\theta + 2k\pi), \;\; z \neq 0", size=26, color=mm.INK_BRIGHT),
            M(r"\text{覆盖投影：}(r, \theta) \longmapsto r e^{i\theta}", size=22, color=mm.MUTED),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).move_to([4.05, 0.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(log_grp)

        self.play_line(19, m.FadeIn(log_grp), frac=0.85, max_dur=1.1)
        self.wait_until(self.line(20).start)
        dt20 = min(2.2, max(0.8, (self.line(20).end - self.line(20).start) * 0.85))
        self.play(orbit_anim(0.45, 0.45 + 2.0 * np.pi, dt20))
        self.finish()


# ===========================================================================
# Chapter 03 — 整数分角与复数开方 (20 lines: 0..19)
# ===========================================================================
class Ch03IntAndRoots(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=66.0 * m.DEGREES, theta=-90.0 * m.DEGREES)
        k_vals = (-2, -1, 0, 1, 2)
        h_pitch = 0.56
        r_min, r_max = 0.22, 1.45

        heli_center = mm.HelicoidSurface(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 24), opacity=0.44)
        q1_center = mm.QuadrantSector(k_range=k_vals, r_min=r_min, r_max=r_max, h=h_pitch, resolution=(2, 6), opacity=0.86)
        q1_eq = M(r"2k\pi < \alpha < 2k\pi + \frac{\pi}{2}, \quad k \in \mathbb{Z}", size=30, color=mm.Q1_STROKE).move_to([3.95, 2.50, 0.0])
        self.camera.add_fixed_in_frame_mobjects(q1_eq)

        self.play_line(0, m.FadeIn(heli_center.group), frac=0.85, max_dur=1.1)
        self.play_line(1, m.FadeIn(q1_center.patches[0]), frac=0.80, max_dur=1.0)
        self.play_line(2, *(m.FadeIn(q1_center.patches[k]) for k in k_vals if k != 0), m.FadeIn(q1_eq), frac=0.85, max_dur=1.1)

        self.wait_until(self.line(3).start)
        self.move_camera(phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES, run_time=1.2)
        self.wait(0.7)
        self.move_camera(phi=66.0 * m.DEGREES, theta=-90.0 * m.DEGREES, run_time=1.1)

        # Lines 4-9: Angular compression + explicit connection to 八卦图法
        heli_left = mm.HelicoidSurface(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 24), opacity=0.42, origin=(-4.35, 0.0, -0.15))
        q1_left = mm.QuadrantSector(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 6), opacity=0.85, origin=(-4.35, 0.0, -0.15))

        heli_mid = mm.HelicoidSurface(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 24), opacity=0.42, origin=(-0.15, 0.0, -0.15))
        q1_mid = mm.QuadrantSector(k_range=k_vals, r_min=0.20, r_max=1.22, h=0.48, resolution=(2, 6), opacity=0.85, origin=(-0.15, 0.0, -0.15))

        lbl_v1 = T("1. 原螺旋面 (θ)", size=24, color=mm.ALPHA_YELLOW).move_to([-4.35, 2.55, 0.0])
        lbl_v2 = T("2. 角度压缩 (θ/n)", size=24, color=mm.BETA_TEAL).move_to([-0.15, 2.55, 0.0])
        lbl_v3 = T("3. 单位圆投影", size=24, color=mm.INK_BRIGHT).move_to([4.15, 2.55, 0.0])
        arr12 = M(r"\longrightarrow", size=34, color=mm.MUTED).move_to([-2.25, 0.0, 0.0])
        arr23 = M(r"\longrightarrow", size=34, color=mm.MUTED).move_to([1.95, 0.0, 0.0])

        c_right = np.array([4.15, 0.15, 0.0])
        circle_2d = mm.make_unit_circle_2d(c_right, radius=1.50, show_q1=False, show_pos_real=True, show_axes_labels=False)
        sec_n1 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=1, fill_opacity=0.40)
        n_badge = M(r"n = 1 \;\; (0^\circ,\, 90^\circ)", size=26, color=mm.BETA_TEAL).move_to([4.15, -1.95, 0.0])
        map_eq = M(r"\mathbf{X}_n(r,\theta) = \left(r\cos\frac{\theta}{n},\, r\sin\frac{\theta}{n},\, c\frac{\theta}{n}\right)", size=26, color=mm.INK_BRIGHT).move_to([-2.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(lbl_v1, lbl_v2, lbl_v3, arr12, arr23, circle_2d, sec_n1, n_badge, map_eq)

        self.play_line(
            4,
            m.FadeOut(heli_center.group), m.FadeOut(q1_center.group), m.FadeOut(q1_eq),
            m.FadeIn(heli_left.group), m.FadeIn(q1_left.group),
            m.FadeIn(heli_mid.group), m.FadeIn(q1_mid.group),
            m.FadeIn(lbl_v1), m.FadeIn(lbl_v2), m.FadeIn(lbl_v3), m.FadeIn(arr12), m.FadeIn(arr23),
            m.FadeIn(circle_2d), m.FadeIn(sec_n1), m.FadeIn(n_badge), m.FadeIn(map_eq),
            frac=0.85, max_dur=1.2,
        )

        sec_n2 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=2, fill_opacity=0.42)
        badge_n2 = M(r"n = 2:\; (0^\circ, 45^\circ),\, (180^\circ, 225^\circ)", size=24, color=mm.BETA_TEAL).move_to([4.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(sec_n2, badge_n2)

        self.play_line(
            5,
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 1.0, 2.0, run_time=2.2),
            m.ReplacementTransform(sec_n1, sec_n2),
            m.FadeOut(n_badge), m.FadeIn(badge_n2),
            frac=0.90, max_dur=2.2,
        )
        self.play_line(6, m.Indicate(sec_n2[0], color=mm.ALPHA_YELLOW), m.Indicate(sec_n2[1], color=mm.ALPHA_YELLOW), frac=0.85, max_dur=1.1)

        sec_n3 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=3, fill_opacity=0.44)
        badge_n3 = M(r"n = 3:\; \text{与八卦图法完全吻合（I、II、III）}", size=22, color=mm.BETA_TEAL).move_to([4.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(sec_n3, badge_n3)
        self.play_line(
            7,
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 2.0, 3.0, run_time=2.0),
            m.ReplacementTransform(sec_n2, sec_n3),
            m.FadeOut(badge_n2), m.FadeIn(badge_n3),
            frac=0.90, max_dur=2.0,
        )

        self.play_line(8, m.Indicate(map_eq, color=mm.ALPHA_YELLOW), m.Indicate(sec_n3, color=mm.Q1_STROKE), frac=0.80, max_dur=1.1)

        sec_n4 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=4, fill_opacity=0.46)
        badge_n4 = M(r"n = 4:\; \text{宽度 } \frac{\pi}{8}", size=24, color=mm.BETA_TEAL).move_to([4.15, -1.95, 0.0])
        sec_n6 = mm.QuadrantSector.projected_2d_sectors(c_right, 1.50, n=6, fill_opacity=0.48)
        badge_n6 = M(r"n = 6:\; \text{6 个扇形，宽度 } \frac{\pi}{12}", size=24, color=mm.ALPHA_YELLOW).move_to([4.15, -1.95, 0.0])
        self.camera.add_fixed_in_frame_mobjects(sec_n4, badge_n4, sec_n6, badge_n6)

        self.wait_until(self.line(9).start)
        self.play(
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 3.0, 4.0, run_time=1.3),
            m.ReplacementTransform(sec_n3, sec_n4),
            m.FadeOut(badge_n3), m.FadeIn(badge_n4),
            run_time=1.3,
        )
        self.play(
            mm.AngularScaling.make_scale_animation([heli_mid, q1_mid], 4.0, 6.0, run_time=1.5),
            m.ReplacementTransform(sec_n4, sec_n6),
            m.FadeOut(badge_n4), m.FadeIn(badge_n6),
            run_time=1.5,
        )

        # Lines 10-14: Complex roots of unity x^n = 1
        self.wait_until(self.line(10).start)
        self.move_camera(phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES, run_time=0.6)
        c_left = np.array([-2.65, 0.30, 0.0])
        R2 = 1.90
        c_plane = mm.make_unit_circle_2d(c_left, radius=R2, show_q1=False, show_pos_real=True, axis_labels=(r"\mathrm{Re}", r"\mathrm{Im}"))
        a_z = math.radians(48.0)
        ray_z, arc_z, dot_z = mm.make_angle_ray_and_arc(c_left, R2 * 0.85, a_z, mm.ALPHA_YELLOW, arc_radius=0.62)
        lbl_z = M(r"z = r e^{i\theta}", size=32, color=mm.ALPHA_YELLOW).next_to(dot_z, m.UR, buff=0.12)

        polar_grp = m.VGroup(
            M(r"z = r(\cos\theta + i\sin\theta) = r e^{i\theta}", size=30, color=mm.INK_BRIGHT),
            M(r"e^{i\theta} = e^{i(\theta + 2k\pi)} \;\; (z \neq 0)", size=30, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.22).move_to([3.05, 1.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(c_plane, ray_z, arc_z, dot_z, lbl_z, polar_grp)

        self.play(
            m.FadeOut(heli_left.group), m.FadeOut(q1_left.group),
            m.FadeOut(heli_mid.group), m.FadeOut(q1_mid.group),
            m.FadeOut(lbl_v1), m.FadeOut(lbl_v2), m.FadeOut(lbl_v3), m.FadeOut(arr12), m.FadeOut(arr23),
            m.FadeOut(circle_2d), m.FadeOut(sec_n6), m.FadeOut(badge_n6), m.FadeOut(map_eq),
            m.Create(c_plane),
            run_time=0.8,
        )

        self.play_line(11, m.Create(ray_z), m.Create(arc_z), m.GrowFromCenter(dot_z), m.Write(lbl_z), m.FadeIn(polar_grp), frac=0.88, max_dur=1.3)

        eq_unity = m.VGroup(
            M(r"x^n = 1", size=38, color=mm.ALPHA_YELLOW),
            M(r"x_k = e^{2k\pi i / n}, \quad k=0,\dots,n-1", size=28, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([3.05, 1.45, 0.0])
        self.camera.add_fixed_in_frame_mobjects(eq_unity)
        self.play_line(12, m.FadeOut(ray_z), m.FadeOut(arc_z), m.FadeOut(dot_z), m.FadeOut(lbl_z), m.FadeOut(polar_grp), m.FadeIn(eq_unity), frac=0.85, max_dur=1.1)

        u2 = mm.RootOfUnity.build(c_left, R2, 2)
        u3 = mm.RootOfUnity.build(c_left, R2, 3)
        n_tag23 = M(r"n = 2,\; 3", size=30, color=mm.BETA_TEAL).move_to([3.05, -0.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(u2, u3, n_tag23)
        self.wait_until(self.line(13).start)
        self.play(m.FadeIn(u2), m.FadeIn(n_tag23), run_time=0.9)
        self.play(m.ReplacementTransform(u2, u3), run_time=1.0)

        u4 = mm.RootOfUnity.build(c_left, R2, 4)
        u5 = mm.RootOfUnity.build(c_left, R2, 5)
        u6 = mm.RootOfUnity.build(c_left, R2, 6)
        n_tag6 = M(r"n = 4, 5, 6:\; \text{正 } n \text{ 边形}", size=28, color=mm.ALPHA_YELLOW).move_to([3.05, -0.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(u4, u5, u6, n_tag6)
        self.wait_until(self.line(14).start)
        self.play(m.ReplacementTransform(u3, u4), m.FadeOut(n_tag23), m.FadeIn(n_tag6), run_time=0.9)
        self.play(m.ReplacementTransform(u4, u5), run_time=0.9)
        self.play(m.ReplacementTransform(u5, u6), run_time=0.9)

        # Lines 15-19: w^n = z closed Riemann surface
        w_eq = m.VGroup(
            M(r"w^n = z \;\; (z \neq 0)", size=30, color=mm.INK_BRIGHT),
            M(r"w_k = r^{1/n} e^{i(\theta + 2k\pi)/n}", size=26, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).move_to([3.65, 2.55, 0.0])
        self.camera.add_fixed_in_frame_mobjects(w_eq)

        self.play_line(15, m.FadeOut(u6), m.FadeOut(c_plane), m.FadeOut(eq_unity), m.FadeOut(n_tag6), m.FadeIn(w_eq), frac=0.85, max_dur=1.1)

        rs2 = mm.RootRiemannSurface(n=2, r_min=0.22, r_max=1.55, height_scale=0.68, resolution=(3, 32), origin=(-1.85, 0.0, 0.0))
        w_center = np.array([3.65, -0.55, 0.0])
        w_r = 1.15
        w_plane = mm.make_unit_circle_2d(w_center, radius=w_r, show_q1=False, show_pos_real=True, axis_labels=(r"\mathrm{Re}\,w", r"\mathrm{Im}\,w"))
        w_lbl = T("输出 w 平面（分支切换）", size=24, color=mm.BETA_TEAL).move_to([3.65, 1.55, 0.0])
        rs_lbl = M(r"w^2 = z \text{ 双叶闭合黎曼面}", size=26, color=mm.INK_BRIGHT).move_to([-2.35, 2.45, 0.0])
        self.camera.add_fixed_in_frame_mobjects(w_plane, w_lbl, rs_lbl)

        self.wait_until(self.line(16).start)
        self.move_camera(
            phi=62.0 * m.DEGREES, theta=-55.0 * m.DEGREES,
            added_anims=[m.FadeIn(rs2.surface), m.FadeIn(w_plane), m.FadeIn(w_lbl), m.FadeIn(rs_lbl)],
            run_time=1.3,
        )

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

        self.play_line(17, m.FadeIn(surf_dot), m.FadeIn(w_ray), m.FadeIn(w_dot), frac=0.25, max_dur=0.7)
        dt17 = min(2.3, max(0.8, self.line(17).end - self.now()))
        self.play(root_anim(rs2, surf_dot, w_ray, w_dot, 2, 0.0, 2.0 * np.pi, dt17))

        self.wait_until(self.line(18).start)
        dt18 = min(2.2, max(0.8, (self.line(18).end - self.line(18).start) * 0.9))
        self.play(root_anim(rs2, surf_dot, w_ray, w_dot, 2, 2.0 * np.pi, 4.0 * np.pi, dt18))

        rs3 = mm.RootRiemannSurface(n=3, r_min=0.22, r_max=1.55, height_scale=0.68, resolution=(3, 48), origin=(-1.85, 0.0, 0.0))
        rs3_lbl = M(r"w^3 = z \text{ 三叶有限重覆盖（绕 3 周闭合）}", size=24, color=mm.INK_BRIGHT).move_to([-2.15, 2.45, 0.0])
        self.camera.add_fixed_in_frame_mobjects(rs3_lbl)
        surf_dot3 = m.Dot3D(rs3.point_at(r_pt, 0.0), radius=0.095, resolution=(5, 5), color=mm.ALPHA_YELLOW)
        w_dot3 = m.Dot(w_p0, radius=0.095, color=mm.NEW_POINT_ORANGE)
        w_ray3 = m.Line(w_center, w_p0, color=mm.BETA_TEAL, stroke_width=3.2)
        self.camera.add_fixed_in_frame_mobjects(w_ray3, w_dot3)

        self.wait_until(self.line(19).start)
        self.play(
            m.FadeOut(rs2.surface), m.FadeOut(surf_dot), m.FadeOut(w_ray), m.FadeOut(w_dot),
            m.FadeIn(rs3.surface), m.FadeIn(surf_dot3), m.FadeIn(w_ray3), m.FadeIn(w_dot3),
            m.FadeOut(rs_lbl), m.FadeIn(rs3_lbl),
            run_time=0.75,
        )
        dt19 = min(2.8, max(0.9, self.line(19).end - self.now()))
        self.play(root_anim(rs3, surf_dot3, w_ray3, w_dot3, 3, 0.0, 6.0 * np.pi, dt19))
        self.finish()


# ===========================================================================
# Chapter 04 — 有理数除数 (10 lines: 0..9)
# ===========================================================================
class Ch04Rationals(TimedScene):
    def construct(self) -> None:
        c_pos = np.array([-2.65, 0.30, 0.0])
        R = 1.95
        alpha0 = math.radians(30.0)
        circle_grp = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))

        ray_a0, arc_a0, dot_a0 = mm.make_angle_ray_and_arc(c_pos, R, alpha0, mm.ALPHA_YELLOW, arc_radius=0.52, stroke_width=3.2)
        lbl_a0 = M(r"\alpha_0 = 30^\circ", size=30, color=mm.ALPHA_YELLOW).next_to(dot_a0, m.UR, buff=0.10)

        def build_rational_pts(lam: float, steps: int):
            angs = mm.AngleCovering.projected_angles(alpha0, lam, range(steps))
            dots, rays, chords = m.VGroup(), m.VGroup(), m.VGroup()
            pts = [c_pos + R * np.array([np.cos(a), np.sin(a), 0.0]) for a in angs]
            for idx, (ang, pt) in enumerate(zip(angs, pts)):
                col = mm.NEW_POINT_ORANGE if idx == len(pts) - 1 else mm.BETA_TEAL
                dots.add(m.Dot(pt, radius=0.088, color=col))
                rays.add(m.Line(c_pos, pt, color=mm.BETA_TEAL, stroke_width=2.4, stroke_opacity=0.70))
                if idx > 0:
                    chords.add(m.Line(pts[idx - 1], pt, color=mm.PROJ_LINE, stroke_width=1.8, stroke_opacity=0.50))
            return angs, pts, dots, rays, chords

        eq_gen = m.VGroup(
            M(r"\alpha_k = \alpha_0 + 2k\pi", size=30, color=mm.ALPHA_YELLOW),
            M(r"\beta_k = \frac{\alpha_0 + 2k\pi}{\lambda}", size=32, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([3.05, 1.55, 0.0])

        self.play_line(0, m.Create(circle_grp), frac=0.85)
        self.play_line(1, m.Create(ray_a0), m.Create(arc_a0), m.GrowFromCenter(dot_a0), m.Write(lbl_a0), m.FadeIn(eq_gen), frac=0.88)

        _, _, d3, r3, c3 = build_rational_pts(3.0, 3)
        lbl_l3 = M(r"\lambda = 3:\; \Delta\beta = \frac{2\pi}{3} \;\; (3\text{ 个点})", size=28, color=mm.BETA_TEAL).move_to([3.05, -0.20, 0.0])
        self.play_line(2, m.Create(r3), m.FadeIn(d3), m.Create(c3), m.FadeIn(lbl_l3), frac=0.85)

        _, _, d32, r32, c32 = build_rational_pts(1.5, 3)
        lbl_l32 = M(r"\lambda = \frac{3}{2}:\; \Delta\beta = \frac{4\pi}{3} \;\; (\text{顺序反转，仍为 } 3 \text{ 个点})", size=26, color=mm.NEW_POINT_ORANGE).move_to([3.05, -0.20, 0.0])
        self.play_line(3, m.ReplacementTransform(r3, r32), m.ReplacementTransform(d3, d32), m.ReplacementTransform(c3, c32), m.FadeOut(lbl_l3), m.FadeIn(lbl_l32), frac=0.88)

        self.play_line(4, m.Indicate(lbl_l32, color=mm.ALPHA_YELLOW), frac=0.75)

        pq_grp = m.VGroup(
            M(r"\lambda = \frac{p}{q}, \quad \gcd(p, q) = 1", size=30, color=mm.INK_BRIGHT),
            M(r"\beta_{k+1} - \beta_k = \frac{2q\pi}{p}", size=30, color=mm.BETA_TEAL),
            M(r"\text{走满 } p \text{ 步：累计 } +2q\pi \;\; (\text{周期 } = p)", size=26, color=mm.ALPHA_YELLOW),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([3.05, 1.25, 0.0])

        self.play_line(5, m.FadeOut(eq_gen), m.FadeOut(lbl_l32), m.FadeIn(pq_grp[0]), frac=0.85)
        self.play_line(6, m.FadeIn(pq_grp[1]), frac=0.85)
        self.play_line(7, m.FadeIn(pq_grp[2]), m.FadeOut(r32), m.FadeOut(d32), m.FadeOut(c32), frac=0.80)

        _, pts53, d53, r53, c53 = build_rational_pts(5.0 / 3.0, 5)
        star_close = m.Line(pts53[-1], pts53[0], color=mm.ALPHA_YELLOW, stroke_width=2.2)
        lbl_53 = M(r"\lambda = \frac{5}{3} \;\Longrightarrow\; p = 5 \text{ 步闭合（而非 } q=3\text{）}", size=26, color=mm.NEW_POINT_ORANGE).move_to([3.05, -0.75, 0.0])

        self.wait_until(self.line(8).start)
        for idx in range(5):
            anims = [m.Create(r53[idx]), m.GrowFromCenter(d53[idx])]
            if idx > 0:
                anims.append(m.Create(c53[idx - 1]))
            self.play(*anims, run_time=0.58)
        self.play(m.Create(star_close), m.FadeIn(lbl_53), run_time=0.65)

        self.play_line(9, m.Indicate(d53[0], color=mm.ALPHA_YELLOW), m.Indicate(lbl_53, color=mm.BETA_TEAL), frac=0.85)
        self.finish()


# ===========================================================================
# Chapter 05 — 无理数与稠密性 (17 lines: 0..16)
# ===========================================================================
class Ch05Irrationals(TimedScene):
    def construct(self) -> None:
        c_pos = np.array([-2.65, 0.30, 0.0])
        R = 1.95
        alpha0 = math.radians(30.0)
        lam = math.sqrt(2.0)

        circle_grp = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))
        irrot = mm.IrrationalRotation(alpha0, lam)
        pts_500 = irrot.points_up_to(500)

        info_top = m.VGroup(
            M(r"\lambda = \sqrt{2} \notin \mathbb{Q}", size=32, color=mm.ALPHA_YELLOW),
            M(r"\Delta\theta = \frac{2\pi}{\sqrt{2}} \approx 254.56^\circ", size=28, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16).move_to([3.05, 1.75, 0.0])

        self.play_line(0, m.Create(circle_grp), m.FadeIn(info_top[0]), frac=0.85)
        self.play_line(1, m.FadeIn(info_top[1]), frac=0.85)

        dot_group = m.VGroup()
        newest_ring = m.Circle(radius=0.15, color=mm.NEW_POINT_ORANGE, stroke_width=2.5)
        n_stat = M(r"N = 1, \quad G_N = 360^\circ", size=28, color=mm.INK_BRIGHT).move_to([3.05, 0.15, 0.0])

        def make_dot(ang: float, col: str = mm.BETA_TEAL, rad: float = 0.065) -> m.Dot:
            return m.Dot(c_pos + R * np.array([np.cos(ang), np.sin(ang), 0.0]), radius=rad, color=col)

        def make_gap_arc(count: int) -> tuple[m.Arc, float]:
            g, s, _ = mm.AngleCovering.max_circular_gap(pts_500[:count])
            arc = m.Arc(radius=R + 0.13, start_angle=s, angle=g, arc_center=c_pos, color=mm.ALPHA_YELLOW, stroke_width=4.0)
            return arc, math.degrees(g)

        d0 = make_dot(pts_500[0], mm.NEW_POINT_ORANGE, 0.08)
        dot_group.add(d0)
        newest_ring.move_to(d0.get_center())
        gap_arc, _ = make_gap_arc(1)

        self.play_line(2, m.GrowFromCenter(d0), m.FadeIn(newest_ring), m.FadeIn(n_stat), m.Create(gap_arc), frac=0.85)

        self.wait_until(self.line(3).start)
        for k in range(1, 10):
            dot_group[-1].set_color(mm.BETA_TEAL)
            dot_group[-1].scale(0.82)
            dk = make_dot(pts_500[k], mm.NEW_POINT_ORANGE, 0.08)
            dot_group.add(dk)
            new_gap, new_g = make_gap_arc(k + 1)
            new_stat = M(rf"N = {k+1}, \quad G_N = {new_g:.1f}^\circ", size=28, color=mm.INK_BRIGHT).move_to([3.05, 0.15, 0.0])
            self.play(
                m.GrowFromCenter(dk),
                newest_ring.animate.move_to(dk.get_center()),
                m.ReplacementTransform(gap_arc, new_gap),
                m.FadeOut(n_stat), m.FadeIn(new_stat),
                run_time=0.36,
            )
            gap_arc, n_stat = new_gap, new_stat

        def add_batch(start_i: int, end_i: int, rad: float):
            return m.VGroup(*(make_dot(pts_500[i], mm.BETA_TEAL, rad) for i in range(start_i, end_i)))

        b30 = add_batch(10, 30, 0.052)
        g30, d30 = make_gap_arc(30)
        s30 = M(rf"N = 30, \quad G_N = {d30:.1f}^\circ", size=28, color=mm.INK_BRIGHT).move_to([3.05, 0.15, 0.0])

        b100 = add_batch(30, 100, 0.042)
        g100, d100 = make_gap_arc(100)
        s100 = M(rf"N = 100, \quad G_N = {d100:.1f}^\circ", size=28, color=mm.INK_BRIGHT).move_to([3.05, 0.15, 0.0])

        b500 = add_batch(100, 500, 0.032)
        g500, d500 = make_gap_arc(500)
        s500 = M(rf"N = 500, \quad G_N = {d500:.1f}^\circ \to 0", size=28, color=mm.ALPHA_YELLOW).move_to([3.05, 0.15, 0.0])

        self.wait_until(self.line(4).start)
        self.play(m.FadeIn(b30), m.ReplacementTransform(gap_arc, g30), m.FadeOut(n_stat), m.FadeIn(s30), run_time=0.95)
        self.play(m.FadeIn(b100), m.ReplacementTransform(g30, g100), m.FadeOut(s30), m.FadeIn(s100), run_time=1.05)
        self.play(m.FadeIn(b500), m.ReplacementTransform(g100, g500), m.FadeOut(s100), m.FadeIn(s500), run_time=1.15)
        gap_arc, n_stat = g500, s500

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
        comp_title = T("不同无理数有限步分布各异，最终皆稠密（N = 120）", size=26, color=mm.INK_BRIGHT).move_to([0.0, 2.35, 0.0])

        self.play_line(
            5,
            m.FadeOut(circle_grp), m.FadeOut(info_top), m.FadeOut(dot_group), m.FadeOut(newest_ring),
            m.FadeOut(b30), m.FadeOut(b100), m.FadeOut(b500), m.FadeOut(gap_arc), m.FadeOut(n_stat),
            m.FadeIn(comp_title), m.FadeIn(comp_grp),
            frac=0.85,
        )

        # Lines 6-9: Contradiction proof
        c_p = np.array([-2.85, 0.25, 0.0])
        c2 = mm.make_unit_circle_2d(c_p, radius=1.80, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))
        a_k = math.radians(34.0)
        dk_dot = m.Dot(c_p + 1.80 * np.array([np.cos(a_k), np.sin(a_k), 0.0]), radius=0.10, color=mm.BETA_TEAL)
        dj_dot = m.Dot(c_p + 1.80 * np.array([np.cos(a_k + 0.42), np.sin(a_k + 0.42), 0.0]), radius=0.10, color=mm.NEW_POINT_ORANGE)
        lk = M(r"k\text{ 层}", size=26, color=mm.BETA_TEAL).next_to(dk_dot, m.RIGHT, buff=0.14)
        lj = M(r"j\text{ 层}", size=26, color=mm.NEW_POINT_ORANGE).next_to(dj_dot, m.UR, buff=0.12)

        p1 = M(r"\text{假设 } \beta_k \equiv \beta_j \pmod{2\pi}", size=30, color=mm.INK_BRIGHT).move_to([2.85, 1.85, 0.0])
        p2 = M(r"\frac{2(k - j)\pi}{\lambda} = 2m\pi \;\; (m \in \mathbb{Z}\setminus\{0\})", size=28, color=mm.ALPHA_YELLOW).move_to([2.85, 0.70, 0.0])
        p3 = M(r"\Longrightarrow\; \lambda = \frac{k - j}{m} \in \mathbb{Q} \quad \text{矛盾！}", size=30, color=mm.BRANCH_BRIGHT).move_to([2.85, -0.50, 0.0])

        self.play_line(6, m.FadeOut(comp_title), m.FadeOut(comp_grp), m.Create(c2), frac=0.85)
        self.play_line(7, m.FadeIn(dk_dot), m.FadeIn(dj_dot), m.Write(lk), m.Write(lj), m.FadeIn(p1), frac=0.85)
        self.play_line(8, dj_dot.animate.move_to(dk_dot.get_center()), m.FadeOut(lj), m.FadeIn(p2), frac=0.85)
        self.play_line(9, m.FadeIn(p3), m.Indicate(p3, color=mm.BRANCH_CUT), frac=0.85)

        # Lines 10-16: Non-repetition != Density -> Pigeonhole Principle
        warn_txt = T("互不重合  ⇏  处处稠密", size=28, color=mm.BRANCH_BRIGHT).move_to([3.05, 2.05, 0.0])
        c_base = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))

        self.play_line(
            10,
            m.FadeOut(c2), m.FadeOut(dk_dot), m.FadeOut(dj_dot), m.FadeOut(lk),
            m.FadeOut(p1), m.FadeOut(p2), m.FadeOut(p3),
            m.Create(c_base), m.FadeIn(warn_txt),
            frac=0.85,
        )

        conv_dots = m.VGroup(*(
            m.Dot(c_pos + R * np.array([np.cos(1.2 - 0.8 * (0.55 ** i)), np.sin(1.2 - 0.8 * (0.55 ** i)), 0.0]), radius=0.06, color=mm.MUTED)
            for i in range(8)
        ))
        self.play_line(11, m.FadeIn(conv_dots), frac=0.85)

        pigeon_title = T("抽屉原理", size=30, color=mm.ALPHA_YELLOW).move_to([3.05, 1.45, 0.0])
        self.play_line(12, m.FadeOut(conv_dots), m.FadeOut(warn_txt), m.FadeIn(pigeon_title), frac=0.85)

        rho = 1.0 / math.sqrt(2.0)
        M_bins = 8
        dividers = m.VGroup(*(
            m.Line(
                c_pos + (R - 0.14) * np.array([np.cos(2 * np.pi * b / M_bins), np.sin(2 * np.pi * b / M_bins), 0.0]),
                c_pos + (R + 0.14) * np.array([np.cos(2 * np.pi * b / M_bins), np.sin(2 * np.pi * b / M_bins), 0.0]),
                color=mm.MUTED, stroke_width=2.0,
            )
            for b in range(M_bins)
        ))
        pigeon_eq = m.VGroup(
            M(r"\rho = \frac{1}{\lambda}, \quad \text{将圆周均分为 } M = 8 \text{ 段}", size=26, color=mm.INK_BRIGHT),
            M(r"0,\; \rho,\; 2\rho,\; \dots,\; M\rho \pmod{1}", size=26, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).move_to([3.05, 0.55, 0.0])

        self.play_line(13, m.Create(dividers), m.FadeIn(pigeon_eq), frac=0.85)

        k1, k2, _, delta_frac, bin_idx = mm.AngleCovering.pigeonhole_close_pair(rho, M_bins)
        p_dots = m.VGroup()
        for k in range(M_bins + 1):
            ang = 2.0 * np.pi * ((k * rho) % 1.0)
            col = mm.NEW_POINT_ORANGE if k in (k1, k2) else mm.BETA_TEAL
            p_dots.add(m.Dot(c_pos + R * np.array([np.cos(ang), np.sin(ang), 0.0]), radius=0.078, color=col))
        bin_arc = m.AnnularSector(
            inner_radius=R - 0.12, outer_radius=R + 0.12,
            start_angle=2.0 * np.pi * bin_idx / M_bins, angle=2.0 * np.pi / M_bins,
            fill_color=mm.ALPHA_YELLOW, fill_opacity=0.28, stroke_color=mm.ALPHA_YELLOW, stroke_width=2.0,
        ).move_arc_center_to(c_pos)

        self.play_line(14, m.FadeIn(p_dots), m.FadeIn(bin_arc), frac=0.85)

        delta_eq = M(rf"|({k2}-{k1})\rho \bmod 1| \approx {abs(delta_frac):.3f} < \frac{{1}}{{8}}", size=28, color=mm.ALPHA_YELLOW).move_to([3.05, -0.55, 0.0])
        self.play_line(15, m.FadeIn(delta_eq), m.Indicate(p_dots[k1], color=mm.ALPHA_YELLOW), m.Indicate(p_dots[k2], color=mm.ALPHA_YELLOW), frac=0.85)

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
        dense_lbl = T("无理旋转  ·  稠密集 (Dense Set)", size=26, color=mm.BETA_TEAL).move_to([3.05, -1.45, 0.0])

        self.play_line(16, m.FadeIn(target_arc), m.Create(step_dots), m.FadeIn(dense_lbl), frac=0.88)
        self.finish()


# ===========================================================================
# Chapter 06 — 扇形覆盖与总结 (18 lines: 0..17)
# ===========================================================================
class Ch06SectorsAndOutro(TimedThreeDScene):
    def construct(self) -> None:
        self.set_camera_orientation(phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES)
        c_pos = np.array([-2.65, 0.30, 0.0])
        R = 1.95

        c_base = mm.make_unit_circle_2d(c_pos, radius=R, show_q1=False, show_pos_real=True, axis_labels=("x", "y"))
        dist_grp = m.VGroup(
            T("可数稠密点集 ≠ 整个圆周 S¹", size=26, color=mm.BRANCH_BRIGHT),
            M(r"\alpha \in \bigcup_{k\in\mathbb{Z}} \left(2k\pi,\, 2k\pi + \frac{\pi}{2}\right)", size=26, color=mm.Q1_STROKE),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16).move_to([3.05, 1.70, 0.0])
        self.camera.add_fixed_in_frame_mobjects(c_base, dist_grp)

        self.play_line(0, m.Create(c_base), m.FadeIn(dist_grp[0]), frac=0.85)

        q1_demo = m.Sector(
            radius=R, start_angle=0.0, angle=np.pi / 2.0,
            fill_color=mm.Q1_SECTOR, fill_opacity=0.28, stroke_color=mm.Q1_STROKE, stroke_width=2.2,
        ).move_arc_center_to(c_pos)
        self.camera.add_fixed_in_frame_mobjects(q1_demo)
        self.play_line(1, m.FadeIn(q1_demo), m.FadeIn(dist_grp[1]), frac=0.85)

        lam1 = math.sqrt(2.0)
        w1 = (np.pi / 2.0) / lam1
        cov1 = mm.CoverageVisualizer(lam1, n_bins=120)
        sec0 = m.Sector(
            radius=R, start_angle=0.0, angle=w1,
            fill_color=mm.Q1_SECTOR, fill_opacity=0.30, stroke_color=mm.Q1_STROKE, stroke_width=1.8,
        ).move_arc_center_to(c_pos)
        w_lbl = M(r"\lambda = \sqrt{2}, \;\; \text{扇形宽度 } = \frac{\pi}{2\sqrt{2}}", size=28, color=mm.BETA_TEAL).move_to([3.05, 0.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(sec0, w_lbl)
        self.play_line(2, m.ReplacementTransform(q1_demo, sec0), m.FadeIn(w_lbl), frac=0.85)

        ring_5, _ = cov1.build_multiplicity_ring(c_pos, R + 0.08, R + 0.28, range(5))
        ring_22, cnt22 = cov1.build_multiplicity_ring(c_pos, R + 0.08, R + 0.28, range(22))
        secs_22 = m.VGroup(*(
            m.Sector(
                radius=R, start_angle=(2.0 * np.pi * k / lam1) % (2.0 * np.pi), angle=w1,
                fill_color=mm.Q1_SECTOR, fill_opacity=0.14, stroke_color=mm.layer_color(k % 7 - 3), stroke_width=1.1,
            ).move_arc_center_to(c_pos)
            for k in range(1, 22)
        ))
        mult_lbl = M(rf"\text{{前 }} 22 \text{{ 层：全圆最低覆盖 }} \geq {int(cnt22.min())} \text{{ 次}}", size=26, color=mm.ALPHA_YELLOW).move_to([3.05, -0.75, 0.0])
        self.camera.add_fixed_in_frame_mobjects(ring_5, ring_22, secs_22, mult_lbl)

        self.play_line(3, m.FadeIn(secs_22[:5]), m.FadeIn(ring_5), frac=0.85)
        self.play_line(4, m.FadeIn(secs_22[5:]), m.ReplacementTransform(ring_5, ring_22), m.FadeIn(mult_lbl), frac=0.88)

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
        lbl_5sq = m.VGroup(
            M(r"\lambda = 5\sqrt{2}, \;\; \text{宽度 } = \frac{\pi}{10\sqrt{2}}", size=26, color=mm.NEW_POINT_ORANGE),
            M(rf"\text{{120 层最低覆盖 }} \geq {int(cnt_5sq.min())} \text{{ 次 }} \to \infty", size=26, color=mm.ALPHA_YELLOW),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([3.05, 0.25, 0.0])
        self.camera.add_fixed_in_frame_mobjects(ring_5sq, secs_5sq, lbl_5sq)

        self.play_line(
            5,
            m.FadeOut(sec0), m.FadeOut(secs_22), m.FadeOut(mult_lbl),
            m.FadeIn(secs_5sq), m.ReplacementTransform(ring_22, ring_5sq), m.FadeOut(w_lbl), m.FadeIn(lbl_5sq),
            frac=0.90,
        )

        final_conc = T("每一个方向，都被覆盖无穷多次", size=28, color=mm.Q1_STROKE).move_to([3.05, -1.10, 0.0])
        self.camera.add_fixed_in_frame_mobjects(final_conc)
        self.play_line(6, m.FadeIn(final_conc), m.Indicate(ring_5sq, color=mm.Q1_STROKE), frac=0.85)

        # Lines 7-12: Summary table
        k_vals = (-2, -1, 0, 1, 2)
        h_pitch = 0.54
        heli = mm.HelicoidSurface(k_range=k_vals, r_min=0.24, r_max=1.45, h=h_pitch, resolution=(2, 24), opacity=0.56, origin=(-2.65, 0.0, 0.0))
        base = mm.PlaneProjection(z_base=-1.95, radius=1.45, origin_xy=(-2.65, 0.0))

        r0 = T("除数         不同终边     性质", size=24, color=mm.INK_BRIGHT)
        r1 = M(r"n \in \mathbb{Z}_{>0} \quad\;\; n \quad\;\;\; \text{有限周期}", size=26, color=mm.BETA_TEAL)
        r2 = M(r"p/q \in \mathbb{Q}_{>0} \quad p \quad\;\;\; \text{有限周期}", size=26, color=mm.ALPHA_YELLOW)
        r3 = M(r"\text{无理数 } \lambda \quad\;\; \infty \quad\;\; \text{无周期且稠密}", size=26, color=mm.NEW_POINT_ORANGE)
        tbl_grp = m.VGroup(r0, m.Line(m.LEFT * 2.4, m.RIGHT * 2.4, color=mm.AXIS_COLOR, stroke_width=1.4), r1, r2, r3).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([3.25, 1.35, 0.0])
        self.camera.add_fixed_in_frame_mobjects(tbl_grp)

        self.wait_until(self.line(7).start)
        self.move_camera(
            phi=65.0 * m.DEGREES, theta=-48.0 * m.DEGREES,
            added_anims=[
                m.FadeOut(c_base), m.FadeOut(dist_grp), m.FadeOut(secs_5sq), m.FadeOut(ring_5sq),
                m.FadeOut(lbl_5sq), m.FadeOut(final_conc),
                m.FadeIn(heli.group), m.FadeIn(base.group), m.FadeIn(tbl_grp),
            ],
            run_time=1.3,
        )

        self.play_line(8, m.Indicate(r1, color=mm.BETA_TEAL), frac=0.80, max_dur=1.0)
        self.play_line(9, m.Indicate(r2, color=mm.ALPHA_YELLOW), frac=0.80, max_dur=1.0)
        self.play_line(10, m.Indicate(r3, color=mm.NEW_POINT_ORANGE), frac=0.85, max_dur=1.0)

        pow_grp = m.VGroup(
            M(r"z^{1/\lambda} = r^{1/\lambda} e^{i(\theta + 2k\pi)/\lambda} \;\; (z \neq 0)", size=28, color=mm.INK_BRIGHT),
            M(r"\text{覆盖投影：}(r, \theta) \longmapsto r e^{i\theta} \;\text{（全部分支）}", size=24, color=mm.BETA_TEAL),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16).move_to([3.15, -0.85, 0.0])
        self.camera.add_fixed_in_frame_mobjects(pow_grp)

        self.play_line(11, m.FadeIn(pow_grp[0]), frac=0.85, max_dur=1.1)
        self.play_line(12, m.FadeIn(pow_grp[1]), frac=0.85, max_dur=1.1)

        # Lines 13-17: Top-down glide back to unit circle
        self.wait_until(self.line(13).start)
        self.move_camera(
            phi=0.0 * m.DEGREES, theta=-90.0 * m.DEGREES,
            added_anims=[m.FadeOut(tbl_grp), m.FadeOut(pow_grp)],
            run_time=2.4,
        )

        kz_lbl = M(r"k \in \mathbb{Z}", size=42, color=mm.BETA_TEAL).move_to([3.15, 1.45, 0.0])
        final_grp = m.VGroup(
            M(r"\alpha \longmapsto \frac{\alpha}{\lambda}", size=40, color=mm.ALPHA_YELLOW),
            T("八卦图法 · 黎曼面 · 无理旋转稠密性", size=25, color=mm.INK_BRIGHT),
        ).arrange(m.DOWN, buff=0.22).move_to([3.15, -0.15, 0.0])
        self.camera.add_fixed_in_frame_mobjects(kz_lbl, final_grp)

        self.play_line(15, m.FadeIn(kz_lbl), frac=0.80, max_dur=1.0)
        self.play_line(16, m.FadeIn(final_grp), frac=0.85, max_dur=1.1)
        self.play_line(17, m.Indicate(final_grp[1], color=mm.ALPHA_YELLOW), frac=0.75, max_dur=1.0)
        self.finish()
