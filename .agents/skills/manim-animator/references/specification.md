# ManimGX & ManimCE Strict Code Specification

Follow these rules to avoid hallucinated APIs, invisible text, broken constraints, and layout overlap.

---

## 1. Visible Information & Motion Invariants

- **Light-Background Text Contrast**:
  - On light backgrounds (`#F5F0E8` or `#FFF9F0`), default Manim text/formula stroke/fill color may be white (`#FFFFFF`). **Always** explicitly set a dark base color (`#141413` or `#454545`) on every `Text`, `Tex`, `MathTex`, `Typst`, and `MathTypst` (including operators, exponents, and `=`) before applying selective accent colors—or use `studio_style.py`'s `T()` / `M()` which pre-configure `color=INK`.
- **Single-State-Variable Geometric Constraints**:
  - Derive dependent geometry from a **single** `ValueTracker` (with `always_redraw`) so invariant lengths, tangencies, intersections, and areas hold strictly at every frame—never interpolate endpoints independently when that breaks geometric constraints.
- **Uniform Motion & Equal-Time Sampling**:
  - When demonstrating constant velocity or equal-time samples, animate the independent variable with `rate_func=linear` and evaluate samples from the same model/timeline rather than guessed positions.
- **Safe-Area Caption Fitting**:
  - Never let a single `Text` exceed horizontal frame width. Cap width (`scale_to_fit_width` / `max_width` or line wrapping). In `video` Studio (`TimedScene`), keep primary geometry and labels above `y > SAFE_BOTTOM` (`-2.6`).

---

## 2. ManimGX vs. ManimCE Rules

### A. Text, Formulas & Typst
- **Chinese / Non-ASCII Text**:
  - Use `Text("中文", ...)` (in `studio_style.py`, use `T("中文")`). Never pass raw Chinese into `MathTex` under ManimCE without XeLaTeX config.
  - In **ManimGX**, `Typst('面积为 $pi r^2$')` natively mixes Chinese prose and math, and `MathTypst('frac(a, b)')` compiles Typst math directly (without enclosing `$` signs).
  - Note: `studio_style.py`'s `M(r"...")` wraps `m.MathTex(...)` and works seamlessly in **both** ManimGX (auto-translated to Typst) and ManimCE (LaTeX), keeping fallback compatibility when switching `@manim Scene ce`.
- **Formula Sub-part Selection**:
  - In **ManimGX `MathTypst`**: Use `MathTypst('{{ a^2 : a }} + b^2 = c^2').select('a')`. Do NOT use `[i]`, `get_part_by_tex`, `substrings_to_isolate`, or `tex_to_color_map` on `MathTypst`.
  - In **`MathTex` (CE & GX compatibility)**: Never rely on brittle raw nested indices like `mob[0][2]` unless you explicitly passed isolated tokens `MathTex("a^2", "+", "b^2", ...)`. Prefer `substrings_to_isolate=[...]` + `get_part_by_tex(...)` or `TransformMatchingTex`.

### B. Forbidden Legacy Syntax (3b1b Manim1)
| Forbidden Legacy | Modern ManimGX / ManimCE |
| :--- | :--- |
| `ShowCreation(mob)` | `Create(mob)` |
| `TexMobject("...")` | `MathTex(r"...")` or `MathTypst("...")` |
| `TextMobject("...")` | `Text("...")` or `Typst("...")` |
| `axes.get_graph(fn)` | `axes.plot(fn)` |
| `mob.get_width()` | `mob.width` (or `set_width(...)`) |
| `mob.get_corner(UP + LEFT)` | `mob.get_corner(UL)` |
| `SmallDot()` | `Dot(radius=0.04)` |
| `number_scale_val=...` | `font_size=...` |

---

## 3. High-Frequency API Traps (From ManimCat `api-index.md`)

1. **`mob.get_center()` vs. `mob.center()`**:
   - `mob.get_center()` **reads** the position; `mob.center()` **mutates/moves** the mobject to `ORIGIN`!
2. **`self.play(mob.animate.shift(...))` vs. `self.play(mob.shift(...))`**:
   - Calling `mob.shift(...)` mutates immediately and returns the mobject (invalid inside `self.play()`). Always use `.animate` inside `self.play()`.
3. **`bring_to_front()` / `bring_to_back()`**:
   - These are **`Scene` methods**, not `Animation` objects—do not pass them to `self.play()`. For z-order control, prefer `mob.set_z_index(n)`.
4. **Sizing Methods**:
   - Use `set_width(w)`, `set_height(h)`, `scale_to_fit_width(w)`, `scale_to_fit_height(h)`, or `stretch_to_fit_width(w)`. **`stretch_to_fit(width=..., height=...)` does not exist.**
5. **`Axes` Configuration**:
   - Place styling keys (`color`, `stroke_width`, `include_numbers`) inside `axis_config={...}` (or `x_axis_config` / `y_axis_config`), never directly as root kwargs to `Axes(...)`.
   - Always map points/curves onto axes via `axes.c2p(x, y)` (or `axes.coords_to_point(x, y)`).
6. **Dashed Lines**:
   - `Line()`, `Circle()`, and `axes.plot()` do NOT accept `dash_length` or `dashed_ratio`. Use `DashedLine(start, end, dash_length=0.1)` or `DashedVMobject(mob, num_dashes=30)`.
7. **Moving Cameras & Screen-Fixed Captions**:
   - In `MovingCameraScene`, animate `self.camera.frame` (`self.camera.frame.animate.scale(0.5).move_to(...)`). **`self.camera.set_zoom()` does not exist.**
   - `add_fixed_in_frame_mobjects()` belongs **only** to `ThreeDScene`—not `Scene` or `MovingCameraScene`.
   - `add_foreground_mobjects()` controls draw order only; it does **not** lock captions to a moving 2D camera frame. For a moving 2D camera, update caption position/size relative to `self.camera.frame`, or transform the geometry while leaving the camera/captions fixed.
8. **Strict Scene Class Ownership**:
   - Do not mix `ThreeDScene` methods (`set_camera_orientation`, `begin_ambient_camera_rotation`, `add_fixed_in_frame_mobjects`) into `Scene`, or `MovingCameraScene` `self.camera.frame` into `Scene`.

---

## 4. `video` Studio (`TimedScene`) Rules

When writing `projects/<name>/scenes.py` in the `video` workspace:
- Import `from studio_style import *` (`np` is already imported; `m` aliases `manimgx` or `manim`).
- Inherit from `TimedScene`:
  - `self.line(i)` returns `.text`, `.start`, `.end` (in seconds relative to clip start). Note: `i` is strictly bounds-checked against the clip's lines!
  - `self.play_line(i, *anims, frac=0.9, lag=0.0)` waits until `line(i).start + lag` and plays within that spoken line.
  - `self.wait_until(t)` / `self.play_until(t, *anims)` synchronize directly to timestamps.
  - **Always call `self.finish()` at the end of `construct()`** so the clip pads cleanly to `self.clip_len` and triggers the `SAFE_BOTTOM` boundary check.
