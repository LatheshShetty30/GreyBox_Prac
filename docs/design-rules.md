# Design rules & metrics

Every map in this project has to respect these targets. All values are in **cm** (UE units) unless marked otherwise.

These are **project starting values**, picked as reasonable defaults for a 5v5 attack/defense shooter. Calibrate them in `00_metrics_gym` with your actual UE character, then update this file. Once a value changes here, update the defaults in `tools/greybox/specio.py` to match.

## 1. Player metrics (calibrate in the gym)

| Metric | Project value | Notes |
|---|---|---|
| Design run speed | **675 cm/s** | Set the UE character's MaxWalkSpeed to this |
| Walk speed (silent) | ~ 50% of run | Not modelled by the validator yet |
| Capsule | radius 42, half-height 96 | UE template default (≈ 192 tall, 84 wide) |
| Eye height (standing) | ~ 160–170 | Template camera; check in the gym |
| Max jump height | **measure** | Template: JumpZVelocity 700, GravityScale 1.75 gives about 140 |

## 2. Heights

| Element | Height | Rule |
|---|---|---|
| Crouch cover | **100** | Hides a crouched player and can be shot over when standing |
| Standing cover | **160** | Head-height. Defines peek angles |
| Full cover / boxes | **200** | Blocks sight completely. Can only be climbed with a jump-up |
| Jumpable step | ≤ max jump − 10 | Every jump spot is intentional, so call it out |
| Wall (unpeekable) | **≥ 400** | Must not be jump-peekable |
| Ceiling in tunnels | **300–350** | Low enough to read as a tunnel, high enough for jumping |
| Elevation step between areas | 100–400 | Height advantage should be a deliberate trade |

The validator warns when a `cover` block isn't 100, 160 or 200 tall, or a `wall` is shorter than 400. Set `"test": true` on a block to suppress this.

## 3. Widths

The player capsule is 84 cm wide, so even a 100 gap is passable (confirmed in the gym). These widths are **gameplay** widths: how a space plays, not whether the player fits.

| Element | Width | Notes |
|---|---|---|
| Door / single-file gap | 200–300 | One player can hold it. Utility can block it |
| Corridor / connector | 300–500 | |
| Main choke into a site | 400–700 | The attackers' main entry. Needs smoke-able width |
| Open lane / courtyard | 1000–2000 | |
| Site (playable footprint) | 1800–3000 per side | Big enough for a post-plant fight, small enough to retake |

## 4. Ramps & stairs

- **Engine limit (measured in the gym, 2026-12-19):** ramps from 15° to 45° are all walkable. This matches UE's default CharacterMovement *Walkable Floor Angle* of ~44.8°. The 53° gym ramp checks the cut-off.
- **Design max: 35°.** This is a readability and flow choice, not physics. The validator warns above it. Anything steeper should be an intentional jump spot or blocked off.
- Prefer 15–25° for main routes.
- Draw stairs as ramps in the greybox. Detail them later.

## 5. Timings (the core of the design)

At 675 cm/s, 1 second of running covers 6.75 m.

| Route | Target | Why |
|---|---|---|
| Defender spawn → each site (closest entry) | **5–9 s** (3-site maps: 5–10 s) | Defenders must arrive and set up before attackers hit; never under 5 s (see §9) |
| Attacker spawn → each site main (end of the main choke) | **11–16 s** (compact maps: 10–15 s) | Measured from the spawn floor; the buy-phase barrier time is not included |
| Attacker spawn → mid control point | **5–9 s** | Mid should be reachable well before sites |
| Defender rotation between the outer sites (fastest) | **10–18 s** (compact maps: 8–16 s) | Shorter than the attackers' rotation |
| Attacker rotation between the outer sites | **14–26 s** | A fake should cost real time |
| Retake path (def spawn → site via second entry) | 8–14 s | Each site needs at least 2 retake routes |

These targets were revised on 2026-12-19, when the 11-map collection was built. The first draft (attacker main 15–22 s, rotations 20–30 s) assumed bigger maps than the 90–130 m footprints the collection settled on; with run speed fixed at 675 cm/s those numbers made every map feel like an open field.

~~A central site that sits beside the defender spawn (3-site maps) is allowed a 1–6 s defender time.~~ **Withdrawn 2026-12-19 (v2 review):** it produced 0.7–1.9 s defender walks onto B, which is a spawn opening onto a site, not a site. Every site on every map now meets §9.

Rotations are measured through the team's own half (defenders behind the sites, attackers through their spawn side), not through mid: mid is contested, and a rotation that needs it is not a safe one.

Since v2, routes in a collection map's `design.py` are **waypoints**. `mapgen.py` times the shortest walkable path through them (`"route_mode": "shortest"`), so a timing can no longer be flattered by a hand-drawn line.

Each route goes in the spec as a `route` with `target_s`. The validator reports OK / UNDER / OVER.

## 6. Structure checklist

- [ ] Attacker spawn, defender spawn, 2 sites (or 3; justify it), mid.
- [ ] **Three lanes**: A, mid, B. Mid connects to both sites or to both lanes.
- [ ] Every site has at least **2 attacker entrances** and at least **2 defender entrances/retakes**.
- [ ] Defenders reach both sites before attackers can (compare timings).
- [ ] Every choke has an answer: a flank, a second angle, or a utility line.
- [ ] Plant zone has cover for both a planter and a post-plant defender.
- [ ] No dead-end rooms unless they're deliberate (and then logged).
- [ ] At least one **signature mechanic or feature** per map, named in the brief.

## 7. Sightlines

- Longest unbroken sightline in a lane: **≤ 4000–5000 cm (40–50 m)**. Break longer ones with cover.
- Every long angle needs a closer, safer alternative angle nearby.
- No angle that sees directly into a spawn.

## 8. Callouts

Every space gets a short, distinct, speakable callout (1–2 syllables is ideal). Callout names are part of the map's identity and must be original.

## 9. Spawn safety (validator errors since 2026-12-19)

Added after the v1 review. User feedback, verbatim:
> the sites with 3 sites are really badly designed having direcr acess to site via spawn is bad design and also having line of site from spawn to other spwan means players can insta kill each others and why does all the maps look similar be better

| Rule | Check | Why |
|---|---|---|
| **No sightline between the spawns** | every pair of standing eye points (165 cm, 1 m grid) inside the two spawn zones must be blocked by geometry | Otherwise the round can be decided by a spawn-to-spawn pick before anyone moves |
| **The attacker spawn cannot see into a site** | same eye-height test, spawn → site zone | Sites are read from the approach, not from spawn |
| **Defender spawn → any site ≥ 4.0 s** | shortest walk, spawn edge → site edge, 50 cm grid, no corner cutting | A spawn must not open straight onto a site: defenders should still have to *get* there and pick a position |
| **Attacker spawn → any site ≥ 9.0 s** | as above | Defenders must be able to set up before the first contact (compare with §5) |
| A spawn has **two or more exits**, and each exit **turns** within ~20 m | design guideline, check in `renders/checks.png` | One exit can be camped; a long straight exit is a sightline waiting to happen |

### 9b. Site entrances (validator error since 2026-12-19)

Added after the v2 review. User feedback, verbatim:
> why does some maps have one entry point for attatckers this makes games too predictive

v2 passed every spawn rule, yet 15 of its 25 sites (on 9 of 11 maps) could be reached by attackers through only one
front. With one way in, the defence stacks that door and the round is a coin flip at the choke.

| Rule | Check |
|---|---|
| **Every site has ≥ 2 attacker entrances** | `analysis.site_entrances()`: find every walkable opening in the site's edge |
| Entrances must be **≥ 10 m apart** | openings less than 10 m apart, in a straight line or walking outside the sites, are one entrance: a pillar in a doorway, or two doors side by side, is still one front a single defender can watch |
| An attacker entrance is one attackers reach **within 18 s** and **no more than 8 s after the defenders** | walks measured from each spawn with every site closed (attackers also can't walk through the defender spawn). Openings that fail this are the defenders' own doors (in v2 those were ≥ 10 s ahead for the defenders; every real attacker entrance was ≤ 5.7 s) |

Each opening is judged on its own walks, so a defenders' door next to an attackers' door doesn't hide it. `metrics.md`
lists every entrance with both walk times, and `renders/checks.png` marks them: a numbered blue disc for each attacker
entrance, an orange square for a defenders' door, and a grey outline round each site.

The second entrance should come from a **different approach**: through mid, a flank or a second bridge, not a
second door off the same corridor. The 10 m rule catches the worst cases, but the floor plan still needs a look.

**Connectivity (mapgen warning).** A route leg whose shortest walk is more than 1.8x the straight
distance between its two waypoints is flagged. In v2 that warning found five doorways drawn on the plan
that could not be walked: floors meeting only at a corner (Rail Yard, Canal, Harbor) and passages that
ran into a 1.5 m step with no ramp (Monastery).

`validate_spec.py` runs these checks on every map with both spawn zones and draws them in `renders/checks.png`: red lines are spawn-to-spawn sightlines, orange and blue are the shortest defender and attacker walks to each site, labelled with their times.

## 10. Variety across the collection (`collection_check.py`)

A collection where every map is the same skeleton with a different theme is one map, eleven times. v1 had ten maps with the defender spawn at top centre, the attacker spawn at bottom centre and mirrored sites in the top corners.

| Rule | Limit (v1 value) |
|---|---|
| Mirror-symmetric maps (walkable area IoU with its own mirror ≥ 0.85) | **≤ 3 of 11** (v1: 10) |
| Layout similarity of any two maps (walkable masks, normalised, best of 8 rotations/mirrors) | **< 0.60** (v1: 15 pairs over, max 0.73) |
| Maps sharing one spawn arrangement (end-to-end centred, end-to-end offset, diagonal) | **≤ 4** (v1: 10 end-to-end centred) |
| Every brief names its **structural** idea (spawn arrangement, lane count, where the sites sit), not just the theme | review |

Run `python tools/greybox/collection_check.py` after any layout change. It writes `maps/collection-metrics.md` and a sheet of every walkable mask side by side (`maps/collection-masks.png`), because sameness is easier to see than to read.

**v2 result (2026-12-19):** 0 mirror-symmetric maps (max 3), max pairwise similarity 0.52 (mean 0.38,
was 0.56), spawn arrangements 3 diagonal / 4 end-to-end offset / 4 end-to-end centred. All 11 maps:
0 spawn-to-spawn sightlines, defender spawn → site 4.6–7.8 s, attacker spawn → site 9.2–13.1 s.

**v3 result (2026-12-19), after the site-entrance rule:** every one of the 25 sites has 2 attacker entrances
(v2: 15 sites had 1). Spawn rules still hold on all 11 maps, all 83 routes are inside their targets, and the
collection check still passes (0 symmetric, max similarity 0.51, mean 0.38).

## 11. Layout rules from the Valorant comparison (validator errors since 2026-12-19)

`docs/reference-study/collection-vs-valorant.md` compared the v3 collection with the Valorant map pool
(design principles only, no layouts) and proposed five rules. Asked which to adopt, the user answered:

> "all"

So all five are now validator errors (`analysis.layout_rules()`), checked on every map with spawns.

| Rule | Measured as | Limit | v3 (fails) |
|---|---|---|---|
| **Height** | distinct walkable floor heights, ≥ 1 m apart | **≥ 2 levels** per map | 6 of 11 maps on one level |
| **Raised position per site** | walkable floor inside the site or within 6 m of it, ≥ 1 m above the site's main floor, that can see the site floor at eye height | **every site** | 22 of 25 sites had none |
| **Width contrast** | per corridor cell (outside sites and spawns), the shorter of its two floor spans | **≥ 15 %** of corridor floor ≤ 4 m wide **and ≥ 15 %** ≥ 10 m wide | 9 maps under 15 % narrow (7 of them at 0–5 %) |
| **Entrance variety** | a site with a third attacker entrance, or a *vertical* one (the attackers' last 8 m into it climb or drop ≥ 1 m) | **≥ 1 site per map** | 7 maps had neither |
| **Callouts** | words per callout label | **no three-word callouts; ≥ 50 % one-word** | every map failed (13 of 192 were one word) |
| **Plant spot** | a `plant` zone inside the site, and `post` zones (post-plant positions) | **every site**: a plant spot on clear floor; **every** marked post sees it (eye height to 30 cm above the plant floor); **≥ 2** posts, **≥ 1 outside the site**, **≥ 8 m apart** | no map had any |

Plant spots are declared in `design.py` as `"plants": {site: [plant_uv, [post_uv, ...]]}`. The floor plan draws
the plant spot as an X in a square and each post-plant position as a ringed dot. `checks.png` draws green lines
from each post to the plant, red if a post can't see it.

**Why a lying marker is an error, not a warning.** The first v4 pass met the "2 posts that see the plant" rule on
every site, but 7 of the 70 markers couldn't see their plant: three stood on a cover box left on a new platform,
four were blocked by a wall or a box by less than a metre. A plan that marks a post-plant position that doesn't work
teaches the wrong thing, so every marked post must now see the plant.

**What these rules don't catch (review by eye).**
- Every v4 raised position is exactly 1.5 m above its site except Quarry (2.4–2.6 m) and Observatory A (1.7 m).
  That is a new sameness risk, the same way "exactly two entrances" was in v3.
- Entrance variety was met with **vertical** entrances on all 11 maps; no site has a third attacker entrance yet.
- Corridor narrowing is measured, not judged: Quarry is 39 % narrow, which reads as rim paths (on theme), but the
  rule would also accept a map that is nothing but 4 m corridors and one big room.

**v4 result (2026-12-19):** all 11 maps pass every rule above plus §9 and §9b. Levels per map 2–4; corridor floor
17–39 % narrow and 30–53 % open; 25 of 25 sites have a raised position and a plant spot with 3 working post-plant positions; 169 of 214
callouts (79 %) are one word and none are three. All 83 routes stay inside their targets, and the collection
check still passes (0 symmetric, max similarity 0.49, mean 0.36). Per-map table: `maps/README.md`.
