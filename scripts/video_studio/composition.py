from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import time

REMOTION = Path(__file__).resolve().parents[2] / "remotion"


def fmt_ass_time(sec: float) -> str:
    cs_tot = max(0, int(round(sec * 100.0)))
    cs = cs_tot % 100
    s_tot = cs_tot // 100
    s = s_tot % 60
    m_tot = s_tot // 60
    m = m_tot % 60
    h = m_tot // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def escape_ass_text(text: str) -> str:
    return text.replace("\\", "\u2216").replace("{", "\uff5b").replace("}", "\uff5d")


def partition_segments(tl: dict, build: Path) -> list[dict]:
    """Split optional open/close title cards and consecutive Manim clips on a shared frame grid."""
    fps = int(tl["fps"])
    sections = {s["id"]: s for s in tl["sections"]}
    segments = []
    cursor = 0

    def append(kind, name, start, end, **extra):
        nonlocal cursor
        first, stop = round(start * fps), round(end * fps)
        if first != cursor or stop <= first:
            raise ValueError(f"{name}: expected frame {cursor}, got [{first}, {stop})")
        segments.append(dict(kind=kind, id=name, start_frame=first, end_frame=stop - 1,
                             n_frames=stop - first, **extra))
        cursor = stop

    def maybe_card(name):
        section = sections.get(name)
        if section and section.get("kind", "card") == "card":
            append("card", name, section["vstart"], section["vend"])

    maybe_card("open")
    for clip in tl["clips"]:
        append("manim", clip["scene"], clip["start"], clip["start"] + clip["dur"],
               src=build / clip["src"])
    maybe_card("close")
    if cursor != tl["total_frames"]:
        raise ValueError(f"Expected {tl['total_frames']} frames, got {cursor}")
    return segments


def render_remotion_card(
    props_path: Path, card_id: str, start_frame: int, end_frame: int, out_mp4: Path, force: bool = False, scale: int = 1
) -> None:
    if out_mp4.exists() and out_mp4.stat().st_size > 0 and not force:
        print(f"• Reusing cached Remotion card: {out_mp4.name} (frames {start_frame}-{end_frame})")
        return
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    npx = shutil.which("npx") or "npx"
    cmd = [
        npx, "remotion", "render", "src/index.ts", "Explainer", str(out_mp4),
        f"--props={props_path}", f"--public-dir={props_path.parent}",
        f"--frames={start_frame}-{end_frame}", "--muted", "--crf=16", "--log=error",
    ]
    if scale != 1:
        cmd.append(f"--scale={scale}")
    print(f"▶ Rendering Remotion <TitleCard> [{card_id}] (scale={scale}) frames {start_frame}-{end_frame}")
    t0 = time.time()
    if subprocess.run(cmd, cwd=REMOTION).returncode != 0:
        subprocess.run(cmd, cwd=REMOTION, check=True)
    print(f"  ✓ Done in {time.time() - t0:.1f}s")
