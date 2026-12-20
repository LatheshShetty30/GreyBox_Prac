# 00 – Metrics Gym · Process log

This is a calibration map. It is not a playable layout. It exists to check that the spec → preview → UE pipeline is correct and to measure real player metrics for `docs/design-rules.md`.

---

## v1 · 2026-12-19 · Pipeline test + calibration layout

**Prompt**
```
this will be done in ue5 make claude.md and anything required for the project
```

**What changed**
- Created the gym: a 60 m x 50 m floor, +X/+Y axis markers, a 50 m run track, a cover-height row (50/100/130/160/200/250), a gap-width wall (100–600), X ramps (15/24/34/45°) plus one +Y ramp, a tunnel with a 300 ceiling, and a test site with a plant zone.

**Validator**
- errors / warnings: 0 / 0
- run_track_50m: 7.4 s (target 7–8, OK)

**Preview**: `renders/preview.png`. The layout reads correctly: ramp arrows point toward +X/+Y, gaps are labelled, and the zones are drawn.

**UE check** (TODO, user)
- [ ] Axis markers match the preview orientation
- [ ] Ramps rise in the right direction; ramp tops sit flush with platforms
- [ ] Colours applied (or note the Output Log warning)
- [ ] Run track time in PIE: _ s (predicted 7.4)
- [ ] Standing: can see over cover heights _ ; crouched: hidden behind _
- [ ] Can jump onto cover heights _
- [ ] Walkable ramps: _
- [ ] Gap feel: door = _, corridor = _, choke = _

**Verdict**: pending the UE check
**What the AI got wrong**: _ (fill after the UE check)

---

## v1 build #1 · 2026-12-19 · First run of build_greybox.py in UE 5.6.1

**Result**: `spawned 29 blocks, 2 zones, 22 labels`, with 0 errors. Spawning, tagging, ramps, TriggerBoxes, TextRenders and PlayerStart all ran.

**What the AI got wrong**
- It assumed `/Engine/BasicShapes/BasicShapeMaterial` exposes a `Color` parameter. It doesn't, so every block came out default white (7 warnings, one per material type).
- **Fix:** the builder now creates its own `M_GB_Base` material (VectorParameter `Color` → Base Color, roughness 0.85). On every build it re-parents the `MI_GB_*` instances to that material and re-applies their colours, so the instances from this first run get repaired automatically.
- It wrote "32 blocks" as the expected count in chat, but the spec has 29. That was a counting slip in the instructions, not a build bug.

**Lesson for the posts**: the AI wrote ~300 lines of UE Python that ran on the first try, except for one guessed engine asset parameter. Engine-specific asset details are where it guesses.

---

## v1 build #2 · 2026-12-19 · Colours fixed; orientation + labels checked

**Result**: block colours work (M_GB_Base fix confirmed). Ramps rise toward their platforms.

**What the AI got wrong**
- **Preview orientation:** the AI assumed the UE Top viewport shows +X up and +Y right. The screenshot shows **+X down, +Y left**, a 180° rotation (not a mirror). Fixed by inverting both preview axes. Docs now state the verified convention.
- **Mirrored labels:** TextRender is single-sided, and the labels read backwards from the camera. Fixed by spawning each label as a back-to-back pair.

**Also noticed**: the Basic level template has its own floor under the gym (checkerboard). Delete it so it can't z-fight with or confuse the greybox.

**Lesson for the posts (build #2)**: the axis markers in the gym did their job. A 2-minute calibration caught an orientation bug that would otherwise have quietly flipped every map preview.

---

## v2 · 2026-12-19 · Labels reverted, real finish line, 53° ramp

**User feedback (verbatim)**
```
TEXT IS FUCKED UP CAN CLIMB EVRY RAMP,GO THROUGH EACH GAP WHERE IS 50M MARKER
```

**What the AI got wrong**
- **Labels, again.** The build #2 "fix" was based on a wrong diagnosis. TextRender's material is two-sided: text was always visible from behind, just mirrored. Spawning a back-to-back pair stacked normal and mirrored text on top of each other, which made it garbled. Fix: back to one label each, with default yaw 180 so the text faces the spawn side (-X). The real lesson: mirrored text means two-sided, not invisible.
- **No physical 50 m marker.** The run track was only a floating label and a route line in the preview. Fix: orange start and finish lines on the floor, with 2.5 m posts on both sides.

**Not bugs (these are measurements)**
- Every ramp 15–45° is walkable. This matches UE's ~44.8° Walkable Floor Angle. Added a 53° ramp to show the cut-off. The design rules now separate the physics limit (~45°) from the design max (35°).
- Every gap, including 100, is passable. The capsule is 84 wide. The design rules now say gap widths are gameplay widths, not fit widths.

**Validator**: 0 errors / 0 warnings; run_track_50m 7.4 s.
