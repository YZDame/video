from studio_style import *


DIVISOR = 998001
QUOTIENT = "#216D85"
REMAINDER = "#AD4F2C"
DIVISOR_COLOR = "#4D6D40"
ZERO = "#716B60"
DIGIT_WIDTH = 0.36
SLOTS = tuple(-3.02 + 3 * DIGIT_WIDTH * i for i in range(8))
QUOTIENT_ALT = "#3E546D"
ZERO_ALT = "#504A42"


def at(obj, x, y):
    return obj.move_to(np.array([x, y, 0]))


def number(value, x, y, color=INK, size=46):
    return at(M(str(value), size=size, color=color), x, y)


def digits(value, right, y, color):
    text = str(value)
    return m.VGroup(*(
        number(digit, right - (len(text) - 1 - i) * DIGIT_WIDTH, y, color, 46)
        for i, digit in enumerate(text)
    ))


def line(x1, y1, x2, y2, color=SAND, width=2):
    return m.Line((x1, y1, 0), (x2, y2, 0), stroke_color=color, stroke_width=width)


def arrow(x1, y1, x2, y2, color=INK2, **kwargs):
    return m.Arrow((x1, y1, 0), (x2, y2, 0), color=color, buff=0,
                   stroke_width=2.5, **kwargs)


def ellipsis_at(x, y):
    return m.VGroup(*(m.Dot((x + offset, y, 0), radius=0.033, color=INK2)
                      for offset in (-0.12, 0, 0.12)))


class LongDivision998(TimedScene):
    offset = 0

    def beat(self, index, fraction, *animations, seconds=0.59):
        cue = self.line(index + self.offset)
        self.wait_until(cue.start + fraction * (cue.end - cue.start))
        self.play(*animations, run_time=seconds)

    def opening(self):
        remainder = 1
        expansion = []
        for _ in range(240):
            quotient, remainder = divmod(1000 * remainder, DIVISOR)
            expansion.append(f"{quotient:03d}")

        def monospace(value, size=24, color=INK):
            return m.Text(value, font="Menlo", font_size=size, color=color)

        def left_align(obj, x, y):
            return at(obj, x + obj.width / 2, y)

        heading = at(monospace("1/998001 = 0.", size=49), 0, 2.91)
        rows = []
        for i in range(10):
            row = "".join(expansion[24 * i:24 * (i + 1)])
            rows.append(left_align(monospace(row), -6.36, 2.03 - 0.43 * i))
        self.beat(0, 0, m.FadeIn(heading), m.FadeIn(m.VGroup(*rows[:3])))
        self.beat(0, 0.37, m.FadeIn(m.VGroup(*rows[3:7]), shift=0.12 * m.UP))
        self.beat(0, 0.68, m.FadeIn(m.VGroup(*rows[7:]), shift=0.12 * m.UP))

        # Use the same advance as the original line so the color change preserves columns.
        advance = (monospace("00").width - monospace("0").width)
        grouped = m.VGroup(*(
            left_align(monospace(block, color=QUOTIENT if i % 2 == 0 else REMAINDER),
                       -6.36 + i * 3 * advance, 2.03)
            for i, block in enumerate(expansion[:24])
        ))
        self.beat(1, 0.10, m.ReplacementTransform(rows[0], grouped))
        focus = m.VGroup(*(digits(block, SLOTS[i], 0.45,
                                  QUOTIENT if i % 2 == 0 else QUOTIENT_ALT)
                           for i, block in enumerate(expansion[:7])))
        continues = ellipsis_at(4.10, 0.45)
        self.beat(1, 0.20, m.ReplacementTransform(grouped, focus),
                  heading.animate.move_to(np.array([0, 1.34, 0])),
                  m.FadeIn(continues),
                  *(m.FadeOut(row) for row in rows[1:]), seconds=1.00)
        underline = line(SLOTS[0] - 0.85, 0.10, SLOTS[0] + 0.13, 0.10, REMAINDER, 3)
        self.beat(1, 0.50, m.Create(underline), seconds=0.36)
        for block in range(1, 7):
            self.beat(1, 0.50 + 0.043 * block, underline.animate.shift(3 * DIGIT_WIDTH * m.RIGHT),
                      seconds=0.26)
        self.beat(1, 0.84, m.FadeOut(underline), seconds=0.32)
        return heading, m.VGroup(focus, continues)

    def construct(self):
        heading, focus = self.opening()
        self.offset = 1
        self.divisor = number(DIVISOR, -5.78, 1.56, DIVISOR_COLOR, 50)
        self.dividend_digit = number("1", -4.10, 1.56, REMAINDER)
        dividend_dot = m.Dot((-3.91, 1.43, 0), radius=0.032, color=REMAINDER)
        hook = m.CubicBezier(
            (-4.56, 1.16, 0), (-4.32, 1.40, 0), (-4.32, 1.83, 0),
            (-4.56, 2.10, 0), stroke_color=INK2, stroke_width=2.8,
        )
        bracket = m.VGroup(line(-4.56, 2.10, 5.15, 2.10, INK2, 2.8), hook)
        integral = m.VGroup(number("0", -4.10, 2.77, QUOTIENT),
                            m.Dot((-3.91, 2.64, 0), radius=0.032, color=QUOTIENT))
        self.beat(1, 0, m.TransformFromCopy(heading, self.divisor),
                  m.FadeOut(heading), m.FadeOut(focus),
                  m.FadeIn(self.dividend_digit), m.FadeIn(dividend_dot),
                  m.FadeIn(integral), m.Create(bracket))
        dividend = self.dividend_digit

        self.zeros = [digits("000", x, 1.56, ZERO if i % 2 == 0 else ZERO_ALT)
                      for i, x in enumerate(SLOTS)]
        all_zeros = m.VGroup(*self.zeros[:4])
        self.dividend_dots = ellipsis_at(SLOTS[4] - DIGIT_WIDTH, 1.56)
        self.quotient_dots = ellipsis_at(SLOTS[4] - DIGIT_WIDTH, 2.77)
        self.beat(1, 0.56, m.FadeIn(all_zeros), m.FadeIn(self.dividend_dots))

        self.divider = line(0.69, 1.03, 0.69, -2.12)
        trail = [number(value, x, 0.56, REMAINDER, 46)
                 for value, x in zip((1, 1000, 1999, 2998), (1.20, 2.62, 4.12, 5.79))]
        title = at(T("每轮结束时的余数", 29, REMAINDER), 3.31, 1.11)
        trail_arrows = [arrow(x1, 0.56, x2, 0.56, REMAINDER)
                        for x1, x2 in ((1.48, 1.97), (3.13, 3.51), (4.70, 5.18))]
        self.beat(2, 0, m.Create(self.divider), m.FadeIn(title),
                  m.TransformFromCopy(dividend, trail[0]), seconds=0.49)

        active = self.bring_down(2, 0.12, 1, dividend, 0)
        work, remainder, first = self.subtract(2, 0.52, 0, 1000, active, 0)
        self.beat(2, 0.89, m.Create(trail_arrows[0]),
                  m.TransformFromCopy(remainder, trail[1]), seconds=0.50)

        active = self.bring_down(3, 0.22, 1000, remainder, 1, work)
        work, remainder, _ = self.subtract(4, 0.26, 1, 1000000, active, 1)
        self.beat(4, 0.91, m.Create(trail_arrows[1]),
                  m.TransformFromCopy(remainder, trail[2]), seconds=0.48)

        active = self.bring_down(5, 0.04, 1999, remainder, 2, work)
        work, remainder, last_quotient = self.subtract(5, 0.46, 2, 1999000, active, 2)
        self.beat(5, 0.91, m.Create(trail_arrows[2]),
                  m.TransformFromCopy(remainder, trail[3]), seconds=0.50)

        proof, work, remainder = self.explain_increment(work, remainder, last_quotient)
        summary = self.finish_cycle(work, remainder, [title, *trail, *trail_arrows, *proof], first)
        self.offset = 0
        self.generalize(self.mobjects.copy(), summary)
        self.finish()

    def bring_down(self, index, fraction, value, source, slot, previous=()):
        right = SLOTS[slot]
        prefix = digits(value, right - 3 * DIGIT_WIDTH, 0.59, REMAINDER)
        zeros = digits("000", right, 0.59, ZERO if slot % 2 == 0 else ZERO_ALT)
        self.beat(index, fraction, m.TransformFromCopy(source, prefix),
                  m.TransformFromCopy(self.zeros[slot], zeros),
                  *(m.FadeOut(obj) for obj in previous if obj is not source))
        if previous:
            self.play(m.FadeOut(source), run_time=0.24)
        return prefix, zeros

    def subtract(self, index, fraction, q, dividend, active, slot,
                 tentative=False, quotient_source=None, remainder_at=None):
        right = SLOTS[slot]
        left = right - max(len(str(dividend)), len(str(q * DIVISOR))) * DIGIT_WIDTH
        regular_color = QUOTIENT if slot % 2 == 0 else QUOTIENT_ALT
        quotient_color = BERRY if tentative else regular_color
        quotient = digits(f"{q:03d}", right, 2.77, quotient_color)
        multiplier = number(rf"\times {q}", left - 0.98, -0.24, quotient_color, 36)
        minus = line(left - 0.20, -0.24, left + 0.04, -0.24, INK2, 2.5)
        product = digits(q * DIVISOR, right, -0.24, DIVISOR_COLOR)
        bar = line(left - 0.20, -0.66, right + 0.18, -0.66, INK2)
        remainder = digits(dividend - q * DIVISOR, right, -1.15, REMAINDER)
        write_quotient = (m.TransformFromCopy(quotient_source, quotient)
                          if quotient_source is not None
                          else m.FadeIn(quotient, shift=0.12 * m.UP))
        self.beat(index, fraction, write_quotient, seconds=0.48)
        self.beat(index, fraction + 0.12, m.TransformFromCopy(quotient, multiplier),
                  m.TransformFromCopy(self.divisor, product), m.FadeIn(minus))
        result_beat = fraction + 0.29 if remainder_at is None else remainder_at
        self.beat(index, result_beat, m.Create(bar), m.FadeIn(remainder, shift=0.13 * m.DOWN))
        return [*active, multiplier, minus, product, bar, remainder], remainder, quotient

    def explain_increment(self, work, remainder, last_quotient):
        differences = [number("+999", x, 0.03, REMAINDER, 34)
                       for x in (1.86, 3.36, 4.99)]
        self.beat(6, 0.76, *(m.FadeIn(obj) for obj in differences))

        increase = number("999", 1.37, -0.76, REMAINDER, 45)
        scale = number(r"\times 1000 =", 2.83, -0.76, INK, 43)
        scaled = number("999000", 4.69, -0.76, REMAINDER, 46)
        self.beat(7, 0.52, m.TransformFromCopy(differences[1], increase), m.FadeIn(scale))
        self.beat(7, 0.83, m.TransformFromCopy(increase, scaled))

        equals = number("=", 2.99, -1.49, INK2, 64)
        one_divisor = number(DIVISOR, 4.10, -1.49, DIVISOR_COLOR, 45)
        plus = number("+", 5.12, -1.49, INK2, 40)
        left_over = number("999", 5.82, -1.49, REMAINDER, 45)
        self.beat(8, 0.35, m.TransformFromCopy(scaled, one_divisor), m.FadeIn(equals))
        self.beat(8, 0.76, m.TransformFromCopy(scaled, left_over), m.FadeIn(plus))
        extra = number("+1", 4.10, -2.10, QUOTIENT, 34)
        quotient_label = at(T("商", 27, QUOTIENT), 3.51, -2.10)
        remainder_label = at(T("余数", 27, REMAINDER), 5.54, -2.10)
        remainder_up = number("+999", 6.35, -2.10, REMAINDER, 34)
        self.beat(9, 0.36, m.TransformFromCopy(one_divisor, extra), m.FadeIn(quotient_label))
        self.beat(9, 0.62, m.TransformFromCopy(left_over, remainder_up), m.FadeIn(remainder_label))

        active = self.bring_down(10, 0.05, 2998, remainder, 3, work)
        work, remainder, _ = self.subtract(10, 0.12, 3, 2998000, active, 3,
                                            quotient_source=last_quotient, remainder_at=0.31)
        limit = at(T("余数必须小于除数", 29, INK2), 3.60, -2.10)
        self.beat(10, 0.80, m.FadeOut(quotient_label), m.FadeOut(remainder_label),
                  m.FadeOut(remainder_up), m.FadeOut(extra), m.FadeIn(limit), m.FadeIn(self.quotient_dots))
        return ([*differences, increase, scale, scaled, equals, one_divisor, plus, left_over, limit],
                work, remainder)

    def finish_cycle(self, work, remainder, proof, first):
        quotient_997 = digits("997", SLOTS[5], 2.77, QUOTIENT_ALT)
        remainder_997 = digits(997003, SLOTS[5], -1.15, REMAINDER)
        self.beat(11, 0.12, *(m.FadeOut(obj) for obj in [*work[:-1], *proof]),
                  m.ReplacementTransform(remainder, remainder_997), m.FadeIn(quotient_997),
                  m.FadeIn(self.zeros[5]), m.FadeIn(self.zeros[6]),
                  m.FadeOut(self.divider), seconds=0.74)

        active = self.bring_down(12, 0.04, 997003, remainder_997, 6, [remainder_997])
        work, trial, tentative = self.subtract(12, 0.27, 998, 997003000, active, 6,
                                               tentative=True, remainder_at=0.79)

        trial_copy = number("998002", -5.11, 0.55, REMAINDER, 52)
        exceeds = number(">", -3.68, 0.55, BERRY, 52)
        divisor_copy = number(DIVISOR, -2.13, 0.55, DIVISOR_COLOR, 52)
        self.beat(13, 0.02, m.TransformFromCopy(trial, trial_copy),
                  m.TransformFromCopy(self.divisor, divisor_copy), m.FadeIn(exceeds))
        difference = number("998002-998001=1", -3.57, -0.53, REMAINDER, 47)
        self.beat(13, 0.31, m.FadeIn(difference))
        extra = number("+1", SLOTS[6] - DIGIT_WIDTH, 3.45, QUOTIENT, 42)
        self.beat(13, 0.55, m.TransformFromCopy(divisor_copy, extra))

        quotient_999 = digits("999", SLOTS[6], 2.77, QUOTIENT)
        remainder_one = digits(1, SLOTS[6], -1.15, REMAINDER)
        new_product = digits(999 * DIVISOR, SLOTS[6], -0.24, DIVISOR_COLOR)
        new_multiplier = number(r"\times 999", SLOTS[6] - 9 * DIGIT_WIDTH - 0.98, -0.24, QUOTIENT, 36)
        _, _, multiplier, _, product, _, _ = work
        self.beat(13, 0.77, m.ReplacementTransform(tentative, quotient_999),
                  m.FadeOut(extra, shift=0.35 * m.DOWN),
                  m.ReplacementTransform(multiplier, new_multiplier),
                  m.ReplacementTransform(product, new_product),
                  m.ReplacementTransform(trial, remainder_one))

        loop_start = number("1", -4.10, 1.56, REMAINDER)
        self.beat(14, 0.28, m.TransformFromCopy(remainder_one, loop_start, path_arc=-0.60),
                  m.FadeOut(trial_copy), m.FadeOut(exceeds),
                  m.FadeOut(divisor_copy), m.FadeOut(difference))
        restart = digits("000", SLOTS[7], 2.77, QUOTIENT_ALT)
        self.beat(14, 0.66, m.TransformFromCopy(first, restart, path_arc=-0.20),
                  m.FadeIn(self.zeros[7]))

        cleaned_work = [*work[:2], new_multiplier, work[3], new_product, work[5], remainder_one]
        loop = arrow(SLOTS[7] - DIGIT_WIDTH, 1.12, SLOTS[0] - DIGIT_WIDTH, 1.12, QUOTIENT, path_arc=-0.78)
        summary = at(T("999 组，每组三位，循环往复", 37, INK), 1.65, -1.50)
        self.beat(15, 0.04, *(m.FadeOut(obj) for obj in [*cleaned_work, loop_start]),
                  m.Create(loop), m.FadeIn(summary), seconds=0.81)
        return summary

    def generalize(self, previous, summary):
        title = at(T("每组可以有几位？", 46), 0, 2.95)
        thousand = number("1000", -1.58, 1.78, QUOTIENT, 59)
        increment = number("999", 1.59, 1.78, REMAINDER, 59)
        gap = arrow(-0.55, 1.78, 0.63, 1.78, INK2)
        less_one = number("-1", 0.04, 2.20, INK2, 36)
        specific = number("998001=999^2=(1000-1)^2", 0, 0.45, DIVISOR_COLOR, 51)
        self.beat(17, 0.08, *(m.FadeOut(obj) for obj in previous if obj is not summary),
                  m.ReplacementTransform(summary, title))
        self.beat(17, 0.53, m.FadeIn(thousand), m.FadeIn(increment),
                  m.Create(gap), m.FadeIn(less_one), m.FadeIn(specific))

        base = number("B=10^m", -3.35, 1.78, QUOTIENT, 52)
        step = number("D=B-1", 0, 1.78, REMAINDER, 52)
        modulus = number("N=D^2", 3.41, 1.78, DIVISOR_COLOR, 52)
        self.beat(18, 0.34, m.ReplacementTransform(thousand, base),
                  m.FadeOut(gap), m.FadeOut(less_one))
        self.beat(18, 0.62, m.ReplacementTransform(increment, step))
        self.beat(18, 0.85, m.ReplacementTransform(specific, modulus))

        left = number("BD=", -2.35, 0.63, INK, 53)
        divisor = number("D^2", -0.36, 0.63, DIVISOR_COLOR, 53)
        plus = number("+", 0.75, 0.63, INK, 46)
        residue = number("D", 1.87, 0.63, REMAINDER, 53)
        divisor_label = at(T("一个除数", 28, DIVISOR_COLOR), -0.36, 0.00)
        residue_label = at(T("余数的增量", 28, REMAINDER), 1.87, 0.00)
        self.beat(19, 0.33, m.TransformFromCopy(base, left),
                  m.FadeIn(divisor), m.FadeIn(divisor_label), m.FadeIn(plus),
                  m.TransformFromCopy(step, residue), m.FadeIn(residue_label))

        recurrence = number(r"Br_k=a_kN+r_{k+1}", 2.65, 0.61, INK, 51)
        assumed = number(r"r_k=1+kD", -3.44, 0.61, REMAINDER, 51)
        self.beat(20, 0.06, m.FadeOut(divisor_label), m.FadeOut(residue_label),
                  m.ReplacementTransform(m.VGroup(left, divisor, plus, residue), recurrence))
        self.beat(20, 0.22, m.FadeIn(assumed))
        current = number(r"B(1+kD)=", -3.12, -0.76, INK, 49)
        multiples = number(r"kD^2", -0.28, -0.76, DIVISOR_COLOR, 49)
        add = number("+", 0.77, -0.76, INK, 40)
        candidate = number(r"1+(k+1)D", 2.53, -0.76, REMAINDER, 49)
        self.beat(20, 0.37, m.TransformFromCopy(assumed, current),
                  m.TransformFromCopy(recurrence, multiples), m.FadeIn(add),
                  m.TransformFromCopy(assumed, candidate))
        regular = number(r"0\le k\le B-3\quad\Longrightarrow\quad 1+(k+1)D<D^2",
                         0, -1.95, INK2, 39)
        actual_quotient = number(r"a_k=k", 4.84, -1.95, QUOTIENT, 40)
        self.beat(20, 0.62, m.FadeIn(regular), m.FadeIn(actual_quotient))

        edge = number(r"k=B-2", 0, 0.35, QUOTIENT, 56)
        incoming = m.VGroup(recurrence, assumed, regular, actual_quotient)
        at_edge = number(r"(B-2)D^2", -2.79, -0.65, DIVISOR_COLOR, 47)
        edge_plus = number("+", -0.31, -0.65, INK, 44)
        spare_divisor = number("D^2", 1.18, -0.65, DIVISOR_COLOR, 47)
        spare_one = number("+1", 2.82, -0.65, REMAINDER, 47)
        self.beat(21, 0.15, m.FadeOut(incoming), m.FadeOut(current), m.FadeOut(add),
                  m.FadeIn(edge), m.ReplacementTransform(multiples, at_edge),
                  m.ReplacementTransform(candidate, m.VGroup(edge_plus, spare_divisor, spare_one)))
        carried = number(r"(B-1)D^2", -2.79, -0.65, DIVISOR_COLOR, 47)
        self.beat(21, 0.62, m.ReplacementTransform(at_edge, carried),
                  m.FadeOut(edge_plus), m.FadeOut(spare_divisor, shift=3.5 * m.LEFT),
                  spare_one.animate.move_to(np.array([-0.80, -0.65, 0])))
        end_quotient = number("B-1", -2.79, -1.62, QUOTIENT, 47)
        end_remainder = number("1", 0.92, -1.62, REMAINDER, 47)
        quotient_label = at(T("商", 30, QUOTIENT), -4.00, -1.62)
        remainder_label = at(T("余数", 30, REMAINDER), -0.06, -1.62)
        self.beat(21, 0.84, m.TransformFromCopy(carried, end_quotient), m.FadeIn(quotient_label),
                  m.TransformFromCopy(spare_one, end_remainder), m.FadeIn(remainder_label))

        theorem = number(r"\frac{1}{(10^m-1)^2}", 0, 1.86, DIVISOR_COLOR, 62)
        values = ("0", "1", "2", None, "B-3", "B-2", "B-1")
        row = []
        for i, (value, x) in enumerate(zip(values, (-5.0, -3.70, -2.40, -1.10, 0.73, 2.88, 5.04))):
            if value is None:
                row.append(ellipsis_at(x, 0.22))
            else:
                row.append(number(value, x, 0.22, BERRY if i == 5 else QUOTIENT, 51))
        self.beat(22, 0.04, m.FadeOut(title), m.FadeOut(base), m.FadeOut(step), m.FadeOut(modulus),
                  m.FadeOut(edge), m.FadeOut(carried),
                  m.FadeOut(spare_one), m.FadeOut(end_quotient), m.FadeOut(end_remainder),
                  m.FadeOut(quotient_label), m.FadeOut(remainder_label), seconds=0.32)
        self.play(m.FadeIn(theorem), run_time=0.44)
        self.beat(23, 0.22, *(m.FadeIn(obj) for obj in row))
        skip = at(T("跳过", 30, BERRY), 2.88, 0.87)
        self.beat(23, 0.55, m.FadeIn(skip))
        repeat = arrow(5.09, -0.34, -5.00, -0.34, QUOTIENT, path_arc=-0.63)
        count = at(T("B − 1 组", 35, QUOTIENT), 0, -1.86)
        self.beat(23, 0.73, m.Create(repeat))
        self.beat(23, 0.90, m.FadeIn(count))

        self.examples([theorem, *row, skip, repeat, count])

    def example(self, places, y):
        base = 10 ** places
        divisor = (base - 1) ** 2
        remainder = 1
        display = []
        for _ in range(base - 1):
            q, remainder = divmod(remainder * base, divisor)
            display.append(f"{q:0{places}d}")
        blocks = display if places == 1 else [*display[:3], None, *display[-2:]]
        ratio = number(rf"\frac{{1}}{{{divisor}}}=0.", -4.35, y, DIVISOR_COLOR, 39)
        notation = number(f"m={places}", -6.06, y, INK2, 38)
        groups = []
        for i, value in enumerate(blocks):
            x = -2.70 + i * (0.90 if places == 1 else 1.39)
            if value is None:
                groups.append(ellipsis_at(x, y))
            else:
                groups.append(number(value, x, y, REMAINDER if i == len(blocks) - 1
                                     else (QUOTIENT if i % 2 == 0 else QUOTIENT_ALT), 44))
        missing_x = 5.69
        missing = number(f"{base - 2:0{places}d}", missing_x, y, BERRY, 43)
        return notation, ratio, groups, missing

    def examples(self, previous):
        heading = at(T("把分组宽度换一换", 45), 0, 2.92)
        label = at(T("跳过", 29, BERRY), 5.69, 2.40)
        self.beat(24, 0.02, *(m.FadeOut(obj) for obj in previous),
                  m.FadeIn(heading), m.FadeIn(label))
        for places, (y, (setup, count, last)) in enumerate(zip(
            (1.60, 0.32, -0.96), ((0.30, 0.64, 0.84), (0.18, 0.52, 0.77), (0.02, 0.07, 0.16))
        ), 1):
            position = 23 + places
            notation, ratio, groups, missing = self.example(places, y)
            self.beat(position, setup, m.FadeIn(notation), m.FadeIn(ratio))
            self.beat(position, count, *(m.FadeIn(obj, shift=0.14 * m.RIGHT) for obj in groups[:-1]))
            self.beat(position, last, m.FadeIn(groups[-1]), m.FadeIn(missing))
        shared_rule = at(T("试减后的余数达到除数，商就再加一", 32, INK), 0, -2.16)
        self.beat(26, 0.75, m.FadeIn(shared_rule))
        self.order_explanation(self.mobjects.copy())

    def order_explanation(self, previous):
        heading = at(T("循环节有多长？", 45), 0, 2.96)
        division = number(r"Br_k=a_kN+r_{k+1}", 0, 1.69, INK, 54)
        recurrence = number(r"r_{k+1}\equiv Br_k\quad(\mathrm{mod}\ N)", 0, 0.45, DIVISOR_COLOR, 52)
        power = number(r"r_k\equiv B^k\quad(\mathrm{mod}\ N)", 0, -0.84, DIVISOR_COLOR, 53)
        initial = number(r"r_0=1", -4.64, -0.84, REMAINDER, 42)
        self.beat(27, 0.00, *(m.FadeOut(obj) for obj in previous), seconds=0.34)
        self.play(m.FadeIn(heading), run_time=0.40)
        self.beat(27, 0.27, m.FadeIn(division))
        self.beat(27, 0.49, m.TransformFromCopy(division, recurrence))
        self.beat(27, 0.77, m.TransformFromCopy(recurrence, power), m.FadeIn(initial))

        expanded = number(r"B^k=(1+D)^k", 0, 1.65, QUOTIENT, 60)
        one = number("1", -3.50, 0.00, INK, 58)
        first_plus = number("+", -2.65, 0.00, INK, 44)
        linear = number("kD", -1.49, 0.00, REMAINDER, 59)
        second_plus = number("+", -0.29, 0.00, INK, 44)
        higher = number(r"\frac{k(k-1)}{2}D^2+\cdots", 2.23, 0.00, DIVISOR_COLOR, 48)
        multiple_label = at(T("都是 D² 的倍数", 33, DIVISOR_COLOR), 2.23, -1.06)
        self.beat(28, 0.05, m.FadeOut(division), m.FadeOut(recurrence), m.FadeOut(initial),
                  m.ReplacementTransform(power, expanded))
        self.beat(28, 0.37, m.TransformFromCopy(expanded, one))
        self.beat(28, 0.53, m.TransformFromCopy(expanded, linear), m.FadeIn(first_plus))
        self.beat(28, 0.73, m.TransformFromCopy(expanded, higher),
                  m.FadeIn(second_plus), m.FadeIn(multiple_label))

        modulus = number(r"N=D^2", 4.75, 1.64, DIVISOR_COLOR, 49)
        zero = number("0", 2.23, 0.00, DIVISOR_COLOR, 50)
        reduced = number(r"B^k\equiv 1+kD\quad(\mathrm{mod}\ D^2)", 0, 0.12, REMAINDER, 57)
        self.beat(29, 0.16, m.FadeIn(modulus))
        self.beat(29, 0.34, m.ReplacementTransform(higher, zero), m.FadeOut(multiple_label))
        self.beat(29, 0.63, m.FadeOut(zero), m.FadeOut(second_plus),
                  m.ReplacementTransform(m.VGroup(one, first_plus, linear), reduced))

        returns = number(r"B^k\equiv1\quad(\mathrm{mod}\ D^2)", -3.77, 0.44, INK, 41)
        divisible_product = number(r"\Longleftrightarrow\quad D^2\mid kD", 0.55, 0.44, DIVISOR_COLOR, 41)
        divisible_step = number(r"\Longleftrightarrow\quad D\mid k", 4.19, 0.44, REMAINDER, 41)
        first = number(r"k=D", 4.91, -0.82, QUOTIENT, 54)
        first_label = at(T("第一次回到 1", 34, QUOTIENT), 2.80, -0.82)
        self.beat(30, 0.04, m.ReplacementTransform(reduced, returns))
        self.beat(30, 0.26, m.FadeIn(divisible_product))
        self.beat(30, 0.52, m.FadeIn(divisible_step))
        self.beat(30, 0.77, m.TransformFromCopy(divisible_step, first), m.FadeIn(first_label))

        order = number(r"\mathrm{ord}_{D^2}(B)=D=B-1", 0, 0.76, QUOTIENT, 65)
        group_count = at(T("每轮 B − 1 组，每组 m 位", 34, INK), 0, -0.33)
        self.beat(31, 0.13, m.FadeOut(returns), m.FadeOut(divisible_product),
                  m.FadeOut(divisible_step), m.FadeOut(first_label), m.FadeOut(expanded),
                  m.FadeOut(modulus), m.ReplacementTransform(first, order))
        self.beat(31, 0.43, m.FadeIn(group_count))

        residues = [
            number(value, x, -1.18, REMAINDER, 39)
            for value, x in zip(("1", "1+D", "1+2D", "1+(D-1)D", "1"),
                                (-5.68, -3.52, -1.18, 2.62, 5.69))
        ]
        dots = ellipsis_at(0.73, -1.18)
        advances = [
            arrow(start, -1.18, end, -1.18, REMAINDER)
            for start, end in ((-5.33, -4.32), (-2.72, -2.00), (4.15, 5.28))
        ]
        first_return = at(T("第一次回到初始余数", 29, QUOTIENT), 5.02, -1.98)
        self.beat(32, 0.30, m.FadeIn(residues[0]), m.FadeIn(residues[1]), m.Create(advances[0]))
        self.beat(32, 0.55, m.FadeIn(residues[2]), m.FadeIn(dots), m.FadeIn(residues[3]),
                  m.Create(advances[1]))
        self.beat(32, 0.76, m.FadeIn(residues[4]), m.Create(advances[2]), m.FadeIn(first_return))
