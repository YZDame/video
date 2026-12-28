from __future__ import annotations

import os
from pathlib import Path
import subprocess

from PIL import Image, ImageFont


def render_backdrop(filename: str, theme: str) -> tuple[Image.Image, Path]:
    from common import output_dir, output_name

    source = Path(filename).resolve()
    project = source.parent
    root = Path(__file__).resolve().parents[2]
    (project / "build").mkdir(exist_ok=True)
    gx = root / ".venv" / "bin" / "manimgx"
    raw_mp4 = project / "build" / "cover_raw.mp4"
    raw_png = project / "build" / "cover_raw.png"
    out_png = output_dir(project) / f"{output_name(project)}_cover.png"
    out_png.parent.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ, STUDIO_THEME=theme, PYTHONPATH=f"{project}:{root / 'manim_scenes'}")
    subprocess.run(
        [str(gx), "render", str(source), "CoverBackdrop", "-o", str(raw_mp4), "-r", "1920x1080", "--fps", "30", "--crf", "16", "--preset", "fast"],
        check=True,
        cwd=project,
        env=env,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw_mp4), "-vframes", "1", str(raw_png)],
        check=True,
    )

    with Image.open(raw_png) as image:
        return image.convert("RGBA"), out_png


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()
