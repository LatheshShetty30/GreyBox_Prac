# Market: brief

**Map id:** `10_market` · **Version:** 2 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 100 x 104 m · **Floor levels:** 0 m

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
- **A Site**: Ink Alley (attackers 9.6 s, defenders 5.7 s); Scribe Alley (attackers 12.0 s, defenders 17.7 s)
- **B Site**: Dye Alley (attackers 9.1 s, defenders 6.5 s); Silk Alley (attackers 9.7 s, defenders 19.2 s)

## Spaces
- **Objective sites:** A Site (22 x 22 m, 0 m), B Site (24 x 22 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (17):** Lantern Street, Scribe Alley, Silk Row, Silk Turn, Silk Alley, Spice Steps, Spice Landing, Cat Lane West, Cat Lane East, Bazaar, Ink Alley, Dye Alley, Fish Stalls, Well Lane, Pottery Lane, Kiln Steps, Bead Lane

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Dense alleys with defenders top, attackers bottom and a straight bazaar axis between the spawns (1,376 pairs).

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks and site entrances. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
