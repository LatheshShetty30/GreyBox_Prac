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

| Element | Width | Notes |
|---|---|---|
| Door / single-file gap | 200–300 | One player can hold it. Utility can block it |
| Corridor / connector | 300–500 | |
| Main choke into a site | 400–700 | The attackers' main entry. Needs smoke-able width |
| Open lane / courtyard | 1000–2000 | |
| Site (playable footprint) | 1800–3000 per side | Big enough for a post-plant fight, small enough to retake |

## 4. Ramps & stairs

- Max walkable ramp angle: **35°**. The validator warns above this.
- Prefer 15–25° for main routes.
- Draw stairs as ramps in the greybox. Detail them later.

## 5. Timings (the core of the design)

At 675 cm/s, 1 second of running covers 6.75 m.

| Route | Target | Why |
|---|---|---|
| Defender spawn → each site (closest entry) | **6–10 s** | Defenders must arrive and set up before attackers hit |
| Attacker spawn → each site main choke | **15–22 s** | Includes the buy-phase barrier drop |
| Attacker spawn → mid control point | 10–15 s | Mid should be reachable before sites |
| Defender rotation A ↔ B (fastest) | **12–20 s** | Shorter than the attackers' rotation |
| Attacker rotation A ↔ B (outside) | **20–30 s** | A fake should cost real time |
| Retake path (def spawn → site via second entry) | 8–14 s | Each site needs at least 2 retake routes |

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
