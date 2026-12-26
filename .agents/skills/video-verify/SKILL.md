---
name: video-verify
description: Verify a local video studio project after script, timeline, sound or animation edits. Use for timing regressions and pre-export review.
---

Run from the repository root with the exact project ID including /vN.

1. Run `./studio verify <id>` on the existing build. If missing or stale, report it. Regenerate with `./studio voice <id>` only within the authorized production task because changed narration can use paid TTS.
2. For each warning, locate the section in script.md and compare build/timeline.json line starts with sfx times. Check the action in scenes.py and build/manim/<scene>.timing.json. Section events use absolute time, scene marks use clip-relative time. A deliberate layered sound can stay at the section start.
3. For a timing change, record before/after event times, check neighboring lines, run `python3 -m unittest discover -s tests` and repeat verify. For visual changes follow AGENTS.md storyboard checks.
4. When a rendered deliverable exists, review affected transitions with sound, accounting for any intro offset. Check the final export and subtitles per AGENTS.md. State what was seen, heard, tested, or skipped separately. A clean timeline does not establish perceptual sync.
