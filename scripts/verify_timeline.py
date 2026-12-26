"""Read-only checks of generated timeline data against the current script."""
import json
from pathlib import Path

from common import die, parse_script
from timeline import sound_events


def audit(script, tl):
    errors, warnings = [], []
    sections = tl["sections"]
    if not sections or [s["id"] for s in sections] != [s.id for s in script.sections]:
        errors.append("段落与讲稿不符，请重新运行 studio voice")
    count = early = anchored = 0
    for source, section in zip(script.sections, sections):
        sid = source.id
        start, dur = section["start"], section["dur"]
        lines = section["lines"]
        if [x["text"] for x in lines] != [x.display for x in source.lines]:
            errors.append(f"{sid}: 口播显示文本已变化")
            continue
        marks = {k: lines[i]["start"] for k, i in source.marks.items()}
        if marks != section.get("marks", {}):
            errors.append(f"{sid}: 标记与口播时间不一致")
        events = section["sfx"]
        expected = sound_events(source, start, dur, marks)
        if len(events) != len(expected) or any(
            a["name"] != b["name"] or a.get("mark") != b.get("mark")
            or abs(a["at"] - b["at"]) > 0.0011 for a, b in zip(events, expected)
        ):
            errors.append(f"{sid}: 音效与讲稿不一致")
        offsets = []
        for event in events:
            count += 1
            offset = round(event["at"] - start, 3)
            if not 0 <= event["at"] < tl["total"]:
                errors.append(f"{sid}: 音效超出全片范围")
            elif not 0 <= offset < dur:
                warnings.append(f"{sid}: 音效落在本段之外")
            if event.get("mark"):
                anchored += 1
            elif 0 <= offset <= 0.65:
                early += 1
                offsets.append(offset)
        if len(offsets) >= 2:
            warnings.append(f"{sid}: 段首音效密集 {offsets}，请核对动作")
    end = 0
    for i, cue in enumerate(tl["captions"], 1):
        if not end <= cue["start"] < cue["end"] <= tl["total"] or "||" in cue["text"]:
            errors.append(f"字幕 {i}: 时间范围、重叠或分隔符异常")
        end = cue["end"]
    return dict(seconds=tl["total"], sections=len(sections), captions=len(tl["captions"]),
                effects=count, anchored=anchored, unanchored_first_650ms=early,
                errors=errors, warnings=warnings)


def verify(directory: Path):
    try:
        script = parse_script(directory / "script.md")
        tl = json.loads((directory / "build/timeline.json").read_text())
        report = audit(script, tl)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        die(f"无法检查时间线，请检查讲稿并运行 studio voice：{exc}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["errors"]:
        raise SystemExit(1)
