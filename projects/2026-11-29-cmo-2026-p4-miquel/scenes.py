"""2026 CMO 第 4 题：猫爪定理与消点法（ManimGX 连续教学动画）"""
from studio_style import *
import math


def _p3(z: complex) -> np.ndarray:
    return np.array([z.real, z.imag, 0.0])


def _circumcircle(A: complex, B: complex, C: complex) -> tuple[complex, float]:
    ax, ay, bx, by, cx, cy = A.real, A.imag, B.real, B.imag, C.real, C.imag
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    O = complex(ux, uy)
    return O, abs(A - O)


def _line_intersect(A: complex, B: complex, C: complex, D: complex) -> complex:
    a1, b1 = B - A, D - C
    det = a1.real * (-b1.imag) - a1.imag * (-b1.real)
    rhs = C - A
    t = (rhs.real * (-b1.imag) - rhs.imag * (-b1.real)) / det
    return A + t * a1


def _circle_circle_other(O1: complex, r1: float, O2: complex, r2: float, known: complex) -> complex:
    d = abs(O2 - O1)
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    u = (O2 - O1) / d
    P = O1 + a * u
    p1, p2 = P + h * (u * 1j), P - h * (u * 1j)
    return p1 if abs(p1 - known) > abs(p2 - known) else p2


def _circle_line_other(O: complex, r: float, A: complex, B: complex, known: complex) -> complex:
    u = (B - A) / abs(B - A)
    proj = A + ((O - A) / u).real * u
    h = math.sqrt(max(0.0, r * r - abs(O - proj) ** 2))
    p1, p2 = proj + h * u, proj - h * u
    return p1 if abs(p1 - known) > abs(p2 - known) else p2


def _tick_mark(A: complex, B: complex, color: str = TERRA, length: float = 0.14) -> m.Line:
    mid = 0.5 * (A + B)
    u = (B - A) / abs(B - A)
    perp = u * 1j
    p1 = mid - 0.5 * length * perp
    p2 = mid + 0.5 * length * perp
    return m.Line(_p3(p1), _p3(p2), color=color, stroke_width=3.2)


def _dot(z: complex, color: str = INK, radius: float = 0.055) -> m.Dot:
    return m.Dot(_p3(z), color=color, radius=radius)


def _lbl(tex: str, z: complex, offset: tuple[float, float], size: float = 28, color: str = INK) -> m.MathTex:
    return M(tex, size=size, color=color).move_to(_p3(z) + np.array([offset[0], offset[1], 0.0]))


def _circle_mob(O: complex, r: float, color: str, width: float = 2.4, opacity: float = 1.0) -> m.Circle:
    return m.Circle(radius=r, arc_center=_p3(O), color=color, stroke_width=width, stroke_opacity=opacity)


class CMO2026P4(TimedScene):
    def construct(self) -> None:
        # ---- 1. 精确坐标构造（全部几何与圆严格位于 y > -2.0 且 x < 0.65） ----
        s, dx, dy = 0.62, -5.25, -1.55
        tr = lambda z: complex(dx + s * z.real, dy + s * z.imag)

        zB = tr(complex(0.0, 0.0))
        zC = tr(complex(6.0, 0.0))
        zI = tr(complex(2.4, 7.0))
        zA = 0.5 * (zI + zB)
        zD = 0.5 * (zI + zC)
        zE = _line_intersect(zA, zC, zB, zD)

        oIBD, rIBD = _circumcircle(zI, zB, zD)
        oIAC, rIAC = _circumcircle(zI, zA, zC)
        zF = _circle_circle_other(oIBD, rIBD, oIAC, rIAC, zI)

        zG = _line_intersect(zA, zA + (zD - zB), zE, zF)
        oAFG, rAFG = _circumcircle(zA, zF, zG)
        zH = _circle_line_other(oAFG, rAFG, zA, zC, zA)

        oABE, rABE = _circumcircle(zA, zB, zE)
        oCDE, rCDE = _circumcircle(zC, zD, zE)

        pA, pB, pC, pD = _p3(zA), _p3(zB), _p3(zC), _p3(zD)
        pE, pF, pG, pH, pI = _p3(zE), _p3(zF), _p3(zG), _p3(zH), _p3(zI)

        # 右侧推导板
        panel = m.RoundedRectangle(
            corner_radius=0.18,
            width=5.80,
            height=5.45,
            fill_color=PAPER,
            fill_opacity=0.96,
            stroke_color=SAND,
            stroke_width=2.0,
        ).move_to(np.array([3.95, 0.55, 0.0]))

        def step_head(text: str, color: str = TERRA):
            return T(text, size=30, color=color).move_to(np.array([3.95, 2.82, 0.0]))

        def eq(tex: str, y: float, size: float = 34, color: str = INK):
            return M(tex, size=size, color=color).move_to(np.array([3.95, y, 0.0]))

        def note(text: str, y: float, size: float = 25, color: str = INK2):
            return T(text, size=size, color=color).move_to(np.array([3.95, y, 0.0]))

        # ---- 2. 基础图形对象 ----
        trap_fill = m.Polygon(pA, pB, pC, pD, fill_color=SAND, fill_opacity=0.35, stroke_width=0)
        seg_AB = m.Line(pA, pB, color=INK, stroke_width=3.0)
        seg_BC = m.Line(pB, pC, color=INK, stroke_width=3.0)
        seg_CD = m.Line(pC, pD, color=INK, stroke_width=3.0)
        seg_DA = m.Line(pD, pA, color=INK, stroke_width=3.0)
        diag_AC = m.Line(pA, pC, color=INK, stroke_width=2.5)
        diag_BD = m.Line(pB, pD, color=INK, stroke_width=2.5)

        dA, dB, dC, dD, dE = _dot(zA), _dot(zB), _dot(zC), _dot(zD), _dot(zE)
        lA = _lbl("A", zA, (-0.22, 0.14))
        lB = _lbl("B", zB, (-0.22, -0.20))
        lC = _lbl("C", zC, (0.22, -0.20))
        lD = _lbl("D", zD, (0.16, 0.26))
        lE = _lbl("E", zE, (-0.30, 0.00), size=26)

        cABE = _circle_mob(oABE, rABE, TEAL, width=2.4)
        cCDE = _circle_mob(oCDE, rCDE, SAGE, width=2.4)
        dF = _dot(zF, color=CORAL, radius=0.06)
        lF = _lbl("F", zF, (-0.01, -0.34), size=21, color=CORAL)

        seg_FG = m.DashedLine(pF, pG, dash_length=0.10, color=DIM, stroke_width=2.2)
        seg_AG = m.Line(pA, pG, color=GOLD, stroke_width=2.8)
        dG = _dot(zG, color=GOLD, radius=0.06)
        lG = _lbl("G", zG, (-0.36, 0.16), size=26, color=GOLD)

        # ---- s1: 题设与草图 (lines 0..3) ----
        h1 = step_head("一、题设与草图", TEAL)
        s1_e1 = eq(r"AD \parallel BC,\quad AC \cap BD = E", 2.00)
        self.play_line(
            0,
            m.FadeIn(panel),
            m.FadeIn(h1),
            m.FadeIn(trap_fill),
            m.Create(seg_AB), m.Create(seg_BC), m.Create(seg_CD), m.Create(seg_DA),
            m.Create(diag_AC), m.Create(diag_BD),
            m.FadeIn(dA, dB, dC, dD, dE, lA, lB, lC, lD, lE),
            m.Write(s1_e1),
            frac=0.85,
        )

        s1_e2 = eq(r"A,B,F,E \text{ 共圆},\quad C,D,E,F \text{ 共圆}", 1.15, size=31, color=TEAL)
        self.play_line(
            1,
            m.Create(cABE), m.Create(cCDE),
            m.GrowFromCenter(dF), m.Write(lF),
            m.Write(s1_e2),
            frac=0.85,
        )

        s1_n3 = note("密克结构（猫爪模型）", 0.35, size=27, color=INK2)
        self.play_line(2, m.FadeIn(s1_n3), m.Indicate(dF, color=CORAL), frac=0.75)

        s1_e4 = eq(r"AG \parallel BD,\quad AE^2 = EF \cdot EG", -0.55, size=33, color=TERRA)
        s1_q = eq(r"\text{求 }\dfrac{AD}{BC} = \, ?", -1.45, size=38, color=CORAL)
        self.play_line(
            3,
            m.Create(seg_FG), m.Create(seg_AG),
            m.GrowFromCenter(dG), m.Write(lG),
            m.Write(s1_e4), m.Write(s1_q),
            frac=0.88,
        )

        # ---- s2: 相交弦造点 H (lines 4..6) ----
        cAFG = _circle_mob(oAFG, rAFG, CORAL, width=2.8)
        dH = _dot(zH, color=CORAL, radius=0.06)
        lH = _lbl("H", zH, (0.00, -0.26), size=24, color=CORAL)
        tick_AE = _tick_mark(zA, zE, color=CORAL)
        tick_EH = _tick_mark(zE, zH, color=CORAL)

        h2 = step_head("二、相交弦定理造点 H", CORAL)
        s2_n1 = note("将乘积条件转化为等长线段", 2.05, size=26, color=INK2)
        self.play_line(
            4,
            m.FadeOut(s1_e1, s1_e2, s1_n3, s1_e4, s1_q),
            m.ReplacementTransform(h1, h2),
            m.FadeIn(s2_n1),
            cABE.animate.set_stroke(opacity=0.25),
            cCDE.animate.set_stroke(opacity=0.25),
            frac=0.85,
        )

        s2_e2 = eq(r"E \in \overline{FG} \implies E \text{ 在 } \odot(AFG)\text{ 内}", 1.15, size=30, color=INK)
        self.play_line(5, m.Create(cAFG), m.Write(s2_e2), frac=0.85)

        s2_e3 = eq(r"EA \cdot EH = EF \cdot EG = AE^2", 0.15, size=33, color=TEAL)
        s2_e4 = eq(r"\implies EA = EH", -0.80, size=40, color=CORAL)
        self.play_line(
            6,
            m.GrowFromCenter(dH), m.Write(lH),
            m.Create(tick_AE), m.Create(tick_EH),
            m.Write(s2_e3), m.Write(s2_e4),
            frac=0.88,
        )

        # ---- s3: 补全梯形与共圆 (lines 7..10) ----
        ext_IA = m.DashedLine(pI, pA, dash_length=0.09, color=DIM, stroke_width=2.2)
        ext_ID = m.DashedLine(pI, pD, dash_length=0.09, color=DIM, stroke_width=2.2)
        dI = _dot(zI, color=TEAL, radius=0.06)
        lI = _lbl("I", zI, (0.00, 0.25), size=28, color=TEAL)
        cIAC = _circle_mob(oIAC, rIAC, TEAL, width=2.8)

        h3 = step_head("三、补全梯形与四点共圆", TEAL)
        s3_n1 = note("延长两腰 BA 与 CD", 2.05, size=26, color=INK2)
        self.play_line(
            7,
            m.FadeOut(s2_n1, s2_e2, s2_e3, s2_e4),
            m.ReplacementTransform(h2, h3),
            m.FadeIn(s3_n1),
            cAFG.animate.set_stroke(opacity=0.28),
            frac=0.85,
        )

        s3_e2 = eq(r"BA \text{ 与 } CD \text{ 必在 } AD \text{ 侧相交？}", 1.25, size=30, color=TERRA)
        self.play_line(8, m.Write(s3_e2), frac=0.85)

        s3_e3 = eq(r"\angle BAF = \angle BEF = \angle DCF", 0.35, size=32, color=INK)
        s3_e4 = eq(r"\angle BAC > \angle DCA \implies AD < BC", -0.45, size=31, color=TEAL)
        self.play_line(
            9,
            m.Write(s3_e3), m.Write(s3_e4),
            m.Create(ext_IA), m.Create(ext_ID),
            m.GrowFromCenter(dI), m.Write(lI),
            frac=0.90,
        )

        s3_e5 = eq(r"\angle IAF + \angle ICF = 180^\circ \implies I,A,F,C\text{ 共圆}", -1.35, size=25, color=CORAL)
        self.play_line(10, m.Create(cIAC), m.Write(s3_e5), frac=0.88)

        # ---- s4: 关键相似与对应点 (lines 11..13) ----
        tri_FCE = m.Polygon(pF, pC, pE, fill_color=CORAL, fill_opacity=0.18, stroke_color=CORAL, stroke_width=2.4)
        tri_FIB = m.Polygon(pF, pI, pB, fill_color=TEAL, fill_opacity=0.15, stroke_color=TEAL, stroke_width=2.4)
        seg_FH = m.Line(pF, pH, color=TERRA, stroke_width=2.6)
        seg_FA = m.Line(pF, pA, color=TERRA, stroke_width=2.6)

        h4 = step_head("四、直接相似与对应点", CORAL)
        s4_n1 = note("避开多余结论，锁定两对相似", 2.05, size=26, color=INK2)
        self.play_line(
            11,
            m.FadeOut(s3_n1, s3_e2, s3_e3, s3_e4, s3_e5),
            m.ReplacementTransform(h3, h4),
            m.FadeIn(s4_n1),
            m.FadeIn(tri_FCE), m.FadeIn(tri_FIB),
            frac=0.85,
        )

        s4_e2 = eq(r"\angle FCE = \angle FIB,\quad \angle FEC = \angle FBA", 1.20, size=29, color=INK)
        s4_e3 = eq(r"\implies \triangle FCE \sim \triangle FIB", 0.35, size=34, color=TEAL)
        self.play_line(12, m.Write(s4_e2), m.Write(s4_e3), frac=0.88)

        s4_e4 = eq(r"\angle AHF = \angle AGF = \angle BEF = \angle BAF", -0.55, size=28, color=TERRA)
        s4_e5 = eq(r"\implies \triangle FHC \sim \triangle FAI \quad (H \leftrightarrow A)", -1.40, size=29, color=CORAL)
        self.play_line(
            13,
            m.Create(seg_FH), m.Create(seg_FA),
            m.Write(s4_e4), m.Write(s4_e5),
            frac=0.90,
        )

        # ---- s5: 消点锁定比值 (lines 14..17) ----
        tick_HC = _tick_mark(zH, zC, color=CORAL)
        seg_AC_key = m.Line(pA, pC, color=CORAL, stroke_width=3.6)

        h5 = step_head("五、消点锁定比值", TERRA)
        s5_e1 = eq(r"\dfrac{CH}{CE} = \dfrac{IA}{IB}", 1.90, size=38, color=INK)
        self.play_line(
            14,
            m.FadeOut(s4_n1, s4_e2, s4_e3, s4_e4, s4_e5),
            m.ReplacementTransform(h4, h5),
            m.Write(s5_e1),
            frac=0.85,
        )

        s5_e2 = eq(r"\dfrac{IA}{IB} = \dfrac{AD}{BC} = \dfrac{AE}{CE}", 0.85, size=36, color=TEAL)
        self.play_line(15, m.Write(s5_e2), frac=0.85)

        s5_e3 = eq(r"\implies CH = AE = EH", -0.15, size=36, color=CORAL)
        self.play_line(
            16,
            m.Write(s5_e3),
            m.FadeOut(cAFG, seg_FG, seg_AG, dG, lG),
            m.FadeOut(cABE, cCDE, cIAC, tri_FCE, tri_FIB, seg_FH, seg_FA, dF, lF),
            m.Create(seg_AC_key),
            m.Create(tick_HC),
            frac=0.90,
        )

        s5_e4 = eq(r"CE = 2AE \implies \dfrac{AD}{BC} = \dfrac{1}{2}", -1.25, size=38, color=SAGE)
        self.play_line(17, m.Write(s5_e4), m.Indicate(seg_AC_key, color=CORAL), frac=0.85)

        # ---- s6: 背后恒等式与推广 (lines 18..20) ----
        h6 = step_head("六、结构恒等式与推广", SAGE)
        s6_e1 = eq(r"CH = AE \text{ 对任意 } AD < BC \text{ 梯形恒成立}", 1.90, size=27, color=INK)
        self.play_line(
            18,
            m.FadeOut(s5_e1, s5_e2, s5_e3, s5_e4),
            m.ReplacementTransform(h5, h6),
            m.Write(s6_e1),
            frac=0.85,
        )

        s6_e2 = eq(r"AE^2 = \lambda \cdot EF \cdot EG \implies EH = \dfrac{AE}{\lambda}", 0.80, size=29, color=TEAL)
        s6_e3 = eq(r"\dfrac{AD}{BC} = \dfrac{\lambda}{1 + \lambda}", -0.25, size=38, color=CORAL)
        self.play_line(19, m.Write(s6_e2), m.Write(s6_e3), frac=0.88)

        s6_n4 = note("恒等式消点 + 等量条件收口", -1.35, size=28, color=TERRA)
        self.play_line(20, m.FadeIn(s6_n4), m.Indicate(s6_e3, color=CORAL), frac=0.85)

        self.finish()
