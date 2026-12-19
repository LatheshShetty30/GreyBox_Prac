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
