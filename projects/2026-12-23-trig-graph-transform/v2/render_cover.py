"""Render 1920x1080 3Blue1Brown-style cover PNG (`out/cover.png`) for v2."""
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

        # Subtle unwarped background reference grid (very dim)
        ref_grid = mm.make_clipped_grid_mobject(
            np.eye(2), origin=(0.0, -1.05), scale=1.0,
            x_vals=range(-7, 8), y_vals=range(-3, 5),
            box=(-7.1, -3.9, 7.1, 1.80),
            line_color=mm.GRID_DARK, axis_color=mm.AXIS_COLOR,
            line_width=1.0, axis_width=1.4, line_opacity=0.38, axis_opacity=0.40,
        )

        # Warped linear-algebra grid (subtle shear + slight rotation)
        M = mm.rot_matrix(10.0) @ mm.shear_matrix(0.55)
        warped_grid = mm.make_clipped_grid_mobject(
            M, origin=(0.0, -1.05), scale=1.0,
            x_vals=range(-8, 9), y_vals=range(-4, 5),
            box=(-7.1, -3.9, 7.1, 1.80),
            line_color=mm.OLD_BLUE, axis_color=mm.OLD_BLUE,
            line_width=1.4, axis_width=2.2, line_opacity=0.36, axis_opacity=0.58,
        )

        # Glowing basis vectors î (green) and ĵ (red)
        basis = mm.make_basis_vectors(
            M, origin=(0.0, -1.05), scale=1.45, stroke_width=6.0, tip_length=0.28, label_font_size=36
        )
        # Nudge labels cleanly into open dark cells beside the arrow tips
        basis.i_lbl.move_to(np.array([1.75, -0.45, 0.0]))
        basis.j_lbl.move_to(np.array([0.48, 0.85, 0.0]))

        # Cyan baseline wave y = sin x and gold transformed wave y = sin(2x + pi/2)
        org_x, org_y = 0.0, -1.05
        xs = np.linspace(-6.6, 6.6, 360)
        old_wave = m.VMobject(color=mm.OLD_BLUE, stroke_width=3.6, stroke_opacity=0.68)
        old_wave.set_points_smoothly([np.array([x, org_y + 0.95 * math.sin(x * 0.72), 0.0]) for x in xs])
        new_wave = m.VMobject(color=mm.NEW_YELLOW, stroke_width=4.6, stroke_opacity=0.92)
        new_wave.set_points_smoothly(
            [np.array([x, org_y + 1.12 * math.sin(2.0 * x * 0.72 + math.pi / 2.0), 0.0]) for x in xs]
        )

        self.add(ref_grid, warped_grid, old_wave, new_wave, basis)
        self.wait(0.1)


def main() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    from video_studio.cover import load_font, render_backdrop

    base, out_png = render_backdrop(__file__, "3b1b")

    # Subtle 3B1B radial glow behind basis vectors and wave crossing
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([540, 390, 1380, 1020], fill=(88, 196, 221, 30))
    gdraw.ellipse([740, 480, 1180, 920], fill=(131, 193, 103, 24))
    gdraw.ellipse([860, 420, 1300, 860], fill=(247, 209, 84, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=95))

    comp = Image.alpha_composite(base, glow)
    draw = ImageDraw.Draw(comp)

    f_title = load_font([
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ], 90)
    f_sub = load_font([
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ], 40)

    title_text = "为什么“左加右减”？"
    sub_text = "从动态标尺到线性代数的空间变换"

    tb = draw.textbbox((0, 0), title_text, font=f_title)
    tw = tb[2] - tb[0]
    tx = (1920 - tw) // 2
    ty = 72
    draw.text((tx, ty + 3), title_text, font=f_title, fill=(0, 0, 0, 190))
    draw.text((tx, ty), title_text, font=f_title, fill=(255, 255, 255, 255))

    # Thin 3B1B blue-to-gold accent divider
    line_y = ty + 130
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
