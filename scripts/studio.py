"""Jim 的讲解视频工作室命令行。一般不直接调用，用根目录的 ./studio：

  ./studio verify 项目名       检查时间线、字幕及音效，输出 JSON
  ./studio sfx search 关键词   搜索 CC0 音效，使用 ./studio sfx get fs:编号 导入
  ./studio list                列出项目和已有产物
  ./studio brand               生成或复用永久 LeyuDame 品牌片头（加 --4k / --force）
  ./studio cover 项目名        单独生成封面
  ./studio new 项目名          从 projects/_template 新建项目
  ./studio voice 项目名        配音（MiniMax 或 edge）+ 响度归一 + 排时间线 + 字幕
  ./studio inspect 项目名      用 manimgx inspect 快速检查排版并输出分镜图（不编视频）
  ./studio manim 项目名        渲染 Manim 片段（默认 GX；--ce 全部改用 ManimCE；--draft 720p 草稿；--4k 4K）
  ./studio mix 项目名          混音（人声 + 背景音乐 + 音效，-15 LUFS）
  ./studio render 项目名       按项目配置合成导出 out/项目名.mp4（加 --4k 导出 3840x2160）
  ./studio preview 项目名      打开 Remotion Studio 边看边调
  ./studio all 项目名          配音、动画、混音、合成并生成项目封面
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
from pathlib import Path
from tempfile import mkdtemp

sys.path.insert(0, os.path.dirname(__file__))
from common import (  # noqa: E402
    PROJECTS, ROOT, VERSION, Project, die, ffprobe_dur, loudness,
    output_dir, output_name, project_path,
)

REMOTION = ROOT / "remotion"


def _artifacts(directory: Path) -> str:
    name = output_name(directory)
    out_dir = output_dir(directory)
    legacy_out = directory / "out"
    has = lambda rel: (out_dir / rel).is_file() or (legacy_out != out_dir and (legacy_out / rel).is_file())
    has_cover = (
        (out_dir / f"{name}_cover.png").is_file()
        or (legacy_out != out_dir and (legacy_out / "cover.png").is_file())
        or (legacy_out == out_dir and (out_dir / "cover.png").is_file())
    )
    files = {"时间线": (directory / f"build/timeline.json").is_file(),
             "混音": (directory / "build/mix.wav").is_file(),
             "草稿": has(f"{name}_draft.mp4"),
             "成片": has(f"{name}.mp4"),
             "无字幕": has(f"{name}_clean.mp4"),
             "4K": has(f"{name}_4k.mp4"),
             "封面": has_cover}
    return " · ".join(label for label, exists in files.items() if exists) or "暂无产物"


def cmd_list() -> None:
    for topic in sorted(PROJECTS.iterdir()):
        if not topic.is_dir() or topic.name.startswith(".") or topic.name == "_template":
            continue
        if (topic / "script.md").is_file():
            print(topic.name, _artifacts(topic), sep="  ")
            continue
        versions = [d for d in topic.iterdir() if VERSION.fullmatch(d.name) and (d / "script.md").is_file()]
        if versions:
            print(topic.name)
            for d in sorted(versions, key=lambda path: int(path.name[1:])):
                print(f"  {d.name}  {_artifacts(d)}")


def cmd_brand(uhd: bool = False, force: bool = False) -> None:
    from video_studio.brand import ensure_brand_assets
    print("▶ 品牌片头资产")
    visual, audio, showcase = ensure_brand_assets(uhd=uhd, force=force)
    print(f"✓ 视觉母版：{visual}")
    print(f"✓ 音频母版：{audio}")
    print(f"✓ 独立成片：{showcase}")


def cmd_cover(p: Project) -> None:
    cover = p.dir / "render_cover.py"
    if not cover.is_file():
        die(f"{p.id} 没有 render_cover.py")
    subprocess.run([sys.executable, str(cover)], cwd=p.dir, check=True)


def cmd_new(name: str) -> None:
    dst = project_path(name)
    if dst.relative_to(PROJECTS).parts[0] == "_template":
        die("_template 仅用作模板")
    if dst.exists():
        die(f"{dst} 已经存在")
    template = PROJECTS / "_template"
    ignore = shutil.ignore_patterns("build", "out", "__pycache__", ".DS_Store")
    topic = dst.parent
    if topic != PROJECTS and (topic / "script.md").is_file():
        if dst.name == "v1":
            die(f"{topic} 已有首版，请使用 {topic.name}/v2")
        # No automatic cleanup: an interrupted rename must never delete the original.
        staging = Path(mkdtemp(prefix=f".{topic.name}-", dir=PROJECTS))
        shutil.copytree(template, staging / dst.name, ignore=ignore)
        staging.chmod(topic.stat().st_mode & 0o777)
        topic.rename(staging / "v1")
        moved_out = False
        try:
            old_out = staging / "v1" / "out"
            if old_out.is_dir():
                old_out.rename(staging / "out")
                moved_out = True
            staging.rename(topic)
        except OSError:
            if not topic.exists():
                if moved_out and (staging / "out").is_dir():
                    (staging / "out").rename(staging / "v1" / "out")
                (staging / "v1").rename(topic)
            else:
                print(f"原项目保留在 {staging / 'v1'}", file=sys.stderr)
            raise
        print(f"首版已移至 {topic / 'v1'}（共用输出目录：{topic / 'out'}）")
    else:
        shutil.copytree(template, dst, ignore=ignore)
    name = dst.relative_to(PROJECTS).as_posix()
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
            die(f"缺少 Manim 片段 {c['src']}，先运行 ./studio manim {p.id}")
    if not p.path("mix.wav").exists():
        die(f"缺少 mix.wav，先运行 ./studio mix {p.id}")
    return str(p.path("timeline.json"))


def cmd_render(p: Project, draft: bool, uhd: bool = False) -> None:
    props = _props(p)
    composer = p.script.meta.get("composer")
    if composer and not draft and (not uhd or p.script.meta.get("composer_4k") == "true"):
        if composer not in ("compose.py", "compose_final.py") or not (p.dir / composer).is_file():
            die(f"无效的项目合成脚本 {composer}")
        # Project caches only check file existence, so rebuild overlays and clean video.
        cmd = [sys.executable, str(p.dir / composer), "--force"]
        if uhd:
            cmd.append("--4k")
        subprocess.run(cmd, cwd=p.dir, check=True)
        return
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
    ok = lambda b: "✓" if b else "✗"
    gx = ROOT / ".venv" / "bin" / "manimgx"
    print(f"{ok(shutil.which('ffmpeg'))} ffmpeg")
    print(f"{ok(shutil.which('node'))} node {subprocess.run(['node', '-v'], capture_output=True, text=True).stdout.strip() if shutil.which('node') else ''}")
    print(f"{ok(gx.exists())} ManimGX {subprocess.run([str(gx), '--version'], capture_output=True, text=True).stdout.strip() if gx.exists() else '（运行 uv sync）'}")
    print(f"{ok((REMOTION / 'node_modules').exists())} Remotion 依赖（remotion/node_modules）")
    ce = os.environ.get("MANIM_CE", "/opt/anaconda3/bin/manim")
    print(f"{ok(os.path.exists(ce))} ManimCE 兜底（{ce}）")
    print(f"{ok(os.environ.get('MINIMAX_API_KEY'))} MINIMAX_API_KEY（{'已读取：环境变量' if os.environ.get('MINIMAX_API_KEY') else '未设置：请配置环境变量；没有也能用 voice: edge'}）")


def main() -> None:
    if sys.argv[1:2] == ["sfx"]:
        import sound_search
        return sound_search.main(sys.argv[2:])
    if sys.argv[1:2] == ["api"]:
        return cmd_api(sys.argv[2:])
    ap = argparse.ArgumentParser(prog="studio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["verify", "list", "brand", "cover", "new", "voice", "inspect", "manim", "mix", "render", "preview", "all", "api", "check"])
    ap.add_argument("project", nargs="?")
    ap.add_argument("--force", action="store_true", help="不管有没有改动都重新生成")
    ap.add_argument("--edge", action="store_true", help="这次用 edge-tts 免费配音")
    ap.add_argument("--ce", action="store_true", help="Manim 全部改用 ManimCE 渲染")
    ap.add_argument("--scene", help="只渲染或检查这个 Manim 场景")
    ap.add_argument("--draft", action="store_true", help="草稿：Manim 720p / 成片半分辨率，更快")
    ap.add_argument("--4k", dest="uhd", action="store_true", help="4K 超清：Manim 与成片均按 3840x2160 渲染")
    ap.add_argument("-j", "--jobs", type=int, default=1, help="并发渲染 Manim 片段数量")
    a = ap.parse_args()
    if a.cmd == "list":
        return cmd_list()
    if a.cmd == "brand":
        return cmd_brand(uhd=a.uhd, force=a.force)
    if a.cmd == "check":
        return cmd_check()
    if not a.project:
        die("请给出项目名，例如 ./studio all 2026-10-25-geometric-series-demo")
    if a.cmd == "new":
        return cmd_new(a.project)
    if a.cmd == "verify":
        from verify_timeline import verify
        return verify(project_path(a.project))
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
    if a.cmd == "cover" or (a.cmd == "all" and not a.draft and (p.dir / "render_cover.py").is_file()):
        cmd_cover(p)
    if a.cmd == "preview":
        cmd_preview(p)


if __name__ == "__main__":
    main()
