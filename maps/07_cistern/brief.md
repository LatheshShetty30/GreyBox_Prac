# Cistern: brief

**Map id:** `07_cistern` · **Version:** 4 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 92 x 106 m · **Floor levels:** 0 m, 1.5 m

## Theme
Underground waterworks: valve hall, settling tank, culverts, sluices, overflows.

## Structural idea (v2)
**End-to-end, offset, compact.** Attackers enter at the bottom-left inlet, defenders hold the valve hall top-right. The Settling Tank in the middle opens into each site through **two parallel tunnels** a few metres apart (culverts to A, sluices to B), so a site can be hit from the tank on two lines at once. The attackers' main routes go round the outside through the overflows.

## Tactical identity
Compact tunnel map (4-6 m passages). The shared Tank opens into each site through a pair of tunnels (culverts to A, sluices to B). A pair a few metres apart is one front, so each site also has a way in from the outer galleries (A Choke, B Choke). Spawns are offset, not facing.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 19600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 5.5 s
- def spawn → B Site: 4.7 s
- atk spawn → A Site: 9.5 s
- atk spawn → B Site: 10.0 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Site**: A Choke (attackers 9.4 s, defenders 16.0 s); Culvert High (attackers 9.6 s, defenders 6.3 s)
- **B Site**: Sluice North (attackers 9.9 s, defenders 4.6 s); B Choke (vertical) (attackers 12.3 s, defenders 15.4 s)

## Layout (design-rules §11)
- Floor levels: 2 (0 m, 1.5 m)
- Corridor floor: 17% narrow (≤ 4 m), 47% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 13 of 21 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Site (22 x 20 m, 0 m), B Site (24 x 20 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (21):** Valves, Pumps, Filters, Shaft, Drain, Weir, Ledge, Tank, Culvert High, Culvert Low, Sluice North, Sluice South, Inlet, Bend, Overflow West, Gallery, A Choke, Grate, Overflow East, Rise, B Choke

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **Overflow East is a raised channel (1.5 m)**, and the **Rise** is an 8 m stair down from it into the B Choke: a vertical entrance. **Weir** (1.5 m) on A's west wall and **Ledge** (1.5 m) in B's north-east corner. Plant spots on both sites. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). **A Choke** moved 10 m west, reached by a re-cut Grate West dog-leg from the West Gallery. A is now hit from the tank (culverts, east) and from the gallery (south-west), 10 m+ apart.
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A: the two culverts and A Choke all opened within 6 m of A's south-east corner, so A had **one** front. The v2 brief sold the twin culverts as "two lines at once". Two tunnels 2 m apart are one door to a defender.
- **v1** (archived in `versions/v1/`): Compact tunnels with spawns facing each other down the central tank (1,403 pairs) and 8.1 s attacker walks.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
