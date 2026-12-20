# Rail Yard: brief

**Map id:** `06_rail_yard` · **Version:** 4 · **Structure:** 2-site, end-to-end, centred spawns · **Footprint:** 128 x 98 m · **Floor levels:** 0 m, 1.5 m

## Theme
Freight yard: long tracks, turntable, engine shed, coal siding.

## Structural idea (v2)
**End-to-end (west → east), centred.** Three long lanes, but the middle Signal Line now ends at the Turntable in front of a solid Engine Shed, so the spawns cannot see each other. The Turntable switches north to A and south to B. A and B sit well forward of the defender spawn (5.0 s and 5.3 s); defenders reach them through the Water Yard, Inspection Pit and Coal Siding.

## Tactical identity
Horizontal map with three long lanes. The north Freight ends at A, the south Coal at B (bigger, further west). The middle Signal feeds the Turntable, which switches north to A and south to B; the Engine Shed behind it is solid. v3: the Cabin branch gives A a second door on its south side, and the B Switch enters B from the west, 10 m+ from the south choke.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 36864 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 4.6 s
- def spawn → B Site: 5.8 s
- atk spawn → A Site: 11.2 s
- atk spawn → B Site: 10.3 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Site**: Tower (attackers 11.1 s, defenders can only reach it through a site); Cabin (attackers 11.3 s, defenders can only reach it through a site)
- **B Site**: B Switch (vertical) (attackers 10.2 s, defenders can only reach it through a site); B Choke (attackers 14.6 s, defenders can only reach it through a site)

## Layout (design-rules §11)
- Floor levels: 2 (0 m, 1.5 m)
- Corridor floor: 35% narrow (≤ 4 m), 30% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 14 of 19 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Site (24 x 22 m, 0 m), B Site (26 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (19):** North Track, Freight, Tower, Platform, A Switch, Signal, Turntable, Cabin, B Switch, South Track, Coal, B Choke, Loader, Depot, Tank, Engine, Pit, Sheds, Siding

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **The south B Switch runs along a 1.5 m embankment**: a ramp up from the turntable and another down into B, so that entrance is vertical. **Platform** (1.5 m) in A and **Loader** (1.5 m) in B. North Track, Freight, South Track, Coal, Depot, Pit, Sheds and Siding narrowed to 4 m. Plant spots on both sites. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). **Signal Box** (6 m) branches east from the north switch to a door in A's south wall. On B, the B Switch moved 4 m west and its door moved up B's west wall, 10.5 m from the B Choke.
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A: one attacker door (Water Tower); the Inspection Pit is the defenders'. B: the B Switch and the B Choke opened 6 m apart round B's south-west corner, so B had one front too.
- **v1** (archived in `versions/v1/`): Horizontal map with three straight parallel lanes; the middle lane ran spawn to spawn (4,550 pairs) and both sites were **2.1 s** from the defender spawn.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
