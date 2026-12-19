"""Hybrid final compositor for 《如果把一个角除以无理数，会发生什么？》.

Renders authentic Remotion React <TitleCard> segments (open & close) at 1920x1080@30fps,
generates word-by-word Flexoki Dark karaoke captions in ASS format (`build/captions.ass`),
normalizes every Manim VFR clip to strict 30fps CFR before frame-accurate trimming with
8-frame #100F0F transitions, burns the karaoke captions, and muxes the -15 LUFS mix.wav.

Usage:
  .venv/bin/python projects/2026-12-18-irrational-angle-division/compose_final.py --test-ass
  .venv/bin/python projects/2026-12-18-irrational-angle-division/compose_final.py [--force]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

PROJ = Path(__file__).resolve().parent
ROOT = PROJ.parent.parent
REMOTION = ROOT / "remotion"
BUILD = PROJ / "build"
OUT = PROJ / "out"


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
    # Map backslash and braces in a single pass using uniform-metric glyphs
    # so Layer 0 background pill has zero seams and libass never parses {0} as a tag.
    table = {
        "\\": "\u2216",
        "{": "\uff5b",
        "}": "\uff5d",
    }
    return "".join(table.get(ch, ch) for ch in text)


def ass_header(res_x: int = 1920, res_y: int = 1080, theme: str = "light") -> str:
    font_name = "PingFang SC" if sys.platform == "darwin" else "Noto Sans CJK SC"
    if theme == "dark":
        pill_style = (
            f"Style: PillBg,{font_name},44,&HFFF0FCFF,&HFF696E69,&H14191A1B,&H40000000,"
            "0,0,0,0,100,100,1,0,3,16,3,2,120,120,40,1"
        )
        text_style = (
            f"Style: TextFg,{font_name},44,&H00F0FCFF,&H00696E69,&H00000000,&H00000000,"
            "0,0,0,0,100,100,1,0,1,0,0,2,120,120,40,1"
        )
    else:
        # Light warm paper pill matching Remotion Captions.tsx:
        # bg rgba(250,249,245,0.94) -> &H0FF5F9FA, active #141413 -> &H00131414, inactive #B3ADA2 -> &H00A2ADB3
        pill_style = (
            f"Style: PillBg,{font_name},46,&HFF131414,&HFFA2ADB3,&H0FF5F9FA,&H201E3C50,"
            "0,0,0,0,100,100,1,0,3,16,2,2,120,120,56,1"
        )
        text_style = (
            f"Style: TextFg,{font_name},46,&H00131414,&H00A2ADB3,&H00000000,&H00000000,"
            "0,0,0,0,100,100,1,0,1,0,0,2,120,120,56,1"
        )
    return (
        "[Script Info]\n"
        "Title: From Angle Division to Riemann Surfaces\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {res_x}\n"
        f"PlayResY: {res_y}\n"
        "WrapStyle: 0\n"
        "ScaledBorderAndShadow: yes\n"
        "YCbCr Matrix: TV.709\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"{pill_style}\n"
        f"{text_style}\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )


def build_karaoke_dialogues(
    start_sec: float,
    end_sec: float,
    text: str,
    chars: list[float] | None = None,
) -> list[str]:
    start_t = max(0.0, start_sec - 0.04)
    end_t = max(start_t + 0.10, end_sec)
    st_str = fmt_ass_time(start_t)
    et_str = fmt_ass_time(end_t)

    # Layer 0: Single continuous background pill without {\k} tags (note fade applies to \3a & \4a only)
    plain_escaped = escape_ass_text(text)
    bg_line = f"Dialogue: 0,{st_str},{et_str},PillBg,,0,0,0,,{{\\fad(120,120)}}{plain_escaped}"

    # Layer 1: Borderless karaoke text aligned identically over Layer 0
    if chars and len(chars) == len(text):
        lead_cs = max(0, int(round((chars[0] - start_t) * 100.0)))
        parts = ["{\\fad(120,120)}"]
        if lead_cs > 0:
            parts.append(f"{{\\k{lead_cs}}}")
        for idx, ch in enumerate(text):
            next_t = chars[idx + 1] if idx + 1 < len(chars) else end_t
            dur_cs = max(1, int(round((next_t - chars[idx]) * 100.0)))
            parts.append(f"{{\\k{dur_cs}}}{escape_ass_text(ch)}")
        body = "".join(parts)
    else:
        body = f"{{\\fad(120,120)}}{plain_escaped}"
    fg_line = f"Dialogue: 1,{st_str},{et_str},TextFg,,0,0,0,,{body}"
    return [bg_line, fg_line]


def generate_ass(tl: dict, out_path: Path) -> int:
    theme = tl.get("theme") or "light"
    lines = [ass_header(tl.get("width", 1920), tl.get("height", 1080), theme=theme)]
    cues = tl.get("captions", [])
    for cue in cues:
        lines.extend(
            build_karaoke_dialogues(
                float(cue["start"]),
                float(cue["end"]),
                cue["text"],
                cue.get("chars"),
            )
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(cues)


def run_test_ass(tl: dict) -> None:
    test_ass = BUILD / "qa_ass_test.ass"
    test_png = BUILD / "qa_ass_test.png"
    sample_text = "C\\{0} · θ = 0⁺ 与 2π⁻ · λ = √2 · k ∈ Z · (r,θ) ↦ re^(iθ) · °Δαβλπρφⁿ₀ ≠ 0"
    n_ch = len(sample_text)
    chars = [0.20 + i * (3.60 / n_ch) for i in range(n_ch)]
    dialogues = "\n".join(build_karaoke_dialogues(0.10, 4.00, sample_text, chars))
    content = ass_header(1920, 1080) + dialogues + "\n"
    test_ass.write_text(content, encoding="utf-8")

    # Escape path safely for ffmpeg ass= filter
    ass_escaped = str(test_ass).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    theme = tl.get("theme") or "light"
    bg_hex = "#100F0F" if theme == "dark" else "#F5F0E8"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", f"color=c={bg_hex}:s=1920x1080:r=30:d=4",
        "-vf", f"ass=filename='{ass_escaped}'",
        "-ss", "2.0", "-vframes", "1",
        str(test_png),
    ]
    subprocess.run(cmd, check=True)
    # Also verify full captions.ass generation parses cleanly
    real_ass = BUILD / "captions.ass"
    n_cues = generate_ass(tl, real_ass)
    print(f"✓ Generated {n_cues} ASS karaoke cues -> {real_ass}")
    print(f"✓ Rendered glyph & pill test PNG -> {test_png}")


def partition_segments(tl: dict) -> list[dict]:
    fps = int(tl["fps"])
    total_frames = int(tl["total_frames"])
    fr = lambda t: int(round(t * fps))

    secs = {s["id"]: s for s in tl["sections"]}
    open_sec = secs["open"]
    close_sec = secs["close"]

    segments: list[dict] = []
    o_start = fr(open_sec["vstart"])
    o_end = fr(open_sec["vend"])
    assert o_start == 0, f"Expected open start 0, got {o_start}"
    segments.append({
        "kind": "card",
        "id": "open",
        "start_frame": o_start,
        "end_frame": o_end - 1,
        "n_frames": o_end - o_start,
    })
    cursor = o_end

    for clip in tl["clips"]:
        s_fr = fr(clip["start"])
        e_fr = fr(clip["start"] + clip["dur"])
        assert s_fr == cursor, f"Timeline discontinuity before {clip['scene']}: {s_fr} != {cursor}"
        segments.append({
            "kind": "manim",
            "id": clip["scene"],
            "src": BUILD / clip["src"],
            "start_frame": s_fr,
            "end_frame": e_fr - 1,
            "n_frames": e_fr - s_fr,
        })
        cursor = e_fr

    c_start = fr(close_sec["vstart"])
    c_end = fr(close_sec["vend"])
    assert c_start == cursor, f"Timeline discontinuity before close: {c_start} != {cursor}"
    assert c_end == total_frames, f"Close end {c_end} != total_frames {total_frames}"
    segments.append({
        "kind": "card",
        "id": "close",
        "start_frame": c_start,
        "end_frame": c_end - 1,
        "n_frames": c_end - c_start,
    })
    assert sum(seg["n_frames"] for seg in segments) == total_frames
    return segments


def render_remotion_card(
    props_path: Path,
    card_id: str,
    start_frame: int,
    end_frame: int,
    out_mp4: Path,
    force: bool = False,
) -> None:
    if out_mp4.exists() and out_mp4.stat().st_size > 0 and not force:
        print(f"• Reusing cached Remotion card: {out_mp4.name} (frames {start_frame}-{end_frame})")
        return
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    npx = shutil.which("npx") or "npx"
    cmd = [
        npx, "remotion", "render", "src/index.ts", "Explainer", str(out_mp4),
        f"--props={props_path}",
        f"--public-dir={BUILD}",
        f"--frames={start_frame}-{end_frame}",
        "--muted", "--crf=16", "--log=error",
    ]
    print(f"▶ Rendering Remotion <TitleCard> [{card_id}] frames {start_frame}-{end_frame} -> {out_mp4.name}")
    t0 = time.time()
    subprocess.run(cmd, cwd=REMOTION, check=True)
    print(f"  ✓ Done in {time.time() - t0:.1f}s")


def main() -> None:
    ap = argparse.ArgumentParser(description="Hybrid Remotion+FFmpeg 1080p composer")
    ap.add_argument("--test-ass", action="store_true", help="Render ASS glyph/karaoke QA PNG and exit")
    ap.add_argument("--force", action="store_true", help="Re-render cached Remotion title cards")
    args = ap.parse_args()

    tl_path = BUILD / "timeline.json"
    if not tl_path.exists():
        raise FileNotFoundError(f"Missing {tl_path}")
    tl = json.loads(tl_path.read_text(encoding="utf-8"))

    if args.test_ass:
        run_test_ass(tl)
        return

    OUT.mkdir(parents=True, exist_ok=True)
    segments = partition_segments(tl)
    print(f"✓ Partitioned {tl['total_frames']} frames across {len(segments)} segments ({tl['total']:.2f}s @ {tl['fps']} fps)")

    rem_cards = BUILD / "rem_cards"
    inputs: list[Path] = []
    for seg in segments:
        if seg["kind"] == "card":
            card_mp4 = rem_cards / f"{seg['id']}.mp4"
            render_remotion_card(
                tl_path, seg["id"], seg["start_frame"], seg["end_frame"], card_mp4, force=args.force
            )
            seg["input_path"] = card_mp4
        else:
            src = seg["src"]
            if not src.exists():
                raise FileNotFoundError(f"Missing Manim clip: {src}")
            seg["input_path"] = src
        inputs.append(seg["input_path"])

    ass_path = BUILD / "captions.ass"
    n_cues = generate_ass(tl, ass_path)
    print(f"✓ Generated {n_cues} karaoke cues -> {ass_path.name}")

    mix_wav = BUILD / tl["audio"]
    if not mix_wav.exists():
        raise FileNotFoundError(f"Missing audio mix: {mix_wav}")

    ass_escaped = str(ass_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    filter_parts: list[str] = []
    concat_labels: list[str] = []
    theme = tl.get("theme") or "light"
    fade_hex = "0x100F0F" if theme == "dark" else "0xF5F0E8"
    for idx, seg in enumerate(segments):
        n_fr = seg["n_frames"]
        base = (
            f"[{idx}:v]fps=30,scale=1920:1080,format=yuv420p,"
            f"tpad=stop_mode=clone:stop_duration=15,"
            f"trim=start_frame=0:end_frame={n_fr},setpts=PTS-STARTPTS"
        )
        if seg["kind"] == "manim":
            fade_n = 8
            base += f",fade=t=in:s=0:n={fade_n}:c={fade_hex},fade=t=out:s={n_fr - fade_n}:n={fade_n}:c={fade_hex}"
        lbl = f"[v{idx}]"
        filter_parts.append(f"{base}{lbl}")
        concat_labels.append(lbl)

    filter_parts.append(
        f"{''.join(concat_labels)}concat=n={len(segments)}:v=1:a=0[vcat];"
        f"[vcat]ass=filename='{ass_escaped}'[vout]"
    )
    filter_complex = ";".join(filter_parts)

    out_mp4 = OUT / f"{tl['name']}.mp4"
    out_srt = OUT / f"{tl['name']}.srt"
    audio_idx = len(inputs)

    cmd = ["ffmpeg", "-y", "-v", "error", "-stats"]
    for inp in inputs:
        cmd += ["-i", str(inp)]
    cmd += ["-i", str(mix_wav)]
    cmd += [
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", f"{audio_idx}:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ]

    print(f"▶ Running ffmpeg hybrid CFR composite -> {out_mp4}")
    t0 = time.time()
    subprocess.run(cmd, check=True)
    elapsed = time.time() - t0

    src_srt = BUILD / "captions.srt"
    if not src_srt.exists():
        raise FileNotFoundError(f"Missing SRT: {src_srt}")
    shutil.copy2(src_srt, out_srt)
    if "||" in out_srt.read_text(encoding="utf-8"):
        raise RuntimeError(f"Raw '||' delimiter found in {out_srt}")

    print(f"✓ Final MP4 complete: {out_mp4} ({out_mp4.stat().st_size / 1e6:.2f} MB in {elapsed:.1f}s)")
    print(f"✓ Final SRT copied:  {out_srt}")


if __name__ == "__main__":
    main()
