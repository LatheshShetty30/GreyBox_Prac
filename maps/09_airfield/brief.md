# Airfield: brief

**Map id:** `09_airfield` · **Version:** 4 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 130 x 110 m · **Floor levels:** 0 m, 1.5 m, 3 m

## Theme
Regional airfield: hangars, terminal, fuel depot, taxiways, apron.

## Structural idea (v2)
**End-to-end, offset, long range.** The spawns are 20 m apart sideways. A Hangar (west) and B Hangar (east) are entered from the defender side through back doors at the far ends of the taxiways, not next to spawn. The wide Apron through the middle links both hangars through small taxi doors, with crates breaking its 60 m sightlines. The Terminal and Fuel Depot masses keep the spawns out of sight of each other.

## Tactical identity
Long-range map. A Hangar (west, lower) and B Hangar (east, higher) are reached by long outer roads; the wide Apron through the middle links both hangars through taxi doors set up the hangar sides, 12 m+ from the main chokes, with crates breaking its 60 m sightlines.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 25600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Hangar: 4.9 s
- def spawn → B Hangar: 7.0 s
- atk spawn → A Hangar: 13.7 s
- atk spawn → B Hangar: 13.0 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Hangar**: A Door (attackers 13.6 s, defenders 16.8 s); A Choke (attackers 13.7 s, defenders 17.9 s)
- **B Hangar**: B Door (vertical) (attackers 13.0 s, defenders 12.7 s); B Choke (vertical) (attackers 13.5 s, defenders 30.7 s)

## Layout (design-rules §11)
- Floor levels: 3 (0 m, 1.5 m, 3 m)
- Corridor floor: 26% narrow (≤ 4 m), 42% open (≥ 10 m)
- Vertical or third attacker entrance: B Hangar
- Callouts: 14 of 22 one word, none of three words
- **A Hangar**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Hangar**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Hangar (24 x 36 m, 0 m), B Hangar (26 x 24 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (22):** Taxiway, A Rear, Tarmac, B Rear, Gate, Office, Catwalk, Apron, A Lane, A Door, B Lane, B Door, Stands, Cargo, Hangars, A Choke, Terminal, Service, B Choke, Fuel, Bowser, Depot

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **B Hangar stands on a 1.5 m plinth**, with stairs at B Rear, the B Choke and the B Lane; the lane stair ends at the side door, so it is a vertical entrance. **Office** (1.5 m) in A and **Catwalk** (3 m, 1.5 m above the hangar floor) in B. Hangars, A Choke, Service and B Choke narrowed to 4 m. Plant spots on both hangars. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). New **taxi lanes** take each taxi door up the hangar side: A's to the middle of its east wall (16 m from A Choke), B's to the top of its west wall (13 m from B Choke). A 2 m wall keeps each lane from opening along the whole hangar side.
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A: A Taxi Door and A Choke opened 8.5 m apart at A's south-east corner. B: B Taxi Door and B Choke were side by side on B's south wall, 2 m apart. Both hangars had one front.
- **v1** (archived in `versions/v1/`): Long-range apron map with spawns facing each other across the open middle (8,644 pairs).

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
