# Monastery: brief

**Map id:** `05_monastery` · **Version:** 4 · **Structure:** 2-site, end-to-end, centred spawns · **Footprint:** 102 x 120 m · **Floor levels:** 0 m, 1.5 m, 3 m, 4.5 m

## Theme
Mountain monastery: pilgrim road, switchbacks, cloister court, chapter house.

## Structural idea (v2)
**End-to-end, centred, lopsided.** Every attack is still uphill (0 → 1.5 → 3 m, defenders at 4.5 m), but A is high (+3 m) and far west, reached by a long switchback, while B is lower (+1.5 m) on the east. The solid Chapter House stands between the spawns. The Cloister Court is mid, with prayer steps up to A, a bell-tower stair to B and two ramped passages to the switchback and vineyard.

## Tactical identity
Every attack is uphill: attackers start at 0 m, B sits at +1.5 m, A at +3 m and the defenders at +4.5 m. The Chapter House blocks the centre; the Court below it is mid, with prayer steps up to A and a bell-tower stair to B. v3: the Cells runs from the top of the Prayer to a second door in A's east wall.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 22400 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Scriptorium: 5.2 s
- def spawn → B Refectory: 6.7 s
- atk spawn → A Scriptorium: 12.6 s
- atk spawn → B Refectory: 9.3 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Scriptorium**: A Choke (attackers 12.5 s, defenders can only reach it through a site); Cells (attackers 12.7 s, defenders can only reach it through a site)
- **B Refectory**: Tower (vertical) (attackers 9.3 s, defenders can only reach it through a site); B Choke (attackers 12.0 s, defenders can only reach it through a site)

## Layout (design-rules §11)
- Floor levels: 4 (0 m, 1.5 m, 3 m, 4.5 m)
- Corridor floor: 20% narrow (≤ 4 m), 33% open (≥ 10 m)
- Vertical or third attacker entrance: B Refectory
- Callouts: 16 of 18 one word, none of three words
- **A Scriptorium**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Refectory**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Scriptorium (24 x 18 m, 3 m), B Refectory (26 x 20 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (18):** Parapet, Abbot, Lectern, A Choke, Herbs, Cells, Switchback, Pilgrim, Pulpit, B Choke, Vineyard, Cloister, Tower, Court, Gate, Crypt, Vault, Prayer

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **Lectern** (4.5 m, 1.5 m above A) and **Pulpit** (3 m, 1.5 m above B). The Tower walk was shortened so its stair (now 6 m, 14°) rises right at B's west door: a vertical entrance. Parapet, Abbot, the Switchback and the Gate narrowed to 4 m. Two A cover boxes moved off the new Lectern stair. Plant spots on both sites. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). **Cell Corridor** (4 m, +3 m) runs north from the top of the Prayer Steps to a door in A's east wall. A is now hit from the south (Herb Garden) and the east (Cell Corridor).
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A Scriptorium had one attacker door: A Choke off the Herb Garden.
- **v1** (archived in `versions/v1/`): Uphill symmetric layout with a straight central axis from the attacker gate to the defender terrace (7,164 sightline pairs).

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
