# Monastery: process log

## v1 · 2026-12-19 · First layout

**Prompt** (user, verbatim excerpt):
> I want a collection of 11 completely ORIGINAL tactical FPS maps, inspired by the general level-design philosophy of VALORANT, but with entirely original layouts and geometry. [...] ABSOLUTELY NO INTERACTIVITY [...] Strict monochromatic palette [...] Flat orthographic top-down presentation.

**What was made:** A climbing map: attackers start at 0 m, mid cloister is +1.5 m, both sites +3 m, defenders +4.5 m. Every attack is uphill; long stair ramps are the main entries.

**Pipeline:** `design.py` -> `mapgen.py` (rasterise at 0.5 m, merge to rectangles, wall masses, 15 cm black outlines on every height edge, flood-fill connectivity check) -> `validate_spec.py` (walkability of every route) -> `render_floorplan.py`.

**Validator:** 0 errors / 0 warnings.

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 53.4 | 7.9 | 5-9 | OK |
| def_to_B | def | 53.4 | 7.9 | 5-9 | OK |
| atk_to_A_main | atk | 78.4 | 11.6 | 11-16 | OK |
| atk_to_B_main | atk | 78.4 | 11.6 | 11-16 | OK |
| atk_to_mid | atk | 37.0 | 5.5 | 5-9 | OK |
| def_rotate_A_B | def | 68.7 | 10.2 | 10-18 | OK |
| atk_rotate_A_B | atk | 95.4 | 14.1 | 14-26 | OK |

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

**Result:** IoU 0.97 (was 0.95–0.97), floor **247**, wall **58** (palette `#f7f7f7` / `#3a3a3a`), site letter 170, ink 13 (8-bit floor for a linear 17). Verifier: all 11 maps OK, 0 with greys off. UE build + capture of all 11: ~45 s.

**Verdict:** UE capture accepted. Known differences from `floorplan.png`: spawns are flat grey in UE (hatched in 2D); outline strips can sit 1 px off.


## v2 · 2026-12-19 · Redesign after review: spawn safety and variety

**Prompt** (user, verbatim): "the sites with 3 sites are really badly designed having direcr acess to site via spawn is bad design and also having line of site from spawn to other spwan means players can insta kill each others and why does all the maps look similar be better do not delete this make this part of creating maps"

**Interpretation.** Three faults, all true of v1: (1) on the 3-site maps a site opened straight off the defender spawn; (2) on most maps the spawns could see each other; (3) all eleven maps shared one skeleton (defenders top centre, attackers bottom centre, mirrored sites). "Do not delete this" → v1 is archived in `versions/v1/` (design, spec, metrics, plans, UE capture). "Make this part of creating maps" → the checks are now validator errors and a collection check, not a one-off fix (design-rules §9–10).

**v1 against the new checks** (`versions/v1/metrics.md`, regenerated with the new validator):
- Spawn-to-spawn sightlines: **7164** of 25600 eye-height pairs (FAIL)
- Attacker spawn sees into: no site
- Spawn → site: def → A Site 5.8 s; def → B Site 5.8 s; atk → A Site 8.6 s **FAIL**; atk → B Site 8.6 s **FAIL**
- Structure: Uphill symmetric layout with a straight central axis from the attacker gate to the defender terrace (7,164 sightline pairs).

**v2 structure.** **End-to-end, centred, lopsided.** Every attack is still uphill (0 → 1.5 → 3 m, defenders at 4.5 m), but A is high (+3 m) and far west, reached by a long switchback, while B is lower (+1.5 m) on the east. The solid Chapter House stands between the spawns. The Cloister Court is mid, with prayer steps up to A, a bell-tower stair to B and two ramped passages to the switchback and vineyard.

**Iterations**
1. Compile 1: attackers reached B in 7.6 s through the bell tower; `atk_to_mid` 3.4 s. Fix: attacker spawn and south row moved 12 m south (Gate Steps now 22 m).
2. Compile 2: attacker rotation 26.3 s (target ≤ 26). Re-routed it up the Prayer Steps: 29.4 s, worse. The Prayer Steps met the Cloister Court **only at a corner**, so they were a dead end. Fix: steps extended 4 m to meet the West Passage and the court; court widened so the bell-tower doorway is 6 m, not 2 m.
3. Compile 3–4: rotation 13.7 s when it ended at the bell tower, 16.4 s ending at B main. Clean.
4. After adding the detour warning: the rotation leg court → vineyard was 79 m for a 37 m gap. **Both side passages (0 m) ran into the switchback and vineyard (+1.5 m) with no ramp**: doorways on the plan, 1.5 m walls in practice. Fix: each passage is now a 16 m ramp (1.5 m rise, about 5°). Clean.

**Validator (v2):** 0 errors, 0 warnings. Spawn-to-spawn sightlines **0** of 22400; attacker spawn sees into: no site.

| From | To | Shortest walk (s) | Min (s) |
|---|---|---|---|
| def spawn | A Scriptorium | 5.2 | 4.0 |
| def spawn | B Refectory | 6.7 | 4.0 |
| atk spawn | A Scriptorium | 12.3 | 9.0 |
| atk spawn | B Refectory | 9.3 | 9.0 |

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 43.4 | 6.4 | 5-9 | OK |
| def_to_B | def | 52.8 | 7.8 | 5-9 | OK |
| atk_to_A_main | atk | 103.7 | 15.4 | 11-16 | OK |
| atk_to_B_main | atk | 92.0 | 13.6 | 11-16 | OK |
| atk_to_mid | atk | 35.0 | 5.2 | 5-9 | OK |
| def_rotate_A_B | def | 113.0 | 16.7 | 10-18 | OK |
| atk_rotate_A_B | atk | 116.1 | 17.2 | 14-26 | OK |

Collection (all 11, `collection_check.py`): PASS. Spawn arrangement for this map: **end-to-end, centred**. Floor plan and `renders/checks.png` opened and checked: no red sightline lines, every orange/blue walk goes through a real doorway.

**What the AI got wrong:** Two kinds of broken doorway in one map: a corner-only contact and a height step with no ramp. Neither showed on the floor plan; both were found from route times.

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

**v2 under the new check** (attacker entrances per site): A Scriptorium: 1; B Refectory: 2. A Scriptorium had one attacker door: A Choke off the Herb Garden.

**Change.** **Cell Corridor** (4 m, +3 m) runs north from the top of the Prayer Steps to a door in A's east wall. A is now hit from the south (Herb Garden) and the east (Cell Corridor).

**Iterations.**
1. Compile 1: clean. The two doors are 12.3 s and 12.4 s from the attacker spawn, so neither is an obvious default.

**Validator (v3):**
```
    Monastery v3  (D:\Valorant maps greybox\maps\05_monastery\spec.json)
      spawn->site  def -> A Scriptorium 5.2 s
      spawn->site  def -> B Refectory 6.7 s
      spawn->site  atk -> A Scriptorium 12.3 s
      spawn->site  atk -> B Refectory 9.3 s
      spawn<->spawn sightlines: 0 of 22400 pairs
      entrances    A Scriptorium  attackers 2: A Choke 12.3s, Cell Corridor 12.4s
      entrances    B Refectory    attackers 2: Bell Tower 9.3s, B Choke 12.0s
      route                       team       len m  time s  target    status
      def_to_A                    def         43.4     6.4  5-9       OK
      def_to_B                    def         52.8     7.8  5-9       OK
      atk_to_A_main               atk        103.7    15.4  11-16     OK
      atk_to_B_main               atk         92.0    13.6  11-16     OK
      atk_to_mid                  atk         35.0     5.2  5-9       OK
      def_rotate_A_B              def        113.0    16.7  10-18     OK
      atk_rotate_A_B              atk        116.1    17.2  14-26     OK
      0 error(s), 0 warning(s)
```

**Site entrances (v3):**
- **A Scriptorium**: A Choke (attackers 12.3 s, defenders can only reach it through a site); Cell Corridor (attackers 12.4 s, defenders can only reach it through a site)
- **B Refectory**: Bell Tower (attackers 9.3 s, defenders can only reach it through a site); B Choke (attackers 12.0 s, defenders can only reach it through a site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.51, mean 0.38.

**UE build #4** (`run_ue_build.py`, all 11 levels in 45 s): capture OK, wall IoU 0.98, floor 247 / wall 58.

**What the AI got wrong.**
- v2 passed every rule the validator had, and the AI didn't ask whether a site could be attacked more than one way. A count it could have run in one line was missing until the user asked.
- The check itself needed two passes. Its first version grouped openings only by walking distance, so two doors side by side on one wall counted as two. Its second judged a group by its fastest defender, which hid real attacker doors that happened to sit next to a defenders' door. Now each opening is judged on its own walks, and openings closer than 10 m in a straight line are one entrance.

**Verdict:** v3. Every site has two attacker entrances; spawn rules, timings and collection variety still pass.


## v4 · 2026-12-19 · Height, width contrast, short callouts and plant spots

**Prompt** (user, verbatim), answering "Which of these should become real rules for a v4 pass? I can also turn this comparison into a page for your portfolio.": "all"

**Interpretation.** Adopt all five candidate rules from `docs/reference-study/collection-vs-valorant.md` §7 as validator errors (design-rules §11), redesign every map that fails, and keep v3 in `versions/v3/`. Rules: at least two floor levels; a raised position at every site; width contrast (15 % of corridor floor ≤ 4 m and 15 % ≥ 10 m); one site per map with a third or vertical attacker entrance; short callouts; a plant spot per site with post-plant positions that see it.

**v3 under the new rules:** no raised position at either site; 2 % narrow; no third or vertical entrance; 2 of 16 callouts one word; no plant spots.

**Change.** **Lectern** (4.5 m, 1.5 m above A) and **Pulpit** (3 m, 1.5 m above B). The Tower walk was shortened so its stair (now 6 m, 14°) rises right at B's west door: a vertical entrance. Parapet, Abbot, the Switchback and the Gate narrowed to 4 m. Two A cover boxes moved off the new Lectern stair. Plant spots on both sites.

**Callouts:** Bell Walk → Parapet, Abbot Walk → Abbot, Herb Garden → Herbs, Cell Corridor → Cells, Pilgrim Road → Pilgrim, Lower Cloister → Cloister, Bell Tower → Tower, Cloister Court → Court, Gate Steps → Gate, West Passage → Crypt, East Passage → Vault, Prayer Steps → Prayer.

**Iterations.**
1. Compile 1: entrance variety failed. The Tower stair climbed 1.5 m over 12 m, so the attackers' last 8 m into B rose only 0.9 m (rule: 1 m).
2. Compile 2: stair shortened to 6 m (14°, inside the 15–25° main-route preference's lower end and well under the 35° design max). Clean.

**Validator (v4):**
```
    Monastery v4  (D:\Valorant maps greybox\maps\05_monastery\spec.json)
      spawn->site  def -> A Scriptorium 5.2 s
      spawn->site  def -> B Refectory 6.7 s
      spawn->site  atk -> A Scriptorium 12.6 s
      spawn->site  atk -> B Refectory 9.3 s
      spawn<->spawn sightlines: 0 of 22400 pairs
      entrances    A Scriptorium  attackers 2: A Choke 12.5s, Cells 12.7s
      entrances    B Refectory    attackers 2: Tower 9.3s, B Choke 12.0s
      route                       team       len m  time s  target    status
      def_to_A                    def         43.4     6.4  5-9       OK
      def_to_B                    def         52.8     7.8  5-9       OK
      atk_to_A_main               atk        103.8    15.4  11-16     OK
      atk_to_B_main               atk         92.0    13.6  11-16     OK
      atk_to_mid                  atk         35.0     5.2  5-9       OK
      def_rotate_A_B              def        114.2    16.9  10-18     OK
      atk_rotate_A_B              atk        116.1    17.2  14-26     OK
      0 error(s), 0 warning(s)
```

**Layout (v4):**
- Floor levels: 4 (0 m, 1.5 m, 3 m, 4.5 m)
- Corridor floor: 20% narrow (≤ 4 m), 33% open (≥ 10 m)
- Vertical or third attacker entrance: B Refectory
- Callouts: 16 of 18 one word, none of three words
- **A Scriptorium**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Refectory**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.49, mean 0.36.

**UE build #5** (`run_ue_build.py`): capture OK, wall IoU 0.98, floor 247 / wall 58. Plant spots and post-plant positions are flat dark marks on the floor.

**What the AI got wrong.**
- The collection had no height, no width contrast and long callouts for three versions, and the AI only measured them when asked for a comparison with shipped maps. Each was a one-line count.
- Assumed any stair next to a door makes a vertical entrance. A long gentle stair doesn't: the height change has to happen where the fight is.
- First pass across all 11 maps: 7 of 70 post-plant markers couldn't see their plant (three stood on cover boxes left on new platforms). The rule only asked for two working posts per site, so every map passed anyway. The rule now fails any marker that can't see its plant.
- Most new raised positions are exactly 1.5 m above their site, and every map met entrance variety with a vertical entrance, none with a third door. Those are the next sameness risks; logged in design-rules §11.

**Verdict:** v4. Passes design-rules §9, §9b and §11; all routes inside their targets.

## 3D level · 2026-12-20 · Lit, walkable 3D version with Blender crate props

**Prompt (verbatim):** "NOW MAKE 3D VERSIONS IN UNREAL ENGINE WITH ELEVEATION AND BOXES AS PROPS U CAN USE BLENDER AS WELL"

**What changed.** A second UE level, `/Game/Maps/L_05_monastery_3D`, built by the new `tools/greybox/build_3d.py` from the same spec.json. The floor-plan level `L_05_monastery` is unchanged and still passes its check.

- Real heights: floor levels at 0, 150, 300, 450 cm, wall masses 850 cm tall, 48 platforms, 11 ramps as solid wedges (Blender `SM_GB_Wedge`, scaled per ramp).
- 15 cover boxes became Blender crate props of exactly the same size: 9 × 100 cm, 4 × 160 cm, 2 × 200 cm (2 × 2 m footprint; the 200 cm one is two stacked 1 m crates).
- Lit grid material (1 m squares in world space), colours by role: grey ground, blue-grey raised levels, terracotta sites, orange / blue spawns, green ramps, light grey walls. Sun, sky atmosphere, sky light, fog, fixed exposure, dark ground plane.
- Site borders, letters, plant spots, post-plant marks and callouts painted on the floor at the height they stand on; callouts that ran under walls in narrow corridors are turned along the corridor or shrunk (never moved more than 4 m).
- A PlayerStart in the attacker spawn: Play drops the template character there (Max Walk Speed 675, the validator's run speed). No other gameplay.
- Captures: `renders/ue_3d_hero.png` (perspective from the plan's bottom edge) and `renders/ue_3d_top.png` (lit top-down).

**Checks.**

```
validate_spec.py: 0 error(s), 0 warning(s)   (re-run after the mapgen fix)
3D height probes: 129/129 match the spec (cover 15/15, floor 33/33, platform 48/48, ramp 33/33)
3D build: 140 blocks, 12 zones, 18 labels; captures fresh and not blank
floor-plan level rebuilt: OK, floor 247 / wall 58 (unchanged)
```
A height probe line-traces the built level straight down at the centre of every floor, platform and crate and at ¼, ½ and ¾ up every ramp, and compares the surface it hits with the spec (±6 cm, ±8 cm for crates and ramps).

**What the AI got wrong.**

- First UE run built nothing: build_3d.py cleared the "don't auto-run" flag while loading the floor-plan builder, so its own `main()` ran during the import with the wrong argument, and the driver then retried a capture of a level that was never built. Both fixed (the flag is restored; retries only for maps UE actually built).
- The first look used the engine's grid texture, which is a coloured checker, and the scene had a blue cast with black shadows. Replaced with our own grey 1 m grid texture, a ground plane, a warmer sky light and a sun aimed from behind the camera. The grid's first lines were 1.2 cm wide and mipmapping erased them; now 4 cm.
- The hero camera first looked from the attacker spawn: on maps with the spawn at the top of the plan every callout read upside down. It now looks from the plan's bottom edge on every map.

**Verdict.** 3D level built and verified against the spec. Check in UE: open `L_05_monastery_3D`, press Play, and walk the routes; note which crates the template character can jump onto (its jump height is not tuned yet; the gym is the place to set it); stand on each raised position.

## Showreel · 2026-12-20

**Prompt (verbatim):** "where are the opther map 3d make showreel for each map"

`renders/showreel.mp4`: 20.1 s at 1920×1080, 24 fps (9.3 MB), rendered in UE from `L_05_monastery_3D` by
`run_ue_build.py --3d --reel`. Shots: overview under the title card → orbit → attacker spawn → each site in letter order →
plan view, captions burned in. A 720p copy (2.3 MB) is in the case study.

**What the AI got wrong.** The first test reel's attacker-spawn shot hung 26 m up behind the spawn, and the outer wall masses
filled the whole frame; it is now framed like a site, from the spawn's outer side. Site shots went from 60° to 66° so the
near wall masses hide less of the site. The reel also makes the templated site cover obvious (see the 3D-level entry).

**Verdict.** Done. Frames from every reel checked (title, spawn, sites, plan).


## Gameplay runs · 2026-12-20

**Prompt (verbatim):** "now make gameplay videos"

`renders/gameplay.mp4`: 34.5 s at 1920×1080, 24 fps (16.1 MB); a 720p copy (3.5 MB) is in the case study as
`video/05_monastery_pov.mp4`. Rendered in UE from `L_05_monastery_3D` by `run_ue_build.py --3d --pov`. These are camera runs, not recorded
play: the level still has no players, weapons or rounds. A camera at 160 cm eye height follows each attacker route from spawn
to site (the validator's shortest walk, kept 75 cm off walls) at 675 cm/s, 90° FOV. It holds 1 s in spawn, then turns
toward the plant spot on arrival. The stopwatch, route and minimap are drawn on afterwards (`pov.py`).

| Site | Route | Validator | Camera run |
|---|---|---|---|
| A | `atk_to_A_main` | 15.4 s | 15.6 s |
| B | `atk_to_B_main` | 13.6 s | 13.7 s |

**What eye height showed.** Nothing new showed up at eye height: every run ends on its site, and the stopwatch matches the plan.

**Lighting.** Eye level mostly sees the shaded sides of walls, so the sky light and fill are raised (×2.0 / ×1.6) for the
run only and reset afterwards; the saved level keeps its own values.

**What the AI got wrong.** The first CLAUDE.md note said the stopwatch must match the validator within 0.2 s. The plan's own numbers contradicted that (up to 0.4 s, caused by the
wall clearance), so it now reads 0.0–0.4 s, with more than 0.5 s meaning a wrong path.

**Verdict.** Done. Contact sheet of every frame second checked; the stopwatch ends on site at the planned time on every run.
