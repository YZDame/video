"""Fast 1080p@30fps / 4K hybrid compositor for 3Blue1Brown-style teaching videos (v2).

Produces deliverables in `out/`:
1. `<name>_clean.mp4` — Pure animation + Remotion <TitleCard> + YouTube-style bottom chapter bar,
   with NO captions and NO audio track (ready for human voiceover).
2. `<name>.mp4`       — Same visual stream + plain borderless serif captions + -15 LUFS `mix.wav`.
3. `<name>_4k.mp4`    — Full 3840x2160 UHD export when invoked with `--4k`.
4. `<name>.srt`       — Verified SRT captions (no raw `||` delimiters) on both 1080p and 4K runs.

Usage:
  .venv/bin/python projects/2026-12-23-trig-graph-transform/v2/compose.py [--force] [--4k]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJ = Path(__file__).resolve().parent
ROOT = next(p for p in PROJ.parents if (p / "studio").is_file())
sys.path.insert(0, str(ROOT / "scripts"))
from common import parse_script
from video_studio.brand import BRAND_DUR, BRAND_FRAMES, ensure_brand_assets, shift_srt
from video_studio.composition import escape_ass_text, fmt_ass_time, partition_segments, render_remotion_card

BUILD = PROJ / "build"
OUT = PROJ / "out"

BAR_W, BAR_H = 1920, 48
CAP_W, CAP_H = 1920, 110
CAP_Y = 916


def verify_and_copy_srt(tl: dict, brand_offset: float = 0.0) -> None:
    """Copy (and optionally shift by brand intro duration) captions.srt to out/<name>.srt."""
    src_srt = BUILD / "captions.srt"
    out_srt = OUT / f"{tl['name']}.srt"
    if src_srt.exists():
        if brand_offset > 0.0:
            n_cues = shift_srt(src_srt, out_srt, brand_offset)
            print(f"✓ Final SRT shifted +{brand_offset:.2f}s & verified ({n_cues} cues): {out_srt}")
        else:
            shutil.copy2(src_srt, out_srt)
            if "||" in out_srt.read_text(encoding="utf-8"):
                raise RuntimeError(f"Raw '||' delimiter found in {out_srt}")
            print(f"✓ Final SRT verified: {out_srt}")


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


def _read_cmap_codepoints(font_path: str, face_index: int = 0) -> set[int]:
    """Read supported Unicode codepoints directly from a TTF/OTF/TTC cmap table."""
    data = Path(font_path).read_bytes()
    if data[:4] == b"ttcf":
        _, _, num_fonts = struct.unpack_from(">4sII", data, 0)
        offset = struct.unpack_from(">I", data, 12 + 4 * min(face_index, num_fonts - 1))[0]
    else:
        offset = 0
    num_tables = struct.unpack_from(">H", data, offset + 4)[0]
    cmap_off = None
    for i in range(num_tables):
        tag, _, tbl_off, _ = struct.unpack_from(">4sIII", data, offset + 12 + 16 * i)
        if tag == b"cmap":
            cmap_off = tbl_off
            break
    if cmap_off is None:
        return set()
    _, num_sub = struct.unpack_from(">HH", data, cmap_off)
    sub_off, best_pri = None, -1
    for i in range(num_sub):
        pid, eid, rel_off = struct.unpack_from(">HHI", data, cmap_off + 4 + 8 * i)
        pri = 3 if (pid == 3 and eid == 10) else 2 if (pid == 0 and eid in (3, 4)) else 1 if (pid == 3 and eid == 1) else -1
        if pri > best_pri:
            best_pri, sub_off = pri, cmap_off + rel_off
    if sub_off is None:
        return set()
    fmt = struct.unpack_from(">H", data, sub_off)[0]
    cps: set[int] = set()
    if fmt == 12:
        n_groups = struct.unpack_from(">I", data, sub_off + 12)[0]
        for i in range(n_groups):
            start, end, _ = struct.unpack_from(">III", data, sub_off + 16 + 12 * i)
            cps.update(range(start, end + 1))
    elif fmt == 4:
        seg_count = struct.unpack_from(">H", data, sub_off + 6)[0] // 2
        end_codes = struct.unpack_from(f">{seg_count}H", data, sub_off + 14)
        start_codes = struct.unpack_from(f">{seg_count}H", data, sub_off + 16 + 2 * seg_count)
        id_deltas = struct.unpack_from(f">{seg_count}h", data, sub_off + 16 + 4 * seg_count)
        id_range_pos = sub_off + 16 + 6 * seg_count
        id_range_offsets = struct.unpack_from(f">{seg_count}H", data, id_range_pos)
        for i in range(seg_count):
            sc, ec, delta, ro = start_codes[i], end_codes[i], id_deltas[i], id_range_offsets[i]
            if sc == 0xFFFF and ec == 0xFFFF:
                break
            for c in range(sc, ec + 1):
                if ro == 0:
                    gid = (c + delta) & 0xFFFF
                else:
                    idx_pos = id_range_pos + 2 * i + ro + 2 * (c - sc)
                    gid = struct.unpack_from(">H", data, idx_pos)[0] if idx_pos + 2 <= len(data) else 0
                    if gid != 0:
                        gid = (gid + delta) & 0xFFFF
                if gid != 0:
                    cps.add(c)
    return cps


def _prefer_math_font(ch: str) -> bool:
    """Prefer STIXTwoMath for Latin-extended accents, Greek, super/subscripts, and math operators."""
    cp = ord(ch)
    return (
        0x00B0 <= cp <= 0x00BF      # ° ± ² ³ ¹ etc.
        or 0x00C0 <= cp <= 0x024F   # î, ĵ, Latin Extended
        or 0x0370 <= cp <= 0x03FF   # Greek (λ, μ, π, φ, ...)
        or 0x2070 <= cp <= 0x209F   # superscripts/subscripts (⁻, ₁, ₂, ...)
        or 0x2190 <= cp <= 0x22FF   # arrows & math operators (→, ⇔, ≠, ...)
    )


def _build_caption_font_chain(size: int) -> tuple[
    list[tuple[ImageFont.FreeTypeFont | ImageFont.ImageFont, set[int]]],
    list[tuple[ImageFont.FreeTypeFont | ImageFont.ImageFont, set[int]]],
]:
    """Return (primary_chain, math_chain) of (PIL font, supported codepoints)."""
    cjk_paths = [
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ]
    math_paths = [
        "/System/Library/Fonts/Supplemental/STIXTwoMath.otf",
        "/System/Library/Fonts/Supplemental/STIXTwoText.ttf",
        "/System/Library/Fonts/Supplemental/STIXGeneral.otf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    cjk_chain = []
    for p in cjk_paths:
        if Path(p).exists():
            cjk_chain.append((ImageFont.truetype(p, size), _read_cmap_codepoints(p)))
    math_chain = []
    for p in math_paths:
        if Path(p).exists():
            f_size = int(round(size * 0.96)) if "STIXTwoMath" in p else size
            math_chain.append((ImageFont.truetype(p, f_size), _read_cmap_codepoints(p)))
    primary = cjk_chain + math_chain
    preferred_math = math_chain + cjk_chain
    if not primary:
        dft = ImageFont.load_default()
        return [(dft, set())], [(dft, set())]
    return primary, preferred_math


def _resolve_font_for_char(
    ch: str,
    primary_chain: list[tuple[ImageFont.FreeTypeFont | ImageFont.ImageFont, set[int]]],
    math_chain: list[tuple[ImageFont.FreeTypeFont | ImageFont.ImageFont, set[int]]],
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cp = ord(ch)
    chain = math_chain if _prefer_math_font(ch) else primary_chain
    for font, cps in chain:
        if not cps or cp in cps:
            return font
    return chain[0][0]


def _split_font_runs(
    text: str,
    primary_chain: list[tuple[ImageFont.FreeTypeFont | ImageFont.ImageFont, set[int]]],
    math_chain: list[tuple[ImageFont.FreeTypeFont | ImageFont.ImageFont, set[int]]],
) -> list[tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]]:
    runs: list[tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]] = []
    for ch in text:
        f = _resolve_font_for_char(ch, primary_chain, math_chain)
        if runs and runs[-1][1] is f:
            runs[-1] = (runs[-1][0] + ch, f)
        else:
            runs.append((ch, f))
    return runs


def _measure_mixed_runs(
    draw: ImageDraw.ImageDraw,
    runs: list[tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]],
) -> tuple[float, float, float]:
    """Return (total_advance, max_ascent_above_baseline, max_descent_below_baseline)."""
    total_adv = 0.0
    min_top = 0.0
    max_bot = 0.0
    for seg, f in runs:
        bbox = draw.textbbox((0, 0), seg, font=f, anchor="ls")
        min_top = min(min_top, bbox[1])
        max_bot = max(max_bot, bbox[3])
        total_adv += draw.textlength(seg, font=f)
    return total_adv, -min_top, max_bot


def _draw_mixed_runs(
    draw: ImageDraw.ImageDraw,
    x: float,
    baseline_y: float,
    runs: list[tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]],
    fill: tuple[int, int, int, int],
) -> None:
    cur_x = x
    for seg, f in runs:
        draw.text((cur_x, baseline_y), seg, font=f, fill=fill, anchor="ls")
        cur_x += draw.textlength(seg, font=f)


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
    primary_chain, math_chain = _build_caption_font_chain(44 * scale)

    cue_imgs: list[tuple[int, int, np.ndarray]] = []
    for cue in cues:
        sf = max(0, int(round((float(cue["start"]) - 0.04) * fps)))
        ef = max(sf + 3, int(round(float(cue["end"]) * fps)))
        txt = cue["text"]
        runs = _split_font_runs(txt, primary_chain, math_chain)

        shadow_img = Image.new("RGBA", (cap_w, cap_h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_img)
        tw, asc, desc = _measure_mixed_runs(sd, runs)
        tx = (cap_w - tw) / 2.0
        baseline_y = (cap_h - (asc + desc)) / 2.0 + asc
        s_off = 2 * scale
        for dx, dy in ((0, s_off), (s_off, s_off), (-s_off, s_off), (0, 0)):
            _draw_mixed_runs(sd, tx + dx, baseline_y + dy, runs, fill=(0, 0, 0, 220))
        shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=3.5 * scale))

        fg_img = Image.new("RGBA", (cap_w, cap_h), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fg_img)
        _draw_mixed_runs(fd, tx, baseline_y, runs, fill=(245, 245, 245, 255))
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


def generate_plain_ass(tl: dict, out_path: Path) -> int:
    """Generate borderless, box-free, non-typewriter serif ASS captions."""
    font_name = "Songti SC" if sys.platform == "darwin" else "Noto Serif CJK SC"
    res_x = int(tl.get("width", 1920))
    res_y = int(tl.get("height", 1080))
    header = (
        "[Script Info]\n"
        "Title: 为什么“左加右减”？从动态标尺到线性代数的空间变换 (3b1b v2)\n"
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

    seg_boxes: list[tuple[int, int, float, float, str]] = []
    cur_x = 0.0
    for idx, ch in enumerate(chapters):
        dur = max(1e-3, float(ch["end"]) - float(ch["start"]))
        w = bar_w * (dur / total_span)
        sx0 = int(round(cur_x))
        sx1 = bar_w if idx == len(chapters) - 1 else int(round(cur_x + w))
        seg_boxes.append((sx0, max(sx0 + 4 * scale, sx1), float(ch["start"]), float(ch["end"]), ch["title"]))
        cur_x += w

    font = _load_serif_font(23 * scale)
    fg_templates: list[tuple[np.ndarray, np.ndarray]] = []
    for active_idx in range(len(seg_boxes)):
        im = Image.new("RGBA", (bar_w, bar_h), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, bar_w - 1, scale - 1], fill=(255, 255, 255, 56))
        for idx, (sx0, sx1, _, _, title) in enumerate(seg_boxes):
            if idx > 0:
                div_w = 2 * scale
                dr.rectangle(
                    [sx0 - div_w // 2, 7 * scale, sx0 - div_w // 2 + div_w - 1, bar_h - 8 * scale],
                    fill=(255, 255, 255, 200),
                )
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

    base_bg = np.array([42, 47, 58, 240], dtype=np.uint8)
    played_bg = np.array([29, 75, 99, 245], dtype=np.uint8)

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


def main() -> None:
    ap = argparse.ArgumentParser(description="Compose 3b1b v2 clean + reference + 4K videos")
    ap.add_argument("--force", action="store_true", help="Re-render cached title cards and chapter bar")
    ap.add_argument("--4k", dest="uhd", action="store_true", help="Render 4K (3840x2160) final video")
    args = ap.parse_args()

    tl_path = BUILD / "timeline.json"
    if not tl_path.exists():
        raise FileNotFoundError(f"Missing {tl_path} (run ./studio voice first)")
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)

    segments = partition_segments(tl, BUILD)
    scale = 2 if args.uhd else 1
    out_w, out_h = 1920 * scale, 1080 * scale
    rem_cards = BUILD / ("rem_cards_4k" if args.uhd else "rem_cards")
    inputs: list[Path] = []
    for seg in segments:
        if seg["kind"] == "card":
            card_mp4 = rem_cards / f"{seg['id']}.mp4"
            render_remotion_card(
                tl_path, seg["id"], seg["start_frame"], seg["end_frame"], card_mp4, force=args.force, scale=scale
            )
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

    use_brand = parse_script(PROJ / "script.md").get("brand_intro") == "true"
    brand_vis: Path | None = None
    brand_aud: Path | None = None
    brand_offset = 0.0
    if use_brand:
        brand_vis, brand_aud, _ = ensure_brand_assets(uhd=args.uhd, force=False)
        brand_offset = BRAND_DUR
        print(f"• Prepending LeyuDame brand intro ({BRAND_DUR:.2f}s, {BRAND_FRAMES} frames): {brand_vis.name}")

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
        next_idx += 1
        filter_parts.append(f"{cur_v}[{cap_idx}:v]overlay=0:{CAP_Y * 2}:format=auto[vout]")

        cmd_4k = ["ffmpeg", "-y", "-v", "error", "-stats"]
        for inp in inputs:
            cmd_4k += ["-i", str(inp)]
        if has_bar:
            cmd_4k += ["-i", str(bar_mov)]
        cmd_4k += ["-i", str(cap_mov), "-i", str(mix_wav)]

        if use_brand and brand_vis is not None and brand_aud is not None:
            bv_idx = next_idx
            ba_idx = next_idx + 1
            cmd_4k += ["-i", str(brand_vis), "-i", str(brand_aud)]
            filter_parts.append(
                f"[{bv_idx}:v]fps=30,scale={out_w}:{out_h},format=yuv420p,"
                f"trim=start_frame=0:end_frame={BRAND_FRAMES},setpts=PTS-STARTPTS[brand_v];"
                f"[brand_v][vout]concat=n=2:v=1:a=0[vfinal];"
                f"[{ba_idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{BRAND_DUR},asetpts=PTS-STARTPTS[brand_a];"
                f"[{aud_idx}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[main_a];"
                f"[brand_a][main_a]concat=n=2:v=0:a=1[afinal]"
            )
            v_map, a_map = "[vfinal]", "[afinal]"
        else:
            v_map, a_map = "[vout]", f"{aud_idx}:a:0"

        cmd_4k += [
            "-filter_complex", ";".join(filter_parts),
            "-map", v_map, "-map", a_map,
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(out_4k),
        ]
        print(f"▶ Rendering 4K MP4 (3840x2160, plain serif captions + mix.wav) -> {out_4k}")
        t0 = time.time()
        subprocess.run(cmd_4k, check=True)
        print(f"  ✓ 4K MP4 complete: {out_4k.stat().st_size / 1e6:.2f} MB in {time.time() - t0:.1f}s")
        verify_and_copy_srt(tl, brand_offset=brand_offset)
        return

    # 1. Render CLEAN version (no captions, no audio, pure #000000 + chapter bar)
    clean_mp4 = OUT / f"{tl['name']}_clean.mp4"
    if clean_mp4.exists() and clean_mp4.stat().st_size > 0 and not args.force:
        print(f"• Reusing existing CLEAN MP4: {clean_mp4.name}")
    else:
        filter_parts = []
        concat_labels = []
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

        next_idx = len(inputs)
        if has_bar:
            bar_idx = next_idx
            next_idx += 1
            filter_parts.append(
                f"{''.join(concat_labels)}concat=n={len(segments)}:v=1:a=0[vcat];"
                f"[vcat][{bar_idx}:v]overlay=0:H-{BAR_H}:format=auto[vclean_main]"
            )
        else:
            filter_parts.append(f"{''.join(concat_labels)}concat=n={len(segments)}:v=1:a=0[vclean_main]")

        cmd_clean = ["ffmpeg", "-y", "-v", "error", "-stats"]
        for inp in inputs:
            cmd_clean += ["-i", str(inp)]
        if has_bar:
            cmd_clean += ["-i", str(bar_mov)]
        if use_brand and brand_vis is not None:
            bv_idx = next_idx
            cmd_clean += ["-i", str(brand_vis)]
            filter_parts.append(
                f"[{bv_idx}:v]fps=30,scale=1920:1080,format=yuv420p,"
                f"trim=start_frame=0:end_frame={BRAND_FRAMES},setpts=PTS-STARTPTS[brand_v];"
                f"[brand_v][vclean_main]concat=n=2:v=1:a=0[vclean]"
            )
        else:
            filter_parts.append("[vclean_main]null[vclean]")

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
    cap_mov = build_captions_overlay_mov(tl, BUILD / "captions_overlay.mov", force=args.force)
    ref_mp4 = OUT / f"{tl['name']}.mp4"
    if use_brand and brand_aud is not None:
        cmd_ref = [
            "ffmpeg", "-y", "-v", "error", "-stats",
            "-i", str(clean_mp4),
            "-i", str(cap_mov),
            "-i", str(mix_wav),
            "-i", str(brand_aud),
            "-filter_complex",
            f"[1:v]setpts=PTS+{BRAND_DUR}/TB[cap_sh];"
            f"[0:v][cap_sh]overlay=0:{CAP_Y}:format=auto:eof_action=pass[vout];"
            f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{BRAND_DUR},asetpts=PTS-STARTPTS[brand_a];"
            f"[2:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[main_a];"
            f"[brand_a][main_a]concat=n=2:v=0:a=1[afinal]",
            "-map", "[vout]", "-map", "[afinal]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(ref_mp4),
        ]
    else:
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

    verify_and_copy_srt(tl, brand_offset=brand_offset)


if __name__ == "__main__":
    main()
