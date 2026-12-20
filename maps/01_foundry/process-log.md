# Foundry: process log

## v1 · 2026-12-19 · First layout

**Prompt** (user, verbatim excerpt):
> I want a collection of 11 completely ORIGINAL tactical FPS maps, inspired by the general level-design philosophy of VALORANT, but with entirely original layouts and geometry. [...] ABSOLUTELY NO INTERACTIVITY [...] Strict monochromatic palette [...] Flat orthographic top-down presentation.

**What was made:** Classic three-lane 2-site map. B is a raised casting floor (+1.5 m) reached by ramps; the open Smelter Yard in mid feeds short side-entries into both sites.

**Pipeline:** `design.py` -> `mapgen.py` (rasterise at 0.5 m, merge to rectangles, wall masses, 15 cm black outlines on every height edge, flood-fill connectivity check) -> `validate_spec.py` (walkability of every route) -> `render_floorplan.py`.

**Validator:** 0 errors / 0 warnings.

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 48.4 | 7.2 | 5-9 | OK |
| def_to_B | def | 49.5 | 7.3 | 5-9 | OK |
| atk_to_A_main | atk | 85.1 | 12.6 | 11-16 | OK |
| atk_to_B_main | atk | 83.1 | 12.3 | 11-16 | OK |
| atk_to_mid | atk | 43.5 | 6.4 | 5-9 | OK |
| def_rotate_A_B | def | 79.2 | 11.7 | 10-18 | OK |
| atk_rotate_A_B | atk | 102.4 | 15.2 | 14-26 | OK |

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
- Spawn-to-spawn sightlines: **12702** of 57600 eye-height pairs (FAIL)
- Attacker spawn sees into: no site
- Spawn → site: def → A Site 4.3 s; def → B Site 4.3 s; atk → A Site 8.7 s **FAIL**; atk → B Site 8.7 s **FAIL**
- Structure: Classic three lanes, defenders top centre, attackers bottom centre, mirrored sites in the top corners. The middle lane ran spawn to spawn.

**v2 structure.** **Diagonal.** Spawns sit in opposite corners (defenders north-east, attackers south-west). A is on the north wall, B on the east wall, raised +1.5 m with three ramps. The Smelter Yard in the middle links everything but is walled off from both spawns, so no lane runs spawn to spawn.

**Iterations**
1. First compile: 0 errors, but `atk_to_A_main` was 10.9 s, under its 11 s target. The draft was revised to 11.9 s before the second compile, which was clean. The exact edit was lost in a context reset and is not recorded here.

**Validator (v2):** 0 errors, 0 warnings. Spawn-to-spawn sightlines **0** of 48384; attacker spawn sees into: no site.

| From | To | Shortest walk (s) | Min (s) |
|---|---|---|---|
| def spawn | A Site | 4.8 | 4.0 |
| def spawn | B Site | 5.1 | 4.0 |
| atk spawn | A Site | 10.9 | 9.0 |
| atk spawn | B Site | 11.8 | 9.0 |

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 40.0 | 5.9 | 5-9 | OK |
| def_to_B | def | 41.1 | 6.1 | 5-9 | OK |
| atk_to_A_main | atk | 80.5 | 11.9 | 11-16 | OK |
| atk_to_B_main | atk | 85.8 | 12.7 | 11-16 | OK |
| atk_to_mid | atk | 54.5 | 8.1 | 5-9 | OK |
| def_rotate_A_B | def | 105.3 | 15.6 | 10-18 | OK |
| atk_rotate_A_B | atk | 166.2 | 24.6 | 14-26 | OK |

Collection (all 11, `collection_check.py`): PASS. Spawn arrangement for this map: **diagonal**. Floor plan and `renders/checks.png` opened and checked: no red sightline lines, every orange/blue walk goes through a real doorway.

**What the AI got wrong:** v1's middle lane was a straight corridor between the spawns, the worst case of the rule: 12,702 of 57,600 eye-point pairs could see each other.

**Verdict:** v2 accepted offline.


## UE build #3 · 2026-12-19 · v2 levels rebuilt

`python tools/greybox/run_ue_build.py`: all 11 levels rebuilt, saved and captured in 40 s (UE open 58 s).
This map: IoU **0.99**, floor 247, wall 58. `renders/ue_check.png` opened: the walls line up with the v2 floor plan.
The capture verifier crashed once on Quarry (it tried to round a missing floor sample); fixed in `run_ue_build.py` (now reports n/a).
The v1 capture is kept in `versions/v1/ue_topdown.webp`.

**Verdict:** v2 accepted in UE (static capture). PIE walk timings are not checked for collection maps (static floor plans by request).


## Check · 2026-12-19 · Site-entrance rule (no change, stays v2)

**Prompt** (user, verbatim): "why does some maps have one entry point for attatckers this makes games too predictive"

The new validator check (design-rules §9b) counts the attacker entrances into each site: openings 10 m or more apart that attackers reach within 18 s and no more than 8 s after the defenders. Foundry already passes on every site, so the geometry is unchanged. `metrics.md` and `renders/checks.png` were regenerated with the entrance table and markers.

- **A Site**: A Door (attackers 10.8 s, defenders 30.4 s); A Furnace (attackers 11.1 s, defenders 11.8 s)
- **B Site**: B Main (attackers 11.7 s, defenders 25.7 s); Kiln Hall (attackers 12.3 s, defenders 11.7 s)

```
    Foundry v2  (D:\Valorant maps greybox\maps\01_foundry\spec.json)
      spawn->site  def -> A Site     4.8 s
      spawn->site  def -> B Site     5.1 s
      spawn->site  atk -> A Site     10.9 s
      spawn->site  atk -> B Site     11.8 s
      spawn<->spawn sightlines: 0 of 48384 pairs
      entrances    A Site         attackers 2: A Door 10.8s, A Furnace 11.1s
      entrances    B Site         attackers 2: B Main 11.7s, Kiln Hall 12.3s
      route                       team       len m  time s  target    status
      def_to_A                    def         40.0     5.9  5-9       OK
      def_to_B                    def         41.1     6.1  5-9       OK
      atk_to_A_main               atk         80.5    11.9  11-16     OK
      atk_to_B_main               atk         85.8    12.7  11-16     OK
      atk_to_mid                  atk         54.5     8.1  5-9       OK
      def_rotate_A_B              def        105.3    15.6  10-18     OK
      atk_rotate_A_B              atk        166.2    24.6  14-26     OK
      0 error(s), 0 warning(s)
```

**Verdict:** passes as v2. No change needed.


## v4 · 2026-12-19 · Height, width contrast, short callouts and plant spots

**Prompt** (user, verbatim), answering "Which of these should become real rules for a v4 pass? I can also turn this comparison into a page for your portfolio.": "all"

**Interpretation.** Adopt all five candidate rules from `docs/reference-study/collection-vs-valorant.md` §7 as validator errors (design-rules §11), redesign every map that fails, and keep v2 in `versions/v2/`. Rules: at least two floor levels; a raised position at every site; width contrast (15 % of corridor floor ≤ 4 m and 15 % ≥ 10 m); one site per map with a third or vertical attacker entrance; short callouts; a plant spot per site with post-plant positions that see it.

**v2 under the new rules:** no raised position at A or B; 0 % of corridor floor 4 m or narrower; 0 of 16 callouts one word; no plant spots.

**Change.** **Ladle** (1.5 m) in A's north-west corner and **Hopper** (3 m, 1.5 m above the kiln floor) in B's south-east corner, each with its own stair. Crane, Furnace, Slag, Ore, Moulds and the A Door narrowed to 4 m. Plant spots on both sites.

**Callouts:** Gantry North → Gantry, East Gantry → Rails, Crane Hall → Crane, A Furnace → Furnace, A Yard → Yard, Slag Walk → Slag, Smelter Yard → Smelter, Ore Lane → Ore, Ingot Row → Ingots, Kiln Hall → Kiln, Dock Road → Docks, Mould Jog → Moulds, Coal Store → Coal.

**Iterations.**
1. Compile 1: narrowing Moulds to 54–58 m left a 2 m gap after the Docks (which ended at 52). The south route broke: atk → B 19.5 s (over 16), rotation 31.9 s (over 26), and B fell to one attacker entrance. Docks extended to 54.
2. Compile 2: clean. Floor plan review: two post-plant markers sat on top of the Ladle and Hopper labels; nudged.
3. Post-plant sweep: the Ladle post was 0.5 m short of a clear line to the plant; moved 0.5 m.

**Validator (v4):**
```
    Foundry v4  (D:\Valorant maps greybox\maps\01_foundry\spec.json)
      spawn->site  def -> A Site     4.8 s
      spawn->site  def -> B Site     5.1 s
      spawn->site  atk -> A Site     11.2 s
      spawn->site  atk -> B Site     11.8 s
      spawn<->spawn sightlines: 0 of 48384 pairs
      entrances    A Site         attackers 2: A Door 11.2s, Furnace 11.4s
      entrances    B Site         attackers 2: B Main 11.7s, Kiln 12.5s
      route                       team       len m  time s  target    status
      def_to_A                    def         40.0     5.9  5-9       OK
      def_to_B                    def         41.1     6.1  5-9       OK
      atk_to_A_main               atk         81.6    12.1  11-16     OK
      atk_to_B_main               atk         85.9    12.7  11-16     OK
      atk_to_mid                  atk         56.0     8.3  5-9       OK
      def_rotate_A_B              def        105.3    15.6  10-18     OK
      atk_rotate_A_B              atk        169.6    25.1  14-26     OK
      0 error(s), 0 warning(s)
```

**Layout (v4):**
- Floor levels: 3 (0 m, 1.5 m, 3 m)
- Corridor floor: 18% narrow (≤ 4 m), 53% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 15 of 18 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.49, mean 0.36.

**UE build #5** (`run_ue_build.py`): capture OK, wall IoU 0.99, floor 247 / wall 58. Plant spots and post-plant positions are flat dark marks on the floor.

**What the AI got wrong.**
- The collection had no height, no width contrast and long callouts for three versions, and the AI only measured them when asked for a comparison with shipped maps. Each was a one-line count.
- Narrowed a corridor without checking where its neighbour started, which cut the south route in two. The detour warning and two timing warnings caught it.
- First pass across all 11 maps: 7 of 70 post-plant markers couldn't see their plant (three stood on cover boxes left on new platforms). The rule only asked for two working posts per site, so every map passed anyway. The rule now fails any marker that can't see its plant.
- Most new raised positions are exactly 1.5 m above their site, and every map met entrance variety with a vertical entrance, none with a third door. Those are the next sameness risks; logged in design-rules §11.

**Verdict:** v4. Passes design-rules §9, §9b and §11; all routes inside their targets.

## 3D level · 2026-12-20 · Lit, walkable 3D version with Blender crate props

**Prompt (verbatim):** "NOW MAKE 3D VERSIONS IN UNREAL ENGINE WITH ELEVEATION AND BOXES AS PROPS U CAN USE BLENDER AS WELL"

**What changed.** A second UE level, `/Game/Maps/L_01_foundry_3D`, built by the new `tools/greybox/build_3d.py` from the same spec.json. The floor-plan level `L_01_foundry` is unchanged and still passes its check.

- Real heights: floor levels at 0, 150, 300 cm, wall masses 700 cm tall, 18 platforms, 5 ramps as solid wedges (Blender `SM_GB_Wedge`, scaled per ramp).
- 17 cover boxes became Blender crate props of exactly the same size: 10 × 100 cm, 5 × 160 cm, 2 × 200 cm (2 × 2 m footprint; the 200 cm one is two stacked 1 m crates).
- Lit grid material (1 m squares in world space), colours by role: grey ground, blue-grey raised levels, terracotta sites, orange / blue spawns, green ramps, light grey walls. Sun, sky atmosphere, sky light, fog, fixed exposure, dark ground plane.
- Site borders, letters, plant spots, post-plant marks and callouts painted on the floor at the height they stand on; callouts that ran under walls in narrow corridors are turned along the corridor or shrunk (never moved more than 4 m).
- A PlayerStart in the attacker spawn: Play drops the template character there (Max Walk Speed 675, the validator's run speed). No other gameplay.
- Captures: `renders/ue_3d_hero.png` (perspective from the plan's bottom edge) and `renders/ue_3d_top.png` (lit top-down).

**Spec fix found by the 3D build (mapgen.py, no layout change).** Post-plant markers on ramps took the ramp's *top* as their height, so in 3D they floated over the slope. mapgen now uses the slope height under the post's centre. Changed zones: `b_site_post_2` 150 → 94 cm; `b_site_post_3` 150 → 75 cm. The validator never used these heights (it samples its own raster), so its plant checks are unchanged.

**Checks.**

```
validate_spec.py: 0 error(s), 0 warning(s)   (re-run after the mapgen fix)
3D height probes: 114/114 match the spec (cover 17/17, floor 64/64, platform 18/18, ramp 15/15)
3D build: 131 blocks, 12 zones, 18 labels; captures fresh and not blank
floor-plan level rebuilt: OK, floor 247 / wall 58 (unchanged)
```
A height probe line-traces the built level straight down at the centre of every floor, platform and crate and at ¼, ½ and ¾ up every ramp, and compares the surface it hits with the spec (±6 cm, ±8 cm for crates and ramps).

**What the AI got wrong.**

- First UE run built nothing: build_3d.py cleared the "don't auto-run" flag while loading the floor-plan builder, so its own `main()` ran during the import with the wrong argument, and the driver then retried a capture of a level that was never built. Both fixed (the flag is restored; retries only for maps UE actually built).
- The first look used the engine's grid texture, which is a coloured checker, and the scene had a blue cast with black shadows. Replaced with our own grey 1 m grid texture, a ground plane, a warmer sky light and a sun aimed from behind the camera. The grid's first lines were 1.2 cm wide and mipmapping erased them; now 4 cm.
- The hero camera first looked from the attacker spawn: on maps with the spawn at the top of the plan every callout read upside down. It now looks from the plan's bottom edge on every map.
- First full run: 2 height probe(s) failed here. The first guess (callout text has collision) was wrong; the cause was the floating post-plant markers above, plus (Observatory) a probe landing exactly on the seam between two crates, and floor markings whose collision was only half switched off. All three fixed.

**Verdict.** 3D level built and verified against the spec. Check in UE: open `L_01_foundry_3D`, press Play, and walk the routes; note which crates the template character can jump onto (its jump height is not tuned yet; the gym is the place to set it); stand on each raised position.

## Showreel · 2026-12-20

**Prompt (verbatim):** "where are the opther map 3d make showreel for each map"

`renders/showreel.mp4`: 20.1 s at 1920×1080, 24 fps (9.6 MB), rendered in UE from `L_01_foundry_3D` by
`run_ue_build.py --3d --reel`. Shots: overview under the title card → orbit → attacker spawn → each site in letter order →
plan view, captions burned in. A 720p copy (2.3 MB) is in the case study.

**What the AI got wrong.** The first test reel's attacker-spawn shot hung 26 m up behind the spawn, and the outer wall masses
filled the whole frame; it is now framed like a site, from the spawn's outer side. Site shots went from 60° to 66° so the
near wall masses hide less of the site. The reel also makes the templated site cover obvious (see the 3D-level entry).

**Verdict.** Done. Frames from every reel checked (title, spawn, sites, plan).


## Gameplay runs · 2026-12-20

**Prompt (verbatim):** "now make gameplay videos"

`renders/gameplay.mp4`: 30.1 s at 1920×1080, 24 fps (13.0 MB); a 720p copy (2.8 MB) is in the case study as
`video/01_foundry_pov.mp4`. Rendered in UE from `L_01_foundry_3D` by `run_ue_build.py --3d --pov`. These are camera runs, not recorded
play: the level still has no players, weapons or rounds. A camera at 160 cm eye height follows each attacker route from spawn
to site (the validator's shortest walk, kept 75 cm off walls) at 675 cm/s, 90° FOV. It holds 1 s in spawn, then turns
toward the plant spot on arrival. The stopwatch, route and minimap are drawn on afterwards (`pov.py`).

| Site | Route | Validator | Camera run |
|---|---|---|---|
| A | `atk_to_A_main` | 12.1 s | 12.1 s |
| B | `atk_to_B_main` | 12.7 s | 12.8 s |

**What eye height showed.** Nothing new showed up at eye height: every run ends on its site, and the stopwatch matches the plan.

**Lighting.** Eye level mostly sees the shaded sides of walls, so the sky light and fill are raised (×2.0 / ×1.6) for the
run only and reset afterwards; the saved level keeps its own values.

**What the AI got wrong.** The first CLAUDE.md note said the stopwatch must match the validator within 0.2 s. The plan's own numbers contradicted that (up to 0.4 s, caused by the
wall clearance), so it now reads 0.0–0.4 s, with more than 0.5 s meaning a wrong path.

**Verdict.** Done. Contact sheet of every frame second checked; the stopwatch ends on site at the planned time on every run.
