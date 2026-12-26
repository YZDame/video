"""渲染 Manim 片段：默认 ManimGX（Rust/GPU，快），遇到不兼容可整体或单个场景退回 ManimCE。

每个片段渲染前会写一份 build/manim/<场景>.timing.json，场景里用 studio_style.TimedScene
读取它，就能按配音的逐句时间安排动画（self.wait_until(self.line(2).start) 之类）。
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from common import FPS, HEIGHT, ROOT, WIDTH, Project, die, ffprobe_dur, sha

GX = ROOT / ".venv" / "bin" / "manimgx"
_PRINT_LOCK = threading.Lock()


def _ce_bin() -> str:
    for c in (os.environ.get("MANIM_CE", ""), "/opt/anaconda3/bin/manim", shutil.which("manim") or ""):
        if c and Path(c).exists():
            return c
    die("找不到 ManimCE（默认用 /opt/anaconda3/bin/manim，可以在 .env 里设 MANIM_CE=路径）")
    return ""


def _manim_env(p: Project, tpath: Path, eng: str) -> dict[str, str]:
    pp = [str(p.dir), str(ROOT / "manim_scenes")]
    if os.environ.get("PYTHONPATH"):
        pp.append(os.environ["PYTHONPATH"])
    return dict(
        os.environ,
        STUDIO_TIMING=str(tpath),
        STUDIO_ENGINE=eng,
        STUDIO_THEME=p.script.get("theme"),
        PYTHONPATH=os.pathsep.join(pp),
    )


def timing_for(tl: dict, clip: dict) -> dict:
    c0 = clip["start"]
    secs = [s for s in tl["sections"] if s["id"] in clip["sections"]]
    return {
        "marks": {k: round(t - c0, 3) for s in secs for k, t in s.get("marks", {}).items()},
        "scene": clip["scene"], "duration": clip["dur"], "fps": tl["fps"],
        "sections": [{"id": s["id"], "title": s["title"], "start": round(s["start"] - c0, 3),
                      "end": round(s["start"] + s["dur"] - c0, 3)} for s in secs],
        "lines": [{"text": l["text"], "start": round(l["start"] - c0, 3), "end": round(l["end"] - c0, 3),
                   "section": s["id"]} for s in secs for l in s["lines"]],
    }


def _render_one(p: Project, tl: dict, clip: dict, scene_file: Path, style_text: str, models_text: str,
                theme: str, engine: str | None, force: bool, draft: bool, uhd: bool = False) -> dict | None:
    name = clip["scene"]
    eng = engine or clip.get("engine") or p.script.get("engine")
    timing = timing_for(tl, clip)
    tpath = p.path("manim", f"{name}.timing.json")
    tpath.write_text(json.dumps(timing, ensure_ascii=False, indent=1), encoding="utf-8")
    out = p.path("clips", f"{name}.mp4")
    h = sha(timing, scene_file.read_text(encoding="utf-8"), style_text, models_text, theme, eng, draft, uhd and not draft)
    hfile = p.path("manim", f"{name}.hash")
    if not force and out.exists() and hfile.exists() and hfile.read_text() == h:
        with _PRINT_LOCK:
            print(f"  {name}: 场景和时间都没变，沿用已有片段")
        return None
    env = _manim_env(p, tpath, eng)
    w, hgt = (1280, 720) if draft else ((3840, 2160) if uhd else (WIDTH, HEIGHT))
    t0 = time.time()
    if eng == "gx":
        cmd = [str(GX), "render", str(scene_file), name, "-o", str(out), "-r", f"{w}x{hgt}",
               "--fps", str(FPS), "--crf", "18", "--preset", "fast"]
        r = subprocess.run(cmd, env=env, cwd=p.dir, text=True, capture_output=True)
        with _PRINT_LOCK:
            if r.stdout.strip():
                print(f"  [{name}]\n    " + r.stdout.strip().replace("\n", "\n    "))
            if r.returncode:
                print(r.stderr[-3000:])
                raise RuntimeError(
                    f"{name}: ManimGX 渲染失败。可以先修场景代码；若是 GX 不支持的功能，"
                    f"把 script.md 里改成 “@manim {name} ce” 只让这个场景走 ManimCE"
                )
    elif eng == "ce":
        media = p.path("manim", f"ce_media_{name}")
        q = "-ql" if draft else ("-qk" if uhd else "-qh")
        cmd = [_ce_bin(), "render", q, "--fps", str(FPS), "--media_dir", str(media), "-o", name,
               str(scene_file), name]
        r = subprocess.run(cmd, env=env, cwd=p.dir, text=True, capture_output=True)
        if r.returncode:
            with _PRINT_LOCK:
                print(r.stdout[-2000:], r.stderr[-3000:])
            raise RuntimeError(f"{name}: ManimCE 渲染失败")
        found = sorted(media.rglob(f"{name}.mp4"), key=lambda f: f.stat().st_mtime)
        if not found:
            raise RuntimeError(f"{name}: ManimCE 没有产出视频")
        shutil.copy(found[-1], out)
    else:
        raise RuntimeError(f"engine 只能是 gx 或 ce，现在是 {eng}")
    secs = time.time() - t0
    hfile.write_text(h)
    got = ffprobe_dur(out)
    warn = "" if abs(got - clip["dur"]) < 0.15 else f"  ⚠ 片段 {got:.2f}s，配音需要 {clip['dur']:.2f}s（场景结尾记得 self.finish()）"
    with _PRINT_LOCK:
        print(f"  {name}: {eng.upper()} 渲染 {secs:.1f}s → {out.name}（{got:.2f}s）{warn}")
    return {"scene": name, "engine": eng, "render_sec": round(secs, 2), "clip_sec": round(got, 2)}


def render_clips(p: Project, engine: str | None = None, force: bool = False, only: str | None = None,
                 draft: bool = False, jobs: int = 1, uhd: bool = False) -> list[dict]:
    tl = p.load("timeline.json")
    scene_file = p.dir / "scenes.py"
    if tl["clips"] and not scene_file.exists():
        die(f"script.md 里用了 @manim，但 {scene_file} 不存在")
    style_text = (ROOT / "manim_scenes" / "studio_style.py").read_text(encoding="utf-8")
    models_file = p.dir / "math_models.py"
    models_text = models_file.read_text(encoding="utf-8") if models_file.exists() else ""
    theme = p.script.get("theme")
    selected = [c for c in tl["clips"] if not only or c["scene"] == only]
    report = []
    try:
        if jobs <= 1 or len(selected) <= 1:
            for clip in selected:
                res = _render_one(p, tl, clip, scene_file, style_text, models_text, theme, engine, force, draft, uhd)
                if res:
                    report.append(res)
        else:
            with ThreadPoolExecutor(max_workers=jobs) as ex:
                futs = [
                    ex.submit(_render_one, p, tl, clip, scene_file, style_text, models_text, theme, engine, force, draft, uhd)
                    for clip in selected
                ]
                for fut in as_completed(futs):
                    res = fut.result()
                    if res:
                        report.append(res)
    except RuntimeError as e:
        die(str(e))
    if report:
        log = p.path("manim", "render_times.json")
        old = json.loads(log.read_text()) if log.exists() else []
        log.write_text(json.dumps(old + [dict(r, at=time.strftime("%F %T")) for r in report], ensure_ascii=False, indent=1))
    return report


def _inspect_one(p: Project, tl: dict, clip: dict, scene_file: Path) -> tuple[dict, bool]:
    name = clip["scene"]
    timing = timing_for(tl, clip)
    tpath = p.path("manim", f"{name}.timing.json")
    tpath.write_text(json.dumps(timing, ensure_ascii=False, indent=1), encoding="utf-8")
    out_png = p.path("clips", f"{name}.storyboard.png")
    for stale in out_png.parent.glob(f"{name}.storyboard*.png"):
        stale.unlink(missing_ok=True)
    env = _manim_env(p, tpath, "gx")
    t0 = time.time()
    r = subprocess.run(
        [str(GX), "inspect", str(scene_file), name, "-o", str(out_png)],
        env=env,
        cwd=p.dir,
        text=True,
        capture_output=True,
    )
    secs = time.time() - t0
    sheets = sorted(out_png.parent.glob(f"{name}.storyboard*.png"))
    with _PRINT_LOCK:
        if r.stdout.strip():
            print(f"  [{name}]\n    " + r.stdout.strip().replace("\n", "\n    "))
        if r.stderr.strip():
            print(f"  [{name} stderr]\n    " + r.stderr.strip().replace("\n", "\n    "), file=sys.stderr)
        if r.returncode != 0:
            print(f"  ✗ {name}: 布局或脚本检查发现问题（耗时 {secs:.1f}s）")
        else:
            print(f"  ✓ {name}: 巡检通过（{secs:.1f}s）→ {', '.join(s.name for s in sheets)}")
    return ({
        "scene": name,
        "ok": r.returncode == 0,
        "inspect_sec": round(secs, 2),
        "storyboards": [str(s) for s in sheets],
    }, r.returncode == 0)


def inspect_clips(p: Project, only: str | None = None, jobs: int = 1) -> list[dict]:
    """用 manimgx inspect 对所有（或指定）@manim 场景做快速排版巡检与分镜图输出（不编码 MP4）。"""
    if not p.path("timeline.json").exists():
        die(f"缺少 timeline.json，请先运行 ./studio voice {p.id}")
    tl = p.load("timeline.json")
    scene_file = p.dir / "scenes.py"
    if tl["clips"] and not scene_file.exists():
        die(f"script.md 里用了 @manim，但 {scene_file} 不存在")
    if not tl["clips"]:
        print("  项目里没有 @manim 片段")
        return []

    targets = []
    for clip in tl["clips"]:
        name = clip["scene"]
        if only and name != only:
            continue
        eng = clip.get("engine") or p.script.get("engine")
        if eng == "ce":
            print(f"  {name}: 标记为 ManimCE 场景，跳过 manimgx inspect")
            continue
        targets.append(clip)

    report = []
    failed = False
    if jobs <= 1 or len(targets) <= 1:
        for clip in targets:
            rec, ok = _inspect_one(p, tl, clip, scene_file)
            report.append(rec)
            if not ok:
                failed = True
    else:
        with ThreadPoolExecutor(max_workers=jobs) as ex:
            futs = [ex.submit(_inspect_one, p, tl, clip, scene_file) for clip in targets]
            for fut in as_completed(futs):
                rec, ok = fut.result()
                report.append(rec)
                if not ok:
                    failed = True

    if failed:
        die("manimgx inspect 检查到排版问题或错误，请查看上面的 storyboard 图与诊断输出")
    return report
