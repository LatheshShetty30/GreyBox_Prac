# Greenhouse: process log

## v1 · 2026-12-19 · First layout

**Prompt** (user, verbatim excerpt):
> I want a collection of 11 completely ORIGINAL tactical FPS maps, inspired by the general level-design philosophy of VALORANT, but with entirely original layouts and geometry. [...] ABSOLUTELY NO INTERACTIVITY [...] Strict monochromatic palette [...] Flat orthographic top-down presentation.

**What was made:** Flat 3-site map with large open halls and heavy cover. B sits in the centre of the map and is contested by both teams early; A and C are reached through wide glasshouse lobbies, and two side walks (Fern / Moss) give defenders fast rotations.

**Pipeline:** `design.py` -> `mapgen.py` (rasterise at 0.5 m, merge to rectangles, wall masses, 15 cm black outlines on every height edge, flood-fill connectivity check) -> `validate_spec.py` (walkability of every route) -> `render_floorplan.py`.

**Validator:** 0 errors / 0 warnings.

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 62.6 | 9.3 | 5-10 | OK |
| def_to_B | def | 21.0 | 3.1 | 2-6 | OK |
| def_to_C | def | 62.6 | 9.3 | 5-10 | OK |
| atk_to_A_main | atk | 79.9 | 11.8 | 11-16 | OK |
| atk_to_B | atk | 49.1 | 7.3 | 6-12 | OK |
| atk_to_C_main | atk | 79.9 | 11.8 | 11-16 | OK |
| atk_to_mid | atk | 35.1 | 5.2 | 5-9 | OK |
| def_rotate_A_C | def | 92.9 | 13.8 | 10-18 | OK |
| atk_rotate_A_C | atk | 137.8 | 20.4 | 14-26 | OK |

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

**Result:** IoU 0.96 (was 0.95–0.97), floor **247**, wall **58** (palette `#f7f7f7` / `#3a3a3a`), site letter 170, ink 13 (8-bit floor for a linear 17). Verifier: all 11 maps OK, 0 with greys off. UE build + capture of all 11: ~45 s.

**Verdict:** UE capture accepted. Known differences from `floorplan.png`: spawns are flat grey in UE (hatched in 2D); outline strips can sit 1 px off.


## v2 · 2026-12-19 · Redesign after review: spawn safety and variety

**Prompt** (user, verbatim): "the sites with 3 sites are really badly designed having direcr acess to site via spawn is bad design and also having line of site from spawn to other spwan means players can insta kill each others and why does all the maps look similar be better do not delete this make this part of creating maps"

**Interpretation.** Three faults, all true of v1: (1) on the 3-site maps a site opened straight off the defender spawn; (2) on most maps the spawns could see each other; (3) all eleven maps shared one skeleton (defenders top centre, attackers bottom centre, mirrored sites). "Do not delete this" → v1 is archived in `versions/v1/` (design, spec, metrics, plans, UE capture). "Make this part of creating maps" → the checks are now validator errors and a collection check, not a one-off fix (design-rules §9–10).

**v1 against the new checks** (`versions/v1/metrics.md`, regenerated with the new validator):
- Spawn-to-spawn sightlines: **4963** of 30720 eye-height pairs (FAIL)
- Attacker spawn sees into: B Site
- Spawn → site: def → A Site 7.0 s; def → B Site 1.9 s **FAIL**; def → C Site 7.0 s; atk → A Site 9.4 s; atk → B Site 6.3 s **FAIL**; atk → C Site 9.4 s
- Structure: 3-site with B in the centre **1.9 s** from the defender spawn, and the attacker spawn could see into B.

**v2 structure.** **End-to-end (west → east), centred, 3 sites stacked north / centre / south.** The solid Palm House stands between B and the defender spawn, so defenders go round either side (5.8 s). A and C sit at the ends of long outer paths. Attackers reach B through two arches off the Fountain Court. Their way into the court drops south through the Cold Frame and enters from below, so no straight line from spawn reaches B.

**Iterations**
1. Compile 1: attackers reached B in 8.1 s and **the attacker spawn could see into B** along the potting shed's bottom edge → Arch South → B. Fix: the Cold Frame drops south and the Potting Shed enters the court from below, so any line leaving spawn slopes down and can't rise into B; the arches got 2 m longer.
2. Compile 2: attacker → B 8.8 s. Fix: Cold Frame and Potting Shed 4 m deeper. Clean (9.4 s).

**Validator (v2):** 0 errors, 0 warnings. Spawn-to-spawn sightlines **0** of 36864; attacker spawn sees into: no site.

| From | To | Shortest walk (s) | Min (s) |
|---|---|---|---|
| def spawn | A Site | 6.4 | 4.0 |
| def spawn | B Site | 5.8 | 4.0 |
| def spawn | C Site | 5.3 | 4.0 |
| atk spawn | A Site | 13.1 | 9.0 |
| atk spawn | B Site | 9.4 | 9.0 |
| atk spawn | C Site | 9.6 | 9.0 |

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 50.2 | 7.4 | 5-10 | OK |
| def_to_B | def | 50.8 | 7.5 | 5-10 | OK |
| def_to_C | def | 51.8 | 7.7 | 5-10 | OK |
| atk_to_A_main | atk | 97.4 | 14.4 | 11-16 | OK |
| atk_to_B | atk | 72.6 | 10.8 | 9-14 | OK |
| atk_to_C_main | atk | 84.4 | 12.5 | 11-16 | OK |
| atk_to_mid | atk | 54.9 | 8.1 | 5-9 | OK |
| def_rotate_A_C | def | 107.3 | 15.9 | 10-18 | OK |
| atk_rotate_A_C | atk | 119.1 | 17.6 | 14-26 | OK |

Collection (all 11, `collection_check.py`): PASS. Spawn arrangement for this map: **end-to-end, centred**. Floor plan and `renders/checks.png` opened and checked: no red sightline lines, every orange/blue walk goes through a real doorway.

**What the AI got wrong:** The first draft looked blocked on the plan, but it wasn't: the potting shed's bottom edge lined up with Arch South, so a line skimming two wall corners reached B. Only the eye-height check found it. The fix changed the direction of the approach (in from below) rather than narrowing a doorway.

**Verdict:** v2 accepted offline.


## UE build #3 · 2026-12-19 · v2 levels rebuilt

`python tools/greybox/run_ue_build.py`: all 11 levels rebuilt, saved and captured in 40 s (UE open 58 s).
This map: IoU **0.99**, floor 247, wall 58. `renders/ue_check.png` opened: the walls line up with the v2 floor plan.
The capture verifier crashed once on Quarry (it tried to round a missing floor sample); fixed in `run_ue_build.py` (now reports n/a).
The v1 capture is kept in `versions/v1/ue_topdown.webp`.

**Verdict:** v2 accepted in UE (static capture). PIE walk timings are not checked for collection maps (static floor plans by request).


## v3 · 2026-12-19 · A second attacker entrance for every site

**Prompt** (user, verbatim): "why does some maps have one entry point for attatckers this makes games too predictive"

**Interpretation.** A site with a single way in lets the defence stack one door, and every attack on it plays the same way. "Make this part of creating maps" still applies, so this is a new validator error (design-rules §9b), not a one-off fix: every site needs **two or more attacker entrances at least 10 m apart**. An opening counts as an attacker entrance if attackers reach it within 18 s and no more than 8 s after the defenders (walks from each spawn, with the other sites closed). v2 is archived in `versions/v2/` first.

**v2 under the new check** (attacker entrances per site): A Site: 1; B Site: 1; C Site: 1. All three sites had one front: A only from Seed Walk, C only from Moss Walk, and B's two arches opened 8 m apart on the same wall.

**Change.** **Arch North** now stops short of B and turns north into the **Glass Passage**, which has a door into A's south wall and a door into B's north wall. **Seedling Row** drops from Arch South into C's north wall. Each site now has an outer-path front and a mid front.

**Iterations.**
1. Compile 1: clean. Mid now feeds all three sites, so the Fountain Court is worth fighting for.

**Validator (v3):**
```
    Greenhouse v3  (D:\Valorant maps greybox\maps\08_greenhouse\spec.json)
      spawn->site  def -> A Site     6.4 s
      spawn->site  def -> B Site     5.8 s
      spawn->site  def -> C Site     5.3 s
      spawn->site  atk -> A Site     12.8 s
      spawn->site  atk -> B Site     9.4 s
      spawn->site  atk -> C Site     9.6 s
      spawn<->spawn sightlines: 0 of 36864 pairs
      entrances    A Site         attackers 2: Glass Passage 12.7s, Seed Walk 13.1s
      entrances    B Site         attackers 2: Arch South 9.3s, Glass Passage 13.6s
      entrances    C Site         attackers 2: Moss Walk 9.6s, Seedling Row 10.3s
      route                       team       len m  time s  target    status
      def_to_A                    def         50.2     7.4  5-10      OK
      def_to_B                    def         50.8     7.5  5-10      OK
      def_to_C                    def         51.8     7.7  5-10      OK
      atk_to_A_main               atk         97.4    14.4  11-16     OK
      atk_to_B                    atk         72.6    10.8  9-14      OK
      atk_to_C_main               atk         84.4    12.5  11-16     OK
      atk_to_mid                  atk         54.9     8.1  5-9       OK
      def_rotate_A_C              def        107.3    15.9  10-18     OK
      atk_rotate_A_C              atk        119.1    17.6  14-26     OK
      0 error(s), 0 warning(s)
```

**Site entrances (v3):**
- **A Site**: Glass Passage (attackers 12.7 s, defenders can only reach it through a site); Seed Walk (attackers 13.1 s, defenders can only reach it through a site)
- **B Site**: Arch South (attackers 9.3 s, defenders can only reach it through a site); Glass Passage (attackers 13.6 s, defenders can only reach it through a site)
- **C Site**: Moss Walk (attackers 9.6 s, defenders can only reach it through a site); Seedling Row (attackers 10.3 s, defenders can only reach it through a site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.51, mean 0.38.

**UE build #4** (`run_ue_build.py`, all 11 levels in 45 s): capture OK, wall IoU 0.99, floor 247 / wall 58.

**What the AI got wrong.**
- v2 passed every rule the validator had, and the AI didn't ask whether a site could be attacked more than one way. A count it could have run in one line was missing until the user asked.
- The check itself needed two passes. Its first version grouped openings only by walking distance, so two doors side by side on one wall counted as two. Its second judged a group by its fastest defender, which hid real attacker doors that happened to sit next to a defenders' door. Now each opening is judged on its own walks, and openings closer than 10 m in a straight line are one entrance.

**Verdict:** v3. Every site has two attacker entrances; spawn rules, timings and collection variety still pass.


## v4 · 2026-12-19 · Height, width contrast, short callouts and plant spots

**Prompt** (user, verbatim), answering "Which of these should become real rules for a v4 pass? I can also turn this comparison into a page for your portfolio.": "all"

**Interpretation.** Adopt all five candidate rules from `docs/reference-study/collection-vs-valorant.md` §7 as validator errors (design-rules §11), redesign every map that fails, and keep v3 in `versions/v3/`. Rules: at least two floor levels; a raised position at every site; width contrast (15 % of corridor floor ≤ 4 m and 15 % ≥ 10 m); one site per map with a third or vertical attacker entrance; short callouts; a plant spot per site with post-plant positions that see it.

**v3 under the new rules:** one floor level; no raised position at any of the 3 sites; 1 % narrow; no third or vertical entrance; 0 of 21 callouts one word; no plant spots.

**Change.** **B is a glasshouse dais 1.5 m up**, with a stair in each of its four doorways; the north door's stair ends at the site edge, so it is a vertical entrance. **Loft** (1.5 m) in A, **Bench** (3 m, 1.5 m above the dais) in B, **Terrace** (1.5 m) in C. The outer paths (West, East, South, Spines, Tools, Ferns, Cactus, Pond, Orchids, Lilies) narrowed to 4 m. Plant spots on all three sites.

**Callouts:** Orchid Room → Orchids, Seed Walk → Seeds, Tool Shed → Tools, Cold Frame → Frames, Potting Shed → Potting, Fountain Court → Fountain, Vine Arch → Vines, Glass Passage → Passage, Seedling Row → Seedlings, Fern Walk → Ferns, Cactus Walk → Cactus, Lily Lane → Lilies, Moss Walk → Moss, Lily Arch → Arbor, Cactus Path → Spines, Pond Walk → Pond.

**Iterations.**
1. Compile 1: B's plant spot had **0** working post-plant positions: a wall and two cover boxes blocked all three lines.
2. Compile 2: plant spot moved into B's open middle; posts placed where they see it through the doorways. Clean.
3. Post-plant sweep: the Loft post stood on a cover box left on the Loft; box moved.

**Validator (v4):**
```
    Greenhouse v4  (D:\Valorant maps greybox\maps\08_greenhouse\spec.json)
      spawn->site  def -> A Site     6.7 s
      spawn->site  def -> B Site     6.3 s
      spawn->site  def -> C Site     5.8 s
      spawn->site  atk -> A Site     12.8 s
      spawn->site  atk -> B Site     9.4 s
      spawn->site  atk -> C Site     9.6 s
      spawn<->spawn sightlines: 0 of 36864 pairs
      entrances    A Site         attackers 2: Passage 12.7s, Seeds 13.1s
      entrances    B Site         attackers 2: Seedlings 9.3s, Passage 13.6s
      entrances    C Site         attackers 2: Moss 9.6s, Seedlings 10.3s
      route                       team       len m  time s  target    status
      def_to_A                    def         51.9     7.7  5-10      OK
      def_to_B                    def         52.2     7.7  5-10      OK
      def_to_C                    def         55.3     8.2  5-10      OK
      atk_to_A_main               atk         97.4    14.4  11-16     OK
      atk_to_B                    atk         72.6    10.8  9-14      OK
      atk_to_C_main               atk         84.8    12.6  11-16     OK
      atk_to_mid                  atk         54.9     8.1  5-9       OK
      def_rotate_A_C              def        109.7    16.2  10-18     OK
      atk_rotate_A_C              atk        119.1    17.6  14-26     OK
      0 error(s), 0 warning(s)
```

**Layout (v4):**
- Floor levels: 3 (0 m, 1.5 m, 3 m)
- Corridor floor: 33% narrow (≤ 4 m), 33% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 19 of 24 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **C Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.49, mean 0.36.

**UE build #5** (`run_ue_build.py`): capture OK, wall IoU 0.99, floor 247 / wall 58. Plant spots and post-plant positions are flat dark marks on the floor.

**What the AI got wrong.**
- The collection had no height, no width contrast and long callouts for three versions, and the AI only measured them when asked for a comparison with shipped maps. Each was a one-line count.
- Placed the B plant spot next to a cover box and drew the post-plant lines across walls, without checking the lines.
- First pass across all 11 maps: 7 of 70 post-plant markers couldn't see their plant (three stood on cover boxes left on new platforms). The rule only asked for two working posts per site, so every map passed anyway. The rule now fails any marker that can't see its plant.
- Most new raised positions are exactly 1.5 m above their site, and every map met entrance variety with a vertical entrance, none with a third door. Those are the next sameness risks; logged in design-rules §11.

**Verdict:** v4. Passes design-rules §9, §9b and §11; all routes inside their targets.

## 3D level · 2026-12-20 · Lit, walkable 3D version with Blender crate props

**Prompt (verbatim):** "NOW MAKE 3D VERSIONS IN UNREAL ENGINE WITH ELEVEATION AND BOXES AS PROPS U CAN USE BLENDER AS WELL"

**What changed.** A second UE level, `/Game/Maps/L_08_greenhouse_3D`, built by the new `tools/greybox/build_3d.py` from the same spec.json. The floor-plan level `L_08_greenhouse` is unchanged and still passes its check.

- Real heights: floor levels at 0, 150, 300 cm, wall masses 700 cm tall, 19 platforms, 8 ramps as solid wedges (Blender `SM_GB_Wedge`, scaled per ramp).
- 20 cover boxes became Blender crate props of exactly the same size: 13 × 100 cm, 4 × 160 cm, 3 × 200 cm (2 × 2 m footprint; the 200 cm one is two stacked 1 m crates).
- Lit grid material (1 m squares in world space), colours by role: grey ground, blue-grey raised levels, terracotta sites, orange / blue spawns, green ramps, light grey walls. Sun, sky atmosphere, sky light, fog, fixed exposure, dark ground plane.
- Site borders, letters, plant spots, post-plant marks and callouts painted on the floor at the height they stand on; callouts that ran under walls in narrow corridors are turned along the corridor or shrunk (never moved more than 4 m).
- A PlayerStart in the attacker spawn: Play drops the template character there (Max Walk Speed 675, the validator's run speed). No other gameplay.
- Captures: `renders/ue_3d_hero.png` (perspective from the plan's bottom edge) and `renders/ue_3d_top.png` (lit top-down).

**Spec fix found by the 3D build (mapgen.py, no layout change).** Post-plant markers on ramps took the ramp's *top* as their height, so in 3D they floated over the slope. mapgen now uses the slope height under the post's centre. Changed zones: `b_site_post_2` 150 → 100 cm. The validator never used these heights (it samples its own raster), so its plant checks are unchanged.

**Checks.**

```
validate_spec.py: 0 error(s), 0 warning(s)   (re-run after the mapgen fix)
3D height probes: 153/153 match the spec (cover 20/20, floor 90/90, platform 19/19, ramp 24/24)
3D build: 182 blocks, 17 zones, 24 labels; captures fresh and not blank
floor-plan level rebuilt: OK, floor 247 / wall 58 (unchanged)
```
A height probe line-traces the built level straight down at the centre of every floor, platform and crate and at ¼, ½ and ¾ up every ramp, and compares the surface it hits with the spec (±6 cm, ±8 cm for crates and ramps).

**What the AI got wrong.**

- First UE run built nothing: build_3d.py cleared the "don't auto-run" flag while loading the floor-plan builder, so its own `main()` ran during the import with the wrong argument, and the driver then retried a capture of a level that was never built. Both fixed (the flag is restored; retries only for maps UE actually built).
- The first look used the engine's grid texture, which is a coloured checker, and the scene had a blue cast with black shadows. Replaced with our own grey 1 m grid texture, a ground plane, a warmer sky light and a sun aimed from behind the camera. The grid's first lines were 1.2 cm wide and mipmapping erased them; now 4 cm.
- The hero camera first looked from the attacker spawn: on maps with the spawn at the top of the plan every callout read upside down. It now looks from the plan's bottom edge on every map.

**Verdict.** 3D level built and verified against the spec. Check in UE: open `L_08_greenhouse_3D`, press Play, and walk the routes; note which crates the template character can jump onto (its jump height is not tuned yet; the gym is the place to set it); stand on each raised position.

## Showreel · 2026-12-20

**Prompt (verbatim):** "where are the opther map 3d make showreel for each map"

`renders/showreel.mp4`: 23.8 s at 1920×1080, 24 fps (13.0 MB), rendered in UE from `L_08_greenhouse_3D` by
`run_ue_build.py --3d --reel`. Shots: overview under the title card → orbit → attacker spawn → each site in letter order →
plan view, captions burned in. A 720p copy (3.2 MB) is in the case study.

**What the AI got wrong.** The first test reel's attacker-spawn shot hung 26 m up behind the spawn, and the outer wall masses
filled the whole frame; it is now framed like a site, from the spawn's outer side. Site shots went from 60° to 66° so the
near wall masses hide less of the site. The reel also makes the templated site cover obvious (see the 3D-level entry).

**Verdict.** Done. Frames from every reel checked (title, spawn, sites, plan).


## Gameplay runs · 2026-12-20

**Prompt (verbatim):** "now make gameplay videos"

`renders/gameplay.mp4`: 45.6 s at 1920×1080, 24 fps (22.1 MB); a 720p copy (4.8 MB) is in the case study as
`video/08_greenhouse_pov.mp4`. Rendered in UE from `L_08_greenhouse_3D` by `run_ue_build.py --3d --pov`. These are camera runs, not recorded
play: the level still has no players, weapons or rounds. A camera at 160 cm eye height follows each attacker route from spawn
to site (the validator's shortest walk, kept 75 cm off walls) at 675 cm/s, 90° FOV. It holds 1 s in spawn, then turns
toward the plant spot on arrival. The stopwatch, route and minimap are drawn on afterwards (`pov.py`).

| Site | Route | Validator | Camera run |
|---|---|---|---|
| A | `atk_to_A_main` | 14.4 s | 14.5 s |
| B | `atk_to_B` | 10.8 s | 10.8 s |
| C | `atk_to_C_main` | 12.6 s | 12.5 s |

**What eye height showed.** This was the test map; it was rendered once on its own, then again with the rest. On the tighter corners of the A and B routes the camera faces the wall for about half a second, because it looks 3 m ahead and that point is already around the corner. That's close to how a player pre-aims a corner, so it was left as it is.

**Lighting.** Eye level mostly sees the shaded sides of walls, so the sky light and fill are raised (×2.0 / ×1.6) for the
run only and reset afterwards; the saved level keeps its own values.

**What the AI got wrong.** The first CLAUDE.md note said the stopwatch must match the validator within 0.2 s. The plan's own numbers contradicted that (up to 0.4 s, caused by the
wall clearance), so it now reads 0.0–0.4 s, with more than 0.5 s meaning a wrong path.

**Verdict.** Done. Contact sheet of every frame second checked; the stopwatch ends on site at the planned time on every run.
