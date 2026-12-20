# Foundry: brief

**Map id:** `01_foundry` · **Version:** 2 · **Structure:** 2-site, diagonal spawns · **Footprint:** 110 x 102 m · **Floor levels:** 0 m, 1.5 m

## Theme
Steelworks: smelter yard, gantries, kiln floor, slag walk.

## Structural idea (v2)
**Diagonal.** Spawns sit in opposite corners (defenders north-east, attackers south-west). A is on the north wall, B on the east wall, raised +1.5 m with three ramps. The Smelter Yard in the middle links everything but is walled off from both spawns, so no lane runs spawn to spawn.

## Tactical identity
Diagonal map: spawns in opposite corners, A on the north wall, B on the east wall. B is a raised kiln floor (+1.5 m) reached by three ramps; the Smelter Yard in the middle links everything and is walled off from both spawns.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 48384 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 4.8 s
- def spawn → B Site: 5.1 s
- atk spawn → A Site: 10.9 s
- atk spawn → B Site: 11.8 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Site**: A Door (attackers 10.8 s, defenders 30.4 s); A Furnace (attackers 11.1 s, defenders 11.8 s)
- **B Site**: B Main (attackers 11.7 s, defenders 25.7 s); Kiln Hall (attackers 12.3 s, defenders 11.7 s)

## Spaces
- **Objective sites:** A Site (26 x 22 m, 0 m), B Site (24 x 22 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (16):** Gantry North, East Gantry, Crane Hall, A Furnace, A Yard, A Door, Slag Walk, Smelter Yard, Ore Lane, Ingot Row, Kiln Hall, Dock Road, Mould Jog, East Dock, B Main, Coal Store

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Classic three lanes, defenders top centre, attackers bottom centre, mirrored sites in the top corners. The middle lane ran spawn to spawn.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks and site entrances. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
