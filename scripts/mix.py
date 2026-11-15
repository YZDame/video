"""混音：人声（按时间线摆放）+ 背景音乐（自动压低让位人声）+ 音效 → build/mix.wav，成片 -15 LUFS。

背景音乐：script.md 头部 bgm: auto（自动合成一段柔和铺底，不涉及版权）/ none / 文件名。
          文件名先在项目文件夹里找，再到 ~/Documents/manim/assets/ 里找。
音效：段落里写 “@sfx pop 1.5”（本段开始后 1.5 秒）。内置 pop / whoosh / chime / click，
      也可以把自己的 xxx.wav / xxx.mp3 放进 assets/sfx/ 后直接 @sfx xxx。
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

from common import ROOT, Project, die, loudness, run

SR = 48000
SFX_DIR = ROOT / "assets" / "sfx"


def _write_wav(path: Path, x: np.ndarray) -> None:
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def _lowpass(x: np.ndarray, hz: float) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / hz) ** 4)
    return np.fft.irfft(X, len(x))


def _bandpass(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (f / hi) ** 4)) * (1 - 1 / (1 + (f / lo) ** 4))
    return np.fft.irfft(X, len(x))


def synth_bgm(total: float, path: Path, seed: int = 7) -> None:
    """柔和的环境铺底：C–G–Am–F 和弦长音 + 稀疏铃音，低通 + 简单混响。"""
    rng = np.random.default_rng(seed)
    midi = lambda n: 440 * 2 ** ((n - 69) / 12)
    prog = [[48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 53, 57, 60]]
    L = int((total + 1) * SR)
    t = np.arange(L) / SR
    mus = np.zeros(L)
    cl = 6.0
    for ci in range(int(total / cl) + 1):
        ch = prog[ci % 4]
        a = int(ci * cl * SR)
        n = min(L - a, int((cl + 3) * SR))
        if n <= 0:
            break
        seg = np.arange(n) / SR
        env = np.minimum(1, seg / 2.0) * np.clip((cl + 3 - seg) / 3.0, 0, 1)
        s = np.zeros(n)
        for k, note in enumerate(ch):
            f = midi(note + 12)
            for det in (-0.08, 0.08):
                s += np.sin(2 * np.pi * f * 2 ** (det / 12) * seg + rng.uniform(0, 6)) * (0.5 if k else 0.8)
        s += 0.5 * np.sin(2 * np.pi * midi(ch[0]) * seg)
        mus[a:a + n] += s / 8 * env
    for k in range(int(total / 1.5)):
        if rng.random() < 0.45:
            st = 1.0 + k * 1.5
            ch = prog[int(st // cl) % 4]
            f = midi(ch[(k * 3) % 4] + 24)
            a = int(st * SR)
            n = min(L - a, int(2.2 * SR))
            if n <= 0:
                continue
            seg = np.arange(n) / SR
            mus[a:a + n] += (np.sin(2 * np.pi * f * seg) + 0.25 * np.sin(4.02 * np.pi * f * seg)) \
                * np.minimum(1, seg / 0.005) * np.exp(-seg / 0.6) * 0.12
    mus = _lowpass(mus, 3000)
    for d, g in ((0.23, 0.3), (0.41, 0.22), (0.67, 0.14)):
        k = int(d * SR)
        mus[k:] += g * mus[:-k]
    fi, fo = int(2.5 * SR), int(3 * SR)
    mus[:fi] *= np.linspace(0, 1, fi)
    mus[-fo:] *= np.linspace(1, 0, fo)
    mus /= np.max(np.abs(mus)) + 1e-9
    st = np.stack([mus, np.roll(mus, int(0.012 * SR))], 1) * 0.8
    _write_wav(path, st[: int(total * SR)])


def ensure_sfx() -> None:
    """第一次用时生成内置音效到 assets/sfx/。"""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(3)
    env = lambda n, a, r: np.minimum(1, np.arange(n) / SR / a) * np.exp(-np.arange(n) / SR / r)
    lib = {}
    n = int(0.3 * SR); seg = np.arange(n) / SR
    lib["pop"] = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-seg * 14) + 300) / SR) * env(n, 0.002, 0.06) * 0.7
    n = int(0.8 * SR); seg = np.arange(n) / SR
    lib["whoosh"] = _bandpass(rng.normal(0, 1, n), 400, 2500) * np.sin(np.pi * seg / 0.8) ** 2 * 0.35
    n = int(1.6 * SR); seg = np.arange(n) / SR
    lib["chime"] = sum(np.sin(2 * np.pi * f * seg) * g for f, g in ((1046.5, 0.5), (1568, 0.3), (2093, 0.15))) \
        * env(n, 0.003, 0.45) * 0.6
    n = int(0.03 * SR)
    lib["click"] = _bandpass(rng.normal(0, 1, n), 2000, 9000) * env(n, 0.0005, 0.006) * 0.6
    for k, x in lib.items():
        p = SFX_DIR / f"{k}.wav"
        if not p.exists():
            _write_wav(p, x)


def _find(name: str, p: Project, dirs: list[Path]) -> Path:
    for d in dirs:
        for cand in (d / name, *(d / f"{name}{ext}" for ext in (".wav", ".mp3", ".m4a", ".aac", ".flac"))):
            if cand.exists():
                return cand
    die(f"找不到音频文件 {name}（找过：{', '.join(str(d) for d in dirs)}）")
    return Path()


def mix(p: Project) -> dict:
    tl = p.load("timeline.json")
    sc = p.script
    T = tl["total"]
    lufs = sc.f("lufs")
    voices = [s for s in tl["sections"] if s["audio"]]
    sfx = [x for s in tl["sections"] for x in s["sfx"]]
    args = ["ffmpeg", "-y", "-v", "error"]
    for s in voices:
        args += ["-i", p.path(s["audio"])]
    fc = []
    for i, s in enumerate(voices):
        ms = int(round(s["start"] * 1000))
        fc.append(f"[{i}]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
    nv = len(voices)
    fc.append("".join(f"[v{i}]" for i in range(nv)) + f"amix=inputs={nv}:normalize=0,apad=whole_dur={T},"
              f"atrim=0:{T},asplit=2[voice][key]")
    idx = nv
    layers = ["[voice]"]
    bgm = sc.get("bgm")
    if bgm != "none":
        if bgm == "auto":
            bp = p.path("audio", "bgm_auto.wav")
            synth_bgm(T, bp)
            args += ["-i", bp]
        else:
            args += ["-stream_loop", "-1", "-i", _find(bgm, p, [p.dir, ROOT / "assets"])]
        fo = max(0.0, T - 2.5)
        fc.append(f"[{idx}]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},afade=t=in:d=1.5,"
                  f"afade=t=out:st={fo}:d=2.5,volume={sc.f('bgm_db')}dB[mus]")
        fc.append("[mus][key]sidechaincompress=threshold=0.03:ratio=5:attack=60:release=500[duck]")
        layers.append("[duck]")
        idx += 1
    else:
        fc.append("[key]anullsink")
    if sfx:
        ensure_sfx()
        for j, x in enumerate(sfx):
            args += ["-i", _find(x["name"], p, [p.dir / "sfx", SFX_DIR])]
            ms = int(round(x["at"] * 1000))
            fc.append(f"[{idx}]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=-8dB[fx{j}]")
            idx += 1
        fc.append("".join(f"[fx{j}]" for j in range(len(sfx))) + f"amix=inputs={len(sfx)}:normalize=0[fx]")
        layers.append("[fx]")
    fc.append("".join(layers) + f"amix=inputs={len(layers)}:normalize=0,atrim=0:{T},alimiter=limit=0.9[out]")
    pre = p.path("audio", "mix_pre.wav")
    run(args + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "-ac", "2", pre])
    # 两遍 loudnorm，把成片拉到目标响度
    j = loudness(pre, lufs)
    f = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
         f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = p.path("mix.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", pre, "-af", f + ",aresample=48000", "-ar", "48000", "-ac", "2", out])
    m = loudness(out)
    print(f"  混音完成：{T:.2f}s，响度 {m['input_i']} LUFS（目标 {lufs}），峰值 {m['input_tp']} dBTP")
    return m
