"""Render 1920x1080 3Blue1Brown-style cover PNG (`out/cover.png`)."""
from __future__ import annotations

import math
import os
from pathlib import Path
import sys

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PROJ = Path(__file__).resolve().parent
ROOT = next(p for p in PROJ.parents if (p / "studio").is_file())
sys.path.insert(0, str(PROJ))
sys.path.insert(0, str(ROOT / "manim_scenes"))

os.environ.setdefault("STUDIO_THEME", "3b1b")
import math_models as mm  # noqa: E402


class CoverBackdrop(m.Scene):
    def construct(self) -> None:
        self.camera.background_color = mm.BG_COLOR

        # Left visual: parallel shifting ruler lines (s=2x+1, t=x+1, x)
        rx = -3.7
        r_top = mm.make_parallel_ruler(
            y_pos=0.15, x_center=rx, half_span=2.3, unit_scale=0.9,
            a=1.0, b=1.0, label_tex=r"t = x+1",
            line_color=mm.SHIFT_TEAL, label_color=mm.SHIFT_TEAL,
            values=(-1, 0, 1, 2), font_size=24, label_font_size=30, zero_color=mm.NEW_YELLOW,
            label_x_shift=0.18,
        )
        r_mid = mm.make_parallel_ruler(
            y_pos=-0.95, x_center=rx, half_span=2.3, unit_scale=0.9,
            a=1.0, b=0.0, label_tex=r"x",
            line_color=mm.AXIS_COLOR, label_color=mm.INK,
            values=(-1, 0, 1), font_size=24, label_font_size=32, zero_color=mm.INK_BRIGHT,
            label_x_shift=0.18,
        )
        r_bot = mm.make_parallel_ruler(
            y_pos=-2.05, x_center=rx, half_span=2.3, unit_scale=0.9,
            a=2.0, b=1.0, label_tex=r"s = 2x+1",
            line_color=mm.SCALE_ORANGE, label_color=mm.SCALE_ORANGE,
            values=(-1, 0, 1, 2), font_size=24, label_font_size=30, zero_color=mm.RESULT_RED,
            label_x_shift=0.18,
        )
        guides = mm.make_alignment_guides(
            x_values=(-1.0, -0.5, 0.0, 1.0),
            y_bot=-2.45, y_top=0.55, x_center=rx, unit_scale=0.9,
        )
        self.add(guides, r_top, r_mid, r_bot)

        # Right visual: y = sin(x) morphing into y = 3*sin(2x + pi/2) + 1
        axes = mm.make_axes(
            x_range=(-math.pi * 0.7, math.pi * 1.4, math.pi / 2.0),
            y_range=(-2.8, 4.5, 1.0),
            x_length=5.6,
            y_length=3.4,
        )
        axes.move_to(np.array([3.35, -1.25, 0.0]))
        grid = mm.make_subtle_grid(
            axes,
            x_vals=(-math.pi / 2, -math.pi / 4, 0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi),
            y_vals=(-2, -1, 0, 1, 2, 3, 4),
        )
        midline = m.DashedLine(
            axes.coords_to_point(-math.pi * 0.65, 1.0),
            axes.coords_to_point(math.pi * 1.30, 1.0),
            color=mm.SHIFT_TEAL,
            stroke_width=1.8,
            stroke_opacity=0.65,
            dash_length=0.10,
        )
        c_old = axes.plot(
            lambda x: math.sin(x),
            x_range=(-math.pi * 0.6, math.pi * 1.25),
            color=mm.OLD_BLUE,
            stroke_width=3.2,
            stroke_opacity=0.72,
        )
        c_new = axes.plot(
            lambda x: mm.trig_value(x, 3.0, 2.0, math.pi / 2.0, 1.0),
            x_range=(-math.pi * 0.6, math.pi * 1.25),
            color=mm.NEW_YELLOW,
            stroke_width=4.4,
        )
        key_pts = mm.trig_five_points(3.0, 2.0, math.pi / 2.0, 1.0)
        dots = m.VGroup(*(
            m.Dot(axes.coords_to_point(px, py), radius=0.075, color=mm.RESULT_RED)
            for px, py in key_pts
        ))
        halos = m.VGroup(*(
            m.Circle(radius=0.14, color=mm.RESULT_RED, stroke_width=1.8, stroke_opacity=0.55)
            .move_to(axes.coords_to_point(px, py))
            for px, py in key_pts
        ))
        lbl_old = mm.mt(r"y = \sin x", font_size=28, color=mm.OLD_BLUE)
        lbl_arr = mm.mt(r"\longrightarrow", font_size=28, color=mm.MUTED)
        lbl_new = mm.mt(r"y = 3\sin\!\left(2x+\frac{\pi}{2}\right)+1", font_size=28, color=mm.NEW_YELLOW)
        lbl_row = m.VGroup(lbl_old, lbl_arr, lbl_new).arrange(m.RIGHT, buff=0.22).move_to(
            np.array([3.35, 1.05, 0.0])
        )
        self.add(grid, axes, midline, c_old, c_new, halos, dots, lbl_row)
        self.wait(0.1)


def main() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    from video_studio.cover import load_font, render_backdrop

    base, out_png = render_backdrop(__file__, "3b1b")

    # Subtle 3b1b radial glow behind rulers and wave comparison
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([180, 430, 960, 980], fill=(92, 208, 179, 26))
    gdraw.ellipse([960, 340, 1780, 980], fill=(88, 196, 221, 30))
    gdraw.ellipse([1120, 420, 1620, 880], fill=(247, 209, 84, 20))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=95))

    comp = Image.alpha_composite(base, glow)
    draw = ImageDraw.Draw(comp)

    f_title = load_font([
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ], 88)
    f_sub = load_font([
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ], 40)

    title_text = "为什么“左加右减”？"
    sub_text = "从动态标尺到三角函数图象变换"

    tb = draw.textbbox((0, 0), title_text, font=f_title)
    tw = tb[2] - tb[0]
    tx = (1920 - tw) // 2
    ty = 72
    draw.text((tx, ty + 3), title_text, font=f_title, fill=(0, 0, 0, 180))
    draw.text((tx, ty), title_text, font=f_title, fill=(255, 255, 255, 255))

    # Thin 3b1b blue-to-gold accent divider
    line_y = ty + 128
    draw.rectangle([790, line_y, 960, line_y + 4], fill=(88, 196, 221, 255))
    draw.rectangle([960, line_y, 1130, line_y + 4], fill=(240, 172, 95, 255))

    sb = draw.textbbox((0, 0), sub_text, font=f_sub)
    sw = sb[2] - sb[0]
    sx = (1920 - sw) // 2
    sy = line_y + 24
    draw.text((sx, sy), sub_text, font=f_sub, fill=(184, 192, 204, 255))

    comp.convert("RGB").save(out_png, "PNG")
    print(f"✓ Cover saved to {out_png}")


if __name__ == "__main__":
    main()
