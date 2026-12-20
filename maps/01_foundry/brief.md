# Foundry: brief

**Map id:** `01_foundry` · **Version:** 4 · **Structure:** 2-site, diagonal spawns · **Footprint:** 110 x 102 m · **Floor levels:** 0 m, 1.5 m, 3 m

## Theme
Steelworks: smelter yard, gantries, kiln floor, slag walk.

## Structural idea (v2)
**Diagonal.** Spawns sit in opposite corners (defenders north-east, attackers south-west). A is on the north wall, B on the east wall, raised +1.5 m with three ramps. The Smelter Yard in the middle links everything but is walled off from both spawns, so no lane runs spawn to spawn.

## Tactical identity
Diagonal map: spawns in opposite corners, A on the north wall, B on the east wall. B is a raised kiln floor (+1.5 m) reached by three ramps; the Smelter in the middle links everything and is walled off from both spawns.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 48384 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 4.8 s
- def spawn → B Site: 5.1 s
- atk spawn → A Site: 11.2 s
- atk spawn → B Site: 11.8 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Site**: A Door (attackers 11.2 s, defenders 31.4 s); Furnace (attackers 11.4 s, defenders 12.0 s)
- **B Site**: B Main (vertical) (attackers 11.7 s, defenders 25.9 s); Kiln (vertical) (attackers 12.5 s, defenders 11.7 s)

## Layout (design-rules §11)
- Floor levels: 3 (0 m, 1.5 m, 3 m)
- Corridor floor: 18% narrow (≤ 4 m), 53% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 15 of 18 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Site (26 x 22 m, 0 m), B Site (24 x 22 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (18):** Gantry, Rails, Crane, Furnace, Yard, A Door, Slag, Smelter, Ore, Ingots, Kiln, Docks, Moulds, East Dock, B Main, Coal, Ladle, Hopper

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **Ladle** (1.5 m) in A's north-west corner and **Hopper** (3 m, 1.5 m above the kiln floor) in B's south-east corner, each with its own stair. Crane, Furnace, Slag, Ore, Moulds and the A Door narrowed to 4 m. Plant spots on both sites. Callouts shortened to one word where possible.
- **v2** (archived in `versions/v2/`): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Classic three lanes, defenders top centre, attackers bottom centre, mirrored sites in the top corners. The middle lane ran spawn to spawn.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
