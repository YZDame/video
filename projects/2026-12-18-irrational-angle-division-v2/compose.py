"""Fast 1080p@30fps hybrid compositor for 3Blue1Brown-style v2 project.

Produces BOTH deliverables in `out/`:
1. `<name>_clean.mp4` — Pure animation + Remotion <TitleCard> + YouTube-style bottom chapter bar,
   with NO captions and NO audio track (ready for human voiceover).
2. `<name>.mp4`       — Same visual stream + plain borderless serif ASS captions (no typewriter/karaoke)
   + -15 LUFS `mix.wav` audio.

Usage:
  .venv/bin/python projects/2026-12-18-irrational-angle-division-v2/compose.py [--force] [--4k]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJ = Path(__file__).resolve().parent
ROOT = PROJ.parent.parent
REMOTION = ROOT / "remotion"
BUILD = PROJ / "build"
OUT = PROJ / "out"

BAR_W, BAR_H = 1920, 48
CAP_W, CAP_H = 1920, 110
CAP_Y = 916


def build_captions_overlay_mov(tl: dict, out_mov: Path, force: bool = False, scale: int = 1) -> Path:
    """Render RGBA borderless serif captions overlay (.mov with png codec, no box/typewriter)."""
    if out_mov.exists() and out_mov.stat().st_size > 0 and not force:
        print(f"• Reusing cached captions overlay: {out_mov.name}")
        return out_mov

    from PIL import ImageFilter

    cap_w, cap_h = CAP_W * scale, CAP_H * scale
    fps = int(tl["fps"])
    total_frames = int(tl["total_frames"])
    cues = tl.get("captions", [])
    font = _load_serif_font(44 * scale)

    # Pre-render each unique cue RGBA template (with soft black shadow, NO box)
    cue_imgs: list[tuple[int, int, np.ndarray]] = []
    for cue in cues:
        sf = max(0, int(round((float(cue["start"]) - 0.04) * fps)))
        ef = max(sf + 3, int(round(float(cue["end"]) * fps)))
        txt = cue["text"]

        shadow_img = Image.new("RGBA", (cap_w, cap_h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_img)
        tb = sd.textbbox((0, 0), txt, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        tx = (cap_w - tw) // 2 - tb[0]
        ty = (cap_h - th) // 2 - tb[1]
        # Soft dark drop-shadow for legibility over bright 3b1b geometry
        s_off = 2 * scale
        for dx, dy in ((0, s_off), (s_off, s_off), (-s_off, s_off), (0, 0)):
            sd.text((tx + dx, ty + dy), txt, font=font, fill=(0, 0, 0, 220))
        shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=3.5 * scale))

        fg_img = Image.new("RGBA", (cap_w, cap_h), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fg_img)
        fd.text((tx, ty), txt, font=font, fill=(245, 245, 245, 255))
        comp = Image.alpha_composite(shadow_img, fg_img)
        cue_imgs.append((sf, ef, np.asarray(comp, dtype=np.uint8)))

    empty_frame = np.zeros((cap_h, cap_w, 4), dtype=np.uint8).tobytes()
    out_mov.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{cap_w}x{cap_h}", "-r", str(fps), "-i", "-",
        "-c:v", "png", "-pix_fmt", "rgba",
        str(out_mov),
    ]
    print(f"▶ Generating borderless serif captions overlay ({len(cue_imgs)} cues, {total_frames} frames)")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    ci = 0
    n_cues = len(cue_imgs)
    for fr in range(total_frames):
        while ci < n_cues and fr >= cue_imgs[ci][1]:
            ci += 1
        if ci < n_cues and cue_imgs[ci][0] <= fr < cue_imgs[ci][1]:
            sf, ef, arr = cue_imgs[ci]
            # Subtle 3-frame fade in/out
            alpha = 1.0
            if fr - sf < 3:
                alpha = (fr - sf + 1) / 3.0
            elif ef - fr <= 3:
                alpha = max(0.0, (ef - fr) / 3.0)
            if alpha < 0.999:
                f_arr = arr.copy()
                f_arr[:, :, 3] = (f_arr[:, :, 3].astype(np.float32) * alpha).astype(np.uint8)
                proc.stdin.write(f_arr.tobytes())
            else:
                proc.stdin.write(arr.tobytes())
        else:
            proc.stdin.write(empty_frame)

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg captions overlay generation failed with exit code {rc}")
    print(f"  ✓ Done in {time.time() - t0:.1f}s ({len(cue_imgs)} cues)")
    return out_mov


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


def generate_plain_ass(tl: dict, out_path: Path) -> int:
    """Generate borderless, box-free, non-typewriter serif ASS captions."""
    font_name = "Songti SC" if sys.platform == "darwin" else "Noto Serif CJK SC"
    res_x = int(tl.get("width", 1920))
    res_y = int(tl.get("height", 1080))
    # BorderStyle=1 (outline + shadow, NO opaque box), PrimaryColour=#F5F5F5 (&H00F5F5F5),
    # OutlineColour=#000000 with subtle alpha (&H30000000), MarginV=64 above bottom chapter bar.
    header = (
        "[Script Info]\n"
        "Title: From Angle Division to Riemann Surfaces (3b1b v2)\n"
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
        f"Style: SerifPlain,{font_name},44,&H00F5F5F5,&H00F5F5F5,&H28000000,&H90000000,"
        "0,0,0,0,100,100,1,0,1,2.2,1.6,2,120,120,64,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = [header]
    cues = tl.get("captions", [])
    for cue in cues:
        start_t = max(0.0, float(cue["start"]) - 0.04)
        end_t = max(start_t + 0.12, float(cue["end"]))
        txt = escape_ass_text(cue["text"])
        lines.append(
            f"Dialogue: 0,{fmt_ass_time(start_t)},{fmt_ass_time(end_t)},SerifPlain,,0,0,0,,{{\\fad(90,90)}}{txt}"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(cues)


def _load_serif_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_chapter_overlay_mov(tl: dict, out_mov: Path, force: bool = False, scale: int = 1) -> bool:
    """Render RGBA full-width bottom chapter ribbon bar (.mov with png codec)."""
    chapters = tl.get("chapters") or []
    if not tl.get("chapter_bar") or not chapters:
        return False
    if out_mov.exists() and out_mov.stat().st_size > 0 and not force:
        print(f"• Reusing cached chapter bar overlay: {out_mov.name}")
        return True

    bar_w, bar_h = BAR_W * scale, BAR_H * scale
    fps = int(tl["fps"])
    total_frames = int(tl["total_frames"])
    first_start = float(chapters[0]["start"])
    last_end = float(chapters[-1]["end"])
    total_span = max(1e-3, last_end - first_start)

    # Proportional segment pixel bounds across full width
    seg_boxes: list[tuple[int, int, float, float, str]] = []
    cur_x = 0.0
    for idx, ch in enumerate(chapters):
        dur = max(1e-3, float(ch["end"]) - float(ch["start"]))
        w = bar_w * (dur / total_span)
        sx0 = int(round(cur_x))
        sx1 = bar_w if idx == len(chapters) - 1 else int(round(cur_x + w))
        seg_boxes.append((sx0, max(sx0 + 4 * scale, sx1), float(ch["start"]), float(ch["end"]), ch["title"]))
        cur_x += w

    # Pre-render transparent foreground (top border, vertical dividers, centered Songti SC titles)
    font = _load_serif_font(23 * scale)
    fg_templates: list[tuple[np.ndarray, np.ndarray]] = []
    for active_idx in range(len(seg_boxes)):
        im = Image.new("RGBA", (bar_w, bar_h), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        # Subtle top border (1px at 1080p, 2px at 4K)
        dr.rectangle([0, 0, bar_w - 1, scale - 1], fill=(255, 255, 255, 56))
        for idx, (sx0, sx1, _, _, title) in enumerate(seg_boxes):
            if idx > 0:
                div_w = 2 * scale
                dr.rectangle([sx0 - div_w // 2, 7 * scale, sx0 - div_w // 2 + div_w - 1, bar_h - 8 * scale], fill=(255, 255, 255, 200))
            col = (255, 255, 255, 255) if idx == active_idx else (210, 215, 224, 235)
            tb = dr.textbbox((0, 0), title, font=font)
            tw, th = tb[2] - tb[0], tb[3] - tb[1]
            tx = sx0 + ((sx1 - sx0) - tw) // 2 - tb[0]
            ty = (bar_h - th) // 2 - tb[1]
            dr.text((tx, ty + scale), title, font=font, fill=(0, 0, 0, 210))
            dr.text((tx, ty), title, font=font, fill=col)
        fg_arr = np.asarray(im, dtype=np.uint8)
        fg_alpha = fg_arr[:, :, 3:4].astype(np.float32) / 255.0
        fg_templates.append((fg_arr[:, :, :3].astype(np.float32), fg_alpha))

    base_bg = np.array([42, 47, 58, 240], dtype=np.uint8)    # #2A2F3A unplayed track
    played_bg = np.array([29, 75, 99, 245], dtype=np.uint8)  # #1D4B63 played sweep

    empty_frame = np.zeros((bar_h, bar_w, 4), dtype=np.uint8).tobytes()
    out_mov.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{bar_w}x{bar_h}", "-r", str(fps), "-i", "-",
        "-c:v", "png", "-pix_fmt", "rgba",
        str(out_mov),
    ]
    print(f"▶ Generating full-width chapter ribbon bar ({bar_w}x{bar_h}, {total_frames} frames) -> {out_mov.name}")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    bg_canvas = np.empty((bar_h, bar_w, 4), dtype=np.uint8)
    for fr in range(total_frames):
        t = fr / fps
        if t < first_start or t >= last_end:
            proc.stdin.write(empty_frame)
            continue
        active_idx = len(seg_boxes) - 1
        for i, (_, _, st, en, _) in enumerate(seg_boxes):
            if st <= t < en:
                active_idx = i
                break

        frac = max(0.0, min(1.0, (t - first_start) / total_span))
        x_now = int(round(bar_w * frac))
        if x_now > 0:
            bg_canvas[:, :x_now] = played_bg
        if x_now < bar_w:
            bg_canvas[:, x_now:] = base_bg

        fg_rgb, fg_a = fg_templates[active_idx]
        out_frame = bg_canvas.copy()
        out_frame[:, :, :3] = np.clip(
            fg_rgb * fg_a + bg_canvas[:, :, :3].astype(np.float32) * (1.0 - fg_a),
            0, 255,
        ).astype(np.uint8)
        out_frame[:, :, 3] = np.maximum(bg_canvas[:, :, 3], (fg_a[:, :, 0] * 255.0).astype(np.uint8))
        proc.stdin.write(out_frame.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg chapter bar generation failed with exit code {rc}")
    print(f"  ✓ Done in {time.time() - t0:.1f}s")
    return True


def partition_segments(tl: dict) -> list[dict]:
    fps = int(tl["fps"])
    total_frames = int(tl["total_frames"])
    fr = lambda t: int(round(t * fps))
    secs = {s["id"]: s for s in tl["sections"]}
    open_sec = secs["open"]
    close_sec = secs["close"]

    segments: list[dict] = []
    o_start, o_end = fr(open_sec["vstart"]), fr(open_sec["vend"])
    segments.append({"kind": "card", "id": "open", "start_frame": o_start, "end_frame": o_end - 1, "n_frames": o_end - o_start})
    cursor = o_end

    for clip in tl["clips"]:
        s_fr, e_fr = fr(clip["start"]), fr(clip["start"] + clip["dur"])
        assert s_fr == cursor, f"Timeline discontinuity before {clip['scene']}: {s_fr} != {cursor}"
        segments.append({"kind": "manim", "id": clip["scene"], "src": BUILD / clip["src"], "start_frame": s_fr, "end_frame": e_fr - 1, "n_frames": e_fr - s_fr})
        cursor = e_fr

    c_start, c_end = fr(close_sec["vstart"]), fr(close_sec["vend"])
    assert c_start == cursor and c_end == total_frames
    segments.append({"kind": "card", "id": "close", "start_frame": c_start, "end_frame": c_end - 1, "n_frames": c_end - c_start})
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
        f"--props={props_path}", f"--public-dir={BUILD}",
        f"--frames={start_frame}-{end_frame}", "--muted", "--crf=16", "--log=error",
    ]
    if scale != 1:
        cmd.append(f"--scale={scale}")
    print(f"▶ Rendering Remotion <TitleCard> [{card_id}] (scale={scale}) frames {start_frame}-{end_frame}")
    t0 = time.time()
    if subprocess.run(cmd, cwd=REMOTION).returncode != 0:
        subprocess.run(cmd, cwd=REMOTION, check=True)
    print(f"  ✓ Done in {time.time() - t0:.1f}s")


def main() -> None:
    ap = argparse.ArgumentParser(description="Compose 3b1b v2 clean + reference videos")
    ap.add_argument("--force", action="store_true", help="Re-render cached title cards and chapter bar")
    ap.add_argument("--4k", dest="uhd", action="store_true", help="Render 4K (3840x2160) MiniMax-voiced final video")
    args = ap.parse_args()

    tl_path = BUILD / "timeline.json"
    if not tl_path.exists():
        raise FileNotFoundError(f"Missing {tl_path} (run ./studio voice first)")
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)

    segments = partition_segments(tl)
    scale = 2 if args.uhd else 1
    out_w, out_h = 1920 * scale, 1080 * scale
    rem_cards = BUILD / ("rem_cards_4k" if args.uhd else "rem_cards")
    inputs: list[Path] = []
    for seg in segments:
        if seg["kind"] == "card":
            card_mp4 = rem_cards / f"{seg['id']}.mp4"
            render_remotion_card(tl_path, seg["id"], seg["start_frame"], seg["end_frame"], card_mp4, force=args.force, scale=scale)
            seg["input_path"] = card_mp4
        else:
            if not seg["src"].exists():
                raise FileNotFoundError(f"Missing Manim clip: {seg['src']}")
            seg["input_path"] = seg["src"]
        inputs.append(seg["input_path"])

    bar_mov = BUILD / ("chapter_bar_4k.mov" if args.uhd else "chapter_bar.mov")
    has_bar = build_chapter_overlay_mov(tl, bar_mov, force=args.force, scale=scale)

    mix_wav = BUILD / tl["audio"]
    if not mix_wav.exists():
        raise FileNotFoundError(f"Missing audio mix: {mix_wav}")

    if args.uhd:
        cap_mov = build_captions_overlay_mov(tl, BUILD / "captions_overlay_4k.mov", force=args.force, scale=2)
        out_4k = OUT / f"{tl['name']}_4k.mp4"
        filter_parts: list[str] = []
        concat_labels: list[str] = []
        for idx, seg in enumerate(segments):
            n_fr = seg["n_frames"]
            base = (
                f"[{idx}:v]fps=30,scale={out_w}:{out_h},format=yuv420p,"
                f"tpad=stop_mode=clone:stop_duration=15,"
                f"trim=start_frame=0:end_frame={n_fr},setpts=PTS-STARTPTS"
            )
            if seg["kind"] == "manim":
                fade_n = 8
                base += f",fade=t=in:s=0:n={fade_n}:c=0x000000,fade=t=out:s={n_fr - fade_n}:n={fade_n}:c=0x000000"
            lbl = f"[v{idx}]"
            filter_parts.append(f"{base}{lbl}")
            concat_labels.append(lbl)

        next_idx = len(inputs)
        cat_chain = f"{''.join(concat_labels)}concat=n={len(segments)}:v=1:a=0[vcat]"
        filter_parts.append(cat_chain)
        cur_v = "[vcat]"
        if has_bar:
            bar_idx = next_idx
            next_idx += 1
            filter_parts.append(f"{cur_v}[{bar_idx}:v]overlay=0:H-{BAR_H * 2}:format=auto[vbar]")
            cur_v = "[vbar]"
        cap_idx = next_idx
        next_idx += 1
        aud_idx = next_idx
        filter_parts.append(f"{cur_v}[{cap_idx}:v]overlay=0:{CAP_Y * 2}:format=auto[vout]")

        cmd_4k = ["ffmpeg", "-y", "-v", "error", "-stats"]
        for inp in inputs:
            cmd_4k += ["-i", str(inp)]
        if has_bar:
            cmd_4k += ["-i", str(bar_mov)]
        cmd_4k += ["-i", str(cap_mov), "-i", str(mix_wav)]
        cmd_4k += [
            "-filter_complex", ";".join(filter_parts),
            "-map", "[vout]", "-map", f"{aud_idx}:a:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(out_4k),
        ]
        print(f"▶ Rendering 4K MP4 (3840x2160, plain serif captions + mix.wav) -> {out_4k}")
        t0 = time.time()
        subprocess.run(cmd_4k, check=True)
        print(f"  ✓ 4K MP4 complete: {out_4k.stat().st_size / 1e6:.2f} MB in {time.time() - t0:.1f}s")
        return

    # 1. Render CLEAN version (no captions, no audio, pure #000000 + chapter bar)
    clean_mp4 = OUT / f"{tl['name']}_clean.mp4"
    if clean_mp4.exists() and clean_mp4.stat().st_size > 0 and not args.force:
        print(f"• Reusing existing CLEAN MP4: {clean_mp4.name}")
    else:
        filter_parts: list[str] = []
        concat_labels: list[str] = []
        for idx, seg in enumerate(segments):
            n_fr = seg["n_frames"]
            base = (
                f"[{idx}:v]fps=30,scale=1920:1080,format=yuv420p,"
                f"tpad=stop_mode=clone:stop_duration=15,"
                f"trim=start_frame=0:end_frame={n_fr},setpts=PTS-STARTPTS"
            )
            if seg["kind"] == "manim":
                fade_n = 8
                base += f",fade=t=in:s=0:n={fade_n}:c=0x000000,fade=t=out:s={n_fr - fade_n}:n={fade_n}:c=0x000000"
            lbl = f"[v{idx}]"
            filter_parts.append(f"{base}{lbl}")
            concat_labels.append(lbl)

        bar_idx = len(inputs)
        if has_bar:
            filter_parts.append(
                f"{''.join(concat_labels)}concat=n={len(segments)}:v=1:a=0[vcat];"
                f"[vcat][{bar_idx}:v]overlay=0:H-{BAR_H}:format=auto[vclean]"
            )
        else:
            filter_parts.append(f"{''.join(concat_labels)}concat=n={len(segments)}:v=1:a=0[vclean]")

        cmd_clean = ["ffmpeg", "-y", "-v", "error", "-stats"]
        for inp in inputs:
            cmd_clean += ["-i", str(inp)]
        if has_bar:
            cmd_clean += ["-i", str(bar_mov)]
        cmd_clean += [
            "-filter_complex", ";".join(filter_parts),
            "-map", "[vclean]",
            "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
            "-movflags", "+faststart",
            str(clean_mp4),
        ]
        print(f"▶ Rendering CLEAN (silent, no-caption) MP4 -> {clean_mp4}")
        t0 = time.time()
        subprocess.run(cmd_clean, check=True)
        print(f"  ✓ Clean MP4 complete: {clean_mp4.stat().st_size / 1e6:.2f} MB in {time.time() - t0:.1f}s")

    # 2. Render REFERENCE version (clean video + plain borderless serif RGBA captions + mix.wav)
    mix_wav = BUILD / tl["audio"]
    if not mix_wav.exists():
        raise FileNotFoundError(f"Missing audio mix: {mix_wav}")

    cap_mov = build_captions_overlay_mov(tl, BUILD / "captions_overlay.mov", force=args.force)
    ref_mp4 = OUT / f"{tl['name']}.mp4"
    cmd_ref = [
        "ffmpeg", "-y", "-v", "error", "-stats",
        "-i", str(clean_mp4),
        "-i", str(cap_mov),
        "-i", str(mix_wav),
        "-filter_complex", f"[0:v][1:v]overlay=0:{CAP_Y}:format=auto[vout]",
        "-map", "[vout]", "-map", "2:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(ref_mp4),
    ]
    print(f"▶ Rendering REFERENCE MP4 (with plain serif captions + mix.wav) -> {ref_mp4}")
    t0 = time.time()
    subprocess.run(cmd_ref, check=True)
    print(f"  ✓ Reference MP4 complete: {ref_mp4.stat().st_size / 1e6:.2f} MB in {time.time() - t0:.1f}s")

    src_srt = BUILD / "captions.srt"
    out_srt = OUT / f"{tl['name']}.srt"
    if src_srt.exists():
        shutil.copy2(src_srt, out_srt)
        if "||" in out_srt.read_text(encoding="utf-8"):
            raise RuntimeError(f"Raw '||' delimiter found in {out_srt}")
        print(f"✓ Final SRT verified: {out_srt}")


if __name__ == "__main__":
    main()
