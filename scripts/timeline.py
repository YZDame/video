"""响度归一 + 排时间线 + 生成字幕。

输入：build/tts/*.mp3 + *.json（逐字时间戳）
输出：build/audio/<段id>.wav（-16 LUFS）、build/timeline.json（给 Remotion 和 Manim 用）、
      build/captions.srt 和 out/<项目名>.srt（上传 B 站 / YouTube 用）
"""
from __future__ import annotations

import difflib
import json

from common import FPS, HEIGHT, PUNCT, WIDTH, Project, die, ffprobe_dur, loudness, run

MAX_CUE = 22   # 一条字幕最多多少字（超过就在标点处拆开）


def normalize(p: Project) -> None:
    for s in p.script.sections:
        src, dst = p.path("tts", f"{s.id}.mp3"), p.path("audio", f"{s.id}.wav")
        if not s.lines:
            dst.unlink(missing_ok=True)
            continue
        if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
            continue
        j = loudness(src)
        f = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
             f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f + ",aresample=48000", "-ar", "48000", "-ac", "1", dst])
        print(f"  {s.id}: 响度 {j['input_i']} → -16 LUFS")


def _fr(t: float) -> float:
    return round(round(t * FPS) / FPS, 4)


def _span(chars: list, a: int, b: int, text: str):
    """字下标区间 [a,b) 的开始、结束时间（跳过标点）。"""
    sel = [c for c in chars if c[0] < b and c[1] > a and not all(ch in PUNCT for ch in text[max(c[0], a):min(c[1], b)])]
    return (min(c[2] for c in sel), max(c[3] for c in sel)) if sel else None


def _clauses(line: str) -> list[tuple[int, int]]:
    parts, a = [], 0
    for i, ch in enumerate(line):
        if ch in "，。？！；：,?!;" or i == len(line) - 1:
            parts.append((a, i + 1))
            a = i + 1
    return parts


def _cue_pieces(spoken: str, display: str):
    """把一句话拆成若干条字幕，返回 [((读法起,止), (字幕起,止)), ...]。
    按标点分句后贪心合并，每条字幕不超过 MAX_CUE 字；读法和字幕分句数不同时整句一条。"""
    cs, cd = _clauses(spoken), _clauses(display)
    if len(display) <= MAX_CUE or len(cs) != len(cd):
        return [((0, len(spoken)), (0, len(display)))]
    groups: list[list[int]] = []
    for i, (a, b) in enumerate(cd):
        if groups and b - cd[groups[-1][0]][0] <= MAX_CUE:
            groups[-1].append(i)
        else:
            groups.append([i])
    return [((cs[g[0]][0], cs[g[-1]][1]), (cd[g[0]][0], cd[g[-1]][1])) for g in groups]


def _align_karaoke_times(
    spoken_slice: str,
    disp_s: str,
    chars: list,
    full_text: str,
    base_idx: int,
    sec_start: float,
    span_start: float,
    span_end: float,
) -> list[float] | None:
    """对齐口播字符时间戳到字幕显示字符串，兼容 `读法 || 字幕` 写法。"""
    if not disp_s or not chars:
        return None

    def char_start(gi: int) -> float | None:
        hit = [c for c in chars if c[0] <= gi < c[1]]
        return (sec_start + hit[0][2]) if hit else None

    if spoken_slice.startswith(disp_s):
        ktimes, last = [], sec_start + span_start
        for k, ch in enumerate(disp_s):
            t_hit = char_start(base_idx + k)
            if t_hit is not None and ch not in PUNCT:
                last = max(last, t_hit)
            ktimes.append(round(last, 3))
        return ktimes

    ktimes = []
    last = sec_start + span_start
    total_end = sec_start + span_end
    opcodes = difflib.SequenceMatcher(None, spoken_slice, disp_s).get_opcodes()
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "delete":
            continue
        if tag == "equal":
            for offset in range(j2 - j1):
                ch = disp_s[j1 + offset]
                t_hit = char_start(base_idx + i1 + offset)
                if t_hit is not None and ch not in PUNCT:
                    last = max(last, t_hit)
                ktimes.append(round(last, 3))
        else:
            count = j2 - j1
            sp_seg = _span(chars, base_idx + i1, base_idx + i2, full_text) if i2 > i1 else None
            seg_start = max(last, sec_start + sp_seg[0]) if sp_seg else last
            if sp_seg:
                seg_end = max(seg_start, sec_start + sp_seg[1])
            else:
                nxt_t = char_start(base_idx + i2)
                seg_end = max(seg_start, nxt_t if nxt_t is not None else total_end)
            for offset in range(count):
                t_cur = seg_start + (seg_end - seg_start) * (offset / max(1, count))
                last = max(last, t_cur)
                ktimes.append(round(last, 3))
    return ktimes if len(ktimes) == len(disp_s) else None


def sound_events(section, start, duration, marks):
    events = []
    for name, offset, anchor in section.sfx:
        base = start if anchor is None else marks[anchor]
        at = round(base + offset, 3)
        event = {"name": name, "at": at}
        if anchor is not None:
            if not round(start, 3) <= at < round(start + duration, 3):
                die(f"{section.id}: {name} 超出标记 {anchor} 所在段落")
            event["mark"] = anchor
        events.append(event)
    return events


def build_timeline(p: Project) -> dict:
    sc = p.script
    gap, lead, tail = sc.f("gap"), sc.f("lead"), sc.f("tail")
    t = lead
    secs, cues = [], []
    for s in sc.sections:
        chars, text = [], s.spoken
        if s.lines:
            chars = json.loads(p.path("tts", f"{s.id}.json").read_text())["chars"]
            dur = ffprobe_dur(p.path("audio", f"{s.id}.wav"))
            if s.hold:
                dur = max(dur, s.hold)
        else:
            dur = s.hold or (2.5 if s.card else 2.0)
        start = t
        lines, off = [], 0
        for ln in s.lines:
            a, b = off, off + len(ln.spoken)
            off = b
            sp = _span(chars, a, b, text)
            if sp is None and len(lines) in s.marks.values():
                die(f"{s.id}: 第 {len(lines)+1} 行缺少标记所需的语音时间戳")
            sp = sp or (0, dur)
            lines.append({"text": ln.display, "start": round(start + sp[0], 3), "end": round(start + sp[1], 3)})
            # 字幕：长句在标点处拆开；读法和显示一致时还能逐字点亮
            for (ca, cb), (da, db) in _cue_pieces(ln.spoken, ln.display):
                span = _span(chars, a + ca, a + cb, text)
                if not span:
                    continue
                disp_s = ln.display[da:db].rstrip("，。、；：,.;: ")
                ktimes = _align_karaoke_times(
                    ln.spoken[ca:cb],
                    disp_s,
                    chars,
                    text,
                    a + ca,
                    start,
                    span[0],
                    span[1],
                )
                cues.append({"text": disp_s, "start": round(start + span[0], 3), "end": round(start + span[1], 3),
                             "chars": ktimes, "sec": s.id})
        marks = {key: lines[i]["start"] for key, i in s.marks.items()}
        secs.append({"id": s.id, "title": s.title, "start": round(start, 3), "dur": round(dur, 3),
                     "kind": "manim" if s.manim else "card" if s.card else "remotion" if s.remotion else "bullets",
                     "manim": s.manim, "engine": s.manim_engine, "remotion": s.remotion,
                     "chapter": s.chapter,
                     "card": {"main": s.card[0], "sub": s.card[1]} if s.card else None,
                     "lines": lines, "sfx": sound_events(s, start, dur, marks),
                     **({"marks": marks} if marks else {}),
                     "audio": f"audio/{s.id}.wav" if s.lines else None})
        t = start + dur + (s.pause if s.pause is not None else gap)
    total = _fr(secs[-1]["start"] + secs[-1]["dur"] + tail)
    # 画面切换放在两段之间停顿的正中间
    for i, s in enumerate(secs):
        s["vstart"] = 0.0 if i == 0 else _fr((secs[i - 1]["start"] + secs[i - 1]["dur"] + s["start"]) / 2)
    for i, s in enumerate(secs):
        s["vend"] = total if i == len(secs) - 1 else secs[i + 1]["vstart"]
    # 字幕收尾：多停留一会儿，但不和下一条重叠
    for i, c in enumerate(cues):
        nxt = cues[i + 1]["start"] if i + 1 < len(cues) else total
        c["end"] = round(min(c["end"] + 0.35, nxt - 0.03), 3)
    # 连续使用同一个 @manim 场景的段落合成一个片段
    clips = []
    for s in secs:
        if not s["manim"]:
            continue
        if clips and clips[-1]["scene"] == s["manim"] and clips[-1]["sections"][-1] == secs[secs.index(s) - 1]["id"]:
            clips[-1]["sections"].append(s["id"])
            clips[-1]["end"] = s["vend"]
        else:
            clips.append({"scene": s["manim"], "engine": s["engine"], "sections": [s["id"]], "start": s["vstart"], "end": s["vend"]})
    for c in clips:
        c["dur"] = round(c["end"] - c["start"], 4)
        c["src"] = f"clips/{c['scene']}.mp4"
    # 构建底部章节进度条（基于 @chapter 标记）
    chapters = []
    chap_starts = [(i, s) for i, s in enumerate(secs) if s.get("chapter")]
    if chap_starts:
        content_end = secs[-2]["vend"] if (len(secs) >= 2 and secs[-1]["kind"] == "card") else total
        for idx, (si, sec) in enumerate(chap_starts):
            ch_end = chap_starts[idx + 1][1]["vstart"] if idx + 1 < len(chap_starts) else content_end
            chapters.append({"title": sec["chapter"], "start": sec["vstart"], "end": round(ch_end, 4)})
    cb_setting = sc.get("chapter_bar")
    chapter_bar = (cb_setting == "true") or (cb_setting == "auto" and sc.get("theme") == "3b1b" and len(chapters) > 0)
    tl = {"name": p.name, "title": sc.get("title") or p.name, "fps": FPS, "width": WIDTH, "height": HEIGHT,
          "total": total, "total_frames": int(round(total * FPS)), "caption": sc.get("caption"),
          "theme": sc.get("theme"), "chapter_bar": chapter_bar, "chapters": chapters,
          "audio": "mix.wav", "sections": secs, "clips": clips, "captions": cues}
    p.save("timeline.json", tl)
    srt = _srt(cues)
    p.path("captions.srt").write_text(srt, encoding="utf-8")
    (p.out / f"{p.name}.srt").write_text(srt, encoding="utf-8")
    print(f"  时间线：{len(secs)} 段，{len(cues)} 条字幕，{len(clips)} 个 Manim 片段，总长 {total:.2f}s")
    return tl


def _srt(cues: list) -> str:
    def ts(x: float) -> str:
        ms = int(round(x * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    return "".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n\n" for i, c in enumerate(cues, 1))
