# Original map collection (01–11)

Eleven original tactical-shooter layouts, each in three forms built from one `spec.json`:
a 2D architectural plan, a **static greyscale floor plan** in UE5 (`L_<id>`: no movement, no camera
controls, no interactive objects, by request), and a **lit 3D greybox** in UE5 (`L_<id>_3D`: real
heights, wedge ramps, Blender crate props, walkable with the template character).
Every layout was designed for this project and is not based on any shipped map.

![All eleven floor plans](../portfolio/images/collection_contact_sheet.png)

![All eleven 3D levels](../portfolio/images/ue_3d_contact_sheet.png)

| # | Map | Ver | Sites | Spawns | Footprint | Theme | Structure |
|---|-----|-----|-------|--------|-----------|-------|-----------|
| 01 | [Foundry](01_foundry/brief.md) | v4 | 2 | diagonal | 110 x 102 m | Steelworks | Diagonal: spawns in opposite corners; A on the north wall, B a +1.5 m kiln floor on the east wall; the Smelter Yard links both but is walled off from both spawns; v4: Ladle (A) and Hopper (B) raised posts, 4 m side corridors |
| 02 | [Harbor](02_harbor/brief.md) | v4 | 2 | end-to-end, offset | 118 x 88 m | Fishing harbour | West → east; a solid harbour basin fills the middle, so every route bends round the water; open pier A, enclosed warehouse B; v3: Hall Door gives B a north front; v4: A is a 1.5 m pier deck climbed from the Slipway, Nets and Office |
| 03 | [Observatory](03_observatory/brief.md) | v4 | 3 | end-to-end, centred | 122 x 110 m | Hilltop observatory | The dome stands in front of the defender spawn; B is a +3 m terrace reached round the ring; low flank sites A and C; v3: Star and Lens corridors give A and C a second way in; v4: Dome above B, Balcony in C, 4 m ring and side walks |
| 04 | [Quarry](04_quarry/brief.md) | v4 | 2 | diagonal | 106 x 94 m | Open-cut quarry | Diagonal: both sites are pits in a +1.5 m rim; a +4.5 m Ridge in the centre blocks the spawn line and drops into both; v3: Ridge drop moved 12 m clear of A's Crusher door; v4: rim roads cut to 4 m paths |
| 05 | [Monastery](05_monastery/brief.md) | v4 | 2 | end-to-end, centred | 102 x 120 m | Mountain monastery | Every attack is uphill (0 → 1.5 → 3 m, defenders 4.5 m); lopsided: high far-west A by a switchback, lower B east; v3: Cells corridor gives A an east door; v4: Lectern (A), Pulpit (B), Tower stair rises at B's door |
| 06 | [Rail Yard](06_rail_yard/brief.md) | v4 | 2 | end-to-end, centred | 128 x 98 m | Freight yard | West → east, three long lanes; the middle lane ends at a turntable in front of a solid engine shed and switches to both sites; v3: Signal Box door into A, B Switch moved clear of the B Choke; v4: south switch on a 1.5 m embankment that drops into B |
| 07 | [Cistern](07_cistern/brief.md) | v4 | 2 | end-to-end, offset | 92 x 106 m | Underground waterworks | Compact tunnels, offset spawns; a shared tank opens into each site through two parallel tunnels; v3: A Choke moved 10 m west of the culverts; v4: raised overflow channel, the Rise stairs down into B |
| 08 | [Greenhouse](08_greenhouse/brief.md) | v4 | 3 | end-to-end, centred | 134 x 98 m | Botanical glasshouses | West → east, three sites stacked north / centre / south; the solid Palm House keeps defenders from walking onto B; v3: Glass Passage (A and B) and Seedling Row (C) from mid; v4: B is a 1.5 m dais climbed from all four doors |
| 09 | [Airfield](09_airfield/brief.md) | v4 | 2 | end-to-end, offset | 130 x 110 m | Regional airfield | Long range, offset spawns; hangars entered through back doors; a 60 m apron with crates links both; v3: taxi doors moved up the hangar sides; v4: B Hangar on a 1.5 m plinth, Catwalk inside |
| 10 | [Market](10_market/brief.md) | v4 | 2 | end-to-end, offset | 100 x 104 m | Old-town bazaar | Flipped (attackers north), offset; densest alleys: an outer and a bazaar alley into each site, 4–6 m chokes; v4: upper street (Turn, Weavers) stairs down into B |
| 11 | [Canal](11_canal/brief.md) | v4 | 3 | diagonal | 124 x 102 m | Canal district | Diagonal: a canal splits the map corner to corner; all three sites on the defenders' bank; v3: five bridges, with Lift Bridge (A) and Sluice Bridge (B) added; v4: Crane (A), Barge (B), Belfry (C) |

All 11 pass `validate_spec.py` with 0 errors and 0 warnings. Every timed route is inside the
targets in [design-rules §5](../docs/design-rules.md), and every map passes the spawn-safety checks in
[§9](../docs/design-rules.md): no spawn-to-spawn sightline, the attacker spawn sees no site, defender
spawn → site 4.6–7.8 s, attacker spawn → site 9.2–13.7 s. Every one of the 25 sites has at least two
attacker entrances 10 m or more apart ([§9b](../docs/design-rules.md)), and every map passes the layout
rules in [§11](../docs/design-rules.md): 2–4 floor levels, a raised position and a plant spot at every site,
17–39 % narrow and 30–53 % open corridor floor, and 169 of 214 callouts one word. Per-map numbers are in each
`metrics.md`; the sightlines, shortest walks, site entrances, plant spots and post-plant lines are drawn in
each `renders/checks.png`.

## v3 → v4: what the Valorant comparison changed

`docs/reference-study/collection-vs-valorant.md` compared v3 with the Valorant map pool (principles only)
and proposed five rules. Asked which to adopt, the user answered (2026-12-19, verbatim): **"all"**.

| Rule (design-rules §11) | v3 | v4 |
|---|---|---|
| ≥ 2 floor levels | 6 of 11 maps flat | 11 of 11 (2–4 levels) |
| Raised position at every site | 3 of 25 sites | 25 of 25 |
| ≥ 15 % of corridor floor ≤ 4 m wide (and ≥ 15 % ≥ 10 m) | 2 of 11 maps | 11 of 11 (17–39 % narrow, 30–53 % open) |
| One site per map with a third or vertical entrance | 4 of 11 maps | 11 of 11 (all vertical) |
| No three-word callouts, half one word | 0 of 11 maps (13 of 192 one word) | 11 of 11 (169 of 214 one word) |
| Plant spot with post-plant positions that see it | none | 25 of 25 sites, 3 working posts each |

Routes stay inside their targets (83 of 83), the spawn rules hold (defender → site 4.6–7.8 s, attacker → site
9.2–13.7 s), and the collection check still passes (0 mirror-symmetric, max similarity 0.49, mean 0.36).
What the rules don't catch yet: nearly every raised position is exactly 1.5 m above its site, and no site has
a third attacker entrance. v3 (v2 for Foundry and Market) is archived per map; the v3 contact sheet is
`portfolio/images/collection_contact_sheet_v3.png`.

## v2 → v3: one way in is one way to play

v2 passed every spawn and variety rule. Then the user asked (2026-12-19, verbatim):

> why does some maps have one entry point for attatckers this makes games too predictive

The validator had no rule for it, so it got one first (design-rules §9b): every site needs **two or more
attacker entrances at least 10 m apart**, each reached by attackers within 18 s and no more than 8 s after the
defenders. Two doors side by side count as one. Measured that way, v2 had **15 of 25 sites with a single
front, on 9 of 11 maps**. Only Foundry and Market passed as they were.

| Map | Single-front sites in v2 | v3 fix |
|---|---|---|
| Harbor | B (two west doors side by side) | Hall Door from the Fish Hall into B's north wall |
| Observatory | A, C | Star Corridor (B Telescope Hall → A) and Lens Corridor (East Arcade → C) |
| Quarry | A (two ramps 9 m apart at one corner) | Ridge drop moved 8 m south, 12 m from the Crusher door |
| Monastery | A | Cell Corridor from the top of the Prayer Steps to A's east wall |
| Rail Yard | A, B | Signal Box door into A's south wall; B Switch door moved 10.5 m from the B Choke |
| Cistern | A (twin culverts + choke within 6 m) | A Choke moved 10 m west, fed by a Grate West dog-leg |
| Greenhouse | A, B, C | Glass Passage (doors into A and B) and Seedling Row (into C) from mid |
| Airfield | A, B | Taxi doors moved up the hangar sides, 13–16 m from the chokes |
| Canal | A, B | Lift Bridge (A) and Sluice Bridge (B) |

After v3: 25 of 25 sites have two attacker entrances, all 83 routes are inside their targets, the spawn rules
still hold, and the collection check still passes (0 mirror-symmetric, max similarity 0.51, mean 0.38).
v2 is archived per map in `versions/v2/`, re-measured with the final check. The v2 contact sheet is
`portfolio/images/collection_contact_sheet_v2.png`.

## v1 → v2: the review that changed the collection

v1 (archived per map in `versions/v1/`, nothing deleted) passed every timing target and still had
three faults the user called out on 2026-12-19:

> the sites with 3 sites are really badly designed having direcr acess to site via spawn is bad design and also having line of site from spawn to other spwan means players can insta kill each others and why does all the maps look similar be better

The validator had no rule for any of them, so they became rules (design-rules §9–10) before the maps were redesigned:

| Check | v1 | v2 |
|---|---|---|
| Maps with a spawn-to-spawn sightline | **9 of 11** (up to 12,702 eye-point pairs) | **0** |
| Defender spawn → nearest site | 0.7 s (Observatory), 1.6 s (Canal), 1.9 s (Greenhouse), 2.1 s (Rail Yard) | ≥ 4.6 s on every map |
| Attacker spawn → nearest site under 9 s | 9 maps | 0 |
| Attacker spawn sees into a site | Greenhouse, Canal | none |
| Mirror-symmetric maps (≤ 3) | **10** | **0** |
| Max layout similarity between two maps (< 0.60) | **0.73** (15 pairs over) | **0.52** (mean 0.38, was 0.56) |
| Spawn arrangements (≤ 4 each) | 10 × end-to-end centred | 3 diagonal, 4 end-to-end offset, 4 end-to-end centred |

![v1 walkable masks](collection-masks-v1.png)
![v2 walkable masks](collection-masks.png)

`maps/collection-metrics.md` (v2) and `maps/collection-metrics-v1.md` hold the full tables. Each map's
`process-log.md` has the v2 entry: v1's numbers, the new structure, every failed compile and what fixed it.

## Regenerate (one command)

Close Unreal Editor, then double-click `build_maps.bat` in the repo root, or run:
```bash
python tools/greybox/run_ue_build.py                 # all maps: compile, validate, plans, UE build, capture, verify
python tools/greybox/run_ue_build.py 07_cistern      # one map
python tools/greybox/run_ue_build.py --capture-only  # re-export UE captures only
```
It opens UE5, builds and saves `/Game/Maps/L_<id>` for each map, waits for shaders, exports
`renders/ue_topdown.png`, closes UE, then checks each capture against its spec (wall alignment,
orientation, blank captures, grey levels). Blank captures are retried once automatically.
Results: `renders/ue_check.png` per map and `portfolio/images/ue_contact_sheet.png`.

The capture renders with post-processing off into an sRGB target, so its greys are the palette
values exactly (floor 247, wall 58, site letter 170). The editor viewport and PIE go through a
near-neutral post volume instead: close to the palette, with the darkest greys slightly crushed.

### The 3D levels

```bash
python tools/greybox/run_ue_build.py --3d            # all 11: Blender props, UE build, height probes, captures
python tools/greybox/run_ue_build.py --3d 04_quarry  # one map
```
Builds `/Game/Maps/L_<id>_3D` (the floor-plan levels are left alone). Every build line-traces the
centre of each floor, platform and crate and three points up each ramp, and compares the height it
hits with the spec: on 2026-12-20 that was 1,342 of 1,342 probes across the 11 maps. Captures:
`renders/ue_3d_hero.png`, `renders/ue_3d_top.png`, and `portfolio/images/ue_3d_contact_sheet.png`.
Open a level and press Play to walk it from the attacker spawn. Details: [ue5-setup §5b](../docs/ue5-setup.md).

Showreels: `python tools/greybox/run_ue_build.py --3d --reel` renders a captioned 20–24 s flight over each
3D level into `renders/showreel.mp4`, and all eleven back to back into `portfolio/images/collection_showreel.mp4`.

**Found by the 3D close-ups, not fixed yet:** site cover is templated. Almost every site uses the same
crate recipe (in site metres: a 100 + 200 cm pair near (5, 17), a 160 cm crate near (13, 7), a 100 cm
crate near (3–5, 3), one more in the far corner), and Greenhouse A matches Canal A crate for crate.
`collection_check.py` compares walkable floor only, so it never saw this. Fixing it means new cover per
site (and re-checking every post-plant sightline), plus a cover-variety rule so it can't come back.

The individual steps, if you need them:

```bash
python tools/greybox/mapgen.py --all
for f in maps/[01][0-9]_*/spec.json; do python tools/greybox/validate_spec.py "$f"; done
python tools/greybox/render_floorplan.py --all
```

In UE5 (Output Log, Cmd mode), to build every map into `/Game/Maps/L_<id>` and export
`renders/ue_topdown.png`:
```
py "D:/Valorant maps greybox/tools/greybox/build_all_maps.py"
```
