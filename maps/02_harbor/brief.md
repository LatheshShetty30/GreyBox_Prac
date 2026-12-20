# Harbor: brief

**Map id:** `02_harbor` · **Version:** 4 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 118 x 88 m · **Floor levels:** 0 m, 1.5 m, 3 m

## Theme
Fishing harbour: quays, fish market, pier, cold-store warehouse.

## Structural idea (v2)
**End-to-end, offset (west → east).** The harbour basin is a solid mass in the middle, so every route bends round the water. Attackers go by the north quay to the open A Pier, or by the cannery to the enclosed B Warehouse. The Fish Market south of the basin is the only short cut, with a slipway up to A and a dog-leg crate alley into B.

## Tactical identity
West-to-east map with offset spawns. The basin blocks the middle: attackers go round it by the north quay to the open A Pier or by the cannery to the enclosed B Warehouse. The Fish Market south of the basin is the only short cut, with a slipway up to A and a crate alley into B. The Hatch off the Scales gives B a second, northern front (v3).

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 37632 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Pier: 4.6 s
- def spawn → B Warehouse: 5.5 s
- atk spawn → A Pier: 10.0 s
- atk spawn → B Warehouse: 9.9 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Pier**: Slipway (vertical) (attackers 9.9 s, defenders can only reach it through a site); Nets (vertical) (attackers 10.1 s, defenders can only reach it through a site)
- **B Warehouse**: Crates (attackers 9.8 s, defenders can only reach it through a site); Hatch (attackers 11.4 s, defenders can only reach it through a site)

## Layout (design-rules §11)
- Floor levels: 3 (0 m, 1.5 m, 3 m)
- Corridor floor: 21% narrow (≤ 4 m), 39% open (≥ 10 m)
- Vertical or third attacker entrance: A Pier
- Callouts: 16 of 17 one word, none of three words
- **A Pier**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Warehouse**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Pier (22 x 16 m, 1.5 m), B Warehouse (24 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (17):** Ropes, Quay, Nets, Deck, Slipway, Office, Bait, Fish Market, Scales, Gallery, Wharf, Cannery, Boats, Crates, Loft, Ice, Hatch

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **A Pier is now a deck 1.5 m above the quay.** Nets, the Office and the Slipway each climb onto it; the Slipway stair ends at the pier edge, so that entrance is vertical. **Deck** (3 m) inside A and **Loft** (1.5 m) inside B. Ropes, Wharf, Crates, Gallery, Ice and Hatch narrowed to 4 m. Plant spots on both sites. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). **Hall Door** (6 x 6 m) from the end of the Fish Hall into B's north wall. B now has a west front (Crate Alley / Boat Lane) and a north front through mid.
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: B Warehouse: Crate Alley and Boat Lane opened side by side into B's west wall (12 m of opening). On the plan that looked like two ways in; to a defender it is one door.
- **v1** (archived in `versions/v1/`): Defenders top, attackers bottom, twin mid lanes around an open Fish Market, mirrored sites.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
