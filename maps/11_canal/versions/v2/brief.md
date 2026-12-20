# Canal: brief

**Map id:** `11_canal` · **Version:** 2 · **Structure:** 3-site, diagonal spawns · **Footprint:** 124 x 102 m · **Floor levels:** 0 m, 1.5 m

## Theme
Canal district: quays, lock gate, grand bridge, fish steps, basin walk.

## Structural idea (v2)
**Diagonal, 3 sites.** The canal (solid) runs corner to corner and splits the map. All three sites are on the defenders' north-west bank; B is in the middle of the bank, 5.4 s from spawn. Attackers cross at the Lock Keeper Bridge (A), the Grand Bridge (B) or the raised Fish Bridge ramp (C, +1.5 m). Warehouse Lane gives attackers a rotation on their own bank.

## Tactical identity
Diagonal 3-site map. The canal splits the map corner to corner; the defenders hold the whole north-west bank with A, B and C spread along it. Attackers cross at the Lock Keeper Bridge (A), the Grand Bridge (B) or the raised Fish Bridge ramp (C, +1.5 m).

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 32256 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 7.8 s
- def spawn → B Site: 5.4 s
- def spawn → C Site: 7.2 s
- atk spawn → A Site: 11.7 s
- atk spawn → B Site: 10.7 s
- atk spawn → C Site: 11.8 s

## Spaces
- **Objective sites:** A Site (24 x 20 m, 0 m), B Site (22 x 20 m, 0 m), C Site (22 x 24 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (17):** North Quay, West Quay, Lock Gate, Lock Walk, Canal Walk, Basin Walk, East Embankment, Lock Keeper Bridge, Spawn Steps, Market Street, Warehouse Lane, Promenade, Grand Bridge, South Embankment, Fish Steps, Rope Walk, Fish Bridge

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): 3-site with a horizontal canal and five bridges; central B **1.6 s** from the defender spawn and 4,235 spawn sightline pairs.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
