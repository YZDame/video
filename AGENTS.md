# Agent Guidelines — Local Video Studio (`~/Documents/video`)

This workspace produces mathematical and technical explainer videos by combining **ManimGX** (default Rust+GPU renderer), **ManimCE** (fallback), **Remotion** (title cards, bullet slides, karaoke captions, paper grain, composition), and **MiniMax TTS / edge-tts** (voiceover with word-level timestamps).

---

## 1. Directory Layout & Skills

- `studio` / `scripts/studio.py`: Single CLI entry point (`./studio <cmd> ...`).
- `manim_scenes/studio_style.py`: Shared visual tokens (`BG`, `PAPER`, `INK`, `CORAL`, `TERRA`, `TEAL`, `SAGE`, `BERRY`, `GOLD`, `SAFE_BOTTOM = -2.6`), helpers (`T()`, `M()`), and `TimedScene`.
- `remotion/`: Composition (`Explainer`), shared theme (`src/theme.ts`), and custom React sections (`src/custom/index.tsx`, registered in `CUSTOM`).
- `projects/<id>/` holds a video's source, including `script.md` and `scenes.py`. Use `projects/_template/` for scaffolding.
- `.agents/skills/`:
  - `manim-animator`: Read `SKILL.md` and its `references/` before designing and coding Manim scenes.
  - `math-plotter`: Read `SKILL.md` when generating high-DPI static Matplotlib figures to embed or use in slides.

---

## 2. Project Names and Git

- Name each video directory `YYYY-MM-DD-short-topic`, using the date work began in the local timezone and a short lowercase ASCII slug separated by hyphens. For example, `2026-11-18-missing-998`. Pass the full directory name to `./studio`.
- Keep ordinary revisions in Git history. When multiple versions need to be independently renderable, keep the original date and slug, and append `-v2`, `-v3`, and so on. Keep `_template` as the fixed scaffold name.
- Commit the source needed to rebuild the project, including scripts, scene code, dependency lockfiles, and small reusable assets with permission to redistribute them. Keep generated narration, render caches, mixed audio, subtitles, and finished videos in the ignored `build/` and `out/` directories. Store large original footage or recordings separately and document how to obtain required inputs.
- Keep credentials and local environment files out of Git. Use `.env.example` to document environment variables with empty values or safe placeholders. Before pushing, review the staged files for media, credentials, and private material.

---

## 3. Standard Production Pipeline (`./studio`)

Run commands from the workspace root (`./studio` automatically uses `.venv/bin/python`):

```bash
./studio new <project>              # 1. Scaffold projects/<project>/ from _template
# 2. Edit projects/<project>/script.md
./studio voice <project>            # 3. Synthesize TTS + -16 LUFS normalize + build timeline.json & .srt
# 4. Edit projects/<project>/scenes.py
./studio inspect <project>          # 5. Fast (~1s) ManimGX layout check & storyboard PNGs
./studio manim <project> --draft    # 6. Render 720p Manim clips (omit --draft for 1080p)
./studio mix <project>              # 7. Mix voice + ducked BGM + SFX (-15 LUFS -> build/mix.wav)
./studio render <project> [--draft] # 8. Remotion composite -> out/<project>.mp4 + .srt
./studio all <project>              # Run voice -> manim -> mix -> render (skips unchanged steps)
./studio preview <project>          # Open Remotion Studio in browser (requires mix)
./studio api <query_or_symbol>      # Query ManimGX / ManimCE / Matplotlib API catalog (--engine gx|ce|matplotlib)
./studio check                      # Verify ffmpeg, node, manimgx, remotion, manimce, MINIMAX_API_KEY
```

---

## 4. Authoring Contract (`script.md` & `scenes.py`)

### `script.md` Syntax
- Frontmatter keys: `title`, `voice` (`minimax` | `edge`), `speed` (`1.03`), `bgm` (`auto` | `none` | filename), `caption` (`karaoke` | `plain` | `none`), `gap`, `lufs`, `engine` (`gx` | `ce`).
- Sections start with `## <id> <title>` (unique ASCII alphanumeric IDs like `card`, `s1`, `s2`).
- Visual directive (at most one per section; defaults to bullet slide if omitted):
  - `@manim <SceneName>` (or `@manim <SceneName> ce` to force ManimCE fallback on that scene). Consecutive sections sharing the same `@manim <SceneName>` merge into **one continuous clip**.
  - `@card <Main Title> | <Subtitle>`
  - `@remotion <CustomComponentName>` (must exist in `remotion/src/custom/index.tsx` `CUSTOM`)
- Timing/audio directives: `@hold <sec>`, `@pause <sec>`, `@sfx <pop|whoosh|chime|click> [offset_sec]`.
- Spoken vs. display split: write `读法 || 字幕` (e.g., `二分之一 || 1/2`). TTS speaks the left side; captions show the right side while preserving `difflib`-aligned karaoke timing.

### `scenes.py` (`TimedScene`) Rules
- Always start with `from studio_style import *` and subclass `TimedScene`.
- Sync animations directly to audio timestamps:
  - `self.line(i)` (`0..N-1`, strict bounds check), `self.section(id)`
  - `self.play_line(i, *anims, frac=0.9, lag=0.0)`
  - `self.wait_until(t)`, `self.play_until(t, *anims)`
  - **Always end `construct()` with `self.finish()`** to pad to `self.clip_len` and run the `SAFE_BOTTOM` check.
- **Visual Safe Area**: Keep all primary geometry, labels, and formulas strictly above `y > SAFE_BOTTOM` (`-2.6`) so Remotion's bottom caption pill never covers content.
- **Theme Consistency**: Use `BG` (`#F5F0E8`), `INK` (`#141413`), `CORAL`, `TERRA`, `TEAL`, `SAGE`, `GOLD`, `T(...)`, and `M(...)` so Manim clips blend seamlessly into Remotion with zero visible borders.

---

## 5. Verification Before Finishing

1. Run `./studio inspect <project>` and read `projects/<project>/build/clips/<Scene>.storyboard*.png` via `read_file` to visually verify layout, label spacing, and `SAFE_BOTTOM` clearance.
2. Check API signatures via `./studio api ...` instead of guessing methods.
3. For scenes using ManimGX-unsupported features, add `ce` after `@manim <SceneName> ce` rather than rewriting the pipeline.
