from studio_style import *


DIVISOR = 998001
QUOTIENT = "#216D85"
REMAINDER = "#AD4F2C"
DIVISOR_COLOR = "#4D6D40"
ZERO = "#716B60"
SLOTS = (-2.83, -1.54, -0.25, 1.04, 2.33, 3.62, 4.91, 6.20)
WORK_RIGHT = -0.70
DIGIT_WIDTH = 0.335


def at(obj, x, y):
    return obj.move_to(np.array([x, y, 0]))


def number(value, x, y, color=INK, size=46):
    return at(M(str(value), size=size, color=color), x, y)


def digits(value, right, y, color):
    text = str(value)
    return m.VGroup(*(
        number(digit, right - (len(text) - 1 - i) * DIGIT_WIDTH, y, color)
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
    def beat(self, index, fraction, *animations, seconds=0.59):
        cue = self.line(index)
        self.wait_until(cue.start + fraction * (cue.end - cue.start))
        self.play(*animations, run_time=seconds)

    def construct(self):
        self.divisor = number(DIVISOR, -5.49, 1.56, DIVISOR_COLOR, 55)
        dividend = number("1.", -3.73, 1.56, REMAINDER, 55)
        bracket = m.VGroup(line(-4.32, 2.10, 6.75, 2.10, INK2),
                           line(-4.32, 2.10, -4.32, 1.19, INK2))
        integral = number("0.", -3.73, 2.77, QUOTIENT, 55)
        self.beat(0, 0, m.FadeIn(self.divisor), m.FadeIn(dividend), m.Create(bracket))
        self.beat(1, 0, m.FadeIn(integral))

        self.zeros = [number("000", x, 1.56, ZERO, 47) for x in SLOTS]
        all_zeros = m.VGroup(*self.zeros[:4])
        self.beat(1, 0.56, m.FadeIn(all_zeros), m.FadeIn(ellipsis_at(SLOTS[4], 1.56)))

        self.divider = line(0.10, 1.03, 0.10, -2.12)
        trail = [number(value, x, 0.56, REMAINDER, 46)
                 for value, x in zip((1, 1000, 1999, 2998), (0.86, 2.40, 4.03, 5.77))]
        title = at(T("每轮结束时的余数", 29, REMAINDER), 3.31, 1.11)
        trail_arrows = [arrow(x1, 0.56, x2, 0.56, REMAINDER)
                        for x1, x2 in ((1.14, 1.73), (3.02, 3.41), (4.65, 5.14))]
        self.beat(2, 0, m.Create(self.divider), m.FadeIn(title),
                  m.TransformFromCopy(dividend, trail[0]), seconds=0.49)

        active = self.bring_down(2, 0.12, 1, dividend, 0)
        work, remainder, first = self.subtract(2, 0.52, 0, 1000, active, 0)
        self.beat(2, 0.89, m.Create(trail_arrows[0]),
                  m.TransformFromCopy(remainder, trail[1]), seconds=0.50)

        active = self.bring_down(3, 0.22, 1000, remainder, 1, work)
        work, remainder, _ = self.subtract(4, 0.10, 1, 1000000, active, 1)
        self.beat(4, 0.91, m.Create(trail_arrows[1]),
                  m.TransformFromCopy(remainder, trail[2]), seconds=0.48)

        active = self.bring_down(5, 0.04, 1999, remainder, 2, work)
        work, remainder, last_quotient = self.subtract(5, 0.35, 2, 1999000, active, 2)
        self.beat(5, 0.91, m.Create(trail_arrows[2]),
                  m.TransformFromCopy(remainder, trail[3]), seconds=0.50)

        proof, work, remainder = self.explain_increment(work, remainder, last_quotient)
        self.finish_cycle(work, remainder, [title, *trail, *trail_arrows, *proof], first)
        self.finish()

    def bring_down(self, index, fraction, value, source, slot, previous=()):
        prefix = digits(value, WORK_RIGHT - 3 * DIGIT_WIDTH, 0.59, REMAINDER)
        zeros = digits("000", WORK_RIGHT, 0.59, ZERO)
        self.beat(index, fraction, m.TransformFromCopy(source, prefix),
                  m.TransformFromCopy(self.zeros[slot], zeros),
                  *(m.FadeOut(obj) for obj in previous if obj is not source))
        if previous:
            self.play(m.FadeOut(source), run_time=0.24)
        return prefix, zeros

    def subtract(self, index, fraction, q, dividend, active, slot,
                 tentative=False, quotient_source=None):
        quotient_color = BERRY if tentative else QUOTIENT
        quotient = number(f"{q:03d}", SLOTS[slot], 2.77, quotient_color, 55)
        multiplier = number(rf"\times {q}", -5.50, -0.24, quotient_color, 40)
        minus = line(-4.50, -0.24, -4.25, -0.24, INK2, 2.5)
        product = digits(q * DIVISOR, WORK_RIGHT, -0.24, DIVISOR_COLOR)
        bar = line(-4.53, -0.66, -0.47, -0.66, INK2)
        remainder = digits(dividend - q * DIVISOR, WORK_RIGHT, -1.15, REMAINDER)
        write_quotient = (m.TransformFromCopy(quotient_source, quotient)
                          if quotient_source is not None
                          else m.FadeIn(quotient, shift=0.12 * m.UP))
        self.beat(index, fraction, write_quotient, seconds=0.48)
        self.beat(index, fraction + 0.12, m.TransformFromCopy(quotient, multiplier),
                  m.TransformFromCopy(self.divisor, product), m.FadeIn(minus))
        self.beat(index, fraction + 0.29, m.Create(bar), m.FadeIn(remainder, shift=0.13 * m.DOWN))
        return [*active, multiplier, minus, product, bar, remainder], remainder, quotient

    def explain_increment(self, work, remainder, last_quotient):
        differences = [number("+999", x, 0.03, REMAINDER, 34)
                       for x in (1.62, 3.23, 4.90)]
        self.beat(6, 0.50, *(m.FadeIn(obj) for obj in differences))

        increase = number("999", 1.00, -0.76, REMAINDER, 45)
        scale = number(r"\times 1000 =", 2.52, -0.76, INK, 43)
        scaled = number("999000", 4.47, -0.76, REMAINDER, 46)
        self.beat(7, 0.10, m.TransformFromCopy(differences[1], increase), m.FadeIn(scale))
        self.beat(7, 0.66, m.TransformFromCopy(increase, scaled))

        equals = number("=", 2.99, -1.49, INK2, 64)
        one_divisor = number(DIVISOR, 4.10, -1.49, DIVISOR_COLOR, 45)
        plus = number("+", 5.12, -1.49, INK2, 40)
        left_over = number("999", 5.82, -1.49, REMAINDER, 45)
        self.beat(8, 0.47, m.TransformFromCopy(scaled, one_divisor),
                  m.TransformFromCopy(scaled, left_over), m.FadeIn(equals), m.FadeIn(plus))
        extra = number("+1", 4.10, -2.10, QUOTIENT, 34)
        quotient_label = at(T("商", 27, QUOTIENT), 3.51, -2.10)
        remainder_label = at(T("余数", 27, REMAINDER), 5.54, -2.10)
        remainder_up = number("+999", 6.35, -2.10, REMAINDER, 34)
        self.beat(9, 0.25, m.TransformFromCopy(one_divisor, extra), m.FadeIn(quotient_label))
        self.beat(9, 0.70, m.TransformFromCopy(left_over, remainder_up), m.FadeIn(remainder_label))

        dots = ellipsis_at(SLOTS[4], 2.77)
        active = self.bring_down(10, 0.05, 2998, remainder, 3, work)
        work, remainder, _ = self.subtract(10, 0.22, 3, 2998000, active, 3,
                                            quotient_source=last_quotient)
        limit = at(T("余数必须小于除数", 29, INK2), 3.60, -2.10)
        self.beat(10, 0.61, m.FadeOut(quotient_label), m.FadeOut(remainder_label),
                  m.FadeOut(remainder_up), m.FadeOut(extra), m.FadeIn(limit), m.FadeIn(dots))
        return ([*differences, increase, scale, scaled, equals, one_divisor, plus, left_over, limit],
                work, remainder)

    def finish_cycle(self, work, remainder, proof, first):
        quotient_997 = number("997", SLOTS[5], 2.77, QUOTIENT, 55)
        remainder_997 = digits(997003, WORK_RIGHT, -1.15, REMAINDER)
        self.beat(11, 0.12, *(m.FadeOut(obj) for obj in [*work[:-1], *proof]),
                  m.ReplacementTransform(remainder, remainder_997), m.FadeIn(quotient_997),
                  m.FadeIn(self.zeros[5]), m.FadeIn(self.zeros[6]), seconds=0.74)

        active = self.bring_down(12, 0.04, 997003, remainder_997, 6, [remainder_997])
        work, trial, tentative = self.subtract(12, 0.24, 998, 997003000, active, 6, tentative=True)

        trial_copy = number("998002", 2.02, 0.55, REMAINDER, 52)
        exceeds = number(">", 3.51, 0.55, BERRY, 52)
        divisor_copy = number(DIVISOR, 5.10, 0.55, DIVISOR_COLOR, 52)
        self.beat(13, 0.02, m.TransformFromCopy(trial, trial_copy),
                  m.TransformFromCopy(self.divisor, divisor_copy), m.FadeIn(exceeds))
        difference = number("998002-998001=1", 3.58, -0.53, REMAINDER, 47)
        self.beat(13, 0.31, m.FadeIn(difference))
        extra = number("+1", SLOTS[6], 3.45, QUOTIENT, 42)
        self.beat(13, 0.55, m.TransformFromCopy(divisor_copy, extra))

        quotient_999 = number("999", SLOTS[6], 2.77, QUOTIENT, 55)
        remainder_one = digits(1, WORK_RIGHT, -1.15, REMAINDER)
        new_product = digits(999 * DIVISOR, WORK_RIGHT, -0.24, DIVISOR_COLOR)
        new_multiplier = number(r"\times 999", -5.50, -0.24, QUOTIENT, 40)
        _, _, multiplier, _, product, _, _ = work
        self.beat(13, 0.77, m.ReplacementTransform(tentative, quotient_999),
                  m.FadeOut(extra, shift=0.35 * m.DOWN),
                  m.ReplacementTransform(multiplier, new_multiplier),
                  m.ReplacementTransform(product, new_product),
                  m.ReplacementTransform(trial, remainder_one))

        loop_start = number("1.", -3.73, 1.56, REMAINDER, 55)
        self.beat(14, 0.17, m.TransformFromCopy(remainder_one, loop_start, path_arc=-0.60),
                  m.FadeOut(trial_copy), m.FadeOut(exceeds),
                  m.FadeOut(divisor_copy), m.FadeOut(difference))
        restart = number("000", SLOTS[7], 2.77, QUOTIENT, 55)
        self.beat(14, 0.66, m.TransformFromCopy(first, restart, path_arc=-0.20),
                  m.FadeIn(self.zeros[7]))

        cleaned_work = [*work[:2], new_multiplier, work[3], new_product, work[5], remainder_one]
        loop = arrow(SLOTS[7], 1.12, SLOTS[0], 1.12, QUOTIENT, path_arc=-0.78)
        summary = at(T("999 组，每组三位，循环往复", 37, INK), 1.65, -1.50)
        self.beat(15, 0.22, *(m.FadeOut(obj) for obj in [*cleaned_work, loop_start, self.divider]),
                  m.Create(loop), m.FadeIn(summary), seconds=0.81)
