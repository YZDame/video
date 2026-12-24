"""公共工具：路径、.env 读取、script.md 解析、ffmpeg 小工具。"""
from __future__ import annotations

import hashlib
import json
import os
import re
import math
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # ~/Documents/video
PROJECTS = ROOT / "projects"
FPS = 30
WIDTH, HEIGHT = 1920, 1080

# ---------- 默认配音参数（script.md 头部可以覆盖） ----------
DEFAULTS = {
    "title": "",
    "voice": "minimax",                      # minimax / edge
    "minimax_voice": "Chinese (Mandarin)_Gentleman",   # 温润男声
    "minimax_model": "speech-2.8-hd",
    "edge_voice": "zh-CN-XiaoxiaoNeural",
    "speed": "1.03",
    "gap": "0.6",          # 段与段之间的停顿（秒）
    "lead": "0.4",         # 片头第一句话之前的留白（秒）
    "tail": "1.2",         # 最后一句话之后的留白（秒）
    "bgm": "auto",         # auto=自动合成柔和铺底；none=不要；也可以写 assets 里的文件名
    "bgm_db": "-21",       # 背景音乐音量（相对人声，dB）
    "caption": "karaoke",  # karaoke=逐字点亮 / plain=整句 / none=不要字幕
    "lufs": "-15",         # 成片响度
    "engine": "gx",        # gx=ManimGX（默认）/ ce=ManimCE 兜底
    "theme": "light",      # light=奶油浅底 / dark=Flexoki深底 / 3b1b=纯黑3Blue1Brown风格
    "chapter_bar": "auto", # auto=3b1b且含@chapter时开启 / true / false
}


def load_env() -> None:
    """读取 ~/Documents/video/.env（KEY=VALUE），不覆盖已有环境变量。"""
    p = ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        if v:
            os.environ.setdefault(k.strip(), v)


def die(msg: str) -> None:
    print(f"\n✗ {msg}", file=sys.stderr)
    sys.exit(1)


def sha(*parts: object) -> str:
    return hashlib.sha1(json.dumps(parts, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], text=True
    )
    return float(out.strip())


def loudness(path: Path, target: float = -16) -> dict:
    """ffmpeg loudnorm 测量（input_i = 整体响度 LUFS，input_tp = 真峰值 dBTP）。"""
    af = f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", af, "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"): r.rindex("}") + 1])


def run(cmd: list[str], **kw) -> None:
    subprocess.run([str(c) for c in cmd], check=True, **kw)


# ---------- script.md 解析 ----------
PUNCT = set("，。？！；：、,.?!;:…—“”‘’\"'（）()《》「」 \t·-")


@dataclass
class Line:
    spoken: str      # 送去配音的文字（读法）
    display: str     # 屏幕字幕上显示的文字


@dataclass
class Section:
    id: str
    title: str = ""
    lines: list[Line] = field(default_factory=list)
    manim: str | None = None          # @manim 场景类名
    manim_engine: str | None = None   # @manim 场景类名 ce  → 这个场景改用 ManimCE
    remotion: str | None = None       # @remotion 自定义组件名
    card: tuple[str, str] | None = None   # @card 主标题 | 副标题
    hold: float | None = None         # @hold 秒（无配音段落的时长，或最短时长）
    pause: float | None = None        # @pause 秒（本段之后的停顿）
    chapter: str | None = None        # @chapter 章节进度条标题
    marks: dict[str, int] = field(default_factory=dict)
    sfx: list[tuple[str, float, str | None]] = field(default_factory=list)

    @property
    def spoken(self) -> str:
        return "".join(l.spoken for l in self.lines)


@dataclass
class Script:
    meta: dict
    sections: list[Section]

    def get(self, k: str) -> str:
        return self.meta.get(k, DEFAULTS[k])

    def f(self, k: str) -> float:
        return float(self.get(k))


def parse_script(path: Path) -> Script:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    meta: dict = {}
    body = text
    m = re.match(r"\s*---\n(.*?)\n---\n", text, flags=re.S)
    if m:
        body = text[m.end():]
        for ln in m.group(1).splitlines():
            ln = ln.split("#", 1)[0].strip()
            if ":" in ln:
                k, v = ln.split(":", 1)
                meta[k.strip()] = v.strip()
    secs: list[Section] = []
    marks = set()
    for raw in body.splitlines():
        ln = raw.strip()
        if not ln or ln.startswith(">") or (ln.startswith("#") and not ln.startswith("## ")):
            continue  # 空行、> 备注、# 一级标题都忽略
        if ln.startswith("## "):
            head = ln[3:].strip().split(None, 1)
            secs.append(Section(id=head[0], title=head[1] if len(head) > 1 else ""))
            continue
        if not secs:
            die(f"{path.name}: 第一段之前出现了正文，请先写 “## s1 标题”：{ln}")
        s = secs[-1]
        if ln.startswith("@"):
            cmd, _, arg = ln[1:].partition(" ")
            arg = arg.strip()
            if cmd == "manim":
                parts = arg.split()
                s.manim = parts[0]
                s.manim_engine = parts[1] if len(parts) > 1 else None
            elif cmd == "remotion":
                s.remotion = arg
            elif cmd == "card":
                a, _, b = arg.partition("|")
                s.card = (a.strip(), b.strip())
            elif cmd == "hold":
                s.hold = float(arg)
            elif cmd == "pause":
                s.pause = float(arg)
            elif cmd == "chapter":
                s.chapter = arg
            elif cmd == "mark":
                if not re.fullmatch(r"[\w-]+", arg) or arg in marks:
                    die(f"{s.id}: 标记名无效或重复 {arg!r}")
                marks.add(arg)
                s.marks[arg] = len(s.lines)
            elif cmd == "sfx":
                parts = arg.split()
                anchor = None
                if parts and parts[-1].startswith("at="):
                    anchor = parts.pop()[3:]
                if len(parts) not in (1, 2) or anchor == "":
                    die(f"{s.id}: 用法 @sfx 名称 [秒] [at=标记]")
                try:
                    offset = float(parts[1]) if len(parts) == 2 else 0.0
                except ValueError:
                    die(f"{s.id}: 音效偏移无效 {arg}")
                if not math.isfinite(offset):
                    die(f"{s.id}: 音效偏移必须为有限数")
                s.sfx.append((parts[0], offset, anchor))
            else:
                die(f"不认识的指令 @{cmd}（可用：@manim @remotion @card @hold @pause @chapter @mark @sfx）")
            continue
        if " || " in ln:
            sp, dp = ln.split(" || ", 1)
            s.lines.append(Line(sp.strip(), dp.strip()))
        else:
            s.lines.append(Line(ln, ln))
    ids = [s.id for s in secs]
    if len(ids) != len(set(ids)):
        die("段落 id 有重复：" + ", ".join(ids))
    for s in secs:
        for key, i in s.marks.items():
            if i >= len(s.lines):
                die(f"{s.id}: 标记 {key} 后缺少口播")
        for _, _, anchor in s.sfx:
            if anchor is not None and anchor not in s.marks:
                die(f"{s.id}: 本段没有标记 {anchor}")
    return Script(meta, secs)


VERSION = re.compile(r"v[1-9][0-9]*")


def project_path(name: str) -> Path:
    """Resolve topic/vN and legacy topic-vN. A bare topic keeps selecting the first edition."""
    topic, sep, version = name.rstrip("/").partition("/")
    if not sep:
        prefix, _, suffix = topic.rpartition("-")
        if prefix and VERSION.fullmatch(suffix):
            topic, version = prefix, suffix
    if not topic or topic.startswith(".") or (version and not VERSION.fullmatch(version)):
        die(f"无效项目名 {name!r}，请使用 项目名 或 项目名/v2")
    base = PROJECTS / topic
    if not version and (base / "v1" / "script.md").is_file():
        version = "v1"
    return base / version if version else base


def output_name(directory: Path) -> str:
    """Keep flat filenames for timelines, MP4 and SRT, independent of the folder layout."""
    if directory.parent == PROJECTS:
        return directory.name
    topic = directory.parent.name
    return topic if directory.name == "v1" else f"{topic}-{directory.name}"


class Project:
    def __init__(self, name: str):
        self.dir = project_path(name)
        self.name = output_name(self.dir)
        self.id = self.dir.relative_to(PROJECTS).as_posix()
        if not (self.dir / "script.md").exists():
            die(f"找不到 {self.dir}/script.md（先运行 ./studio new {name}）")
        self.build = self.dir / "build"
        self.out = self.dir / "out"
        for d in (self.build / "tts", self.build / "audio", self.build / "clips", self.build / "manim", self.out):
            d.mkdir(parents=True, exist_ok=True)
        self.script = parse_script(self.dir / "script.md")

    def path(self, *p: str) -> Path:
        return self.build.joinpath(*p)

    def load(self, name: str):
        return json.loads(self.path(name).read_text(encoding="utf-8"))

    def save(self, name: str, obj) -> None:
        self.path(name).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
