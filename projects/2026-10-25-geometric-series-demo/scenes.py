"""示例场景：1/4 + 1/16 + 1/64 + … = 1/3 的“L 形三等分”图。

一个场景跨 s1–s3 三段（script.md 里三段都写了 @manim Squares），
动画节奏全部来自配音时间：self.line(i) 是第 i 句话的开始/结束时间。
"""
from studio_style import *

S = 5.0                  # 大正方形边长
X0, Y0 = -6.2, -2.25     # 左下角（底边高于字幕安全线 SAFE_BOTTOM）
LEVELS = 6


def level(k: int):
    """第 k 层（从 1 开始）：右上角剩下的区域四等分，返回 左下、左上、右下 三块和分割线。"""
    off = S * (1 - 2 ** -(k - 1))
    h = S / 2 ** k
    bx, by = X0 + off, Y0 + off
    sq = lambda i, j: m.Square(side_length=h, stroke_width=0).move_to([bx + h * (i + 0.5), by + h * (j + 0.5), 0])
    cross = m.VGroup(
        m.Line([bx + h, by, 0], [bx + h, by + 2 * h, 0], color=INK2, stroke_width=2.5),
        m.Line([bx, by + h, 0], [bx + 2 * h, by + h, 0], color=INK2, stroke_width=2.5),
    )
    return sq(0, 0), sq(0, 1), sq(1, 0), cross, h


class Squares(TimedScene):
    def construct(self) -> None:
        outline = m.Square(side_length=S, color=INK, stroke_width=4).move_to([X0 + S / 2, Y0 + S / 2, 0])
        lv = [level(k) for k in range(1, LEVELS + 1)]
        for bl, tl, br, _, _ in lv:
            bl.set_fill(CORAL, opacity=0.92)
            tl.set_fill(TEAL, opacity=0.0)
            br.set_fill(SAGE, opacity=0.0)

        f = M(r"\frac{1}{4}", "+", r"\frac{1}{16}", "+", r"\frac{1}{64}", r"+\cdots", "=", r"\frac{1}{3}", size=68)
        f.move_to([3.3, 0.9, 0])
        f[7].set_color(TERRA)
        lab1 = M(r"\frac{1}{4}", size=64, color=PAPER).move_to(lv[0][0])
        lab2 = M(r"\frac{1}{16}", size=34, color=PAPER).move_to(lv[1][0])

        # s1：画正方形 → 十字分成四份 → 涂左下角
        l0 = self.line(0)
        d0 = l0.end - l0.start
        self.wait_until(max(0.0, l0.start - 0.4))
        self.play(m.Create(outline), run_time=0.45 * d0)
        self.play(m.Create(lv[0][3]), run_time=0.2 * d0)
        self.play(m.FadeIn(lv[0][0]), m.Write(lab1), m.Write(f[0]), run_time=0.3 * d0)

        # s2：右上角再分 → 涂 1/16 → 越分越小
        l1 = self.line(1)
        d1 = l1.end - l1.start
        self.wait_until(l1.start)
        self.play(m.Create(lv[1][3]), run_time=0.22 * d1)
        self.play(m.FadeIn(lv[1][0]), m.Write(lab2), m.Write(f[1]), m.Write(f[2]), run_time=0.25 * d1)
        rest = 0.45 * d1 / (LEVELS - 2)
        for k in range(2, LEVELS):
            extra = [m.Write(f[3]), m.Write(f[4])] if k == 2 else [m.Write(f[5])] if k == 3 else []
            self.play(m.Create(lv[k][3]), m.FadeIn(lv[k][0]), *extra, run_time=rest)

        # s3：每层另外两块也上色，三块一样大 → 涂色的是 1/3
        l2 = self.line(2)
        self.wait_until(l2.start)
        note = T("每一层：三块一样大，只涂一块", size=34, color=INK2).move_to([3.3, -0.6, 0])
        self.play(
            m.LaggedStart(*[m.AnimationGroup(tl.animate.set_fill(TEAL, opacity=0.35), br.animate.set_fill(SAGE, opacity=0.35))
                            for _, tl, br, _, _ in lv], lag_ratio=0.25),
            m.FadeIn(note, shift=0.3 * m.UP),
            run_time=0.85 * (l2.end - l2.start),
        )
        l3 = self.line(3)
        self.wait_until(l3.start + 0.3)
        self.play(m.Write(f[6]), m.Write(f[7]), run_time=0.45 * (l3.end - l3.start))
        self.play(m.Circumscribe(f[7], color=TERRA), run_time=1.0)
        self.finish()
