# Greenhouse: brief

**Map id:** `08_greenhouse` · **Version:** 3 · **Structure:** 3-site, end-to-end, centred spawns · **Footprint:** 134 x 98 m · **Floor levels:** 0 m

## Theme
Botanical glasshouses: palm house, orchid room, fountain court, fern and cactus walks.

## Structural idea (v2)
**End-to-end (west → east), centred, 3 sites stacked north / centre / south.** The solid Palm House stands between B and the defender spawn, so defenders go round either side (5.8 s). A and C sit at the ends of long outer paths. Attackers reach B through two arches off the Fountain Court. Their way into the court drops south through the Cold Frame and enters from below, so no straight line from spawn reaches B.

## Tactical identity
West-to-east 3-site map. A (north) and C (south) sit at the end of long outer paths; B in the centre is contested early: attackers reach it by Arch South off the Fountain Court or by the Glass Passage, which also has a door into A; Seedling Row drops from Arch South into C. Defenders go round either side of the solid Palm House.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 36864 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 6.4 s
- def spawn → B Site: 5.8 s
- def spawn → C Site: 5.3 s
- atk spawn → A Site: 12.8 s
- atk spawn → B Site: 9.4 s
- atk spawn → C Site: 9.6 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Site**: Glass Passage (attackers 12.7 s, defenders can only reach it through a site); Seed Walk (attackers 13.1 s, defenders can only reach it through a site)
- **B Site**: Arch South (attackers 9.3 s, defenders can only reach it through a site); Glass Passage (attackers 13.6 s, defenders can only reach it through a site)
- **C Site**: Moss Walk (attackers 9.6 s, defenders can only reach it through a site); Seedling Row (attackers 10.3 s, defenders can only reach it through a site)

## Spaces
- **Objective sites:** A Site (24 x 20 m, 0 m), B Site (20 x 20 m, 0 m), C Site (28 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (21):** West Path, Orchid Room, Seed Walk, East Path, Tool Shed, Cold Frame, Potting Shed, Fountain Court, Vine Arch, Arch North, Glass Passage, Seedling Row, Arch South, Fern Walk, Cactus Walk, South Path, Lily Lane, Moss Walk, Lily Arch, Cactus Path, Pond Walk

## Versions
- **v3** (current): every site gets a second attacker entrance (2026-12-19 review). **Arch North** now stops short of B and turns north into the **Glass Passage**, which has a door into A's south wall and a door into B's north wall. **Seedling Row** drops from Arch South into C's north wall. Each site now has an outer-path front and a mid front.
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: All three sites had one front: A only from Seed Walk, C only from Moss Walk, and B's two arches opened 8 m apart on the same wall.
- **v1** (archived in `versions/v1/`): 3-site with B in the centre **1.9 s** from the defender spawn, and the attacker spawn could see into B.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks and site entrances. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
