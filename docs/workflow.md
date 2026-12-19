# Workflow: one map, start to finish

## 0. Set up the folder

```
maps/NN_slug/
  brief.md          ← copy templates/map-brief.md
  spec.json         ← copy templates/map-spec.json
  process-log.md    ← copy templates/process-log.md
  renders/
```
Point `tools/greybox/active_map.txt` at the new spec.

## 1. Brief (human + Claude)

Fill in `brief.md` with the concept, the signature mechanic, the number of sites, the theme words (for callout names), and any special targets. Keep it to one screen. **Log the prompt you used.**

## 2. Layout pass: floors + routes only

Ask Claude to block out floors, ramps, and the main walls, then add routes for every timing in design-rules §5.

Loop until the timings are inside targets:
```
validate_spec.py  →  preview_2d.py  →  Claude reads preview.png  →  adjust  →  log
```
Don't add cover yet. Timings and flow come first.

## 3. Build in UE + first walk

1. Open (or create) `L_NN_slug` in the UE project.
2. Run `build_greybox.py` (see [ue5-setup.md](ue5-setup.md)).
3. In PIE, run each route with a stopwatch. Record measured vs predicted times in the log. A big gap usually means a missing ramp or a route that cuts a corner.
4. Note anything that *feels* wrong: cramped spaces, a choke that's too open, spawns that are too exposed.

## 4. Cover & sightline pass

Add cover, site boxes, and angle breakers. For each site, write down in the log the 3–5 key **defender positions** and the **attacker answer** to each. Re-check the longest sightlines (design-rules §7).

## 5. Mechanic pass

Add the signature feature as `mechanic` blocks (placeholder geometry) and describe how it would behave in the brief.

## 6. Freeze

- Bump the version and write a "v1.0 frozen" entry in the log.
- Screenshots (save to `renders/`):
  - Top-down ortho of the whole map (Top viewport, lit or unlit)
  - One shot per site from the attacker entrance
  - One shot of the mechanic
  - `preview.png` next to the UE top-down, for the posts
- Fill the "Summary for posts" section at the bottom of `process-log.md`.

## 7. Post

Copy `templates/post.md` to `posts/NN_slug.md` and write it from the log.

## Rules of thumb for prompting Claude

- Give targets as numbers ("A main choke 500 wide, defender to A in 8 s"), not adjectives.
- Change one thing per iteration. That keeps the log readable and gives good before/after images.
- When Claude's spec is wrong, describe what you saw in UE, not how to fix it. The diagnosis is part of what gets documented.
