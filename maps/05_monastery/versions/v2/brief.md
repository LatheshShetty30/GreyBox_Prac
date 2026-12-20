# Monastery: brief

**Map id:** `05_monastery` · **Version:** 2 · **Structure:** 2-site, end-to-end, centred spawns · **Footprint:** 102 x 120 m · **Floor levels:** 0 m, 1.5 m, 3 m, 4.5 m

## Theme
Mountain monastery: pilgrim road, switchbacks, cloister court, chapter house.

## Structural idea (v2)
**End-to-end, centred, lopsided.** Every attack is still uphill (0 → 1.5 → 3 m, defenders at 4.5 m), but A is high (+3 m) and far west, reached by a long switchback, while B is lower (+1.5 m) on the east. The solid Chapter House stands between the spawns. The Cloister Court is mid, with prayer steps up to A, a bell-tower stair to B and two ramped passages to the switchback and vineyard.

## Tactical identity
Every attack is uphill: attackers start at 0 m, B sits at +1.5 m, A at +3 m and the defenders at +4.5 m. The Chapter House blocks the centre; the Cloister Court below it is mid, with prayer steps up to A and a bell-tower stair to B.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 22400 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Scriptorium: 5.2 s
- def spawn → B Refectory: 6.7 s
- atk spawn → A Scriptorium: 12.3 s
- atk spawn → B Refectory: 9.3 s

## Spaces
- **Objective sites:** A Scriptorium (24 x 18 m, 3 m), B Refectory (26 x 20 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (15):** Bell Walk, Abbot Walk, A Choke, Herb Garden, Switchback, Pilgrim Road, B Choke, Vineyard, Lower Cloister, Bell Tower, Cloister Court, Gate Steps, West Passage, East Passage, Prayer Steps

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Uphill symmetric layout with a straight central axis from the attacker gate to the defender terrace (7,164 sightline pairs).

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
