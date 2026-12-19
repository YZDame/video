"""Jim 的讲解视频工作室命令行。一般不直接调用，用根目录的 ./studio：

  ./studio new 项目名          从 projects/_template 新建项目
  ./studio voice 项目名        配音（MiniMax 或 edge）+ 响度归一 + 排时间线 + 字幕
  ./studio inspect 项目名      用 manimgx inspect 快速检查排版并输出分镜图（不编视频）
  ./studio manim 项目名        渲染 Manim 片段（默认 GX；--ce 全部改用 ManimCE；--draft 720p 草稿；--4k 4K）
  ./studio mix 项目名          混音（人声 + 背景音乐 + 音效，-15 LUFS）
  ./studio render 项目名       Remotion 合成导出 out/项目名.mp4（加 --4k 导出 3840x2160）
  ./studio preview 项目名      打开 Remotion Studio 边看边调
  ./studio all 项目名          以上全部按顺序跑一遍（没改动的步骤会自动跳过）
  ./studio api 查询/符号       查询 ManimGX / ManimCE / Matplotlib API 签名（支持 --engine gx|ce|matplotlib）
  ./studio check               检查环境
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from common import PROJECTS, ROOT, Project, die, ffprobe_dur, load_env, loudness  # noqa: E402

REMOTION = ROOT / "remotion"


def cmd_new(name: str) -> None:
    dst = PROJECTS / name
    if dst.exists():
        die(f"{dst} 已经存在")
    shutil.copytree(PROJECTS / "_template", dst, ignore=shutil.ignore_patterns("build", "out"))
    print(f"✓ 新项目：{dst}\n  1) 编辑 script.md（稿子）  2) 编辑 scenes.py（Manim 动画）  3) ./studio all {name}")


def cmd_voice(p: Project, force: bool, voice: str | None) -> None:
    from timeline import build_timeline, normalize
    from tts import run_tts
    print("▶ 配音");     run_tts(p, force=force, voice=voice)
    print("▶ 响度归一"); normalize(p)
    print("▶ 时间线");   build_timeline(p)


def cmd_manim(p: Project, engine: str | None, force: bool, only: str | None, draft: bool, jobs: int = 1, uhd: bool = False) -> None:
    from manim_render import render_clips
    print("▶ Manim 片段")
    render_clips(p, engine=engine, force=force, only=only, draft=draft, jobs=jobs, uhd=uhd)


def cmd_inspect(p: Project, only: str | None, jobs: int = 1) -> None:
    from manim_render import inspect_clips
    print("▶ ManimGX 排版巡检")
    inspect_clips(p, only=only, jobs=jobs)


def cmd_api(argv: list[str]) -> None:
    script = ROOT / ".agents" / "skills" / "manim-animator" / "scripts" / "search_api.py"
    if not script.exists():
        die(f"找不到 API 检索脚本：{script}")
    r = subprocess.run([sys.executable, str(script), *argv], cwd=ROOT)
    if r.returncode != 0:
        sys.exit(r.returncode)


def cmd_mix(p: Project) -> None:
    from mix import mix
    print("▶ 混音")
    mix(p)


def _npx() -> str:
    if not (REMOTION / "node_modules").exists():
        die("Remotion 依赖还没装：cd ~/Documents/video/remotion && npm install")
    return shutil.which("npx") or die("找不到 npx（需要 Node.js）")


def _props(p: Project) -> str:
    tl = p.load("timeline.json")
    for c in tl["clips"]:
        if not p.path(c["src"]).exists():
            die(f"缺少 Manim 片段 {c['src']}，先运行 ./studio manim {p.name}")
    if not p.path("mix.wav").exists():
        die(f"缺少 mix.wav，先运行 ./studio mix {p.name}")
    return str(p.path("timeline.json"))


def cmd_render(p: Project, draft: bool, uhd: bool = False) -> None:
    props = _props(p)
    out = p.out / (f"{p.name}_draft.mp4" if draft else f"{p.name}.mp4")
    print(f"▶ Remotion 合成 → {out}")
    cmd = [_npx(), "remotion", "render", "src/index.ts", "Explainer", str(out), f"--props={props}",
           f"--public-dir={p.build}", "--log=error"]
    if draft:
        cmd += ["--scale=0.5"]
    elif uhd:
        cmd += ["--scale=2"]
    t0 = time.time()
    if subprocess.run(cmd, cwd=REMOTION).returncode != 0:
        # macOS 首次启动 Chrome Headless Shell 会做安全校验，可能超时；自动重试一次
        print("  Remotion 失败，重试一次（首次运行时浏览器启动较慢属正常）…")
        subprocess.run(cmd, cwd=REMOTION, check=True)
    m = loudness(out, p.script.f("lufs"))
    print(f"✓ 导出完成 {out}（{ffprobe_dur(out):.2f}s，{out.stat().st_size / 1e6:.1f} MB，"
          f"{m['input_i']} LUFS，用时 {time.time() - t0:.0f}s）")


def cmd_preview(p: Project) -> None:
    props = _props(p)
    subprocess.run([_npx(), "remotion", "studio", "src/index.ts", f"--props={props}", f"--public-dir={p.build}"],
                   cwd=REMOTION)


def cmd_check() -> None:
    load_env()
    ok = lambda b: "✓" if b else "✗"
    gx = ROOT / ".venv" / "bin" / "manimgx"
    print(f"{ok(shutil.which('ffmpeg'))} ffmpeg")
    print(f"{ok(shutil.which('node'))} node {subprocess.run(['node', '-v'], capture_output=True, text=True).stdout.strip() if shutil.which('node') else ''}")
    print(f"{ok(gx.exists())} ManimGX {subprocess.run([str(gx), '--version'], capture_output=True, text=True).stdout.strip() if gx.exists() else '（运行 uv sync）'}")
    print(f"{ok((REMOTION / 'node_modules').exists())} Remotion 依赖（remotion/node_modules）")
    ce = os.environ.get("MANIM_CE", "/opt/anaconda3/bin/manim")
    print(f"{ok(os.path.exists(ce))} ManimCE 兜底（{ce}）")
    print(f"{ok(os.environ.get('MINIMAX_API_KEY'))} MINIMAX_API_KEY（{'已读取：环境变量或 .env' if os.environ.get('MINIMAX_API_KEY') else '未设置：export 或写进 .env；没有也能用 voice: edge'}）")


def main() -> None:
    if sys.argv[1:2] == ["api"]:
        return cmd_api(sys.argv[2:])
    ap = argparse.ArgumentParser(prog="studio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["new", "voice", "inspect", "manim", "mix", "render", "preview", "all", "api", "check"])
    ap.add_argument("project", nargs="?")
    ap.add_argument("--force", action="store_true", help="不管有没有改动都重新生成")
    ap.add_argument("--edge", action="store_true", help="这次用 edge-tts 免费配音")
    ap.add_argument("--ce", action="store_true", help="Manim 全部改用 ManimCE 渲染")
    ap.add_argument("--scene", help="只渲染或检查这个 Manim 场景")
    ap.add_argument("--draft", action="store_true", help="草稿：Manim 720p / 成片半分辨率，更快")
    ap.add_argument("--4k", dest="uhd", action="store_true", help="4K 超清：Manim 与成片均按 3840x2160 渲染")
    ap.add_argument("-j", "--jobs", type=int, default=1, help="并发渲染 Manim 片段数量")
    a = ap.parse_args()
    if a.cmd == "check":
        return cmd_check()
    if not a.project:
        die("请给出项目名，例如 ./studio all 2026-10-25-geometric-series-demo")
    if a.cmd == "new":
        return cmd_new(a.project)
    p = Project(a.project)
    voice = "edge" if a.edge else None
    engine = "ce" if a.ce else None
    if a.cmd in ("voice", "all"):
        cmd_voice(p, a.force, voice)
    if a.cmd == "inspect":
        cmd_inspect(p, a.scene, jobs=a.jobs)
    if a.cmd in ("manim", "all"):
        cmd_manim(p, engine, a.force, a.scene, a.draft, jobs=a.jobs, uhd=a.uhd)
    if a.cmd in ("mix", "all"):
        cmd_mix(p)
    if a.cmd in ("render", "all"):
        cmd_render(p, a.draft, a.uhd)
    if a.cmd == "preview":
        cmd_preview(p)


if __name__ == "__main__":
    main()
