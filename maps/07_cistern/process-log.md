# Cistern: process log

## v1 · 2026-12-19 · First layout

**Prompt** (user, verbatim excerpt):
> I want a collection of 11 completely ORIGINAL tactical FPS maps, inspired by the general level-design philosophy of VALORANT, but with entirely original layouts and geometry. [...] ABSOLUTELY NO INTERACTIVITY [...] Strict monochromatic palette [...] Flat orthographic top-down presentation.

**What was made:** Compact close-quarters map: 4 m tunnels, small sites, two parallel entries into each site from a shared tank room. Fast timings by design.

**Pipeline:** `design.py` -> `mapgen.py` (rasterise at 0.5 m, merge to rectangles, wall masses, 15 cm black outlines on every height edge, flood-fill connectivity check) -> `validate_spec.py` (walkability of every route) -> `render_floorplan.py`.

**Validator:** 0 errors / 0 warnings.

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 41.7 | 6.2 | 5-9 | OK |
| def_to_B | def | 41.7 | 6.2 | 5-9 | OK |
| atk_to_A_main | atk | 73.6 | 10.9 | 10-15 | OK |
| atk_to_B_main | atk | 73.6 | 10.9 | 10-15 | OK |
| atk_to_mid | atk | 37.0 | 5.5 | 5-9 | OK |
| def_rotate_A_B | def | 62.8 | 9.3 | 8-16 | OK |
| atk_rotate_A_B | atk | 104.1 | 15.4 | 12-24 | OK |

**Verdict:** v1 accepted offline. Still to check in UE5: the static capture (`ue_topdown.png`) against `floorplan.png`.

## UE build #1 · 2026-12-19 · Automated build (run_ue_build.py)

Three automated runs before it worked:
1. `-ExecutePythonScript` started the script, then UE quit the editor two frames later. **Fix:** a startup hook (`Content/Python/init_unreal.py`) that only runs when the driver sets `GB_BOOT`.
2. Creating a level pumped Slate, which re-entered the tick runner, so maps 02–04 started inside map 01's new_level and the editor crashed (EXCEPTION_ACCESS_VIOLATION). **Fix:** a re-entrancy guard.
3. Success: all 11 built, saved and captured in 62 s. Walls line up with the spec at IoU 0.95–0.97, orientation is correct and flat labels read correctly.

**Open issue:** the greys. The white paper comes out at ~200 with darker corners, floor 247 → ~195, wall 58 → 4. The filmic tone curve and vignette are still on, so the post-process overrides are not taking effect. The builder also logs "could not set 'Color'" for every MI_GBF instance, but the greys still differ by type. Next: a diagnostic capture comparing final colour, scene colour HDR and base colour.

## UE build #2 · 2026-12-19 · Greys fixed (exact palette in the capture)

**Prompt** (user, verbatim): "continue where we left"

**Diagnosis** (one-off script: read back every material, then capture L_01_foundry 7 ways):
- The `could not set 'Color'` warning was a **false alarm**. Every MI_GBF_* holds exactly the palette value (paper 1.0, floor0 0.930, wall 0.042 linear). In UE 5.6 the setter's return value is unreliable, so the builder now reads the value back and warns only on a mismatch.
- The **render target format** was the real bug. With post-processing off but a plain `RGBA8` target, site `#e6e6e6` came out at 202, because the linear value was stored unencoded. The same capture into `RGBA8_SRGB` gave 230.
- Post-processing on top of that: exposure, the tonemapper, vignette and the template's local-exposure contrast (0.8) put paper at 186–197 and pushed floor and site to the same grey.
- **Text was black.** The engine text material is lit and the levels have no lights, so the faint site letters (170) rendered at 0.

**Fix** (`build_greybox.py`):
1. The capture uses the `PostProcessing` show flag off and an `RTF_RGBA8_SRGB` target, so unlit colours reach the PNG untouched.
2. `M_GB_TextUnlit` is an unlit copy of the engine text material, with the text colour wired into Emissive. Flat labels get pre-linearised colours, because the vertex colour arrives as linear: sRGB 170 rendered as 213 until this was fixed.
3. The post volume and camera also neutralise local exposure, expand gamut and blue correction. That brings the editor viewport and PIE close to the palette, though not exactly: the tonemapper still crushes the darkest greys a little.

**Result:** IoU 0.98 (was 0.95–0.97), floor **247**, wall **58** (palette `#f7f7f7` / `#3a3a3a`), site letter 170, ink 13 (8-bit floor for a linear 17). Verifier: all 11 maps OK, 0 with greys off. UE build + capture of all 11: ~45 s.

**Verdict:** UE capture accepted. Known differences from `floorplan.png`: spawns are flat grey in UE (hatched in 2D); outline strips can sit 1 px off.


## v2 · 2026-12-19 · Redesign after review: spawn safety and variety

**Prompt** (user, verbatim): "the sites with 3 sites are really badly designed having direcr acess to site via spawn is bad design and also having line of site from spawn to other spwan means players can insta kill each others and why does all the maps look similar be better do not delete this make this part of creating maps"

**Interpretation.** Three faults, all true of v1: (1) on the 3-site maps a site opened straight off the defender spawn; (2) on most maps the spawns could see each other; (3) all eleven maps shared one skeleton (defenders top centre, attackers bottom centre, mirrored sites). "Do not delete this" → v1 is archived in `versions/v1/` (design, spec, metrics, plans, UE capture). "Make this part of creating maps" → the checks are now validator errors and a collection check, not a one-off fix (design-rules §9–10).

**v1 against the new checks** (`versions/v1/metrics.md`, regenerated with the new validator):
- Spawn-to-spawn sightlines: **1403** of 20480 eye-height pairs (FAIL)
- Attacker spawn sees into: no site
- Spawn → site: def → A Site 4.3 s; def → B Site 4.3 s; atk → A Site 8.1 s **FAIL**; atk → B Site 8.1 s **FAIL**
- Structure: Compact tunnels with spawns facing each other down the central tank (1,403 pairs) and 8.1 s attacker walks.

**v2 structure.** **End-to-end, offset, compact.** Attackers enter at the bottom-left inlet, defenders hold the valve hall top-right. The Settling Tank in the middle opens into each site through **two parallel tunnels** a few metres apart (culverts to A, sluices to B), so a site can be hit from the tank on two lines at once. The attackers' main routes go round the outside through the overflows.

**Iterations**
1. Compile 1: attackers reached A in 8.5 s and B in 8.8 s (min 9.0); A main 9.2 s (compact target 10–15). Fix: attacker spawn moved 8 m south with the inlet and west gallery. Clean.
2. Final check: defender → B was exactly 4.0 s, legal with no margin. The Filter Shaft moved 6 m east: 4.7 s.

**Validator (v2):** 0 errors, 0 warnings. Spawn-to-spawn sightlines **0** of 19600; attacker spawn sees into: no site.

| From | To | Shortest walk (s) | Min (s) |
|---|---|---|---|
| def spawn | A Site | 5.5 | 4.0 |
| def spawn | B Site | 4.7 | 4.0 |
| atk spawn | A Site | 9.6 | 9.0 |
| atk spawn | B Site | 10.0 | 9.0 |

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 47.8 | 7.1 | 5-9 | OK |
| def_to_B | def | 43.8 | 6.5 | 5-9 | OK |
| atk_to_A_main | atk | 69.6 | 10.3 | 10-15 | OK |
| atk_to_B_main | atk | 86.1 | 12.8 | 10-15 | OK |
| atk_to_mid | atk | 59.6 | 8.8 | 5-9 | OK |
| def_rotate_A_B | def | 106.8 | 15.8 | 8-16 | OK |
| atk_rotate_A_B | atk | 105.7 | 15.7 | 12-24 | OK |

Collection (all 11, `collection_check.py`): PASS. Spawn arrangement for this map: **end-to-end, offset**. Floor plan and `renders/checks.png` opened and checked: no red sightline lines, every orange/blue walk goes through a real doorway.

**What the AI got wrong:** Compact maps make the 9 s attacker minimum tight; the first draft missed it on both sites.

**Verdict:** v2 accepted offline.


## UE build #3 · 2026-12-19 · v2 levels rebuilt

`python tools/greybox/run_ue_build.py`: all 11 levels rebuilt, saved and captured in 40 s (UE open 58 s).
This map: IoU **0.98**, floor 247, wall 58. `renders/ue_check.png` opened: the walls line up with the v2 floor plan.
The capture verifier crashed once on Quarry (it tried to round a missing floor sample); fixed in `run_ue_build.py` (now reports n/a).
The v1 capture is kept in `versions/v1/ue_topdown.webp`.

**Verdict:** v2 accepted in UE (static capture). PIE walk timings are not checked for collection maps (static floor plans by request).


## v3 · 2026-12-19 · A second attacker entrance for every site

**Prompt** (user, verbatim): "why does some maps have one entry point for attatckers this makes games too predictive"

**Interpretation.** A site with a single way in lets the defence stack one door, and every attack on it plays the same way. "Make this part of creating maps" still applies, so this is a new validator error (design-rules §9b), not a one-off fix: every site needs **two or more attacker entrances at least 10 m apart**. An opening counts as an attacker entrance if attackers reach it within 18 s and no more than 8 s after the defenders (walks from each spawn, with the other sites closed). v2 is archived in `versions/v2/` first.

**v2 under the new check** (attacker entrances per site): A Site: 1; B Site: 2. A: the two culverts and A Choke all opened within 6 m of A's south-east corner, so A had **one** front. The v2 brief sold the twin culverts as "two lines at once". Two tunnels 2 m apart are one door to a defender.

**Change.** **A Choke** moved 10 m west, reached by a re-cut Grate West dog-leg from the West Gallery. A is now hit from the tank (culverts, east) and from the gallery (south-west), 10 m+ apart.

**Iterations.**
1. Compile 1: choke straight off the top of the gallery. `atk_to_A_main` 9.9 s, under the compact target (10–15).
2. Compile 2: Grate West as a dog-leg (the choke sits 6 m east of the gallery). 10.1 s. Clean.

**Validator (v3):**
```
    Cistern v3  (D:\Valorant maps greybox\maps\07_cistern\spec.json)
      spawn->site  def -> A Site     5.5 s
      spawn->site  def -> B Site     4.7 s
      spawn->site  atk -> A Site     9.5 s
      spawn->site  atk -> B Site     10.0 s
      spawn<->spawn sightlines: 0 of 19600 pairs
      entrances    A Site         attackers 2: A Choke 9.4s, Culvert High 9.6s
      entrances    B Site         attackers 2: Sluice North 9.9s, B Choke 12.3s
      route                       team       len m  time s  target    status
      def_to_A                    def         47.8     7.1  5-9       OK
      def_to_B                    def         43.8     6.5  5-9       OK
      atk_to_A_main               atk         67.9    10.1  10-15     OK
      atk_to_B_main               atk         86.1    12.8  10-15     OK
      atk_to_mid                  atk         59.6     8.8  5-9       OK
      def_rotate_A_B              def        106.8    15.8  8-16      OK
      atk_rotate_A_B              atk        103.7    15.4  12-24     OK
      0 error(s), 0 warning(s)
```

**Site entrances (v3):**
- **A Site**: A Choke (attackers 9.4 s, defenders 16.0 s); Culvert High (attackers 9.6 s, defenders 6.3 s)
- **B Site**: Sluice North (attackers 9.9 s, defenders 4.6 s); B Choke (attackers 12.3 s, defenders 15.4 s)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.51, mean 0.38.

**UE build #4** (`run_ue_build.py`, all 11 levels in 45 s): capture OK, wall IoU 0.98, floor 247 / wall 58.

**What the AI got wrong.**
- v2 passed every rule the validator had, and the AI didn't ask whether a site could be attacked more than one way. A count it could have run in one line was missing until the user asked.
- The v2 brief called the parallel culverts two attack lines. Measured, they are one.
- The check itself needed two passes. Its first version grouped openings only by walking distance, so two doors side by side on one wall counted as two. Its second judged a group by its fastest defender, which hid real attacker doors that happened to sit next to a defenders' door. Now each opening is judged on its own walks, and openings closer than 10 m in a straight line are one entrance.

**Verdict:** v3. Every site has two attacker entrances; spawn rules, timings and collection variety still pass.


## v4 · 2026-12-19 · Height, width contrast, short callouts and plant spots

**Prompt** (user, verbatim), answering "Which of these should become real rules for a v4 pass? I can also turn this comparison into a page for your portfolio.": "all"

**Interpretation.** Adopt all five candidate rules from `docs/reference-study/collection-vs-valorant.md` §7 as validator errors (design-rules §11), redesign every map that fails, and keep v3 in `versions/v3/`. Rules: at least two floor levels; a raised position at every site; width contrast (15 % of corridor floor ≤ 4 m and 15 % ≥ 10 m); one site per map with a third or vertical attacker entrance; short callouts; a plant spot per site with post-plant positions that see it.

**v3 under the new rules:** one floor level; no raised position at either site; no third or vertical entrance; 1 of 19 callouts one word; no plant spots (width contrast already passed).

**Change.** **Overflow East is a raised channel (1.5 m)**, and the **Rise** is an 8 m stair down from it into the B Choke: a vertical entrance. **Weir** (1.5 m) on A's west wall and **Ledge** (1.5 m) in B's north-east corner. Plant spots on both sites.

**Callouts:** Valve Hall → Valves, Pump Room → Pumps, Filter Hall → Filters, Filter Shaft → Shaft, Drain Hall → Drain, Settling Tank → Tank, Inlet Bend → Bend, West Gallery → Gallery, Grate West → Grate, B Rise → Rise.

**Iterations.**
1. Compile 1: defender rotation 16.2 s (over 16).
2. Compile 2: blamed the new Weir in A's north corner and moved it to the west wall. No change: wrong diagnosis.
3. Compile 3: the real cause was two A cover boxes, moved to make room for the Weir, now sitting on the rotation's start waypoint. Boxes moved. Clean (rotation back under 16 s).
4. Post-plant sweep: the Ledge post stood on a cover box left on the Ledge; box moved.

**Validator (v4):**
```
    Cistern v4  (D:\Valorant maps greybox\maps\07_cistern\spec.json)
      spawn->site  def -> A Site     5.5 s
      spawn->site  def -> B Site     4.7 s
      spawn->site  atk -> A Site     9.5 s
      spawn->site  atk -> B Site     10.0 s
      spawn<->spawn sightlines: 0 of 19600 pairs
      entrances    A Site         attackers 2: A Choke 9.4s, Culvert High 9.6s
      entrances    B Site         attackers 2: Sluice North 9.9s, Rise 12.3s
      route                       team       len m  time s  target    status
      def_to_A                    def         47.8     7.1  5-9       OK
      def_to_B                    def         43.8     6.5  5-9       OK
      atk_to_A_main               atk         67.9    10.1  10-15     OK
      atk_to_B_main               atk         86.1    12.8  10-15     OK
      atk_to_mid                  atk         59.6     8.8  5-9       OK
      def_rotate_A_B              def        106.8    15.8  8-16      OK
      atk_rotate_A_B              atk        103.7    15.4  12-24     OK
      0 error(s), 0 warning(s)
```

**Layout (v4):**
- Floor levels: 2 (0 m, 1.5 m)
- Corridor floor: 17% narrow (≤ 4 m), 47% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 13 of 21 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.49, mean 0.36.

**UE build #5** (`run_ue_build.py`): capture OK, wall IoU 0.98, floor 247 / wall 58. Plant spots and post-plant positions are flat dark marks on the floor.

**What the AI got wrong.**
- The collection had no height, no width contrast and long callouts for three versions, and the AI only measured them when asked for a comparison with shipped maps. Each was a one-line count.
- Diagnosed the timing change from what it had just added (the Weir) instead of from the route itself; the cause was a cover box on a waypoint.
- First pass across all 11 maps: 7 of 70 post-plant markers couldn't see their plant (three stood on cover boxes left on new platforms). The rule only asked for two working posts per site, so every map passed anyway. The rule now fails any marker that can't see its plant.
- Most new raised positions are exactly 1.5 m above their site, and every map met entrance variety with a vertical entrance, none with a third door. Those are the next sameness risks; logged in design-rules §11.

**Verdict:** v4. Passes design-rules §9, §9b and §11; all routes inside their targets.

## 3D level · 2026-12-20 · Lit, walkable 3D version with Blender crate props

**Prompt (verbatim):** "NOW MAKE 3D VERSIONS IN UNREAL ENGINE WITH ELEVEATION AND BOXES AS PROPS U CAN USE BLENDER AS WELL"

**What changed.** A second UE level, `/Game/Maps/L_07_cistern_3D`, built by the new `tools/greybox/build_3d.py` from the same spec.json. The floor-plan level `L_07_cistern` is unchanged and still passes its check.

- Real heights: floor levels at 0, 150 cm, wall masses 600 cm tall, 7 platforms, 4 ramps as solid wedges (Blender `SM_GB_Wedge`, scaled per ramp).
- 13 cover boxes became Blender crate props of exactly the same size: 8 × 100 cm, 3 × 160 cm, 2 × 200 cm (2 × 2 m footprint; the 200 cm one is two stacked 1 m crates).
- Lit grid material (1 m squares in world space), colours by role: grey ground, blue-grey raised levels, terracotta sites, orange / blue spawns, green ramps, light grey walls. Sun, sky atmosphere, sky light, fog, fixed exposure, dark ground plane.
- Site borders, letters, plant spots, post-plant marks and callouts painted on the floor at the height they stand on; callouts that ran under walls in narrow corridors are turned along the corridor or shrunk (never moved more than 4 m).
- A PlayerStart in the attacker spawn: Play drops the template character there (Max Walk Speed 675, the validator's run speed). No other gameplay.
- Captures: `renders/ue_3d_hero.png` (perspective from the plan's bottom edge) and `renders/ue_3d_top.png` (lit top-down).

**Checks.**

```
validate_spec.py: 0 error(s), 0 warning(s)   (re-run after the mapgen fix)
3D height probes: 101/101 match the spec (cover 13/13, floor 69/69, platform 7/7, ramp 12/12)
3D build: 121 blocks, 12 zones, 21 labels; captures fresh and not blank
floor-plan level rebuilt: OK, floor 247 / wall 58 (unchanged)
```
A height probe line-traces the built level straight down at the centre of every floor, platform and crate and at ¼, ½ and ¾ up every ramp, and compares the surface it hits with the spec (±6 cm, ±8 cm for crates and ramps).

**What the AI got wrong.**

- First UE run built nothing: build_3d.py cleared the "don't auto-run" flag while loading the floor-plan builder, so its own `main()` ran during the import with the wrong argument, and the driver then retried a capture of a level that was never built. Both fixed (the flag is restored; retries only for maps UE actually built).
- The first look used the engine's grid texture, which is a coloured checker, and the scene had a blue cast with black shadows. Replaced with our own grey 1 m grid texture, a ground plane, a warmer sky light and a sun aimed from behind the camera. The grid's first lines were 1.2 cm wide and mipmapping erased them; now 4 cm.
- The hero camera first looked from the attacker spawn: on maps with the spawn at the top of the plan every callout read upside down. It now looks from the plan's bottom edge on every map.

**Verdict.** 3D level built and verified against the spec. Check in UE: open `L_07_cistern_3D`, press Play, and walk the routes; note which crates the template character can jump onto (its jump height is not tuned yet; the gym is the place to set it); stand on each raised position.

## Showreel · 2026-12-20

**Prompt (verbatim):** "where are the opther map 3d make showreel for each map"

`renders/showreel.mp4`: 20.1 s at 1920×1080, 24 fps (9.1 MB), rendered in UE from `L_07_cistern_3D` by
`run_ue_build.py --3d --reel`. Shots: overview under the title card → orbit → attacker spawn → each site in letter order →
plan view, captions burned in. A 720p copy (2.2 MB) is in the case study.

**What the AI got wrong.** The first test reel's attacker-spawn shot hung 26 m up behind the spawn, and the outer wall masses
filled the whole frame; it is now framed like a site, from the spawn's outer side. Site shots went from 60° to 66° so the
near wall masses hide less of the site. The reel also makes the templated site cover obvious (see the 3D-level entry).

**Verdict.** Done. Frames from every reel checked (title, spawn, sites, plan).


## Gameplay runs · 2026-12-20

**Prompt (verbatim):** "now make gameplay videos"

`renders/gameplay.mp4`: 28.8 s at 1920×1080, 24 fps (12.5 MB); a 720p copy (3.0 MB) is in the case study as
`video/07_cistern_pov.mp4`. Rendered in UE from `L_07_cistern_3D` by `run_ue_build.py --3d --pov`. These are camera runs, not recorded
play: the level still has no players, weapons or rounds. A camera at 160 cm eye height follows each attacker route from spawn
to site (the validator's shortest walk, kept 75 cm off walls) at 675 cm/s, 90° FOV. It holds 1 s in spawn, then turns
toward the plant spot on arrival. The stopwatch, route and minimap are drawn on afterwards (`pov.py`).

| Site | Route | Validator | Camera run |
|---|---|---|---|
| A | `atk_to_A_main` | 10.1 s | 10.5 s |
| B | `atk_to_B_main` | 12.8 s | 13.1 s |

**What eye height showed.** A is the fastest run in the collection (10.5 s on camera). The camera is 0.3–0.4 s behind the validator for the same reason as Observatory: tight corners.

**Lighting.** Eye level mostly sees the shaded sides of walls, so the sky light and fill are raised (×2.0 / ×1.6) for the
run only and reset afterwards; the saved level keeps its own values.

**What the AI got wrong.** The first CLAUDE.md note said the stopwatch must match the validator within 0.2 s. The plan's own numbers contradicted that (up to 0.4 s, caused by the
wall clearance), so it now reads 0.0–0.4 s, with more than 0.5 s meaning a wrong path.

**Verdict.** Done. Contact sheet of every frame second checked; the stopwatch ends on site at the planned time on every run.
