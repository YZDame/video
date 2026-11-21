from studio_style import *


def at(mob, x, y):
    return mob.move_to(np.array([x, y, 0]))


def rule(y):
    return m.Line((-5.85, y, 0), (5.85, y, 0), stroke_color=SAND, stroke_width=2)


def ellipsis_at(x, y):
    return m.VGroup(*(m.Dot((x + offset, y, 0), radius=0.036, color=INK2)
                      for offset in (-0.13, 0, 0.13)))


def digit_block(value, x, y, color=INK, fill=PAPER):
    tile = m.RoundedRectangle(
        corner_radius=0.14, width=1.22, height=0.76,
        stroke_color=SAND, stroke_width=2, fill_color=fill, fill_opacity=1,
    )
    return at(m.VGroup(tile, M(value, size=43, color=color)), x, y)


def arithmetic_row(values, y, size=41):
    positions = (-4.85, -2.45, 0.3, 2.9, 5.05)
    colors = (INK, INK, INK2, TEAL, TERRA)
    return m.VGroup(*(
        at(M(value, size=size, color=color), x, y)
        for value, x, color in zip(values, positions, colors)
    ))


class Missing998(TimedScene):
    def reveal(self, line, *objects, lag=0.0):
        self.play_line(line, *(m.FadeIn(obj, shift=0.12 * m.UP) for obj in objects),
                       frac=0.30, lag=lag)

    def change_shot(self, line, title, previous_title, contents, *incoming):
        self.play_line(
            line, m.ReplacementTransform(previous_title, title),
            *(m.FadeOut(obj) for obj in contents),
            *(m.FadeIn(obj) for obj in incoming),
            frac=0.25,
        )

    def construct(self):
        title, contents = self.hook()
        title, contents = self.long_division(title, contents)
        title, contents = self.remainder_rule(title, contents)
        self.wraparound(title, contents)
        self.finish()

    def heading(self, label):
        return at(T(label, 48), 0, 2.87)

    def hook(self):
        title = self.heading("循环小数里消失的 998")
        fraction = at(M(r"\frac{1}{998001}", size=78), 0, 1.36)
        self.reveal(0, title, fraction)

        prefix = at(M("=0.", size=50), -5.43, -0.06)
        first = [digit_block(value, x, -0.06, TEAL) for value, x in
                 zip(("000", "001", "002", "003"), (-3.95, -2.56, -1.17, 0.22))]
        ellipsis = ellipsis_at(1.56, -0.06)
        self.reveal(1, prefix, *first, ellipsis, lag=1.05)

        last = [digit_block(value, x, -0.06, color) for value, x, color in
                (("996", 2.85, INK), ("997", 4.24, INK), ("999", 5.63, TERRA))]
        trailing = ellipsis_at(6.65, -0.06)
        question = at(T("998 去哪儿了？", 45, TERRA), 0, -1.58)
        self.reveal(2, *last, trailing, question)
        return title, [fraction, prefix, *first, ellipsis, *last, trailing, question]

    def long_division(self, previous_title, contents):
        title = self.heading("长除法每次算三位")
        columns = m.VGroup(*(
            at(T(label, 26, INK2), x, 1.32)
            for label, x in zip(
                ("当前余数", "乘 1000", "减去除数的倍数", "写下三位", "新余数"),
                (-4.85, -2.45, 0.3, 2.9, 5.05),
            )
        ))
        divider = rule(0.95)
        self.change_shot(3, title, previous_title, contents, columns, divider)

        first = arithmetic_row(("1", "1000", "0", "000", "1000"), 0.43)
        second = arithmetic_row(("1000", "1000000", "998001", "001", "1999"), -0.40)
        third = arithmetic_row(("1999", "1999000", "1996002", "002", "2998"), -1.23)
        rows = (first, second, third)
        for line_number, row in enumerate(rows, 4):
            narration = self.line(line_number)
            duration = narration.end - narration.start
            for fraction, cells in ((0.05, row[:2]), (0.38, row[2:3]), (0.62, row[3:])):
                self.wait_until(narration.start + fraction * duration)
                self.play(*(m.FadeIn(cell) for cell in cells), run_time=0.43)

        pattern = m.VGroup(
            at(T("商 +1", 31, TEAL), 2.9, -2.10),
            at(T("余数 +999", 31, TERRA), 5.05, -2.10),
        )
        self.reveal(7, pattern)
        return title, [columns, divider, *(cell for row in rows for cell in row), pattern]

    def remainder_rule(self, previous_title, contents):
        title = self.heading("为什么每次都加一？")
        divisor = at(M("998001=999^2", size=65), 0, 1.49)
        self.change_shot(8, title, previous_title, contents, divisor)

        expansion = at(M("1000(1+999n)=(999+1)(1+999n)", size=40), 0, 0.50)
        left = at(M("=", size=64), -3.48, -0.30)
        multiple = at(M("999^2n", size=48, color=TEAL), -2.12, -0.30)
        plus = at(M("+", size=48), -0.90, -0.30)
        remainder = at(M(r"\bigl[1+999(n+1)\bigr]", size=48, color=TERRA), 1.30, -0.30)
        formula = m.VGroup(left, multiple, plus, remainder)
        self.reveal(9, expansion, formula, lag=1.0)

        multiple_label = at(T("n 个除数", 28, TEAL), -2.12, -0.98)
        remainder_label = at(T("当前余数再加 999", 28, TERRA), 1.30, -0.98)
        descriptions = m.VGroup(multiple_label, remainder_label)
        self.reveal(10, descriptions)

        condition = at(T("新余数 < 998001 时，才能恰好写下 n。", 36), 0, -1.96)
        self.reveal(11, condition)
        return title, [divisor, expansion, formula, descriptions, condition]

    def wraparound(self, previous_title, contents):
        title = self.heading("为什么从 997 跳到 999？")
        divisor = at(M("998001", size=46), 4.38, 1.27)
        divisor_label = at(T("除数", 29, INK2), 4.38, 1.89)
        divider = m.Line((2.62, 1.97, 0), (2.62, -0.35, 0),
                         stroke_color=SAND, stroke_width=2)
        previous = at(T("写下 997 后", 34, TEAL), -4.48, 1.26)
        previous_remainder = at(M("997003", size=48, color=TERRA), -0.87, 1.26)
        below_threshold = at(M(r"<\ 998001", size=44, color=INK2), 1.23, 1.26)
        self.change_shot(12, title, previous_title, contents, previous,
                         previous_remainder, below_threshold, divider, divisor_label, divisor)

        trial = at(T("试写 998 后", 34, INK2), -4.48, 0.19)
        overflow = at(M("998002", size=48, color=BERRY), -0.87, 0.19)
        threshold = at(M(r">\ 998001", size=44, color=BERRY), 1.23, 0.19)
        self.reveal(13, trial, overflow, threshold, lag=1.0)

        actual = at(T("再多除一次", 34, TEAL), -4.48, -0.88)
        leftover = at(M("998002-998001=1", size=48, color=TERRA), 0.02, -0.88)
        actual_block = digit_block("999", 4.38, -0.88, TEAL)
        self.reveal(14, actual, leftover, actual_block, lag=0.65)

        previous_objects = (previous, previous_remainder, below_threshold, divider, divisor_label,
                            divisor, trial, overflow, threshold, actual, leftover, actual_block)
        cycle_title = self.heading("余数回到 1，下一组又是 000")
        sequence = m.VGroup(
            digit_block("000", -4.69, 0.50, TEAL),
            digit_block("001", -3.28, 0.50, TEAL),
            digit_block("002", -1.87, 0.50, TEAL),
            ellipsis_at(-0.47, 0.50),
            digit_block("996", 0.93, 0.50),
            digit_block("997", 2.34, 0.50),
            digit_block("999", 3.75, 0.50, TERRA),
        )
        arrow = m.Arrow((4.40, 0.50, 0), (5.46, 0.50, 0),
                        buff=0.10, color=TEAL, stroke_width=3)
        restart = digit_block("000", 6.02, 0.50, TEAL)
        total = at(T("循环节 999 组，共 2997 位", 42), 0, -1.11)
        self.change_shot(15, cycle_title, title, previous_objects,
                         sequence, arrow, restart, total)
