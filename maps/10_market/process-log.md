# Market: process log

## v1 · 2026-12-19 · First layout

**Prompt** (user, verbatim excerpt):
> I want a collection of 11 completely ORIGINAL tactical FPS maps, inspired by the general level-design philosophy of VALORANT, but with entirely original layouts and geometry. [...] ABSOLUTELY NO INTERACTIVITY [...] Strict monochromatic palette [...] Flat orthographic top-down presentation.

**What was made:** Dense alley map with the most route options in the set: two parallel alleys into each site, cross-lanes behind mid, and side alleys from the central Bazaar. Narrow 4-5 m chokes.

**Pipeline:** `design.py` -> `mapgen.py` (rasterise at 0.5 m, merge to rectangles, wall masses, 15 cm black outlines on every height edge, flood-fill connectivity check) -> `validate_spec.py` (walkability of every route) -> `render_floorplan.py`.

**Validator:** 0 errors / 0 warnings.

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 46.4 | 6.9 | 5-9 | OK |
| def_to_B | def | 46.4 | 6.9 | 5-9 | OK |
| atk_to_A_main | atk | 82.7 | 12.3 | 11-16 | OK |
| atk_to_B_main | atk | 82.7 | 12.3 | 11-16 | OK |
| atk_to_mid | atk | 43.0 | 6.4 | 5-9 | OK |
| def_rotate_A_B | def | 71.5 | 10.6 | 10-18 | OK |
| atk_rotate_A_B | atk | 100.2 | 14.8 | 14-26 | OK |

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
- Spawn-to-spawn sightlines: **1376** of 20480 eye-height pairs (FAIL)
- Attacker spawn sees into: no site
- Spawn → site: def → A Site 4.9 s; def → B Site 4.9 s; atk → A Site 9.2 s; atk → B Site 9.2 s
- Structure: Dense alleys with defenders top, attackers bottom and a straight bazaar axis between the spawns (1,376 pairs).

**v2 structure.** **End-to-end, offset, flipped.** Attackers start in the north-east, defenders in the south-west (the only map with attackers at the top). Each site has an outer alley and a bazaar alley (4–6 m chokes). The Cat Lanes give attackers a north-side rotation; defenders own the pottery lanes in the south.

**Iterations**
1. Compile 1: clean (0 errors, 0 warnings).

**Validator (v2):** 0 errors, 0 warnings. Spawn-to-spawn sightlines **0** of 19600; attacker spawn sees into: no site.

| From | To | Shortest walk (s) | Min (s) |
|---|---|---|---|
| def spawn | A Site | 4.6 | 4.0 |
| def spawn | B Site | 6.1 | 4.0 |
| atk spawn | A Site | 9.7 | 9.0 |
| atk spawn | B Site | 9.2 | 9.0 |

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 36.8 | 5.5 | 5-9 | OK |
| def_to_B | def | 46.6 | 6.9 | 5-9 | OK |
| atk_to_A_main | atk | 92.6 | 13.7 | 11-16 | OK |
| atk_to_B_main | atk | 74.6 | 11.0 | 11-16 | OK |
| atk_to_mid | atk | 47.9 | 7.1 | 5-9 | OK |
| def_rotate_A_B | def | 83.2 | 12.3 | 10-18 | OK |
| atk_rotate_A_B | atk | 126.0 | 18.7 | 14-26 | OK |

Collection (all 11, `collection_check.py`): PASS. Spawn arrangement for this map: **end-to-end, offset**. Floor plan and `renders/checks.png` opened and checked: no red sightline lines, every orange/blue walk goes through a real doorway.

**What the AI got wrong:** Nothing in v2 compile.

**Verdict:** v2 accepted offline.


## UE build #3 · 2026-12-19 · v2 levels rebuilt

`python tools/greybox/run_ue_build.py`: all 11 levels rebuilt, saved and captured in 40 s (UE open 58 s).
This map: IoU **0.98**, floor 247, wall 58. `renders/ue_check.png` opened: the walls line up with the v2 floor plan.
The capture verifier crashed once on Quarry (it tried to round a missing floor sample); fixed in `run_ue_build.py` (now reports n/a).
The v1 capture is kept in `versions/v1/ue_topdown.webp`.

**Verdict:** v2 accepted in UE (static capture). PIE walk timings are not checked for collection maps (static floor plans by request).


## Check · 2026-12-19 · Site-entrance rule (no change, stays v2)

**Prompt** (user, verbatim): "why does some maps have one entry point for attatckers this makes games too predictive"

The new validator check (design-rules §9b) counts the attacker entrances into each site: openings 10 m or more apart that attackers reach within 18 s and no more than 8 s after the defenders. Market already passes on every site, so the geometry is unchanged. `metrics.md` and `renders/checks.png` were regenerated with the entrance table and markers.

- **A Site**: Ink Alley (attackers 9.6 s, defenders 5.7 s); Scribe Alley (attackers 12.0 s, defenders 17.7 s)
- **B Site**: Dye Alley (attackers 9.1 s, defenders 6.5 s); Silk Alley (attackers 9.7 s, defenders 19.2 s)

```
    Market v2  (D:\Valorant maps greybox\maps\10_market\spec.json)
      spawn->site  def -> A Site     4.6 s
      spawn->site  def -> B Site     6.1 s
      spawn->site  atk -> A Site     9.7 s
      spawn->site  atk -> B Site     9.2 s
      spawn<->spawn sightlines: 0 of 19600 pairs
      entrances    A Site         attackers 2: Ink Alley 9.6s, Scribe Alley 12.0s
      entrances    B Site         attackers 2: Dye Alley 9.1s, Silk Alley 9.7s
      route                       team       len m  time s  target    status
      def_to_A                    def         36.8     5.5  5-9       OK
      def_to_B                    def         46.6     6.9  5-9       OK
      atk_to_A_main               atk         92.6    13.7  11-16     OK
      atk_to_B_main               atk         74.6    11.0  11-16     OK
      atk_to_mid                  atk         47.9     7.1  5-9       OK
      def_rotate_A_B              def         83.2    12.3  10-18     OK
      atk_rotate_A_B              atk        126.0    18.7  14-26     OK
      0 error(s), 0 warning(s)
```

**Verdict:** passes as v2. No change needed.


## v4 · 2026-12-19 · Height, width contrast, short callouts and plant spots

**Prompt** (user, verbatim), answering "Which of these should become real rules for a v4 pass? I can also turn this comparison into a page for your portfolio.": "all"

**Interpretation.** Adopt all five candidate rules from `docs/reference-study/collection-vs-valorant.md` §7 as validator errors (design-rules §11), redesign every map that fails, and keep v2 in `versions/v2/`. Rules: at least two floor levels; a raised position at every site; width contrast (15 % of corridor floor ≤ 4 m and 15 % ≥ 10 m); one site per map with a third or vertical attacker entrance; short callouts; a plant spot per site with post-plant positions that see it.

**v2 under the new rules:** one floor level; no raised position at either site; no third or vertical entrance; 2 three-word callouts (Cat Lane West, Cat Lane East) and 1 of 17 one word; no plant spots (width contrast already passed).

**Change.** **The Silk Turn and the Weavers form an upper street 1.5 m up**: a stair from Silk, a stair from Strays, and the Weavers stair down into B, which makes it a vertical entrance. **Awning** (1.5 m) in A and **Stall** (1.5 m) in B. Plant spots on both sites. Two cover boxes moved off the new stairs.

**Callouts:** Lantern Street → Lanterns, Scribe Alley → Scribes, Silk Row → Silk, Silk Turn → Turn, Silk Alley → Weavers, Spice Steps → Spice, Spice Landing → Landing, Cat Lane West → Cats, Cat Lane East → Strays, Ink Alley → Ink, Dye Alley → Dye, Fish Stalls → Stalls, Well Lane → Well, Pottery Lane → Pottery, Kiln Steps → Kiln, Bead Lane → Beads.

**Iterations.**
1. Compile 1: clean.

**Validator (v4):**
```
    Market v4  (D:\Valorant maps greybox\maps\10_market\spec.json)
      spawn->site  def -> A Site     4.6 s
      spawn->site  def -> B Site     6.1 s
      spawn->site  atk -> A Site     9.7 s
      spawn->site  atk -> B Site     9.2 s
      spawn<->spawn sightlines: 0 of 19600 pairs
      entrances    A Site         attackers 2: Ink 9.6s, Scribes 12.0s
      entrances    B Site         attackers 2: Dye 9.1s, Weavers 9.7s
      route                       team       len m  time s  target    status
      def_to_A                    def         36.8     5.5  5-9       OK
      def_to_B                    def         46.6     6.9  5-9       OK
      atk_to_A_main               atk         92.6    13.7  11-16     OK
      atk_to_B_main               atk         74.6    11.0  11-16     OK
      atk_to_mid                  atk         47.9     7.1  5-9       OK
      def_rotate_A_B              def         83.2    12.3  10-18     OK
      atk_rotate_A_B              atk        126.0    18.7  14-26     OK
      0 error(s), 0 warning(s)
```

**Layout (v4):**
- Floor levels: 2 (0 m, 1.5 m)
- Corridor floor: 24% narrow (≤ 4 m), 37% open (≥ 10 m)
- Vertical or third attacker entrance: B Site
- Callouts: 19 of 19 one word, none of three words
- **A Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Site**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.49, mean 0.36.

**UE build #5** (`run_ue_build.py`): capture OK, wall IoU 0.98, floor 247 / wall 58. Plant spots and post-plant positions are flat dark marks on the floor.

**What the AI got wrong.**
- The collection had no height, no width contrast and long callouts for three versions, and the AI only measured them when asked for a comparison with shipped maps. Each was a one-line count.
- First pass across all 11 maps: 7 of 70 post-plant markers couldn't see their plant (three stood on cover boxes left on new platforms). The rule only asked for two working posts per site, so every map passed anyway. The rule now fails any marker that can't see its plant.
- Most new raised positions are exactly 1.5 m above their site, and every map met entrance variety with a vertical entrance, none with a third door. Those are the next sameness risks; logged in design-rules §11.

**Verdict:** v4. Passes design-rules §9, §9b and §11; all routes inside their targets.

## 3D level · 2026-12-20 · Lit, walkable 3D version with Blender crate props

**Prompt (verbatim):** "NOW MAKE 3D VERSIONS IN UNREAL ENGINE WITH ELEVEATION AND BOXES AS PROPS U CAN USE BLENDER AS WELL"

**What changed.** A second UE level, `/Game/Maps/L_10_market_3D`, built by the new `tools/greybox/build_3d.py` from the same spec.json. The floor-plan level `L_10_market` is unchanged and still passes its check.

- Real heights: floor levels at 0, 150 cm, wall masses 600 cm tall, 5 platforms, 5 ramps as solid wedges (Blender `SM_GB_Wedge`, scaled per ramp).
- 17 cover boxes became Blender crate props of exactly the same size: 12 × 100 cm, 3 × 160 cm, 2 × 200 cm (2 × 2 m footprint; the 200 cm one is two stacked 1 m crates).
- Lit grid material (1 m squares in world space), colours by role: grey ground, blue-grey raised levels, terracotta sites, orange / blue spawns, green ramps, light grey walls. Sun, sky atmosphere, sky light, fog, fixed exposure, dark ground plane.
- Site borders, letters, plant spots, post-plant marks and callouts painted on the floor at the height they stand on; callouts that ran under walls in narrow corridors are turned along the corridor or shrunk (never moved more than 4 m).
- A PlayerStart in the attacker spawn: Play drops the template character there (Max Walk Speed 675, the validator's run speed). No other gameplay.
- Captures: `renders/ue_3d_hero.png` (perspective from the plan's bottom edge) and `renders/ue_3d_top.png` (lit top-down).

**Spec fix found by the 3D build (mapgen.py, no layout change).** Post-plant markers on ramps took the ramp's *top* as their height, so in 3D they floated over the slope. mapgen now uses the slope height under the post's centre. Changed zones: `b_site_post_2` 150 → 38 cm. The validator never used these heights (it samples its own raster), so its plant checks are unchanged.

**Checks.**

```
validate_spec.py: 0 error(s), 0 warning(s)   (re-run after the mapgen fix)
3D height probes: 119/119 match the spec (cover 17/17, floor 82/82, platform 5/5, ramp 15/15)
3D build: 139 blocks, 12 zones, 19 labels; captures fresh and not blank
floor-plan level rebuilt: OK, floor 247 / wall 58 (unchanged)
```
A height probe line-traces the built level straight down at the centre of every floor, platform and crate and at ¼, ½ and ¾ up every ramp, and compares the surface it hits with the spec (±6 cm, ±8 cm for crates and ramps).

**What the AI got wrong.**

- First UE run built nothing: build_3d.py cleared the "don't auto-run" flag while loading the floor-plan builder, so its own `main()` ran during the import with the wrong argument, and the driver then retried a capture of a level that was never built. Both fixed (the flag is restored; retries only for maps UE actually built).
- The first look used the engine's grid texture, which is a coloured checker, and the scene had a blue cast with black shadows. Replaced with our own grey 1 m grid texture, a ground plane, a warmer sky light and a sun aimed from behind the camera. The grid's first lines were 1.2 cm wide and mipmapping erased them; now 4 cm.
- The hero camera first looked from the attacker spawn: on maps with the spawn at the top of the plan every callout read upside down. It now looks from the plan's bottom edge on every map.
- First full run: 1 height probe(s) failed here. The first guess (callout text has collision) was wrong; the cause was the floating post-plant markers above, plus (Observatory) a probe landing exactly on the seam between two crates, and floor markings whose collision was only half switched off. All three fixed.

**Verdict.** 3D level built and verified against the spec. Check in UE: open `L_10_market_3D`, press Play, and walk the routes; note which crates the template character can jump onto (its jump height is not tuned yet; the gym is the place to set it); stand on each raised position.

## Showreel · 2026-12-20

**Prompt (verbatim):** "where are the opther map 3d make showreel for each map"

`renders/showreel.mp4`: 20.1 s at 1920×1080, 24 fps (10.1 MB), rendered in UE from `L_10_market_3D` by
`run_ue_build.py --3d --reel`. Shots: overview under the title card → orbit → attacker spawn → each site in letter order →
plan view, captions burned in. A 720p copy (2.5 MB) is in the case study.

**What the AI got wrong.** The first test reel's attacker-spawn shot hung 26 m up behind the spawn, and the outer wall masses
filled the whole frame; it is now framed like a site, from the spawn's outer side. Site shots went from 60° to 66° so the
near wall masses hide less of the site. The reel also makes the templated site cover obvious (see the 3D-level entry).

**Verdict.** Done. Frames from every reel checked (title, spawn, sites, plan).


## Gameplay runs · 2026-12-20

**Prompt (verbatim):** "now make gameplay videos"

`renders/gameplay.mp4`: 30.1 s at 1920×1080, 24 fps (13.1 MB); a 720p copy (3.0 MB) is in the case study as
`video/10_market_pov.mp4`. Rendered in UE from `L_10_market_3D` by `run_ue_build.py --3d --pov`. These are camera runs, not recorded
play: the level still has no players, weapons or rounds. A camera at 160 cm eye height follows each attacker route from spawn
to site (the validator's shortest walk, kept 75 cm off walls) at 675 cm/s, 90° FOV. It holds 1 s in spawn, then turns
toward the plant spot on arrival. The stopwatch, route and minimap are drawn on afterwards (`pov.py`).

| Site | Route | Validator | Camera run |
|---|---|---|---|
| A | `atk_to_A_main` | 13.7 s | 13.8 s |
| B | `atk_to_B_main` | 11.0 s | 11.1 s |

**What eye height showed.** Nothing new showed up at eye height: every run ends on its site, and the stopwatch matches the plan.

**Lighting.** Eye level mostly sees the shaded sides of walls, so the sky light and fill are raised (×2.0 / ×1.6) for the
run only and reset afterwards; the saved level keeps its own values.

**What the AI got wrong.** The first CLAUDE.md note said the stopwatch must match the validator within 0.2 s. The plan's own numbers contradicted that (up to 0.4 s, caused by the
wall clearance), so it now reads 0.0–0.4 s, with more than 0.5 s meaning a wrong path.

**Verdict.** Done. Contact sheet of every frame second checked; the stopwatch ends on site at the planned time on every run.
