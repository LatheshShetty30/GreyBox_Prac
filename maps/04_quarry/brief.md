# Quarry: brief

**Map id:** `04_quarry` · **Version:** 4 · **Structure:** 2-site, diagonal spawns · **Footprint:** 106 x 94 m · **Floor levels:** 0 m, 1.5 m, 4.5 m

## Theme
Open-cut quarry: rim roads, crusher, spoil heaps, a central ridge.

## Structural idea (v2)
**Diagonal.** Attackers north-west, defenders south-east. Both sites are pits (0 m) cut into a +1.5 m rim: A on the east rim, B on the south rim. The +4.5 m Ridge fills the centre, blocks the spawn-to-spawn line and drops into both pits. Attackers either walk the long rim roads round the outside or take the Ridge through the middle.

## Tactical identity
Diagonal map. A pit sits on the east rim, B pit on the south rim; attackers walk the long rim roads round the outside or take the Ridge (+4.5 m) through the middle, which overlooks both pits and drops into each (into A low on its west wall, 12 m from the Crusher door).

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 24192 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Pit: 4.8 s
- def spawn → B Pit: 4.8 s
- atk spawn → A Pit: 10.2 s
- atk spawn → B Pit: 11.0 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Pit**: Crusher (vertical) (attackers 10.1 s, defenders 29.9 s); Ridge (vertical) (attackers 11.4 s, defenders 11.1 s)
- **B Pit**: Ridge (vertical) (attackers 10.9 s, defenders 12.2 s); Spoil (vertical) (attackers 11.3 s, defenders 24.8 s)

## Layout (design-rules §11)
- Floor levels: 3 (0 m, 1.5 m, 4.5 m)
- Corridor floor: 39% narrow (≤ 4 m), 33% open (≥ 10 m)
- Vertical or third attacker entrance: A Pit, B Pit
- Callouts: 10 of 10 one word, none of three words
- **A Pit**: raised position 2.6 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Pit**: raised position 2.4 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Pit (26 x 20 m, 0 m), B Pit (24 x 22 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (10):** Rim, Weighbridge, Crusher, Haul, Scarp, Spoil, Track, Path, Ridge, Workshop

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). The rim roads (Rim, Weighbridge, Crusher, Haul, Scarp, Spoil, Track) narrowed to 4 m: they now read as cut paths along the pit edges, against the open Ridge. Plant spots in both pits. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). The **Ridge Drop A** ramp moved 8 m south. It now meets A's west wall 12 m from the Crusher door, so A is hit from the rim (north) and from the Ridge (west).
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A Pit: the Crusher ramp and the Ridge drop both met A's north-west corner, 9 m apart. Two ramps, one front.
- **v1** (archived in `versions/v1/`): Defenders top, attackers bottom, two sunken pits mirrored left and right, a ridge in the middle in line with both spawns.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
