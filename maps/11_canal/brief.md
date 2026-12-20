# Canal: brief

**Map id:** `11_canal` · **Version:** 4 · **Structure:** 3-site, diagonal spawns · **Footprint:** 124 x 102 m · **Floor levels:** 0 m, 1.5 m, 3 m

## Theme
Canal district: quays, lock gate, grand bridge, fish steps, basin walk.

## Structural idea (v2)
**Diagonal, 3 sites.** The canal (solid) runs corner to corner and splits the map. All three sites are on the defenders' north-west bank; B is in the middle of the bank, 5.4 s from spawn. Attackers cross at the Lock Keeper Bridge (A), the Grand Bridge (B) or the raised Fish Bridge ramp (C, +1.5 m). Warehouse Lane gives attackers a rotation on their own bank.

## Tactical identity
Diagonal 3-site map. The canal splits the map corner to corner; the defenders hold the whole north-west bank with A, B and C spread along it. Attackers cross at the Keeper (A), the Grand Bridge (B) or the raised Fish Bridge ramp (C, +1.5 m). v3: a second crossing for A (Lift Bridge) and B (Sluice Bridge), so no site has a single bridge.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 32256 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 7.8 s
- def spawn → B Site: 5.4 s
- def spawn → C Site: 7.2 s
- atk spawn → A Site: 11.5 s
- atk spawn → B Site: 10.9 s
- atk spawn → C Site: 11.8 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **A Site**: Lift Bridge (attackers 11.4 s, defenders can only reach it through a site); Keeper (attackers 12.0 s, defenders can only reach it through a site)
- **B Site**: Grand Bridge (attackers 10.8 s, defenders can only reach it through a site); Sluice Bridge (attackers 11.1 s, defenders can only reach it through a site)
- **C Site**: Fish Bridge (vertical) (attackers 11.7 s, defenders can only reach it through a site); Basin (vertical) (attackers 14.7 s, defenders can only reach it through a site)

## Layout (design-rules §11)
- Floor levels: 3 (0 m, 1.5 m, 3 m)
- Corridor floor: 32% narrow (≤ 4 m), 30% open (≥ 10 m)
- Vertical or third attacker entrance: C Site
- Callouts: 16 of 22 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **C Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** A Site (24 x 20 m, 0 m), B Site (22 x 20 m, 0 m), C Site (22 x 24 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (22):** Quay, Towpath, Lock, Lockside, Crane, Barge, Belfry, Bank, Basin, Embankment, Keeper, Steps, Market Street, Warehouse, Promenade, Grand Bridge, Esplanade, Fish Steps, Ropes, Fish Bridge, Lift Bridge, Sluice Bridge

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **Crane** (1.5 m) in A, **Barge** (1.5 m) in B and **Belfry** (3 m, 1.5 m above C). Towpath, Embankment, Quay, Market Street, Warehouse and the east promenade narrowed to 4 m. Plant spots on all three sites. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). **Lift Bridge** runs from the top of Market Street to A's south wall (10.5 m from the Lock Keeper Bridge). **Sluice Bridge** runs from the Promenade to a door in B's east wall (11.7 m from the Grand Bridge).
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A had one crossing (Lock Keeper Bridge) and B had one (Grand Bridge). On a canal map that means one bridge to hold per site.
- **v1** (archived in `versions/v1/`): 3-site with a horizontal canal and five bridges; central B **1.6 s** from the defender spawn and 4,235 spawn sightline pairs.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
