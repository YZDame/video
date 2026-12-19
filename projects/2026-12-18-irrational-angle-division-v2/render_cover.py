"""Render 1920x1080 3Blue1Brown-style cover PNG (`out/cover.png`) for v2."""
from __future__ import annotations

import math
import os
from pathlib import Path
import subprocess
import sys

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PROJ = Path(__file__).resolve().parent
ROOT = PROJ.parent.parent
sys.path.insert(0, str(PROJ))
sys.path.insert(0, str(ROOT / "manim_scenes"))

os.environ.setdefault("STUDIO_THEME", "3b1b")
import math_models as mm  # noqa: E402


class CoverBackdrop(m.ThreeDScene):
    def construct(self) -> None:
        self.camera.background_color = mm.BG_COLOR
        self.set_camera_orientation(phi=64.0 * m.DEGREES, theta=-52.0 * m.DEGREES)

        heli = mm.HelicoidSurface(
            k_range=(-2, -1, 0, 1, 2),
            r_min=0.25,
            r_max=1.55,
            h=0.58,
            resolution=(4, 20),
            opacity=0.62,
            origin=(0.0, 0.0, -0.25),
        )
        q1 = mm.QuadrantSector(
            k_range=(-1, 0, 1, 2),
            r_min=0.25,
            r_max=1.55,
            h=0.58,
            resolution=(2, 6),
            opacity=0.90,
            origin=(0.0, 0.0, -0.25),
        )
        base = mm.PlaneProjection(z_base=-1.95, radius=1.55, origin_xy=(0.0, 0.0))
        self.add(base.group, heli.group, q1.group)

        c_left = np.array([-4.55, -0.35, 0.0])
        R = 1.42
        circ_l = mm.make_unit_circle_2d(c_left, radius=R, show_q1=True, show_pos_real=True, show_axes_labels=False)
        ray_a, arc_a, dot_a = mm.make_angle_ray_and_arc(c_left, R, math.radians(30.0), mm.ALPHA_YELLOW, arc_radius=0.55)
        lbl_a = m.MathTex(
            r"\alpha", font_size=40, color=mm.ALPHA_YELLOW,
            typst_preamble='#set text(font: ("New Computer Modern", "Songti SC"))\n',
        ).next_to(dot_a, m.UR, buff=0.10)
        lbl_l = m.Text("第一象限角", font="Songti SC", font_size=24, color=mm.MUTED).next_to(circ_l, m.DOWN, buff=0.22)

        c_right = np.array([4.55, -0.35, 0.0])
        circ_r = mm.make_unit_circle_2d(c_right, radius=R, show_q1=False, show_pos_real=True, show_axes_labels=False)
        angs = mm.AngleCovering.projected_angles(math.radians(30.0), math.sqrt(2.0), range(160))
        dots_r = m.VGroup(*(
            m.Dot(
                c_right + R * np.array([np.cos(a), np.sin(a), 0.0]),
                radius=0.075 if idx == len(angs) - 1 else 0.040,
                color=mm.NEW_POINT_ORANGE if idx == len(angs) - 1 else mm.BETA_TEAL,
            )
            for idx, a in enumerate(angs)
        ))
        newest_halo = m.Circle(radius=0.15, color=mm.NEW_POINT_ORANGE, stroke_width=2.4).move_to(dots_r[-1].get_center())
        lbl_r = m.MathTex(
            r"\lambda = \sqrt{2}", font_size=34, color=mm.BETA_TEAL,
            typst_preamble='#set text(font: ("New Computer Modern", "Songti SC"))\n',
        ).next_to(circ_r, m.DOWN, buff=0.22)

        self.add_fixed_in_frame_mobjects(circ_l, ray_a, arc_a, dot_a, lbl_a, lbl_l, circ_r, dots_r, newest_halo, lbl_r)
        self.wait(0.1)


def main() -> None:
    gx = ROOT / ".venv" / "bin" / "manimgx"
    raw_mp4 = PROJ / "build" / "cover_raw.mp4"
    raw_png = PROJ / "build" / "cover_raw.png"
    out_png = PROJ / "out" / "cover.png"
    out_png.parent.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ, STUDIO_THEME="3b1b", PYTHONPATH=f"{PROJ}:{ROOT / 'manim_scenes'}")
    subprocess.run(
        [str(gx), "render", str(Path(__file__).resolve()), "CoverBackdrop", "-o", str(raw_mp4), "-r", "1920x1080", "--fps", "30", "--crf", "16", "--preset", "fast"],
        check=True,
        cwd=PROJ,
        env=env,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw_mp4), "-vframes", "1", str(raw_png)],
        check=True,
    )

    base = Image.open(raw_png).convert("RGBA")

    # Subtle 3b1b radial blue/teal glow behind central helicoid
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([560, 270, 1360, 960], fill=(88, 196, 221, 32))
    gdraw.ellipse([700, 380, 1220, 860], fill=(92, 208, 179, 24))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=95))

    comp = Image.alpha_composite(base, glow)
    draw = ImageDraw.Draw(comp)

    def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        for path in candidates:
            if Path(path).exists():
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    f_title = _load_font([
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ], 86)
    f_sub = _load_font([
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ], 40)

    title_text = "如果把一个角除以无理数？"
    sub_text = "从高中三角函数到黎曼面"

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
