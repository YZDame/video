# Agent Guidelines — Local Video Studio (`~/Documents/video`)

This workspace produces mathematical and technical explainer videos by combining **ManimGX** (default Rust+GPU renderer), **ManimCE** (fallback), **`compose.py`** (final hybrid compositor), **MiniMax TTS / edge-tts** (voiceover with word-level timestamps), and **Remotion** (standby: `--draft`, `./studio preview`, optional legacy/custom components and optional `@card`).

---

## 1. Directory Layout & Skills

- `studio` / `scripts/studio.py`: Single CLI entry point (`./studio <cmd> ...`).
- `manim_scenes/studio_style.py`: Shared visual tokens (`theme: 3b1b` default palette for math teaching videos plus optional/legacy `light` and `dark` palettes, `SAFE_BOTTOM = -2.6`), helpers (`T()`, `TX()`, `M()`, `SERIF_PREAMBLE`), and `TimedScene` / `TimedThreeDScene`.
- `remotion/`: Composition (`Explainer`), shared theme (`src/theme.ts`), and custom React sections (`src/custom/index.tsx`, registered in `CUSTOM`).
- `projects/<id>/` holds a video's source, including `script.md` and `scenes.py`. Use `projects/_template/` for scaffolding.
- `.agents/skills/`:
  - `manim-animator`: Read `SKILL.md` and its `references/` before designing and coding Manim scenes.
  - `math-plotter`: Read `SKILL.md` when generating high-DPI static Matplotlib figures to embed or use in slides.

---

## 2. Project Names and Git

- Name each new video directory `YYYYMMDD-中文标题`, using the date work began in the local timezone without hyphens (e.g. `20261224-三角函数图像变换`) and a concise Chinese title (avoid spaces, special punctuation, and trailing `-vN`). Pass the full project ID to `./studio`. Keep existing historical directories (`YYYY-MM-DD-...`) untouched.
- Keep ordinary revisions in Git history. For independent editions, use `projects/<topic>/v1/`, `v2/`, etc. Each version owns its sources and `build/` directory, while **all editions share `projects/<topic>/out/`** so finished videos, subtitles, and covers sit side by side for comparison (`<topic>.*` for `v1`, `<topic>-v2.*` for `v2`; covers use `<name>_cover.png`). Use `./studio new <topic>/v2` to move a single edition into `v1/` (keeping `out/` at `<topic>/out/`) and scaffold `v2/`. Use `<topic>/vN` as the project ID. A bare topic selects the first edition. Legacy `-vN` aliases and output filenames remain supported. Keep `_template` as the fixed scaffold name.
- Commit the source needed to rebuild the project, including scripts, scene code, dependency lockfiles, and small reusable assets with permission to redistribute them. Keep generated narration, render caches, mixed audio, subtitles, and finished videos in the ignored `build/` and `out/` directories. Store large original footage or recordings separately and document how to obtain required inputs.
- Supply credentials through inherited environment variables (especially `MINIMAX_API_KEY`); do not store API keys or local environment files in Git. Before pushing, review the staged files for media, credentials, and private material.

---

## 3. Standard Production Pipeline (`./studio`)

Run commands from the workspace root (`./studio` automatically uses `.venv/bin/python`). For narration anchors and timeline validation see [docs/video-optimization.md](docs/video-optimization.md):

```bash
./studio list                       # List projects and artifacts on disk
./studio brand [--4k] [--force]     # Build/mux permanent LeyuDame 6.50s brand intro assets (assets/brand/)
./studio cover <project>            # Run the project's render_cover.py
./studio new <project>              # 1. Scaffold projects/<project>/ from _template
# 2. Edit projects/<project>/script.md
./studio voice <project>            # 3. Synthesize TTS + -16 LUFS normalize + build timeline.json & .srt
# 4. Edit projects/<project>/scenes.py
./studio inspect <project>          # 5. Fast (~1s) ManimGX layout check & storyboard PNGs
./studio manim <project> --draft    # 6. Render 720p Manim clips (omit --draft for 1080p)
./studio manim <project> --4k -j 2  #    Render native 4K (3840x2160) Manim clips
./studio mix <project>              # 7. Mix voice + ducked BGM + SFX (-15 LUFS -> build/mix.wav)
./studio render <project> [--draft] # 8. Use configured composer or Remotion (always Remotion for drafts)
./studio render <project> --4k      #    Export 4K (3840x2160) video via compose.py (requires composer_4k: true)
./studio all <project>              # Run voice -> manim -> mix -> render -> optional cover (non-draft)
./studio preview <project>          # Open Remotion Studio in browser (requires mix)
./studio api <query_or_symbol>      # Query ManimGX / ManimCE / Matplotlib API catalog (--engine gx|ce|matplotlib)
./studio verify <project>           # Validate recorded narration cues, subtitles, and sound effects
./studio check                      # Verify ffmpeg, node, manimgx, remotion, manimce, MINIMAX_API_KEY
```

---

## 4. Default Visual Identity (`theme: 3b1b`)

Mathematical teaching videos in this repository use the `2026-12-18-irrational-angle-division/v2` **3Blue1Brown dark visual style** as the default fixed framework. Existing projects using `light` (warm cream `#F5F0E8`) or `dark` (Flexoki `#100F0F`) remain valid as optional/legacy themes (`scripts/common.py` keeps `light` / `karaoke` / `auto` / `brand_intro: "false"` defaults for backwards compatibility, so new teaching videos must declare the `3b1b` frontmatter explicitly).

- **Canvas & Semantic Palette** (`STUDIO_THEME=3b1b`):
  - Pure black canvas: `BG = #000000` (with `PAPER = #111318`, `SAND = #222630` only when a subtle surface is genuinely needed).
  - Classic 3Blue1Brown semantic colors: `BLUE #58C4DD`, `YELLOW #F7D154`, `TEAL #5CD0B3`, `RED #FC6255`, `ORANGE #FF862F`, `GREEN #83C167`, `PURPLE #9A72AC`, `GOLD #F0AC5F`.
  - Neutral typography & geometry: `INK #ECECEC` / `#FFFFFF`, `MUTED #A0A8B8` (`INK2`), `AXIS #555A66` / `#646B7A` (`DIM`).
- **Serif Typography**: `New Computer Modern` + `Songti SC` via `studio_style.py`'s `T()`, `TX()`, and `M()` helpers (which automatically apply `SERIF_PREAMBLE` in `3b1b` mode with `ENGINE=gx`).
- **Clean Floating Typography**: Zero rounded-rectangle boxes around text or formulas; let text and equations float cleanly over the black canvas.
- **No Top-Left Chapter Tags**: Do not draw top-left chapter badges inside scenes. Instead, use the full-width YouTube-style bottom chapter ribbon bar (`chapter_bar: true` + `@chapter <章节名>`), rendered by `compose.py` (`48px` tall at 1080p, `96px` at 4K; unplayed track `#2A2F3A`, played sweep `#1D4B63`).
- **Plain Borderless Serif Captions**: Use `caption: plain` rendered as borderless serif text with a soft black drop-shadow (no opaque box, no typewriter/karaoke animation), positioned just above the bottom chapter bar (`CAP_Y = 916` at 1080p, `1832` at 4K). Keep all Manim visuals strictly above `y > SAFE_BOTTOM` (`-2.6`; recommended `-2.5`).

---

## 5. Authoring Contract (`script.md`, `scenes.py` & Compositor)

### Standard Teaching-Video `script.md` Frontmatter & Structure

New mathematical teaching videos start with this standard frontmatter:

```yaml
---
title: <视频标题>
composer: compose.py
composer_4k: true
brand_intro: true
voice: minimax
speed: 1.02
theme: 3b1b
caption: plain
chapter_bar: true
bgm: auto
bgm_db: -25
gap: 0.55
lead: 0.5
tail: 1.8
engine: gx
---
```

- **Required Section Skeleton** (supported by `scripts/video_studio/composition.py`'s `partition_segments`):
  - **No default `@card` title cards**: With the 6.50s `LeyuDame` brand intro already opening the video, Remotion is kept as standby (`--draft`, `./studio preview`, optional legacy/custom components). Start directly with `@manim <SceneName>` and `@chapter <标题>` sections (consecutive sections sharing the same `<SceneName>` merge into one continuous clip).
  - Optional `## open ...` / `## close ...` `@card <Main Title> | <Subtitle>` (with `@hold <sec>`) are still supported when explicitly desired; `partition_segments()` only invokes Remotion for `open`/`close` sections whose `kind` is `"card"`.
- Optional legacy keys & directives:
  - `composer: compose.py` or `composer: compose_final.py` selects the project script for full HD exports (must accept `--force`; set `composer_4k: true` only when it also accepts `--4k`). Reuse helpers in `scripts/video_studio/`.
  - Other frontmatter keys: `brand_intro` (`true` | `false`; defaults to `false` in `scripts/common.py`), `voice` (`minimax` | `edge`), `theme` (`3b1b` | `light` | `dark`), `caption` (`plain` | `karaoke` | `none`), `chapter_bar` (`true` | `false` | `auto`), `bgm` (`auto` | `none` | filename), `lufs` (default `-15`), `engine` (`gx` | `ce`).
  - Sections start with `## <id> <title>` (unique ASCII alphanumeric IDs like `open`, `ch1_hook`, `close`).
  - Visual directive (at most one per section; defaults to bullet slide if omitted):
    - `@manim <SceneName>` (or `@manim <SceneName> ce` to force ManimCE fallback on that scene).
    - `@card <Main Title> | <Subtitle>`
    - `@remotion <CustomComponentName>` (must exist in `remotion/src/custom/index.tsx` `CUSTOM`)
  - Timing/audio directives: `@hold <sec>`, `@pause <sec>`, `@chapter <章节名>`, `@sfx <pop|whoosh|chime|click> [offset_sec]`.

### MiniMax TTS Pronunciation Contract (Mandatory)

This contract overrides older Chinese transliterations found in legacy scripts (including `2026-12-18-irrational-angle-division/v2/script.md`):

- On the spoken side (left of `||`, or standalone lines), **ALWAYS** keep English letters, math function names, and most Greek letter names in their original English/Latin spelling: `x`, `y`, `u`, `v`, `t`, `s`, `a`, `b`, `A`, `f(x)`, `sin`, `cos`, `lambda`, `mu`, `omega`, `phi`, `alpha`, `theta`.
- **NEVER** write Chinese phonetic transliterations like `兰姆达`, `欧米伽`, `阿尔法`, `西塔`, `派`, `缪` in the spoken text.
- **Exception for `π` (`pi`)**: On MiniMax `speech-2.8-hd` (`Chinese (Mandarin)_Gentleman`, `language_boost: "Chinese"`), ASCII `pi` / `Pi` is spelled letter-by-letter as `"P-I"`, `pai` is spelled `"P-A-I"`, and Chinese `派` sounds like a stiff Mandarin 4th-tone `pài`. On the spoken side (left of `||`), write lowercase English **`pie`** (e.g., `二分之 pie || π/2`, `二 pie || 2π`) so MiniMax routes it through English G2P to natural standard English `/paɪ/`, while keeping `π` on the display subtitle side. Avoid placing `)` immediately after `pie` (e.g., write `t 减二分之 pie 再除以 2` rather than `二分之(t 减 二分之 pie)`).
- Use `读法 || 字幕` only for math expressions, fractions, or symbols so TTS reads naturally while captions display crisp typography (e.g., `y 等于 lambda 倍的 f(ax 加 b) 加 mu || y = λf(ax + b) + μ`, `二分之一 || 1/2`).
- Keep punctuation counts (commas, periods, semicolons) matched across `||` so cue splitting and timing alignment stay clean.

### Hybrid Compositor & 4K / Cover Pipeline

- **`LeyuDame` Brand Intro** (permanent 6.50s / 195-frame @ 30 fps opening bumper; enabled via `brand_intro: true` in `script.md`, default `"false"` in `scripts/common.py` for legacy compatibility):
  - Visual source: `manim_scenes/brand_intro.py` (`LeyuDameIntro`, pure `#000000` 09:43 Roman-numeral mathematical watch countdown — locks on `09:43` at `t=3.00s`, then reveals **`LeyuDame`** with no extra tagline, generous `1.60s` hold, smooth fade to `#000000`).
  - Audio & helper module: `scripts/video_studio/brand.py` (`synth_brand_audio` synthesizing Swiss watch escapement ticks at `1.0/1.5/2.0/2.5s` + `A5` minute-repeater chime at `3.0s` + inharmonic felt-piano `F#m -> Amaj9` + warm string pad normalized to `-15 LUFS`, `6.50s`, `shift_srt`, `ensure_brand_assets`).
  - Cached masters under `assets/brand/` (built/refreshed via `./studio brand [--4k] [--force]`):
    - `assets/brand/leyudame_intro.wav` (48 kHz stereo audio master)
    - `assets/brand/leyudame_intro_visual_1080p.mp4` / `leyudame_intro_visual_4k.mp4` (clean silent visual masters)
    - `assets/brand/leyudame_intro_1080p.mp4` / `leyudame_intro_4k.mp4` (muxed standalone showcases)
- **`compose.py`** (adapted from `projects/2026-12-18-irrational-angle-division/v2/compose.py`, reusing `scripts/video_studio/composition.py`):
  - Must support `--force` and `--4k` (with `composer: compose.py` and `composer_4k: true` in `script.md`).
  - When `brand_intro: true`, prepend the cached 6.50s brand visual and audio masters inside the **single final ffmpeg encode pass** (with zero chapter bar and zero captions during the 6.50s brand intro), and apply `shift_srt(..., BRAND_DUR)` to shift `out/<name>.srt` timestamps by `+6.50s`.
  - Produces in `out/` (shared at `projects/<topic>/out/` for multi-version projects, with `<name>` = `<topic>` for `v1` and `<topic>-v2` for `v2`):
    - `out/<name>_clean.mp4` — 1080p silent video with brand intro, Manim clips, and bottom chapter ribbon bar (no captions, ready for human voiceover).
    - `out/<name>.mp4` — 1080p video with plain borderless serif captions (`CAP_Y = 916`) and `-15 LUFS` `mix.wav`.
    - `out/<name>_4k.mp4` — 3840x2160 full UHD video with 2x-scaled chapter bar (`96px`), plain borderless serif captions (`CAP_Y = 1832`), and `-15 LUFS` `mix.wav`.
    - `out/<name>.srt` — final subtitle file verified to contain zero `||` delimiters (copy and verify in both 1080p and `--4k` code paths).
- **`render_cover.py`** (adapted from `projects/2026-12-18-irrational-angle-division/v2/render_cover.py`, reusing `scripts/video_studio/cover.py`):
  - Renders a 1920x1080 3B1B dark backdrop (`CoverBackdrop` with `theme="3b1b"`), composites glow, `Songti SC` title, blue-to-gold accent divider, and subtitle, and saves `out/<name>_cover.png`.
- **4K Render Commands**:
  - `./studio manim <project> --4k -j 2`
  - `./studio render <project> --4k`
  - `./studio cover <project>`

### `scenes.py` (`TimedScene` / `TimedThreeDScene`) Rules
- Always start with `from studio_style import *` and subclass `TimedScene` (or `TimedThreeDScene` for 3D scenes).
- Sync animations directly to audio timestamps:
  - `self.line(i)` (`0..N-1`, strict bounds check), `self.section(id)`
  - `self.play_line(i, *anims, frac=0.9, lag=0.0)`
  - `self.wait_until(t)`, `self.play_until(t, *anims)`
  - **Always end `construct()` with `self.finish()`** to pad to `self.clip_len` and run the `SAFE_BOTTOM` check.
- **Visual Safe Area**: Keep all primary geometry, labels, and formulas strictly above `y > SAFE_BOTTOM` (`-2.6`; recommended `-2.5`) so bottom captions and the chapter ribbon bar never cover content.
- **Theme Consistency**: For the default `3b1b` teaching-video framework, use `BG` (`#000000`), `INK` (`#ECECEC` / `#FFFFFF`), `INK2` (`#A0A8B8`), `DIM` (`#555A66`), `BLUE_3B1B` (`#58C4DD`), `YELLOW_3B1B` (`#F7D154`), `TEAL_3B1B` (`#5CD0B3`), `RED_3B1B` (`#FC6255`), `ORANGE_3B1B` (`#FF862F`), `GREEN_3B1B` (`#83C167`), `PURPLE_3B1B` (`#9A72AC`), `T(...)`, `TX(...)`, and `M(...)` with zero rounded-rectangle boxes and zero top-left chapter tags. Legacy `light` (`#F5F0E8`) and `dark` (`#100F0F`) projects continue to use the theme-mapped tokens in `studio_style.py`.

---

## 6. Verification Before Finishing

1. Run `./studio inspect <project>` and read `projects/<project>/build/clips/<Scene>.storyboard*.png` via `read_file` to visually verify layout, label spacing, and `SAFE_BOTTOM` clearance (no ghost objects, no rounded-rectangle boxes around formulas, no top-left chapter tags).
2. Check API signatures via `./studio api ...` instead of guessing methods.
3. For scenes using ManimGX-unsupported features, add `ce` after `@manim <SceneName> ce` rather than rewriting the pipeline.
4. Confirm `script.md` has zero forbidden Chinese phonetic math transliterations on the spoken side (`兰姆达`, `欧米伽`, `阿尔法`, `西塔`, `派`, `缪`), uses lowercase `pie` instead of standalone ASCII `pi` / `Pi` / `pai` on the spoken side (keeping `π` on the display side, with no `pie)` adjacency), and verify `out/<name>.srt` contains zero `||` delimiters.
5. After rendering (`--4k` and `./studio cover`), inspect `out/<name>_cover.png` and sampled frames from `out/<name>_4k.mp4` (brand intro, each chapter, bottom chapter ribbon bar, borderless serif captions) and verify resolution, fps, audio stream, and loudness with `ffprobe` / `ffmpeg`.
