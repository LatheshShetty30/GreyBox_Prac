# Our collection vs the Valorant map pool

_Studied 2026-12-19, against the collection at v3 (Foundry and Market v2, the other nine v3)._

_Update, same day: the user adopted all five candidate rules (§7). They are now design-rules §11, and all 11 maps
were redesigned to v4 to pass them. §1–§6 describe v3 as studied; §8 says what v4 closed and what is still open._

This compares design **principles**, not layouts. Under the project rules, shipped maps are studied in writing only:
no coordinates, no traced geometry, no minimaps. Read the two sides differently:

- **Our side** is measured. Every number comes from the specs and `metrics.md` files, using `validate_spec.py`
  and `analysis.py`.
- **The Valorant side** is design commentary from [valorant-maps.md](valorant-maps.md) and general knowledge of
  how the maps play. It has **no Valorant timings**: the measuring table in that file is still empty, and we do
  not quote numbers we haven't measured. Items marked **[verify]** should be checked in a custom game before
  they go into a post.

---

## 1. At a glance

| Dimension | Valorant pool (13 maps in our notes) | Our collection (11 maps, measured) | Verdict |
|---|---|---|---|
| Site count | 2 three-site maps (Haven, Lotus), the rest two-site: about 15% three-site | 3 three-site (Observatory, Greenhouse, Canal), 8 two-site: 27% three-site | Heavier on 3-site than the pool. Fine for practice, but each 3-site map has to justify its third site |
| Signature mechanic | Almost every map has one: site doors (Ascent), teleporters (Bind), ropes (Split), ziplines (Icebox), rotating doors and a breakable wall (Lotus), open edges (Abyss). Pearl is the deliberate exception | **None on any map.** The collection is static floor plans by request, so identity comes only from structure, height and theme | Every map of ours plays like Pearl: layout only. That's a fair test of the layouts, but they are less memorable for it |
| Mid | Most maps have a contested mid; Bind has none and uses teleporters instead; Split's mid is layered vertically | Every map has a mid or mid-like space. Harbor's is weakest (a solid basin with one short cut) | Comparable. Harbor is our Bind case without Bind's rotation tool (see §2) |
| Verticality | Every map has real height play: elevated defender spots ("heaven"), stairs, boxes to climb, drops | **6 of 11 maps are a single floor level** (Harbor, Rail Yard, Cistern, Greenhouse, Airfield, Market). Height range on the rest: 1.5–4.5 m | Our biggest structural gap |
| Elevated holds over a site | Common, clearest on Split **[verify per map]** | None. No site has a raised defender position above it | Gap |
| Spawns | Spawns are out of each other's sight and behind buy-phase barriers. Most maps run attackers on one side, defenders on the other; Fracture is the notable exception | 0 spawn-to-spawn sightlines on all 11. 3 diagonal, 4 end-to-end offset, 4 end-to-end centred | Match on safety. More spawn-arrangement variety than the pool |
| Symmetry | No shipped map is mirror-symmetric **[verify]** | 0 of 11 mirror-symmetric; closest pair 0.51 similar | Match |
| Ways into a site | Usually a main and a mid or link entrance; many sites add a third option (a drop, a window, a vertical route) **[verify per site]** | **Every one of the 25 sites has exactly 2** attacker entrances (design-rules §9b minimum) | We meet the floor everywhere and never go above it. That uniformity is a new template risk |
| Site furnishing | Dense: boxes, stacks, default plant spots, post-plant angles designed in | 4.0–5.0 cover pieces per site, single boxes 1–2 m tall; no plant spots marked | Sites are undesigned beyond their outline |
| Wall geometry | Angled walls, irregular rooms, varied ceiling heights | Rectangles on a 0.5 m grid; every wall is axis-aligned | Reads as a grid. A greybox limit, but also a design limit |
| Corridor widths | Widths vary to set up choke contrast: tight doors against open courtyards | **158 of 222 floor pieces (71%) are exactly 6 m wide**, 41 are 4 m, 6 are 2 m | Too uniform: a 6 m corridor plays the same everywhere |
| Callouts | Mostly one short word ("Heaven", "Hell", "Link", "Market", "Tree") | 192 callouts: 13 one-word, 165 two-word (86%), 14 three-word ("Lock Keeper Bridge") | Ours break our own rule (design-rules §8: 1–2 syllables is ideal) |
| Timings | Not measured yet | Defender → site 5.5–8.9 s (route), attacker → site main 10.1–15.4 s, defender rotation 11.7–16.7 s, attacker rotation 14.3–25.5 s | Can't compare until the custom-game table is filled in (§6) |

---

## 2. Map by map: the closest Valorant **principle**

This is not "which map does it look like". Each row names the shipped map whose **design idea** is nearest, what
we share with it, and what the shipped map does that ours doesn't.

| Our map | Closest principle | What we share | What the shipped map has that ours lacks | Borrow |
|---|---|---|---|---|
| **Foundry** (diagonal, raised B) | Ascent: a contested central space | The Smelter Yard links both sites and is walled off from both spawns | A mechanic that changes the yard's value (Ascent's closable site doors) | Make one site entrance from the yard narrower and riskier, so taking mid is a real choice |
| **Harbor** (solid basin mid) | Bind: no real mid | Routes bend round the water; the Fish Market is the only short cut | Bind makes up for having no mid with fast, loud teleporters. Harbor has no rotation tool, and its attacker rotation is **25.3 s against a 26 s cap** | A second, exposed short cut across the basin: fast but visible from one defender spot |
| **Observatory** (3-site, raised centre B) | Haven and Lotus: three sites | B on a +3 m terrace, A and C as low flank sites | Lotus's rotating doors and breakable wall make rotations a decision | An exposed route across the terrace between A and C, as an alternative to the ring |
| **Quarry** (pits and a central ridge) | Split: verticality in mid | The +4.5 m Ridge overlooks both pits and drops into each | Split pairs every high spot with a counter-route up | Add a way onto the Ridge from below, so its high ground can be contested |
| **Monastery** (every attack uphill) | No direct analogue in our notes | Height runs one way: 0 → 1.5 → 3 → 4.5 m | Shipped maps give both teams high and low ground | Give attackers one high position near each site, or the uphill climb is a permanent handicap |
| **Rail Yard** (three long lanes) | Pearl: layout fundamentals, no mechanic | Three lanes, a turntable mid, two doors per site | Pearl's lanes vary in width and length; ours are 6 m almost everywhere | Vary lane widths: a tight Signal Box, an open Freight Line |
| **Cistern** (compact tunnels) | The tight end of the scale lever (Split vs Breeze) | 4–6 m tunnels, a shared tank | Tight shipped maps still have height layers | A raised gantry over the Settling Tank |
| **Greenhouse** (3 sites stacked) | Haven: three sites, mid fights matter | Mid now feeds a door into every site (v3) | Defender-side height and site furnishing | Glasshouse balconies over A and C |
| **Airfield** (60 m apron) | Breeze: scale as a meta lever | A long-range apron with crates | Breeze still breaks its long sightlines with height changes and structures **[verify]** | A control tower or raised hangar walkways; the apron is flat |
| **Market** (dense alleys, attackers north) | Split and Bind tightness: utility-heavy fights | 4 m alleys, two alleys into each site | Rooftops and windows add a second layer in shipped dense maps | Rooftop links over the bazaar |
| **Canal** (3-site, bridges) | Haven and Lotus: three sites | Five bridges, two crossings per site (v3) | Rotation mechanics and height | Raise a bridge or two so crossings differ in height, not only in place |

---

## 3. Where we already match

- **Spawn safety.** Shipped maps never let the spawns see each other, and their sites aren't on the spawn
  doorstep. Ours enforce both as validator errors: 0 sightlines on every map, defender spawn → nearest site
  4.6–7.8 s, attacker spawn → nearest site 9.2–13.7 s.
- **Asymmetry.** No map of ours is mirror-symmetric (v1 had 10), and no two are more than 0.51 alike.
- **Two ways into every site.** Since v3, matching the baseline the shipped pool sets.
- **Defenders closer than attackers.** On every site the defender walk is shorter than the attacker walk
  (shortest walks: defender 4.6–7.8 s, attacker 9.2–13.7 s). That is the standard tactical-shooter setup.
- **Some real height.** Monastery (4.5 m of climb), Quarry (pits and a 4.5 m ridge) and Observatory (a +3 m terrace)
  use height as their core idea, like Split and Icebox.

## 4. Where we fall short, ranked

Each item gives the number, why it matters, and a candidate fix. None of these is a rule yet; see §7.

1. **No mechanics: every map is a Pearl.** The collection is static by request, so moving parts are out. But
   some mechanics are just geometry and fit a static plan: a **one-way drop** (a ledge you can jump down but not
   climb), a **window** (sight without passage), a **breakable wall** drawn as a marked block. One-way drops would
   need support in `analysis.py`, whose walks currently treat any step over 50 cm as a wall in both directions.
2. **Flatness: 6 of 11 maps have one floor level**, and no site has a raised defender position. Shipped maps
   layer every site. Without height, every fight is decided on one plane and the only cover is boxes.
3. **Uniform widths: 71% of floor pieces are exactly 6 m.** Chokes only feel like chokes next to open spaces.
   Our design rules give ranges (door 2–3 m, choke 4–7 m, courtyard 10–20 m) that the maps barely use: only 6
   pieces are 2 m wide, and 14 are 10 m or wider.
4. **Every site has exactly two entrances.** We met the new minimum and stopped. Shipped sites vary: some have
   three ways in, some have a vertical one. A collection where every site has a main plus one side door is a
   new template.
5. **Sites are empty outlines.** 4–5 single boxes per site, no default plant spot, no designed post-plant
   positions. In shipped maps the inside of a site is where most of the design work is.
6. **Callouts are too long.** 86% are two words and 14 are three ("Lock Keeper Bridge", "East Service Road").
   Shipped callouts are mostly one word because they are shouted mid-fight. Design-rules §8 already says
   1–2 syllables; the maps don't follow it.
7. **Axis-aligned rectangles only.** Every wall runs north–south or east–west. Angled walls create off-angle peeks
   and break up long sightlines; ours can only do that with boxes.
8. **Timings are unproven.** Our targets (design-rules §5) were set from first principles and revised twice.
   They have never been checked against a shipped map (§6).

---

## 5. Resemblance check (originality)

The collection was designed from written briefs, and no shipped layout was traced or approximated. The overlaps
that do exist are generic to the genre, not borrowed from a particular map:

- **Three sites in a row on the defender side** (Greenhouse, and in a different arrangement Canal). That is
  the natural shape of any 3-site map, Haven included. Greenhouse's sites are stacked north to south against an
  east-side defender spawn, with a solid block shielding B.
- **A contested central space** (Foundry, Greenhouse). Common to almost every two-lane-plus-mid map.
- **Water or a gap splitting the map** (Harbor's basin, Canal's canal). The idea is generic; our maps split
  corner to corner (Canal) or block the centre outright (Harbor).

Callouts are our own words, not Valorant callouts, except where the word is plain English vocabulary for a
space (for example "Market" in "Fish Market"). Keep it that way: no map of ours should use a callout set that
reads as a Valorant map's.

---

## 6. What can't be compared yet: timings

Our numbers come from the validator at 675 cm/s. The Valorant column needs your custom-game runs, using the method
in [valorant-maps.md](valorant-maps.md): knife out, stopwatch, 3 runs averaged, with date and patch noted.

| Measure | Ours (min–max over 11 maps) | Valorant (fill in) | Our target (design-rules §5) |
|---|---|---|---|
| Defender spawn → site (route to site edge) | 5.5–8.9 s | | 5–9 s (3-site 5–10) |
| Attacker spawn → site main | 10.1–15.4 s | | 11–16 s (compact 10–15) |
| Attacker spawn → mid | 5.2–8.8 s | | 5–9 s |
| Defender rotation, site to site | 11.7–16.7 s | | 10–18 s (compact 8–16) |
| Attacker rotation, site to site | 14.3–25.5 s | | 14–26 s |

One caution before comparing: Valorant's run speed may not equal our 675 cm/s design speed. Compare
**ratios** (attacker time ÷ defender time, rotation ÷ attacker time) as well as raw seconds. Where the shipped
maps disagree with our targets, update the targets and log why (design-rules §5).

---

## 7. Candidate rules (adopted 2026-12-19 as design-rules §11)

These came out of §4. Asked which should become rules, the user answered **"all"**. As implemented, three are
slightly different from how they were proposed; the differences are listed so nobody quotes the proposal as the rule.

| Candidate | As implemented (validator error) | v3 failed | v4 |
|---|---|---|---|
| Each map has at least 2 floor levels, and each site has 1 raised position or approach | ≥ 2 levels ≥ 1 m apart; every site has walkable floor ≥ 1 m above it, inside or within 6 m, that sees the site | 6 maps on levels; 22 of 25 sites | all pass |
| Width contrast: ≥ 15% of floor area under 4 m and ≥ 15% over 10 m | measured on **corridor** floor only (sites and spawns excluded), per cell, as the shorter of its two floor spans; ≤ 4 m and ≥ 10 m | 9 maps | all pass (17–39% narrow, 30–53% open) |
| Entrance variety: at least a third of sites have 3 attacker entrances, or a vertical one | **per map**: at least one site with a third attacker entrance or a vertical one (the attackers' last 8 m into it climb or drop ≥ 1 m) | 7 maps | all pass; collection-wide 12 of 25 sites (48%), so the proposed "a third of sites" also holds |
| Callouts: no three-word callouts; at least half one word | as proposed, per map | every map | all pass (169 of 214 one word) |
| Every site marks a default plant spot and 2 post-plant positions | a `plant` zone and `post` zones; **every** marked post must see the plant, ≥ 2 of them, ≥ 1 outside the site, ≥ 8 m apart | every site | all 25 sites (3 posts each) |

## 8. After v4: closed and still open

| §4 shortfall | After v4 |
|---|---|
| 1. No signature mechanics | **Open.** Still static floor plans by request; v4 adds no mechanic. One-way drops would need the analysis to treat a step as passable downward only |
| 2. Too flat | **Closed by rule.** 2–4 levels on every map; every site has a raised position. But nearly all of them are exactly 1.5 m above their site (Quarry and Observatory A are the exceptions): a new sameness to watch |
| 3. Uniform widths | **Closed by rule.** 4 m corridors against 10 m+ rooms on every map. Quarry overshot to 48% narrow on the first pass and was pulled back to 39% |
| 4. Every site has exactly two entrances | **Half closed.** Every map now has a vertical entrance, but every site still has exactly two attacker entrances; none has a third |
| 5. Empty sites | **Partly closed.** Plant spots and post-plant positions are designed and checked; cover is still single 1–2 m boxes |
| 6. Long callouts | **Closed.** No three-word callouts; 79% are one word |
| 7. Grid geometry | **Open.** Every wall is still axis-aligned on the 0.5 m grid |
| 8. Unproven timings | **Open.** The Valorant timing column (§6) still needs the user's custom-game runs |

---

## Sources

- [valorant-maps.md](valorant-maps.md): our written study of each Valorant map, with its [verify] flags
- Our side: `maps/*/design.py`, `maps/*/spec.json`, `maps/*/metrics.md`, `tools/greybox/analysis.py`
  (`site_entrances`), `maps/collection-metrics.md`

**Added 2026-12-20, from the 3D build:** the site cover is templated across the collection (the same five-crate
recipe on almost every site; Greenhouse A and Canal A are identical). Shipped sites read as different places partly
because their cover is specific to the space. Still open, see `maps/README.md`.
