# Airfield: process log

## v1 · 2026-12-19 · First layout

**Prompt** (user, verbatim excerpt):
> I want a collection of 11 completely ORIGINAL tactical FPS maps, inspired by the general level-design philosophy of VALORANT, but with entirely original layouts and geometry. [...] ABSOLUTELY NO INTERACTIVITY [...] Strict monochromatic palette [...] Flat orthographic top-down presentation.

**What was made:** Large, open long-range map. Both sites are big hangars; mid is a wide Runway apron with scattered crates that break the long sightlines. Short apron doors link mid to each hangar.

**Pipeline:** `design.py` -> `mapgen.py` (rasterise at 0.5 m, merge to rectangles, wall masses, 15 cm black outlines on every height edge, flood-fill connectivity check) -> `validate_spec.py` (walkability of every route) -> `render_floorplan.py`.

**Validator:** 0 errors / 0 warnings.

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 59.4 | 8.8 | 5-9 | OK |
| def_to_B | def | 59.4 | 8.8 | 5-9 | OK |
| atk_to_A_main | atk | 80.2 | 11.9 | 11-16 | OK |
| atk_to_B_main | atk | 80.2 | 11.9 | 11-16 | OK |
| atk_to_mid | atk | 34.0 | 5.0 | 5-9 | OK |
| def_rotate_A_B | def | 81.4 | 12.1 | 10-18 | OK |
| atk_rotate_A_B | atk | 124.7 | 18.5 | 14-26 | OK |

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
- Spawn-to-spawn sightlines: **8644** of 30720 eye-height pairs (FAIL)
- Attacker spawn sees into: no site
- Spawn → site: def → A Hangar 6.4 s; def → B Hangar 6.4 s; atk → A Hangar 8.0 s **FAIL**; atk → B Hangar 8.2 s **FAIL**
- Structure: Long-range apron map with spawns facing each other across the open middle (8,644 pairs).

**v2 structure.** **End-to-end, offset, long range.** The spawns are 20 m apart sideways. A Hangar (west) and B Hangar (east) are entered from the defender side through back doors at the far ends of the taxiways, not next to spawn. The wide Apron through the middle links both hangars through small taxi doors, with crates breaking its 60 m sightlines. The Terminal and Fuel Depot masses keep the spawns out of sight of each other.

**Iterations**
1. Compile 1: defender → B 3.4 s (the taxiway ran along the hangar right next to spawn); attacker rotation 13.2 s. Fixes: the hangars are entered through back doors at the ends of the taxiways; the east side was widened 8 m. Clean.
2. Collection check: 5 maps were 'end-to-end, centred' (max 4). Airfield's spawns were offset 10 m each way (lateral offset 0.15 of the map width). The A back door moved, and the fuel lane was re-jogged so the attacker exit still turns. Clean, and the collection passed.

**Validator (v2):** 0 errors, 0 warnings. Spawn-to-spawn sightlines **0** of 25600; attacker spawn sees into: no site.

| From | To | Shortest walk (s) | Min (s) |
|---|---|---|---|
| def spawn | A Hangar | 4.9 | 4.0 |
| def spawn | B Hangar | 7.0 | 4.0 |
| atk spawn | A Hangar | 12.4 | 9.0 |
| atk spawn | B Hangar | 11.9 | 9.0 |

| Route | Team | Length (m) | Time (s) | Target (s) | Status |
|---|---|---|---|---|---|
| def_to_A | def | 42.5 | 6.3 | 5-9 | OK |
| def_to_B | def | 56.3 | 8.3 | 5-9 | OK |
| atk_to_A_main | atk | 102.1 | 15.1 | 11-16 | OK |
| atk_to_B_main | atk | 98.0 | 14.5 | 11-16 | OK |
| atk_to_mid | atk | 51.5 | 7.6 | 5-9 | OK |
| def_rotate_A_B | def | 112.4 | 16.6 | 10-18 | OK |
| atk_rotate_A_B | atk | 97.7 | 14.5 | 14-26 | OK |

Collection (all 11, `collection_check.py`): PASS. Spawn arrangement for this map: **end-to-end, offset**. Floor plan and `renders/checks.png` opened and checked: no red sightline lines, every orange/blue walk goes through a real doorway.

**What the AI got wrong:** v1's apron design put a 60 m open sightline exactly between the two spawns.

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

**v2 under the new check** (attacker entrances per site): A Hangar: 1; B Hangar: 1. A: A Taxi Door and A Choke opened 8.5 m apart at A's south-east corner. B: B Taxi Door and B Choke were side by side on B's south wall, 2 m apart. Both hangars had one front.

**Change.** New **taxi lanes** take each taxi door up the hangar side: A's to the middle of its east wall (16 m from A Choke), B's to the top of its west wall (13 m from B Choke). A 2 m wall keeps each lane from opening along the whole hangar side.

**Iterations.**
1. Compile 1: clean. Both hangars now have an apron front and an outer-road front 13.0–13.7 s from spawn.

**Validator (v3):**
```
    Airfield v3  (D:\Valorant maps greybox\maps\09_airfield\spec.json)
      spawn->site  def -> A Hangar   4.9 s
      spawn->site  def -> B Hangar   7.0 s
      spawn->site  atk -> A Hangar   13.7 s
      spawn->site  atk -> B Hangar   13.0 s
      spawn<->spawn sightlines: 0 of 25600 pairs
      entrances    A Hangar       attackers 2: A Taxi Door 13.6s, A Choke 13.7s
      entrances    B Hangar       attackers 2: B Taxi Door 13.0s, B Choke 13.0s
      route                       team       len m  time s  target    status
      def_to_A                    def         42.5     6.3  5-9       OK
      def_to_B                    def         56.3     8.3  5-9       OK
      atk_to_A_main               atk        102.1    15.1  11-16     OK
      atk_to_B_main               atk         98.0    14.5  11-16     OK
      atk_to_mid                  atk         51.5     7.6  5-9       OK
      def_rotate_A_B              def        112.4    16.6  10-18     OK
      atk_rotate_A_B              atk         97.7    14.5  14-26     OK
      0 error(s), 0 warning(s)
```

**Site entrances (v3):**
- **A Hangar**: A Taxi Door (attackers 13.6 s, defenders 16.8 s); A Choke (attackers 13.7 s, defenders 17.9 s)
- **B Hangar**: B Taxi Door (attackers 13.0 s, defenders 12.7 s); B Choke (attackers 13.0 s, defenders 12.7 s)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.51, mean 0.38.

**UE build #4** (`run_ue_build.py`, all 11 levels in 45 s): capture OK, wall IoU 0.98, floor 247 / wall 58.

**What the AI got wrong.**
- v2 passed every rule the validator had, and the AI didn't ask whether a site could be attacked more than one way. A count it could have run in one line was missing until the user asked.
- The check itself needed two passes. Its first version grouped openings only by walking distance, so two doors side by side on one wall counted as two. Its second judged a group by its fastest defender, which hid real attacker doors that happened to sit next to a defenders' door. Now each opening is judged on its own walks, and openings closer than 10 m in a straight line are one entrance.

**Verdict:** v3. Every site has two attacker entrances; spawn rules, timings and collection variety still pass.


## v4 · 2026-12-19 · Height, width contrast, short callouts and plant spots

**Prompt** (user, verbatim), answering "Which of these should become real rules for a v4 pass? I can also turn this comparison into a page for your portfolio.": "all"

**Interpretation.** Adopt all five candidate rules from `docs/reference-study/collection-vs-valorant.md` §7 as validator errors (design-rules §11), redesign every map that fails, and keep v3 in `versions/v3/`. Rules: at least two floor levels; a raised position at every site; width contrast (15 % of corridor floor ≤ 4 m and 15 % ≥ 10 m); one site per map with a third or vertical attacker entrance; short callouts; a plant spot per site with post-plant positions that see it.

**v3 under the new rules:** one floor level; no raised position at either hangar; 12 % narrow; no third or vertical entrance; 7 three-word callouts (A Back Door, B Back Door, A Taxi Lane, A Taxi Door, B Taxi Lane, B Taxi Door, East Service Road) and 1 of 20 one word; no plant spots.

**Change.** **B Hangar stands on a 1.5 m plinth**, with stairs at B Rear, the B Choke and the B Lane; the lane stair ends at the side door, so it is a vertical entrance. **Office** (1.5 m) in A and **Catwalk** (3 m, 1.5 m above the hangar floor) in B. Hangars, A Choke, Service and B Choke narrowed to 4 m. Plant spots on both hangars.

**Callouts:** Taxiway West → Taxiway, Taxiway East → Tarmac, A Back Door → A Rear, B Back Door → B Rear, Gate 3 → Gate, A Taxi Lane → A Lane, A Taxi Door → A Door, B Taxi Lane → B Lane, B Taxi Door → B Door, Apron West → Stands, Cargo Road → Cargo, Hangar Row → Hangars, Terminal Road → Terminal, East Service Road → Service, Fuel Lane → Fuel, Fuel Bend → Bowser, Fuel Gate → Depot.

**Iterations.**
1. Compile 1: one B post was blocked by a cover box by about half a metre; moved 1 m.
2. Floor plan review: `checks.png` showed the Catwalk post's line in red (a cover box in the way). The rule still passed on the other two posts; the box moved anyway, because the Catwalk is the site's high ground.

**Validator (v4):**
```
    Airfield v4  (D:\Valorant maps greybox\maps\09_airfield\spec.json)
      spawn->site  def -> A Hangar   4.9 s
      spawn->site  def -> B Hangar   7.0 s
      spawn->site  atk -> A Hangar   13.7 s
      spawn->site  atk -> B Hangar   13.0 s
      spawn<->spawn sightlines: 0 of 25600 pairs
      entrances    A Hangar       attackers 2: A Door 13.6s, A Choke 13.7s
      entrances    B Hangar       attackers 2: B Door 13.0s, B Choke 13.5s
      route                       team       len m  time s  target    status
      def_to_A                    def         42.5     6.3  5-9       OK
      def_to_B                    def         56.3     8.3  5-9       OK
      atk_to_A_main               atk        102.1    15.1  11-16     OK
      atk_to_B_main               atk         98.4    14.6  11-16     OK
      atk_to_mid                  atk         51.5     7.6  5-9       OK
      def_rotate_A_B              def        112.4    16.6  10-18     OK
      atk_rotate_A_B              atk        115.7    17.1  14-26     OK
      0 error(s), 0 warning(s)
```

**Layout (v4):**
- Floor levels: 3 (0 m, 1.5 m, 3 m)
- Corridor floor: 26% narrow (≤ 4 m), 42% open (≥ 10 m)
- Vertical or third attacker entrance: B Hangar
- Callouts: 14 of 22 one word, none of three words
- **A Hangar**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)
- **B Hangar**: raised position 1.5 m above the site floor; plant spot with 3 post-plant positions that see it (2 outside the site)

**Collection check:** PASS. 0 mirror-symmetric maps, max pairwise similarity 0.49, mean 0.36.

**UE build #5** (`run_ue_build.py`): capture OK, wall IoU 0.98, floor 247 / wall 58. Plant spots and post-plant positions are flat dark marks on the floor.

**What the AI got wrong.**
- The collection had no height, no width contrast and long callouts for three versions, and the AI only measured them when asked for a comparison with shipped maps. Each was a one-line count.
- First pass across all 11 maps: 7 of 70 post-plant markers couldn't see their plant (three stood on cover boxes left on new platforms). The rule only asked for two working posts per site, so every map passed anyway. The rule now fails any marker that can't see its plant.
- Most new raised positions are exactly 1.5 m above their site, and every map met entrance variety with a vertical entrance, none with a third door. Those are the next sameness risks; logged in design-rules §11.

**Verdict:** v4. Passes design-rules §9, §9b and §11; all routes inside their targets.

## 3D level · 2026-12-20 · Lit, walkable 3D version with Blender crate props

**Prompt (verbatim):** "NOW MAKE 3D VERSIONS IN UNREAL ENGINE WITH ELEVEATION AND BOXES AS PROPS U CAN USE BLENDER AS WELL"

**What changed.** A second UE level, `/Game/Maps/L_09_airfield_3D`, built by the new `tools/greybox/build_3d.py` from the same spec.json. The floor-plan level `L_09_airfield` is unchanged and still passes its check.

- Real heights: floor levels at 0, 150, 300 cm, wall masses 700 cm tall, 19 platforms, 5 ramps as solid wedges (Blender `SM_GB_Wedge`, scaled per ramp).
- 22 cover boxes became Blender crate props of exactly the same size: 14 × 100 cm, 2 × 160 cm, 6 × 200 cm (2 × 2 m footprint; the 200 cm one is two stacked 1 m crates).
- Lit grid material (1 m squares in world space), colours by role: grey ground, blue-grey raised levels, terracotta sites, orange / blue spawns, green ramps, light grey walls. Sun, sky atmosphere, sky light, fog, fixed exposure, dark ground plane.
- Site borders, letters, plant spots, post-plant marks and callouts painted on the floor at the height they stand on; callouts that ran under walls in narrow corridors are turned along the corridor or shrunk (never moved more than 4 m).
- A PlayerStart in the attacker spawn: Play drops the template character there (Max Walk Speed 675, the validator's run speed). No other gameplay.
- Captures: `renders/ue_3d_hero.png` (perspective from the plan's bottom edge) and `renders/ue_3d_top.png` (lit top-down).

**Spec fix found by the 3D build (mapgen.py, no layout change).** Post-plant markers on ramps took the ramp's *top* as their height, so in 3D they floated over the slope. mapgen now uses the slope height under the post's centre. Changed zones: `b_hangar_post_3` 150 → 75 cm. The validator never used these heights (it samples its own raster), so its plant checks are unchanged.

**Checks.**

```
validate_spec.py: 0 error(s), 0 warning(s)   (re-run after the mapgen fix)
3D height probes: 125/125 match the spec (cover 22/22, floor 69/69, platform 19/19, ramp 15/15)
3D build: 145 blocks, 12 zones, 22 labels; captures fresh and not blank
floor-plan level rebuilt: OK, floor 247 / wall 58 (unchanged)
```
A height probe line-traces the built level straight down at the centre of every floor, platform and crate and at ¼, ½ and ¾ up every ramp, and compares the surface it hits with the spec (±6 cm, ±8 cm for crates and ramps).

**What the AI got wrong.**

- First UE run built nothing: build_3d.py cleared the "don't auto-run" flag while loading the floor-plan builder, so its own `main()` ran during the import with the wrong argument, and the driver then retried a capture of a level that was never built. Both fixed (the flag is restored; retries only for maps UE actually built).
- The first look used the engine's grid texture, which is a coloured checker, and the scene had a blue cast with black shadows. Replaced with our own grey 1 m grid texture, a ground plane, a warmer sky light and a sun aimed from behind the camera. The grid's first lines were 1.2 cm wide and mipmapping erased them; now 4 cm.
- The hero camera first looked from the attacker spawn: on maps with the spawn at the top of the plan every callout read upside down. It now looks from the plan's bottom edge on every map.

**Verdict.** 3D level built and verified against the spec. Check in UE: open `L_09_airfield_3D`, press Play, and walk the routes; note which crates the template character can jump onto (its jump height is not tuned yet; the gym is the place to set it); stand on each raised position.

## Showreel · 2026-12-20

**Prompt (verbatim):** "where are the opther map 3d make showreel for each map"

`renders/showreel.mp4`: 20.1 s at 1920×1080, 24 fps (9.3 MB), rendered in UE from `L_09_airfield_3D` by
`run_ue_build.py --3d --reel`. Shots: overview under the title card → orbit → attacker spawn → each site in letter order →
plan view, captions burned in. A 720p copy (2.2 MB) is in the case study.

**What the AI got wrong.** The first test reel's attacker-spawn shot hung 26 m up behind the spawn, and the outer wall masses
filled the whole frame; it is now framed like a site, from the spawn's outer side. Site shots went from 60° to 66° so the
near wall masses hide less of the site. The reel also makes the templated site cover obvious (see the 3D-level entry).

**Verdict.** Done. Frames from every reel checked (title, spawn, sites, plan).


## Gameplay runs · 2026-12-20

**Prompt (verbatim):** "now make gameplay videos"

`renders/gameplay.mp4`: 35.0 s at 1920×1080, 24 fps (15.7 MB); a 720p copy (3.4 MB) is in the case study as
`video/09_airfield_pov.mp4`. Rendered in UE from `L_09_airfield_3D` by `run_ue_build.py --3d --pov`. These are camera runs, not recorded
play: the level still has no players, weapons or rounds. A camera at 160 cm eye height follows each attacker route from spawn
to site (the validator's shortest walk, kept 75 cm off walls) at 675 cm/s, 90° FOV. It holds 1 s in spawn, then turns
toward the plant spot on arrival. The stopwatch, route and minimap are drawn on afterwards (`pov.py`).

| Site | Route | Validator | Camera run |
|---|---|---|---|
| A | `atk_to_A_main` | 15.1 s | 15.2 s |
| B | `atk_to_B_main` | 14.6 s | 14.6 s |

**What eye height showed.** Nothing new showed up at eye height: every run ends on its site, and the stopwatch matches the plan.

**Lighting.** Eye level mostly sees the shaded sides of walls, so the sky light and fill are raised (×2.0 / ×1.6) for the
run only and reset afterwards; the saved level keeps its own values.

**What the AI got wrong.** The first CLAUDE.md note said the stopwatch must match the validator within 0.2 s. The plan's own numbers contradicted that (up to 0.4 s, caused by the
wall clearance), so it now reads 0.0–0.4 s, with more than 0.5 s meaning a wrong path.

**Verdict.** Done. Contact sheet of every frame second checked; the stopwatch ends on site at the planned time on every run.
