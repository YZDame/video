# Publication-Grade Mathematical Plotting Guide (Matplotlib)

## 1. Visual Aesthetics & Palettes

### Option A: Clean Print Palette (Recommended for LaTeX Handouts & Exams)
- White or transparent background (`fig.patch.set_facecolor('white')` or `transparent=True` in `savefig`).
- Deep charcoal ink `#1F2937` for axes, ticks, and text; subtle gridlines (`#E5E7EB`, dashed).
- Accessible high-contrast curve colors:
  - Primary curve: `#2B5C8F` (steel blue) or `#1F77B4`
  - Secondary / tangent: `#D95F02` (burnt orange) or `#C15F3C`
  - Highlighted region / integral fill: `alpha=0.22`
  - Critical points / extrema: `#B4453A` (crimson)

### Option B: Warm Editorial Palette (Matches `video` Studio & ManimCat)
- Cream background `#F5F0E8` (or `#FFF9F0`), dark ink `#141413` / `#454545`, muted guide lines `#8A8478` / `#A6B1BA`.
- Accents: Coral `#D97757`, Teal `#3F7F92`, Sage `#5E7D4E`, Gold `#C8963E`, Morandi `#E89B96` / `#9AAEDB`.

---

## 2. Standard Coordinate Axes Setup

```python
import matplotlib.pyplot as plt
import numpy as np

fig, ax = plt.subplots(figsize=(7, 4.8), dpi=300)

# Zero-centered Cartesian spines for high-school calculus / function plots
ax.spines['left'].set_position('zero')
ax.spines['bottom'].set_position('zero')
ax.spines['right'].set_color('none')
ax.spines['top'].set_color('none')
ax.xaxis.set_ticks_position('bottom')
ax.yaxis.set_ticks_position('left')
ax.grid(True, linestyle='--', alpha=0.45, color='#CCCCCC')
```

- Enforce `ax.set_aspect('equal', adjustable='box')` whenever geometric angles, circles, or perpendicularity are visually meaningful.
- Clip poles/asymptotes before plotting (e.g. mask `np.abs(y) > ymax` with `np.nan`) so vertical asymptotes do not draw spurious vertical jump segments.

---

## 3. Typography, Annotations & LaTeX

- Use raw strings for math labels: `ax.set_title(r"$f(x) = x e^{-x^2}$", fontsize=13, pad=10)`.
- For Chinese labels alongside math: configure CJK font fallbacks explicitly before creating figures:
  ```python
  plt.rcParams['font.sans-serif'] = ['PingFang SC', 'Noto Sans CJK SC', 'Songti SC', 'DejaVu Sans']
  plt.rcParams['axes.unicode_minus'] = False
  ```
- Annotate key points with clear offsets and subtle arrows:
  ```python
  ax.annotate(
      r"$(x_0, f(x_0))$",
      xy=(x0, y0),
      xytext=(x0 + 0.6, y0 + 0.8),
      arrowprops=dict(arrowstyle="->", color="#454545", lw=1.0),
      fontsize=11,
  )
  ```

---

## 4. Execution & Export Rules
- **Never** call blocking `plt.show()`.
- Prefer `format="pdf"` for `latex` handouts/papers and `format="png"` (`dpi=300`) for slides/video frames.
- For multi-figure scripts, keep each figure separate (`plt.figure(...)`)—`render_plot.py` saves every open figure cleanly as `plot_1.<ext>`, `plot_2.<ext>`, etc.
