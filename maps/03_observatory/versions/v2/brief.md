# Observatory: brief

**Map id:** `03_observatory` · **Version:** 2 · **Structure:** 3-site, end-to-end, centred spawns · **Footprint:** 122 x 110 m · **Floor levels:** 0 m, 3 m

## Theme
Hilltop observatory: dome, terraces, archive, lens rooms, planetarium.

## Structural idea (v2)
**End-to-end, centred, 3 sites.** The dome now stands directly in front of the defender spawn, so defenders walk round the ring (5.2 s) to reach B. The defender half is a +3 m terrace. Attackers climb into B up two side halls. B's south wall faces the Planetarium (mid) with no way through. A (archive) and C (library) are low flank sites, each with a long attacker walk and a cross-hall up to the ring.

## Tactical identity
3-site map. The dome blocks the centre: B is on a +3 m terrace south of it, reached by defenders round the ring and by attackers up two side halls; B's south wall faces the Planetarium (mid) with no way through. A (archive) and C (library) are low sites on the flanks, each with a long attacker walk and a cross-hall to the ring.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 25600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → B Site: 5.2 s
- def spawn → A Site: 5.6 s
- def spawn → C Site: 5.9 s
- atk spawn → B Site: 11.0 s
- atk spawn → A Site: 11.8 s
- atk spawn → C Site: 11.5 s

## Spaces
- **Objective sites:** B Site (36 x 16 m, 3 m), A Site (24 x 16 m, 0 m), C Site (24 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (20):** West Terrace, East Terrace, Ring West, Ring East, A Telescope Hall, A Choke, A Garden, West Walk, B Telescope Hall, West Cloister, C Library, C Lens Hall, C Gate, East Walk, B Lens Room, East Cloister, Planetarium, West Arcade, East Arcade, Planetarium Steps

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Ring corridor round a solid dome, with B on a +3 m terrace **0.7 s** from the defender spawn: B was effectively part of spawn.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
