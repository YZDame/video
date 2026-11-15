# Manim Common Runtime Errors & Auto-Healing Recipes

When `manimgx inspect`, `./studio manim`, or `manim` fails, diagnose the traceback and apply the minimal surgical patch without deleting the core feature.

---

### 1. `AttributeError: '...' object has no attribute '...'` or `TypeError: unexpected keyword argument`
- **Action**: Query the exact class/method in the API catalog before guessing:
  ```bash
  python3 "<SKILL_DIR>/scripts/search_api.py" --engine gx -s ClassName.method_name -q "keyword"
  ```
- **Common Causes**:
  - `Axes(..., color=BLUE)` -> Move into `axis_config={"color": BLUE}`.
  - `axes.get_graph(fn)` -> Use `axes.plot(fn)`.
  - `Line(..., dash_length=0.1)` -> Use `DashedLine(..., dash_length=0.1)` or `DashedVMobject(mob)`.
  - `mob.get_width()` -> Use `mob.width` or `mob.set_width(...)`.
  - `self.camera.set_zoom(...)` -> Subclass `MovingCameraScene` and animate `self.camera.frame.animate.scale(...)`.
  - `mob.stretch_to_fit(width=...)` -> Use `mob.stretch_to_fit_width(...)` or `mob.set_width(..., stretch=True)`.

---

### 2. Formula / Typst / LaTeX Compilation Errors
- **ManimGX (`MathTypst` / `Typst` / `MathTex`)**:
  - `Typst` error from stray `$` inside `MathTypst`: Remember `MathTypst('frac(a, b)')` takes the math body *without* `$`, while `Typst('文本 $a + b$')` wraps math in `$ ... $`.
  - Exotic LaTeX macro rejected by GX's Typst converter: Either rewrite using standard Typst (`MathTypst(...)`), simplify the LaTeX macro, or mark that scene `@manim SceneName ce` in `script.md` to use full TeX Live via ManimCE.
- **ManimCE (`MathTex` / `Tex`)**:
  - `LaTeX compilation error` on Chinese characters: Move Chinese prose into `Text("...")` (or `T("...")` in `studio_style.py`) and keep pure math in raw string `MathTex(r"...")`.

---

### 3. `IndexError` on `self.line(i)` (`TimedScene`) or `MathTex`
- **`TimedScene.line(i)` out of range**: Check how many spoken lines belong to the section(s) marked `@manim <Scene>` in `script.md`. Adjust indices (`0 .. N-1`) or check whether consecutive sections share the same `@manim <Scene>` name.
- **`MathTex` indexing failure**: Replace `eq[0][k]` with explicit segmented strings `MathTex("a^2", "+", "b^2", ...)` or `substrings_to_isolate=[...]` + `get_part_by_tex(...)` (or in `MathTypst`, use `'{{ a^2 : a }}'` + `.select('a')`).

---

### 4. `ValueError: ... is not in scene` or `Transform` / `Wait` Failures
- `Transform(a, b)` morphs `a` into `b`'s shape while keeping `a` in the scene (`b` is never added). Subsequent animations must target `a`, or use `ReplacementTransform(a, b)`.
- Negative `run_time` or `wait(dt <= 0)`: When using `TimedScene`, if earlier animations overran `self.line(i).start`, use `self.play_until(t, ...)` (clamped with `min_time=0.3`) or shorten earlier `run_time` values so audio timestamps stay ahead of `self.now()`.

---

### 5. `manimgx inspect` Layout Warnings / `SAFE_BOTTOM` Warnings
- **Clipped content / text outside frame**: Reduce `font_size`, call `.scale_to_fit_width(...)`, or shift closer to `ORIGIN` (stay inside `x in [-6.5, 6.5]`, `y in [-2.5, 3.6]` when subtitles are active).
- **Overlapping text / lines over text**: Add `buff=0.2`+ in `.next_to()`, fade out temporary helper objects from earlier shots (`FadeOut`), or set `BackgroundRectangle(label, color=BG, fill_opacity=0.85)` behind labels crossing curves.
- **`⚠ [SAFE_BOTTOM]` warning from `TimedScene.finish()`**: Move bottom mobjects up so every visible element satisfies `mob.get_bottom()[1] >= -2.6`.

---

### 6. ManimGX Unsupported Feature -> Seamless ManimCE Fallback
If ManimGX 0.1.1 lacks a specific mobject or LaTeX package:
- In `video` Studio:
  - Per scene: write `@manim SceneName ce` in `script.md`.
  - Per project: set `engine: ce` in `script.md` frontmatter.
  - One-off run: `./studio manim <project> --ce`.
- Ensure code using `studio_style.py` sticks to `m.*`, `T()`, `M()`, and `TimedScene` so both engines run cleanly from the same source.
