"""Local adapter for the public vibe-motion/sound Freesound search."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from common import ROOT

HOME = ROOT / ".sound"
SCRIPT = HOME / "sfx.py"
REV = "5cedc7e0fd0f2021221198184c778c50d5228fdd"
SHA = "b487b981fcabd0c35e6ce2c8894d732a64894909370c418d095377637b986ca4"


def install():
    HOME.mkdir(exist_ok=True)
    if not SCRIPT.exists():
        url = f"https://raw.githubusercontent.com/vibe-motion/sound/{REV}/scripts/sfx.py"
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != SHA:
            raise SystemExit("Sound 脚本校验失败")
        SCRIPT.write_bytes(data)
    if hashlib.sha256(SCRIPT.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Sound 脚本与锁定版本不符")


def import_effect(key):
    if not re.fullmatch(r"fs:[0-9]+", key):
        raise SystemExit("请输入 fs:数字")
    index = HOME / ".cache/sfx-sources/index.json"
    row = json.loads(index.read_text()).get(key) if index.exists() else None
    if not row or row.get("license") != "CC0":
        raise SystemExit("请先搜索并确认 CC0 许可")
    sid = key[3:]
    if not re.fullmatch(r"https://(?:cdn\.)?freesound.org/previews/\d+/" + sid + r"_[\w-]+\.mp3", row["url"]):
        raise SystemExit("音效预览链接与编号不匹配")
    dest = ROOT / "assets/sfx" / f"fs_{sid}.mp3"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=HOME) as tmp:
        with urllib.request.urlopen(urllib.request.Request(row["url"], headers={"User-Agent":"Studio SFX"}), timeout=60) as response:
            data = response.read(10000001)
        if len(data) > 10000000:
            raise SystemExit("超出短音效大小限制 10 MB")
        clip = Path(tmp) / dest.name
        clip.write_bytes(data)
        codec = subprocess.check_output(["ffprobe", "-v","error","-f","mp3","-select_streams","a:0","-show_entries","stream=codec_name","-of","json",clip], text=True)
        if not any(s.get("codec_name") == "mp3" for s in json.loads(codec).get("streams", [])):
            raise SystemExit("无效音效")
        digest = hashlib.sha256(data).hexdigest()
        if dest.exists() and dest.read_bytes() != data:
            raise SystemExit("已有同名不同内容的音效，保留原文件")
        row.update(source=f"https://freesound.org/s/{sid}/", sha256=digest)
        meta = Path(tmp) / "source.json"
        meta.write_text(json.dumps(row, ensure_ascii=False, indent=2))
        meta.replace(dest.with_suffix(".json"))
        clip.replace(dest)
    print(f"{dest}\n@sfx {dest.stem} 0.35")


def main(argv):
    ap = argparse.ArgumentParser(prog="studio sfx", description="Freesound CC0 非音乐音效")
    commands = ap.add_subparsers(required=True, dest="cmd")
    search = commands.add_parser("search")
    search.add_argument("query")
    search.add_argument("-n", type=int, default=8)
    search.add_argument("--sort", choices=["relevance","downloads","rating","short"], default="relevance")
    commands.add_parser("get").add_argument("key")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "get":
            return import_effect(args.key)
        install()
        subprocess.run([sys.executable, SCRIPT, "freesound", args.query, "--license", "cc0",
                        "--urls", "-n", str(args.n), "--sort", args.sort],
                       env=dict(os.environ, HOME=str(HOME)), check=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        ap.error(str(exc))
