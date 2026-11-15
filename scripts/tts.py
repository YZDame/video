"""配音：MiniMax（默认，温润男声）或 edge-tts（免费兜底）。

每段输出 build/tts/<段id>.mp3 和 <段id>.json：
  {"engine", "text", "hash", "chars": [[起始字下标, 结束字下标, 开始秒, 结束秒], ...]}
chars 是逐字时间戳，字幕和 Manim 对时都靠它。文字没改就不会重新请求（省额度）。
"""
from __future__ import annotations

import asyncio
import json
import os
import urllib.request

from common import Project, die, load_env, sha

MINIMAX_URL = "https://api.minimaxi.com/v1/t2a_v2"   # 国内站；api.minimax.io 用不了国内 key


def _post_json(url: str, body: dict, headers: dict, timeout: int = 180) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def tts_minimax(text: str, sc) -> tuple[bytes, list, dict]:
    key = os.environ.get("MINIMAX_API_KEY", "").strip()
    if not key:
        die("没有 MINIMAX_API_KEY：请在 ~/Documents/manim/.env 里填上，或在 script.md 头部写 voice: edge 改用免费配音")
    body = {
        "model": sc.get("minimax_model"),
        "text": text,
        "stream": False,
        "subtitle_enable": True,
        "subtitle_type": "word",          # 逐字时间戳
        "language_boost": "Chinese",
        "voice_setting": {"voice_id": sc.get("minimax_voice"), "speed": sc.f("speed"), "vol": 1, "pitch": 0},
        "audio_setting": {"sample_rate": 44100, "bitrate": 256000, "format": "mp3", "channel": 1},
    }
    j = _post_json(MINIMAX_URL, body, {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    br = j.get("base_resp") or {}
    if br.get("status_code") != 0:
        die(f"MiniMax 返回错误 {br.get('status_code')}: {br.get('status_msg')}")
    audio = bytes.fromhex(j["data"]["audio"])
    with urllib.request.urlopen(j["data"]["subtitle_file"], timeout=60) as r:
        sub = json.loads(r.read().decode())
    chars = []
    for seg in sub:
        for w in seg.get("timestamped_words") or []:
            chars.append([w["word_begin"], w["word_end"], w["time_begin"] / 1000, w["time_end"] / 1000])
    return audio, chars, j.get("extra_info") or {}


def tts_edge(text: str, sc) -> tuple[bytes, list, dict]:
    import edge_tts

    pct = round((sc.f("speed") - 1) * 100)
    comm = edge_tts.Communicate(text, sc.get("edge_voice"), rate=f"{pct:+d}%", boundary="WordBoundary")

    async def go():
        audio, words = bytearray(), []
        async for ch in comm.stream():
            if ch["type"] == "audio":
                audio += ch["data"]
            elif ch["type"] == "WordBoundary":
                words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
        return bytes(audio), words

    audio, words = asyncio.run(go())
    # 词 → 字：按顺序在原文里找到每个词，再把时长平均分给词里的每个字
    chars, cur = [], 0
    for w, t0, t1 in words:
        i = text.find(w, cur)
        if i < 0:
            continue
        n = len(w)
        for k in range(n):
            chars.append([i + k, i + k + 1, t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n])
        cur = i + n
    return audio, chars, {}


def run_tts(p: Project, force: bool = False, voice: str | None = None) -> None:
    load_env()
    sc = p.script
    engine = voice or sc.get("voice")
    if engine not in ("minimax", "edge"):
        die(f"voice 只能是 minimax 或 edge，现在是 {engine}")
    billed = 0
    for s in sc.sections:
        text = s.spoken
        mp3, js = p.path("tts", f"{s.id}.mp3"), p.path("tts", f"{s.id}.json")
        if not text:
            for f in (mp3, js):
                f.unlink(missing_ok=True)
            continue
        vid = sc.get("minimax_voice") if engine == "minimax" else sc.get("edge_voice")
        h = sha(engine, vid, sc.get("minimax_model"), sc.get("speed"), text)
        if not force and js.exists() and mp3.exists() and json.loads(js.read_text())["hash"] == h:
            print(f"  {s.id}: 文字没变，沿用已有配音")
            continue
        fn = tts_minimax if engine == "minimax" else tts_edge
        audio, chars, info = fn(text, sc)
        if not chars:
            die(f"{s.id}: 没拿到逐字时间戳")
        mp3.write_bytes(audio)
        js.write_text(json.dumps({"engine": engine, "voice": vid, "text": text, "hash": h, "chars": chars},
                                 ensure_ascii=False), encoding="utf-8")
        billed += info.get("usage_characters", 0)
        extra = f"，计费 {info.get('usage_characters')} 字符" if info else ""
        print(f"  {s.id}: {engine} 配音完成 {chars[-1][3]:.1f}s{extra}")
    if billed:
        print(f"  本次 MiniMax 共计费 {billed} 字符（中文 1 字 = 2 字符）")
