"""Permanent LeyuDame brand intro assets (09:43 watch countdown), audio synthesis, and SRT shift helper."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BRAND_DIR = ROOT / "assets" / "brand"
BRAND_SCENE_PY = ROOT / "manim_scenes" / "brand_intro.py"
BRAND_SCENE_CLASS = "LeyuDameIntro"
BRAND_DUR = 6.5
BRAND_FPS = 30
BRAND_FRAMES = 195
SAMPLE_RATE = 48000

_SRT_TIME_RE = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")


def _fmt_srt_time(sec: float) -> str:
    ms_tot = max(0, int(round(sec * 1000.0)))
    ms = ms_tot % 1000
    s_tot = ms_tot // 1000
    s = s_tot % 60
    m_tot = s_tot // 60
    m = m_tot % 60
    h = m_tot // 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def shift_srt(src_srt: Path, out_srt: Path, offset_sec: float = BRAND_DUR) -> int:
    """Shift all SRT cue timestamps forward by `offset_sec`, preserving text and formatting."""
    raw = src_srt.read_text(encoding="utf-8")
    if "||" in raw:
        raise RuntimeError(f"Raw '||' delimiter found in {src_srt}")

    def _shift_match(match: re.Match[str]) -> str:
        hh, mm, ss, ms = (int(g) for g in match.groups())
        total = hh * 3600.0 + mm * 60.0 + ss + ms / 1000.0
        return _fmt_srt_time(total + float(offset_sec))

    out_lines: list[str] = []
    cue_count = 0
    for line in raw.splitlines():
        if "-->" in line:
            out_lines.append(_SRT_TIME_RE.sub(_shift_match, line))
            cue_count += 1
        else:
            out_lines.append(line)

    out_srt.parent.mkdir(parents=True, exist_ok=True)
    result = "\n".join(out_lines) + ("\n" if raw.endswith("\n") else "")
    if "||" in result:
        raise RuntimeError(f"Raw '||' delimiter found in {out_srt}")
    out_srt.write_text(result, encoding="utf-8")
    return cue_count


def _pan_gains(pan: float) -> tuple[float, float]:
    angle = (max(-1.0, min(1.0, pan)) + 1.0) * (math.pi / 4.0)
    return math.cos(angle), math.sin(angle)


def _add_stereo(
    mix_l: np.ndarray,
    mix_r: np.ndarray,
    start_s: float,
    sig: np.ndarray,
    pan: float = 0.0,
    gain: float = 1.0,
) -> None:
    i0 = int(round(start_s * SAMPLE_RATE))
    if i0 < 0 or i0 >= len(mix_l):
        return
    n = min(len(sig), len(mix_l) - i0)
    if n <= 0:
        return
    gl, gr = _pan_gains(pan)
    chunk = sig[:n] * gain
    mix_l[i0:i0 + n] += chunk * gl
    mix_r[i0:i0 + n] += chunk * gr


def _watch_escapement_tick(rng: np.random.Generator, variant: int = 0, amp: float = 0.55) -> np.ndarray:
    """Realistic Swiss mechanical watch double-impulse escapement tick (pallet unlock + lock)."""
    dur = 0.065
    n = int(round(dur * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    # Alternate subtle tick / tock timbre
    pitch_mult = 1.0 if (variant % 2 == 0) else 0.94

    # Impulse 1: crisp metallic unlocking ping at 0 ms (2.8 kHz + 5.6 kHz)
    n_burst1 = rng.standard_normal(n) * np.exp(-t / 0.0009)
    # Soft high-frequency shaping via first difference for crisp click energy
    click1 = np.diff(n_burst1, prepend=0.0) * 0.45
    imp1 = (
        0.55 * np.sin(2.0 * math.pi * 2800.0 * pitch_mult * t) * np.exp(-t / 0.0024)
        + 0.30 * np.sin(2.0 * math.pi * 5600.0 * pitch_mult * t) * np.exp(-t / 0.0014)
        + 0.25 * click1
    )

    # Impulse 2: pallet locking transient + watch-case body resonance 14 ms later
    t2 = np.maximum(0.0, t - 0.014)
    active2 = (t >= 0.014).astype(np.float64)
    n_burst2 = rng.standard_normal(n) * np.exp(-t2 / 0.0011) * active2
    click2 = np.diff(n_burst2, prepend=0.0) * 0.35
    imp2 = active2 * (
        0.52 * np.sin(2.0 * math.pi * 3400.0 * pitch_mult * t2) * np.exp(-t2 / 0.0022)
        + 0.38 * np.sin(2.0 * math.pi * 650.0 * pitch_mult * t2) * np.exp(-t2 / 0.0095)
        + 0.22 * np.sin(2.0 * math.pi * 1380.0 * pitch_mult * t2) * np.exp(-t2 / 0.0050)
        + 0.22 * click2
    )

    sig = imp1 * 0.72 + imp2 * 1.00
    # Tiny 0.4 ms fade-in & clean end taper
    fi = int(0.0004 * SAMPLE_RATE)
    sig[:fi] *= np.linspace(0.0, 1.0, fi)
    sig[-fi * 6:] *= np.linspace(1.0, 0.0, fi * 6)
    return amp * sig


def _minute_repeater_chime(freq: float = 880.0, dur: float = 3.4, amp: float = 0.30) -> np.ndarray:
    """Inharmonic crystal horological chime (ratios 1.00, 2.00, 2.756, 5.404) tuned to A5."""
    n = int(round(dur * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    atk = 0.5 - 0.5 * np.cos(math.pi * np.minimum(1.0, t / 0.004))
    partials = (
        (1.000, 1.00, 2.65),
        (2.000, 0.36, 1.35),
        (2.756, 0.22, 0.72),
        (5.404, 0.09, 0.24),
    )
    sig = np.zeros(n, dtype=np.float64)
    for ratio, weight, tau in partials:
        f = freq * ratio
        if f >= SAMPLE_RATE * 0.45:
            continue
        sig += weight * np.sin(2.0 * math.pi * f * t) * np.exp(-t / tau)
    return amp * atk * sig


def _felt_piano_note(
    freq: float,
    dur: float,
    rng: np.random.Generator,
    amp: float = 0.30,
    warmth: float = 1.0,
) -> np.ndarray:
    """Inharmonic stiff-string felt piano (10 partials, B=0.00025, 3-string unison, hammer thump)."""
    n = int(round(dur * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    # Smooth 7ms attack to prevent clicks while preserving gentle felt onset
    atk = 0.5 - 0.5 * np.cos(math.pi * np.minimum(1.0, t / 0.007))
    # Fundamental decay lengthens on bass strings
    tau_base = max(0.85, min(3.2, 2.35 * (260.0 / max(75.0, freq)) ** 0.38))
    B = 0.00025
    cents_detune = (-0.6, 0.0, 0.7)

    sig = np.zeros(n, dtype=np.float64)
    for p_idx in range(1, 11):
        f_base = p_idx * freq * math.sqrt(1.0 + B * p_idx * p_idx)
        if f_base >= 6800.0:
            break
        p_weight = (1.0 / (p_idx ** (1.52 + 0.14 * warmth)))
        tau_p = tau_base / (1.0 + 0.34 * ((p_idx - 1) ** 1.35))
        env_p = np.exp(-t / tau_p)
        unison = np.zeros(n, dtype=np.float64)
        for c_off in cents_detune:
            fc = f_base * (2.0 ** (c_off / 1200.0))
            unison += np.sin(2.0 * math.pi * fc * t + (p_idx * 0.37 + c_off * 0.9))
        sig += p_weight * env_p * (unison / 3.0)

    # Soft felt-hammer thump (band-limited noise around 180-600 Hz, 8ms decay)
    thump_len = min(n, int(0.055 * SAMPLE_RATE))
    tt = t[:thump_len]
    noise = rng.standard_normal(thump_len)
    # Simple moving-average smoothing acts as gentle low-pass below ~650 Hz
    win = 28
    smooth_n = np.convolve(noise, np.ones(win) / win, mode="same")
    # Modulate slightly around 280 Hz for wooden keybed body
    body = 0.55 * smooth_n + 0.45 * np.sin(2.0 * math.pi * 240.0 * tt) * smooth_n
    sig[:thump_len] += 0.24 * body * np.exp(-tt / 0.008)

    return amp * atk * sig


def _warm_string_pad(
    freq: float,
    dur: float,
    amp: float = 0.18,
    fade_in: float = 0.85,
    fade_out_start: float = 2.0,
) -> np.ndarray:
    """Velvety bowed string pad with multi-voice unison detune and gentle vibrato."""
    n = int(round(dur * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    env_in = 0.5 - 0.5 * np.cos(math.pi * np.minimum(1.0, t / max(1e-3, fade_in)))
    out_dur = max(1e-3, dur - fade_out_start)
    out_u = np.clip((t - fade_out_start) / out_dur, 0.0, 1.0)
    env_out = 0.5 + 0.5 * np.cos(math.pi * out_u)
    env = env_in * env_out

    sig = np.zeros(n, dtype=np.float64)
    for detune_cents, ph in ((-5.5, 0.2), (-1.8, 1.4), (1.9, 2.5), (5.8, 3.7)):
        f = freq * (2.0 ** (detune_cents / 1200.0))
        vib = 0.0014 * np.sin(2.0 * math.pi * 4.5 * t + ph)
        phase = 2.0 * math.pi * f * (t + np.cumsum(vib) / SAMPLE_RATE) + ph
        for h, w_amp in ((1, 1.00), (2, 0.40), (3, 0.18), (4, 0.07), (5, 0.03)):
            if h * f < 5500.0:
                sig += (w_amp / 4.0) * np.sin(h * phase)
    return amp * env * sig


def _stereo_diffusion_reverb(
    dry_l: np.ndarray,
    dry_r: np.ndarray,
    wet: float = 0.40,
) -> tuple[np.ndarray, np.ndarray]:
    """Dense prime-delay cross-fed stereo hall diffusion (pure numpy)."""
    n = len(dry_l)
    rev_l = np.zeros(n, dtype=np.float64)
    rev_r = np.zeros(n, dtype=np.float64)
    taps = (
        (0.029, 0.30, True),
        (0.043, 0.27, False),
        (0.061, 0.24, True),
        (0.089, 0.21, False),
        (0.113, 0.19, True),
        (0.149, 0.17, False),
        (0.197, 0.15, True),
        (0.251, 0.13, False),
        (0.313, 0.11, True),
        (0.389, 0.092, False),
        (0.467, 0.076, True),
        (0.563, 0.060, False),
        (0.677, 0.046, True),
        (0.809, 0.034, False),
        (0.953, 0.024, True),
        (1.123, 0.016, False),
    )
    for delay_s, g, same_side in taps:
        d = int(round(delay_s * SAMPLE_RATE))
        if d >= n:
            continue
        if same_side:
            rev_l[d:] += g * dry_l[:n - d]
            rev_r[d:] += g * dry_r[:n - d]
        else:
            rev_l[d:] += g * dry_r[:n - d]
            rev_r[d:] += g * dry_l[:n - d]
    # Two-pass Gaussian-like smoothing blurs reflections into lush concert-hall air
    k = np.array([0.05, 0.12, 0.20, 0.26, 0.20, 0.12, 0.05], dtype=np.float64)
    for _ in range(2):
        rev_l = np.convolve(rev_l, k, mode="same")
        rev_r = np.convolve(rev_r, k, mode="same")
    return (1.0 - wet) * dry_l + wet * rev_l, (1.0 - wet) * dry_r + wet * rev_r


def synth_brand_audio(out_wav: Path | None = None, force: bool = False) -> Path:
    """Synthesize the 6.50s LeyuDame watch countdown + felt piano F#m -> Amaj9 sting (-15 LUFS)."""
    dst = Path(out_wav) if out_wav is not None else (BRAND_DIR / "leyudame_intro.wav")
    if dst.exists() and dst.stat().st_size > 0 and not force:
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(94300)  # deterministic for reproducible 09:43 master
    n = int(round(BRAND_DUR * SAMPLE_RATE))
    dry_l = np.zeros(n, dtype=np.float64)
    dry_r = np.zeros(n, dtype=np.float64)
    # Keep ticks slightly drier so mechanical escapement stays razor-crisp
    tick_l = np.zeros(n, dtype=np.float64)
    tick_r = np.zeros(n, dtype=np.float64)

    # 1. Breathing warm cello/sub-pad during countdown: F#2 (92.5) -> E2 (82.4)
    _add_stereo(dry_l, dry_r, 0.15, _warm_string_pad(92.50, 1.85, amp=0.20, fade_in=0.75, fade_out_start=1.15), pan=-0.10)
    _add_stereo(dry_l, dry_r, 1.45, _warm_string_pad(82.41, 1.85, amp=0.21, fade_in=0.55, fade_out_start=1.20), pan=0.10)
    _add_stereo(dry_l, dry_r, 0.35, _warm_string_pad(138.59, 2.70, amp=0.07, fade_in=0.90, fade_out_start=1.95), pan=0.02)  # C#3 whisper

    # 2. Swiss watch escapement ticks + rising felt-piano countdown motif (1.00, 1.50, 2.00, 2.50s)
    countdown = [
        (1.00, 277.18, -0.24, 0.24),  # C#4
        (1.50, 329.63, -0.10, 0.25),  # E4
        (2.00, 369.99,  0.06, 0.26),  # F#4
        (2.50, 415.30,  0.20, 0.28),  # G#4
    ]
    for idx, (t0, freq, pan, p_amp) in enumerate(countdown):
        _add_stereo(tick_l, tick_r, t0, _watch_escapement_tick(rng, variant=idx, amp=0.46), pan=0.05 * (1 if idx % 2 == 0 else -1))
        _add_stereo(dry_l, dry_r, t0, _felt_piano_note(freq, 2.1, rng, amp=p_amp, warmth=1.1), pan=pan)

    # 3. 09:43 lock at t=3.00s: crisp latch tick + A5 minute-repeater chime + rolled Amaj9 felt piano
    _add_stereo(tick_l, tick_r, 3.00, _watch_escapement_tick(rng, variant=4, amp=0.52), pan=0.0)
    _add_stereo(dry_l, dry_r, 3.00, _minute_repeater_chime(880.00, 3.50, amp=0.22), pan=0.14)

    amaj9 = [
        (3.000, 110.00, -0.30, 0.30, 1.25),  # A2
        (3.009, 164.81, -0.18, 0.25, 1.15),  # E3
        (3.018, 246.94, -0.06, 0.22, 1.05),  # B3
        (3.027, 277.18,  0.06, 0.22, 1.00),  # C#4
        (3.036, 329.63,  0.18, 0.21, 0.96),  # E4
        (3.045, 440.00,  0.30, 0.22, 0.92),  # A4
    ]
    for t0, freq, pan, amp, warmth in amaj9:
        _add_stereo(dry_l, dry_r, t0, _felt_piano_note(freq, BRAND_DUR - t0, rng, amp=amp, warmth=warmth), pan=pan)

    # Velvety string pad swelling warmly through 3.2s-5.0s as LeyuDame enters & holds
    _add_stereo(dry_l, dry_r, 2.88, _warm_string_pad(110.00, 3.62, amp=0.17, fade_in=0.72, fade_out_start=2.35), pan=-0.16)  # A2
    _add_stereo(dry_l, dry_r, 2.90, _warm_string_pad(164.81, 3.60, amp=0.14, fade_in=0.75, fade_out_start=2.30), pan=0.16)   # E3
    _add_stereo(dry_l, dry_r, 2.95, _warm_string_pad(277.18, 3.55, amp=0.10, fade_in=0.80, fade_out_start=2.25), pan=-0.08)  # C#4
    _add_stereo(dry_l, dry_r, 2.98, _warm_string_pad(246.94, 3.52, amp=0.09, fade_in=0.85, fade_out_start=2.20), pan=0.08)   # B3

    # Gentle high felt-piano echo motif during the LeyuDame hold
    _add_stereo(dry_l, dry_r, 3.85, _felt_piano_note(493.88, 2.65, rng, amp=0.15, warmth=1.2), pan=-0.20)  # B4
    _add_stereo(dry_l, dry_r, 4.25, _felt_piano_note(659.25, 2.25, rng, amp=0.13, warmth=1.25), pan=0.22)  # E5

    # Hall reverb on musical bed; very light room air on crisp escapement ticks
    mus_l, mus_r = _stereo_diffusion_reverb(dry_l, dry_r, wet=0.40)
    tk_l, tk_r = _stereo_diffusion_reverb(tick_l, tick_r, wet=0.12)
    out_l = mus_l + tk_l
    out_r = mus_r + tk_r

    peak = max(1e-9, float(max(np.max(np.abs(out_l)), np.max(np.abs(out_r)))))
    scale = 0.84 / peak
    stereo = np.empty((n, 2), dtype=np.int16)
    stereo[:, 0] = np.clip(out_l * scale * 32767.0, -32768, 32767).astype(np.int16)
    stereo[:, 1] = np.clip(out_r * scale * 32767.0, -32768, 32767).astype(np.int16)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        raw_wav = Path(tf.name)
    try:
        with wave.open(str(raw_wav), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(stereo.tobytes())

        # Warm mastering EQ + silky end fade to exact silence by 6.50s + two-pass -15 LUFS loudnorm
        pre_filter = (
            "lowshelf=f=160:g=2,highshelf=f=4500:g=-3,lowpass=f=7200:poles=2,"
            "afade=t=in:st=0:d=0.04,afade=t=out:st=5.80:d=0.70"
        )
        measure_cmd = [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(raw_wav),
            "-af", f"{pre_filter},loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
            "-f", "null", "-",
        ]
        stderr = subprocess.run(measure_cmd, capture_output=True, text=True, check=True).stderr
        stats = json.loads(stderr[stderr.rindex("{"): stderr.rindex("}") + 1])

        ln = (
            f"loudnorm=I=-15:TP=-1.5:LRA=11:"
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true"
        )
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", f"{pre_filter},{ln},aresample={SAMPLE_RATE},atrim=0:{BRAND_DUR}",
            "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
            str(dst),
        ], check=True)
    finally:
        raw_wav.unlink(missing_ok=True)
    return dst


def ensure_brand_assets(uhd: bool = False, force: bool = False) -> tuple[Path, Path, Path]:
    """Ensure visual master, audio sting, and muxed standalone showcase exist in `assets/brand/`.

    Returns (visual_mp4, audio_wav, showcase_mp4).
    """
    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    tag = "4k" if uhd else "1080p"
    res = "3840x2160" if uhd else "1920x1080"
    visual_mp4 = BRAND_DIR / f"leyudame_intro_visual_{tag}.mp4"
    audio_wav = BRAND_DIR / "leyudame_intro.wav"
    showcase_mp4 = BRAND_DIR / f"leyudame_intro_{tag}.mp4"

    if force or not visual_mp4.exists() or visual_mp4.stat().st_size == 0:
        gx = ROOT / ".venv" / "bin" / "manimgx"
        env = dict(os.environ, STUDIO_THEME="3b1b", PYTHONPATH=str(ROOT / "manim_scenes"))
        subprocess.run(
            [str(gx), "render", str(BRAND_SCENE_PY), BRAND_SCENE_CLASS, "-o", str(visual_mp4),
             "-r", res, "--fps", str(BRAND_FPS), "--crf", "16", "--preset", "fast"],
            check=True,
            cwd=ROOT,
            env=env,
        )

    synth_brand_audio(audio_wav, force=force)

    if force or not showcase_mp4.exists() or showcase_mp4.stat().st_size == 0:
        w, h = (3840, 2160) if uhd else (1920, 1080)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(visual_mp4),
            "-i", str(audio_wav),
            "-filter_complex",
            f"[0:v]fps={BRAND_FPS},scale={w}:{h},format=yuv420p,trim=start_frame=0:end_frame={BRAND_FRAMES},setpts=PTS-STARTPTS[v];"
            f"[1:a]aresample={SAMPLE_RATE},aformat=channel_layouts=stereo,atrim=0:{BRAND_DUR},asetpts=PTS-STARTPTS[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(BRAND_FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SAMPLE_RATE), "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(showcase_mp4),
        ], check=True)

    return visual_mp4, audio_wav, showcase_mp4
