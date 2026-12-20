# Cistern: brief

**Map id:** `07_cistern` · **Version:** 2 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 92 x 106 m · **Floor levels:** 0 m

## Theme
Underground waterworks: valve hall, settling tank, culverts, sluices, overflows.

## Structural idea (v2)
**End-to-end, offset, compact.** Attackers enter at the bottom-left inlet, defenders hold the valve hall top-right. The Settling Tank in the middle opens into each site through **two parallel tunnels** a few metres apart (culverts to A, sluices to B), so a site can be hit from the tank on two lines at once. The attackers' main routes go round the outside through the overflows.

## Tactical identity
Compact tunnel map (4-6 m passages). The shared Settling Tank opens into each site through two parallel tunnels a few metres apart (culverts to A, sluices to B), so a site can be hit from the tank on two lines at once. Spawns are offset, not facing.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 19600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 5.5 s
- def spawn → B Site: 4.7 s
- atk spawn → A Site: 9.6 s
- atk spawn → B Site: 10.0 s

## Spaces
- **Objective sites:** A Site (22 x 20 m, 0 m), B Site (24 x 20 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (19):** Valve Hall, Pump Room, Filter Hall, Filter Shaft, Drain Hall, Settling Tank, Culvert High, Culvert Low, Sluice North, Sluice South, Inlet, Inlet Bend, Overflow West, West Gallery, Grate West, A Choke, Overflow East, B Rise, B Choke

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Compact tunnels with spawns facing each other down the central tank (1,403 pairs) and 8.1 s attacker walks.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
