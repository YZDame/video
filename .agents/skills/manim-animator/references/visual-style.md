# Visual Style & Palette Standards

Both the `video` Studio (`studio_style.py` + Remotion) and ManimCat share a warm, high-legibility light-mode editorial aesthetic designed for long mathematical explanations without eye strain.

---

## 1. `video` Studio Default Palette (`studio_style.py`)

When writing `scenes.py` in `video`, `from studio_style import *` sets `m.config.background_color = BG` and provides these semantic constants:

| Constant | Hex | Semantic Role |
| :--- | :--- | :--- |
| `BG` | `#F5F0E8` | Warm cream background (seamless match with Remotion canvas) |
| `PAPER` | `#FAF9F5` | Brighter paper fill for cards, grids, or light text on solid blocks |
| `INK` | `#141413` | Primary text, formulas, and main outlines |
| `INK2` | `#3D3A33` | Secondary annotations and axis/divider strokes |
| `DIM` | `#8A8478` | Auxiliary guide lines, axes, and subdued ticks |
| `SAND` | `#E3DACC` | Subtle warm sand fills |
| `CORAL` | `#D97757` | Primary emphasis (curves, active highlights) |
| `TERRA` | `#C15F3C` | Deep terracotta (final answers, vertices, callouts) |
| `TEAL` | `#3F7F92` | Cool contrast (secondary curves, dual quantities) |
| `SAGE` | `#5E7D4E` | Positive / verified / third partition color |
| `BERRY` | `#B4453A` | Warning / error / counter-example highlight |
| `GOLD` | `#C8963E` | Warm ochre accent (never harsh neon yellow on cream!) |

- **Canvas**: `1920x1080`, `30 fps`.
- **Subtitle Safe Line**: `SAFE_BOTTOM = -2.6`. Keep all essential geometry, equations, and labels above `y = -2.6` so Remotion's bottom caption pill never covers math content.

---

## 2. Standalone ManimCat Warm Ivory Morandi Palette (`shared/visual-style.md`)

When rendering standalone scenes outside `video` Studio, use this cohesive light palette:

- **Background**: Warm Ivory `#FFF9F0`
- **Text & Formulas**: Dark Charcoal `#454545` (explicitly set on all `Text`, `Tex`, `MathTex`, `Typst`, `MathTypst`)
- **Auxiliary / Grid Lines**: Muted Gray-Blue `#A6B1BA`
- **Macaron Morandi Accents** (low-to-medium saturation, high legibility, translucent fills `fill_opacity=0.2..0.35`):
  - Rose Coral: `#E89B96`
  - Apricot Amber: `#E8B184`
  - Matcha Sage: `#CAD895`
  - Mint Teal: `#97CEB9`
  - Periwinkle Blue: `#9AAEDB`

### Visual Restraint Rules
- Keep labels minimal: show only necessary point names, variables, values, and units.
- Distinguish objects primarily through color, stroke weight, and solid vs. dashed line hierarchy rather than cluttered text boxes.
- Do not add decorative titles or filler slogans unless requested by the script/user.
