# Market: brief

**Map id:** `10_market` · **Version:** 4 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 100 x 104 m · **Floor levels:** 0 m, 1.5 m

## Theme
Old-town bazaar: lantern street, spice steps, silk row, dye works, pottery lane.

## Structural idea (v2)
**End-to-end, offset, flipped.** Attackers start in the north-east, defenders in the south-west (the only map with attackers at the top). Each site has an outer alley and a bazaar alley (4–6 m chokes). The Cat Lanes give attackers a north-side rotation; defenders own the pottery lanes in the south.

## Tactical identity
The densest route network in the collection, with attackers in the north. Each site has an outer alley and a bazaar alley (4-6 m chokes); the Cat Lanes give attackers a north-side rotation, and the defenders own the pottery lanes in the south.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 19600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 4.6 s
- def spawn → B Site: 6.1 s
- atk spawn → A Site: 9.7 s
- atk spawn → B Site: 9.2 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Site**: Ink (attackers 9.6 s, defenders 5.7 s); Scribes (attackers 12.0 s, defenders 17.7 s)
- **B Site**: Dye (attackers 9.1 s, defenders 6.5 s); Weavers (vertical) (attackers 9.7 s, defenders 19.2 s)

## Layout (design-rules §11)
- Floor levels: 2 (0 m, 1.5 m)
- Corridor floor: 24% narrow (≤ 4 m), 37% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 19 of 19 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Site (22 x 22 m, 0 m), B Site (24 x 22 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (19):** Lanterns, Scribes, Silk, Turn, Weavers, Spice, Landing, Cats, Strays, Awning, Stall, Bazaar, Ink, Dye, Stalls, Well, Pottery, Kiln, Beads

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **The Silk Turn and the Weavers form an upper street 1.5 m up**: a stair from Silk, a stair from Strays, and the Weavers stair down into B, which makes it a vertical entrance. **Awning** (1.5 m) in A and **Stall** (1.5 m) in B. Plant spots on both sites. Two cover boxes moved off the new stairs. Callouts shortened to one word where possible.
- **v2** (archived in `versions/v2/`): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Dense alleys with defenders top, attackers bottom and a straight bazaar axis between the spawns (1,376 pairs).

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
