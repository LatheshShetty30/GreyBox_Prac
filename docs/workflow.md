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

Before drawing anything, write down the **structure** in the brief: where the two spawns sit relative
to each other (end-to-end centred, end-to-end offset, diagonal), where each site sits, and what solid
mass stands between the spawns. Check it against the rest of the collection (`maps/collection-metrics.md`):
an arrangement already used by 4 maps is not available (design-rules §10).

Loop until the timings are inside targets **and the spawn-safety, site-entrance and layout checks pass**:
```
mapgen.py  →  validate_spec.py  →  render_floorplan.py  →  Claude reads floorplan.png + checks.png  →  adjust  →  log
```
Spawn safety (design-rules §9) is designed in from the first block, not patched afterwards: put a solid
mass between the spawns, make every spawn exit turn, and keep sites ≥ 4 s from the defender spawn.
Give every site two attacker entrances from different approaches (design-rules §9b) while drawing the
lanes: a main, plus a way in through mid or a flank. Two doors off the same corridor count as one.
Draw height from the start (design-rules §11): at least two floor levels, a raised position at every
site, and one site whose way in climbs or drops. Mix 4 m corridors with 10 m+ rooms instead of drawing
every lane 6 m wide. Name spaces with one short word. Before cover, place each site's plant spot and
two or three post-plant positions (one outside the site), then check in `checks.png` that every green
line is green.
Don't add cover yet. Timings and flow come first. Once the map passes, run `collection_check.py`.

## 3. Build in UE + first walk

1. Open (or create) `L_NN_slug` in the UE project.
2. Run `build_greybox.py` (see [ue5-setup.md](ue5-setup.md)).
3. In PIE, run each route with a stopwatch. Record measured vs predicted times in the log. A big gap usually means a missing ramp or a route that cuts a corner.
4. Note anything that *feels* wrong: cramped spaces, a choke that's too open, spawns that are too exposed.

Collection maps: the walkable version is the 3D level. `python tools/greybox/run_ue_build.py --3d <id>` builds
`L_<id>_3D` (crate props from Blender, wedge ramps, real heights), and must report `height probes N/N`, meaning the built
level stands at the spec's heights everywhere it was traced. Open it, press Play, and time the routes from the attacker
spawn. A failed probe is a builder or spec bug, never something to tolerate: the first full 3D run found post-plant
markers floating 75 cm over ramps because mapgen took the ramp's top as their height.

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
