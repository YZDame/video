# Pedagogical Framing & 5-Section Storyboard Methodology

Distilled from ManimCat's `problem-framing` and `concept-designer` architecture.

---

## Part 0: Reverse Knowledge Tree (For Complex / Multi-Concept Topics)

Use this step for multi-scene explainers, advanced theorems, or paper-to-video topics with non-obvious prerequisites; skip it for short single-concept exercises where prerequisites are already clear.

1. **Recursive Prerequisite Discovery**: Starting from the target concept, recursively ask *"What must the viewer understand BEFORE this?"* until reaching the target audience's assumed baseline (e.g., high-school algebra/geometry or first-year calculus), forming a minimal prerequisite DAG.
2. **Topological Ordering & Pruning**: Order the teaching arc bottom-up along the DAG so each prerequisite is introduced right before it pays off; explicitly prune tangential branches into the "out of scope" list to prevent bloating the video.
3. **Node-to-Anchor Mapping**: Assign each retained node a **math anchor** (the exact formula or invariant) and a **visual metaphor** so color coding and object identity stay consistent across consecutive `@manim` scenes.

---

## Part 1: Problem Framing (Before Storyboarding)

Answer these three framing questions before placing any mobject on screen:

1. **One Question, One Answer**: State a single clear question (*What*, *Why*, or *How*) and a one-sentence answer. Define the audience prerequisites and what is deliberately out of scope (for complex topics, derive both from Part 0).
2. **Teaching Paradigm** (pick the best fit):
   - **对偶 (Duality)**: Every symbol in the formula corresponds to a visible geometric entity (length, area, angle, vector).
   - **破解 (Paradox)**: Show a surprising or counter-intuitive phenomenon first, then peel back the hidden mechanism.
   - **逼近 (Approximation)**: Slide smoothly from a few discrete cases toward the continuous/infinite limit.
   - **降维 (Projection)**: Simulate a 3D/high-D concept in 1D/2D first, then lift back up.
3. **Staging Archetype**:
   - **左右分屏 (Left-Right Split)**: Algebraic formula/derivation on one half, linked geometry on the other (ideal for calculus/analytic geometry).
   - **居中全屏 (Center Fullscreen)**: Single coordinate plane, complex plane, or 3D solid undergoing continuous global transformation.
   - **上下层级 (Top-Bottom Layers)**: Macro phenomenon above, local/infinitesimal magnification below.

### Narrative Flow & Continuity Principles
- **Visible Background Rules**: Introduce objects, rules, and setups cleanly from a clear starting state without leaking the final answer. Highlight conditions again when the derivation uses them.
- **Route Comparison & Edge Cases**: Among candidate proof paths, prefer the one with the fewest visual steps and clearest causal chain. Account for degenerate/boundary cases explicitly.
- **Morphing Chain ("一以贯之")**: Prefer transforming or recoloring objects from the previous step into the next (`Transform`, `ReplacementTransform`, `TransformMatchingTex`, `.animate`) rather than wiping the board and redrawing from scratch.
- **Visible Verbs Only**: Plan actions in concrete visible verbs—appear, move, split, gather, project, morph, contrast, scale, zoom camera, rotate 3D camera, recolor, pulse (`Indicate`).

---

## Part 2: 5-Section Storyboard & Ghost Object Audit

Before writing Python code, draft a concise `<design>` outline covering these 5 sections:

1. **重点 (Key Points)**: Which plan steps and epiphany reveals this scene covers.
2. **舞台 (Stage)**: Screen zones and exact `(x, y)` anchor points.
   - Standard Manim frame is `14.22 x 8.0` world units (`x in [-7.1, 7.1]`, `y in [-4.0, 4.0]`).
   - **Subtitle Safe Zone**: When rendering for `video` Studio (`Remotion` captions at bottom), keep all essential visual content above **`y > SAFE_BOTTOM` (`-2.6`)**.
3. **物体动画 (Objects & Per-Shot Lifecycle)**:
   - Use consistent variable names for every object (`axes`, `curve`, `tangent`, `eq_1`).
   - For every shot, explicitly mark each object's lifecycle:
     - `enter`: newly created/faded in
     - `keep`: persists and participates or anchors context
     - `transform`: morphs from `obj_a -> obj_b`
     - `exit`: explicitly faded out / uncreated before clutter accumulates
   - Identity & hierarchy rules: same mathematical origin = same color; distinguish active objects vs. auxiliary guides using solid vs. dashed strokes and opacity; one focus per screen zone.
4. **衔接变换 (Transitions)**: How each shot connects smoothly to the next (and synced to voiceover line indices `self.line(i)` when inside `TimedScene`).
5. **复检 (Ghost Object Review)**:
   - Audit the storyboard for **ghost objects**: any mobject or temporary label/helper line that enters in an early shot, stops updating, never exits, and overlaps or distracts in a later shot.
   - Verify no two labels share the same coordinates and no text overflows horizontal bounds.
