# Observatory: brief

**Map id:** `03_observatory` · **Version:** 3 · **Structure:** 3-site, end-to-end, centred spawns · **Footprint:** 122 x 110 m · **Floor levels:** 0 m, 3 m

## Theme
Hilltop observatory: dome, terraces, archive, lens rooms, planetarium.

## Structural idea (v2)
**End-to-end, centred, 3 sites.** The dome now stands directly in front of the defender spawn, so defenders walk round the ring (5.2 s) to reach B. The defender half is a +3 m terrace. Attackers climb into B up two side halls. B's south wall faces the Planetarium (mid) with no way through. A (archive) and C (library) are low flank sites, each with a long attacker walk and a cross-hall up to the ring.

## Tactical identity
3-site map. The dome blocks the centre: B is on a +3 m terrace south of it, reached by defenders round the ring and by attackers up two side halls; B's south wall faces the Planetarium (mid) with no way through. A (archive) and C (library) are low sites on the flanks, each with a long attacker walk and a cross-hall to the ring. v3: the Star Corridor and Lens Corridor give A and C a second attacker way in, through the telescope halls.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 25600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → B Site: 5.2 s
- def spawn → A Site: 5.6 s
- def spawn → C Site: 5.9 s
- atk spawn → B Site: 11.0 s
- atk spawn → A Site: 11.8 s
- atk spawn → C Site: 11.5 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **B Site**: B Telescope Hall (attackers 10.9 s, defenders 8.7 s); B Lens Room (attackers 11.0 s, defenders 9.3 s)
- **A Site**: A Choke (attackers 11.7 s, defenders 10.4 s); A Telescope Hall (attackers 12.0 s, defenders 5.5 s)
- **C Site**: C Gate (attackers 11.4 s, defenders 9.4 s); C Lens Hall (attackers 13.3 s, defenders 5.8 s)

## Spaces
- **Objective sites:** B Site (36 x 16 m, 3 m), A Site (24 x 16 m, 0 m), C Site (24 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (22):** West Terrace, East Terrace, Ring West, Ring East, A Telescope Hall, A Choke, A Garden, West Walk, B Telescope Hall, West Cloister, C Library, C Lens Hall, C Gate, East Walk, B Lens Room, East Cloister, Planetarium, West Arcade, East Arcade, Planetarium Steps, Star Corridor, Lens Corridor

## Versions
- **v3** (current): every site gets a second attacker entrance (2026-12-19 review). **Star Corridor** (4 m) runs north from the low end of the B Telescope Hall to the A Telescope Hall and a door in A's east wall. **Lens Corridor** (4 m) runs from the East Arcade past the B Lens Room to the C Lens Hall and a door in C's west wall.
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A had one attacker door (A Choke) and C had one (C Gate). B already had two halls, one each side.
- **v1** (archived in `versions/v1/`): Ring corridor round a solid dome, with B on a +3 m terrace **0.7 s** from the defender spawn: B was effectively part of spawn.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks and site entrances. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
