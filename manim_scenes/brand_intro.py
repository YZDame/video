"""Permanent LeyuDame 3Blue1Brown Brand Intro — 09:43 Roman-Numeral Mathematical Watch.

Exact duration: 6.50s = 195 frames @ 30 fps.
Pure #000000 canvas, champagne gold + 3B1B cyan + crimson second hand, zero rounded boxes,
wordmark `LeyuDame` ONLY (no extra tagline, no nephroid).
"""
from __future__ import annotations

import math

import manimgx as m
import numpy as np

# Palette
BG = "#000000"
GOLD = "#F0AC5F"
GOLD_BRIGHT = "#F7D154"
GOLD_WORD = "#F5D076"
CYAN = "#58C4DD"
IVORY = "#ECECEC"
WHITE = "#FFFFFF"
NUMERAL_COLOR = "#DCE2EE"
SLATE_DIM = "#222938"
SLATE_TICK = "#555A66"
CRIMSON = "#FC6255"

SERIF_PREAMBLE = (
    '#set text(font: ("New Computer Modern", "Songti SC"))\n'
    '#show math.equation: set text(font: ("New Computer Modern Math", "Songti SC"))\n'
)

m.config.background_color = BG
m.config.frame_rate = 30
m.config.pixel_width, m.config.pixel_height = 1920, 1080


def _polar(center: np.ndarray, radius: float, deg: float) -> np.ndarray:
    rad = math.radians(deg)
    return center + radius * np.array([math.cos(rad), math.sin(rad), 0.0])


def _make_tapered_hand(
    center: np.ndarray,
    deg: float,
    length: float,
    tail: float,
    half_width: float,
    color: str,
    fill_opacity: float = 0.96,
) -> m.Polygon:
    """Sleek horological dauphine/tapered hand centered at `center` pointing along `deg`."""
    rad = math.radians(deg)
    fwd = np.array([math.cos(rad), math.sin(rad), 0.0])
    perp = np.array([-math.sin(rad), math.cos(rad), 0.0])
    tip = center + length * fwd
    shoulder_l = center + (0.14 * length) * fwd + half_width * perp
    shoulder_r = center + (0.14 * length) * fwd - half_width * perp
    back = center - tail * fwd
    return m.Polygon(
        back, shoulder_l, tip, shoulder_r,
        color=color, fill_color=color, fill_opacity=fill_opacity,
        stroke_color=color, stroke_width=0.6,
    )


def _make_second_hand(center: np.ndarray, deg: float, length: float, tail: float) -> m.VGroup:
    """Thin crimson sweep second hand with classic horological counterweight circle."""
    rad = math.radians(deg)
    fwd = np.array([math.cos(rad), math.sin(rad), 0.0])
    shaft = m.Line(center - tail * fwd, center + length * fwd, color=CRIMSON, stroke_width=2.6)
    counter = m.Circle(
        radius=0.055, arc_center=center - 0.72 * tail * fwd,
        color=CRIMSON, fill_color=BG, fill_opacity=1.0, stroke_width=2.2,
    )
    return m.VGroup(shaft, counter)


def _snap_rate(t: float) -> float:
    """Snappy mechanical escapement step with tiny horological settle."""
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    # Slight overshoot (~1.06) settling cleanly to 1.0
    s = 1.0 - (1.0 - t) ** 3
    bump = 0.08 * math.sin(math.pi * t) * (1.0 - t)
    return min(1.06, s + bump)


class LeyuDameIntro(m.Scene):
    def construct(self) -> None:
        c0 = np.array([0.0, 0.15, 0.0])
        R = 2.05

        # Exact polar angles (90° = XII, clockwise = negative)
        # 09:43:00 target
        HOUR_END = 90.0 - 360.0 * (9.0 + 43.0 / 60.0) / 12.0       # 158.5°
        MIN_END = 90.0 - 360.0 * 43.0 / 60.0                       # 192.0° (-168° mod 360)
        # 09:42:55 start
        HOUR_START = 90.0 - 360.0 * (9.0 + (42.0 + 55.0 / 60.0) / 60.0) / 12.0
        MIN_START = 90.0 - 360.0 * (42.0 + 55.0 / 60.0) / 60.0     # 192.5°
        SEC_ANGLES = [120.0, 114.0, 108.0, 102.0, 96.0, 90.0]      # 55, 56, 57, 58, 59, 00

        # ------------------------------------------------------------------
        # Build static dial components
        # ------------------------------------------------------------------
        bezel_outer = m.Circle(radius=R, arc_center=c0, color=GOLD, stroke_width=3.0, stroke_opacity=0.95)
        bezel_hair = m.Circle(radius=R + 0.075, arc_center=c0, color=GOLD, stroke_width=0.9, stroke_opacity=0.38)
        chapter_ring = m.Circle(radius=0.915 * R, arc_center=c0, color=CYAN, stroke_width=1.4, stroke_opacity=0.72)
        phi_circle = m.Circle(radius=0.618 * R, arc_center=c0, color=SLATE_DIM, stroke_width=1.25, stroke_opacity=0.90)

        # Subtle horological sector crosshair contained cleanly inside golden-ratio circle (never slices XII/III/VI/IX)
        cross_v = m.Line(_polar(c0, 0.618 * R, -90.0), _polar(c0, 0.618 * R, 90.0), color=SLATE_DIM, stroke_width=1.0, stroke_opacity=0.85)
        cross_h = m.Line(_polar(c0, 0.618 * R, 180.0), _polar(c0, 0.618 * R, 0.0), color=SLATE_DIM, stroke_width=1.0, stroke_opacity=0.85)

        ticks = m.VGroup()
        for k in range(60):
            deg = 90.0 - 6.0 * k
            is_hour = (k % 5 == 0)
            is_43 = (k == 43)
            r_in = (0.895 if is_hour else 0.928) * R
            r_out = 0.985 * R
            if is_43:
                col, sw, op = GOLD_BRIGHT, 3.2, 1.0
                r_in = 0.875 * R
            elif is_hour:
                col, sw, op = IVORY, 2.3, 0.92
            else:
                col, sw, op = SLATE_TICK, 1.15, 0.72
            ticks.add(m.Line(_polar(c0, r_in, deg), _polar(c0, r_out, deg), color=col, stroke_width=sw, stroke_opacity=op))

        romans = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
        numerals = m.VGroup()
        for idx, sym in enumerate(romans):
            deg = 90.0 - 30.0 * idx
            col = GOLD if sym in ("XII", "IX") else NUMERAL_COLOR
            fs = 26 if sym in ("XII", "III", "VI", "IX") else 19 if sym == "VIII" else 22
            nr = 0.768 * R
            num = m.Text(
                sym,
                font="New Computer Modern",
                font_size=fs,
                color=col,
                typst_preamble=SERIF_PREAMBLE,
            ).move_to(_polar(c0, nr, deg))
            numerals.add(num)

        # Subtle hairline aperture readout for 09:43 at 6 o'clock (revealed strictly on lock)
        readout_line = m.Line(
            c0 + np.array([-0.42, -0.62, 0.0]),
            c0 + np.array([0.42, -0.62, 0.0]),
            color=GOLD, stroke_width=0.9, stroke_opacity=0.55,
        )
        readout_line_bot = m.Line(
            c0 + np.array([-0.42, -0.98, 0.0]),
            c0 + np.array([0.42, -0.98, 0.0]),
            color=GOLD, stroke_width=0.9, stroke_opacity=0.55,
        )
        readout_txt = m.Text(
            "09:43",
            font="New Computer Modern",
            font_size=26,
            color=GOLD_BRIGHT,
            typst_preamble=SERIF_PREAMBLE,
        ).move_to(c0 + np.array([0.0, -0.80, 0.0]))
        readout_halo = m.BackgroundRectangle(readout_txt, color=BG, fill_opacity=0.98, buff=0.05, stroke_width=0)
        readout_grp = m.VGroup(readout_line, readout_line_bot, readout_halo, readout_txt)

        # Pinion cap
        pinion_outer = m.Dot(c0, radius=0.075, color=GOLD)
        pinion_inner = m.Dot(c0, radius=0.032, color=WHITE)

        # Trackers for live mechanical motion
        sec_deg_tr = m.ValueTracker(SEC_ANGLES[0])
        min_deg_tr = m.ValueTracker(MIN_START)
        hr_deg_tr = m.ValueTracker(HOUR_START)
        arc_span_tr = m.ValueTracker(30.0)  # 120° -> 90°

        hour_hand = m.always_redraw(
            lambda: _make_tapered_hand(c0, hr_deg_tr.get_value(), length=0.50 * R, tail=0.12 * R, half_width=0.055, color=IVORY)
        )
        min_hand = m.always_redraw(
            lambda: _make_tapered_hand(c0, min_deg_tr.get_value(), length=0.73 * R, tail=0.14 * R, half_width=0.038, color=IVORY)
        )
        sec_hand = m.always_redraw(
            lambda: _make_second_hand(c0, sec_deg_tr.get_value(), length=0.84 * R, tail=0.22 * R)
        )
        countdown_arc = m.always_redraw(
            lambda: m.Arc(
                radius=R,
                start_angle=math.radians(90.0),
                angle=math.radians(max(0.01, arc_span_tr.get_value())),
                arc_center=c0,
                color=GOLD_BRIGHT,
                stroke_width=5.0,
                stroke_opacity=0.95 if arc_span_tr.get_value() > 0.2 else 0.0,
            )
        )

        # ------------------------------------------------------------------
        # Phase 1: 0.00s - 1.00s — Watch dial emerges at 09:42:55 (NO wordmark)
        # ------------------------------------------------------------------
        self.play(
            m.Create(bezel_outer, run_time=0.65),
            m.FadeIn(bezel_hair, run_time=0.55),
            m.Create(chapter_ring, run_time=0.65),
            m.Create(phi_circle, run_time=0.60),
            m.Create(cross_v, run_time=0.45),
            m.Create(cross_h, run_time=0.45),
            run_time=0.65,
        )
        self.add(hour_hand, min_hand, sec_hand, countdown_arc, pinion_outer, pinion_inner)
        self.play(
            m.FadeIn(ticks),
            m.FadeIn(numerals),
            m.FadeIn(pinion_outer),
            m.FadeIn(pinion_inner),
            run_time=0.35,
        )

        # ------------------------------------------------------------------
        # Phase 2: 1.00s - 3.00s — 4 crisp mechanical ticks (55->56->57->58->59)
        # ------------------------------------------------------------------
        for idx in range(4):
            frac = (idx + 1) / 5.0
            self.play(
                sec_deg_tr.animate(rate_func=_snap_rate).set_value(SEC_ANGLES[idx + 1]),
                min_deg_tr.animate(rate_func=m.linear).set_value(MIN_START + (MIN_END - MIN_START) * frac),
                hr_deg_tr.animate(rate_func=m.linear).set_value(HOUR_START + (HOUR_END - HOUR_START) * frac),
                arc_span_tr.animate(rate_func=_snap_rate).set_value(30.0 * (1.0 - frac)),
                run_time=0.10,
            )
            self.wait(0.40)

        # ------------------------------------------------------------------
        # Strike 5 at t = 3.00s -> EXACT LOCK on 09:43:00 + ripple + readout
        # ------------------------------------------------------------------
        ripple = m.Circle(radius=R, arc_center=c0, color=GOLD_BRIGHT, stroke_width=4.0, stroke_opacity=0.85)
        self.play(
            sec_deg_tr.animate(rate_func=_snap_rate).set_value(SEC_ANGLES[5]),
            min_deg_tr.animate(rate_func=_snap_rate).set_value(MIN_END),
            hr_deg_tr.animate(rate_func=_snap_rate).set_value(HOUR_END),
            arc_span_tr.animate(rate_func=m.linear).set_value(0.0),
            ripple.animate(run_time=0.20).scale(1.22).set_stroke(opacity=0.0),
            m.FadeIn(readout_grp, run_time=0.20),
            run_time=0.20,
        )

        # Freeze live hands into a clean static VGroup for smooth upward glide & scale
        self.remove(hour_hand, min_hand, sec_hand, countdown_arc, ripple)
        hour_locked = _make_tapered_hand(c0, HOUR_END, length=0.50 * R, tail=0.12 * R, half_width=0.055, color=IVORY)
        min_locked = _make_tapered_hand(c0, MIN_END, length=0.73 * R, tail=0.14 * R, half_width=0.038, color=IVORY)
        sec_locked = _make_second_hand(c0, SEC_ANGLES[5], length=0.84 * R, tail=0.22 * R)
        self.add(hour_locked, min_locked, sec_locked, pinion_outer, pinion_inner)

        watch_all = m.VGroup(
            bezel_outer, bezel_hair, chapter_ring, phi_circle,
            cross_v, cross_h, ticks, numerals, readout_grp,
            hour_locked, min_locked, sec_locked, pinion_outer, pinion_inner,
        )

        # ------------------------------------------------------------------
        # Phase 3: 3.20s - 4.15s (0.95s) — Watch glides up + `LeyuDame` ONLY
        # ------------------------------------------------------------------
        wm_left = m.Text(
            "Leyu",
            font="New Computer Modern",
            font_size=76,
            color=WHITE,
            typst_preamble=SERIF_PREAMBLE,
        )
        wm_right = m.Text(
            "Dame",
            font="New Computer Modern",
            font_size=76,
            color=GOLD_WORD,
            typst_preamble=SERIF_PREAMBLE,
        )
        wm_right.next_to(wm_left, m.RIGHT, buff=0.04)
        # Align Latin baselines identically
        wm_right.shift(m.UP * (wm_left.get_top()[1] - wm_right.get_top()[1]))
        wordmark = m.VGroup(wm_left, wm_right).move_to(np.array([0.0, -1.65, 0.0]))

        self.play(
            watch_all.animate.scale(0.78).move_to(np.array([0.0, 0.85, 0.0])),
            m.FadeIn(wordmark, shift=m.UP * 0.22),
            run_time=0.95,
        )

        # ------------------------------------------------------------------
        # Phase 4: 4.15s - 5.75s (1.60s) — Generous confident hold
        # ------------------------------------------------------------------
        self.wait(1.60)

        # ------------------------------------------------------------------
        # Phase 5: 5.75s - 6.50s (0.75s) — Smooth fade to #000000
        # ------------------------------------------------------------------
        self.play(m.FadeOut(watch_all), m.FadeOut(wordmark), run_time=0.75)
