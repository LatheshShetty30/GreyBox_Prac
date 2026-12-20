# Observatory: brief

**Map id:** `03_observatory` · **Version:** 4 · **Structure:** 3-site, end-to-end, centred spawns · **Footprint:** 122 x 110 m · **Floor levels:** 0 m, 1.5 m, 3 m, 4.5 m

## Theme
Hilltop observatory: dome, terraces, archive, lens rooms, planetarium.

## Structural idea (v2)
**End-to-end, centred, 3 sites.** The dome now stands directly in front of the defender spawn, so defenders walk round the ring (5.2 s) to reach B. The defender half is a +3 m terrace. Attackers climb into B up two side halls. B's south wall faces the Planetarium (mid) with no way through. A (archive) and C (library) are low flank sites, each with a long attacker walk and a cross-hall up to the ring.

## Tactical identity
3-site map. The dome blocks the centre: B is on a +3 m terrace south of it, reached by defenders round the ring and by attackers up two side halls; B's south wall faces the Planetarium (mid) with no way through. A (archive) and C (library) are low sites on the flanks, each with a long attacker walk and a cross-hall to the ring. v3: the Stars and Optics give A and C a second attacker way in, through the telescope halls.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 25600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → B Site: 5.2 s
- def spawn → A Site: 5.8 s
- def spawn → C Site: 6.1 s
- atk spawn → B Site: 11.0 s
- atk spawn → A Site: 11.8 s
- atk spawn → C Site: 11.4 s

## Site entrances (design-rules §9b)
Every site has at least two attacker entrances, 10 m or more apart (walk times from each spawn, other sites closed):
- **B Site**: Refractor (vertical) (attackers 10.9 s, defenders 8.8 s); Prism (vertical) (attackers 11.0 s, defenders 9.4 s)
- **A Site**: A Choke (attackers 11.7 s, defenders 10.6 s); Telescope (attackers 12.0 s, defenders 5.7 s)
- **C Site**: Gate (attackers 11.3 s, defenders 9.4 s); Lenses (attackers 13.3 s, defenders 6.0 s)

## Layout (design-rules §11)
- Floor levels: 4 (0 m, 1.5 m, 3 m, 4.5 m)
- Corridor floor: 19% narrow (≤ 4 m), 38% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 17 of 24 one word, none of three words
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **A Site**: raised position 1.7 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **C Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

## Spaces
- **Objective sites:** B Site (36 x 16 m, 3 m), A Site (24 x 16 m, 0 m), C Site (24 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (24):** West Terrace, East Terrace, Crescent, Halo, Dome, Telescope, A Choke, Garden, Colonnade, Refractor, West Cloister, Library, Balcony, Lenses, Gate, Portico, Prism, East Cloister, Planetarium, West Arcade, East Arcade, Steps, Stars, Optics

## Versions
- **v4** (current): layout rules from the Valorant comparison (design-rules §11). **Dome** (4.5 m, 1.5 m above B's terrace) and **Balcony** (1.5 m inside C). Crescent, Halo, Colonnade and Portico narrowed to 4 m. Plant spots on all three sites. Callouts shortened to one word where possible.
- **v3** (archived in `versions/v3/`): every site gets a second attacker entrance (2026-12-19 review). **Star Corridor** (4 m) runs north from the low end of the B Telescope Hall to the A Telescope Hall and a door in A's east wall. **Lens Corridor** (4 m) runs from the East Arcade past the B Lens Room to the C Lens Hall and a door in C's west wall.
- **v2** (archived in `versions/v2/`): redesigned for spawn safety and variety. Fault found later: A had one attacker door (A Choke) and C had one (C Gate). B already had two halls, one each side.
- **v1** (archived in `versions/v1/`): Ring corridor round a solid dome, with B on a +3 m terrace **0.7 s** from the defender spawn: B was effectively part of spawn.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines, shortest spawn → site walks, site entrances, plant spots and post-plant lines. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
