# Valorant map pool: design study notes

Written commentary on how each map plays and what it teaches. These notes contain no layouts, coordinates or traced geometry. Every "Measure it" section is for **you** to fill in from a Valorant custom game (stopwatch + run knife-out), so your notes hold your own data.

Notes marked **[verify]** are things I'm not certain of. Check them in-game before you quote them in a post. Maps marked **[fill in]** are ones I don't know well enough to comment on; write those from your own play.

---

## How to measure in a custom game (same method for every map)

1. Custom game → pick the map → cheats on (infinite ability, no-clip off).
2. Knife out (fastest run speed). Start the stopwatch when the barrier drops, or when you leave spawn.
3. Time each run 3 times and write down the average.
4. For widths, compare with the gym: stand in the choke and ask "is this more like my gap 300 or gap 600?"

Standard runs to time on every map:
- atk spawn → each site's main entrance
- def spawn → each site (closest entry)
- def rotation site ↔ site (fastest)
- atk rotation site ↔ site (outside)
- atk spawn → mid control point (if the map has a mid)

---

## Ascent

**Identity:** a classic two-site map built around a large, open mid that both teams fight for.
**Signature mechanic:** a closable door on each site that can be shut and broken.
**Why it works:**
- Mid control is the map's central decision. Owning it opens a second route into each site and makes rotations cheaper.
- The site doors let defenders cut off one entrance at a cost, so it's a choice, not a free wall.
**Principle to take:** *a contested mid gives a 2-site map a third decision space without adding a third site.*
**Measure it:** atk → A main _ s · atk → B main _ s · def → A _ s · def → B _ s · atk spawn → mid _ s · def rotate A↔B _ s

---

## Bind

**Identity:** a two-site map with **no traditional mid**.
**Signature mechanic:** one-way teleporters connecting the two halves of the map. Using one is audible.
**Why it works:**
- With no mid, rotations would be very long. The teleporters make them fast but loud, so they become a fake/info tool.
- Each site is a stronger "lane fight" because there's no mid pressure from the side.
**Principle to take:** *a fast rotation that leaks information is a better design tool than a fast silent one.*
**Measure it:** atk → A _ s · atk → B _ s · def → A _ s · def → B _ s · rotate via teleporter _ s vs. on foot _ s

---

## Haven

**Identity:** a **three-site** map.
**Signature mechanic:** the third site itself.
**Why it works:**
- Defenders have to spread five players across three sites, so stacking is riskier and retakes matter more.
- Attackers get more fake options, but their rotations between the outer sites are long.
**Principle to take:** *every extra site weakens the defense's setup, and rotation timing has to compensate.*
**Measure it:** def → A/B/C _ / _ / _ s · atk A↔C rotation _ s · def A↔C rotation _ s

---

## Split

**Identity:** a vertical, tight two-site map with a strong defender side.
**Signature mechanic:** ropes (ascenders) for vertical movement, plus layered high and low positions.
**Why it works:**
- Height positions ("heaven") give defenders strong holds. Attackers have to win the vertical fight, not just the flat one.
- Mid has several levels, which makes mid control layered rather than one open space.
**Principle to take:** *verticality multiplies angles; every high position needs a clear counter-route.*
**Measure it:** atk → A main _ s · atk → B main _ s · def → A _ s · def → B _ s · rope climb time _ s

---

## Bind / Split / Ascent comparison prompt (for a post)

"Three ways to connect two sites: an open mid (Ascent), no mid plus teleporters (Bind), a vertical mid (Split)." Time the rotations on all three and put them in one table.

---

## Icebox

**Identity:** a two-site map with a lot of verticality and stacked cover (containers).
**Signature mechanic:** ziplines.
**Why it works:**
- Sites have many layered angles, so planting and holding a post-plant are both hard. The fights are about clearing angles.
- Ziplines give fast but exposed vertical movement.
**Principle to take:** *dense, layered cover makes clearing slow; make sure the attackers' time budget allows for it.*
**Measure it:** atk → A _ s · atk → B _ s · def → A _ s · def → B _ s · zipline time _ s

---

## Breeze

**Identity:** a large, open two-site map with long sightlines.
**Signature mechanic:** a switch-operated door in mid **[verify]**.
**Why it works:**
- Big spaces favour long-range weapons and agents, which deliberately changes the meta compared with tight maps.
- Long distances mean rotations are expensive, so committing early is risky.
**Principle to take:** *map scale is a meta lever: open maps reward range, tight maps reward utility and close fights.*
**Measure it:** longest sightline you can find (estimate in metres) _ · atk → A _ s · atk → B _ s · def rotate _ s

---

## Fracture

**Identity:** an unusual two-site layout where **attackers can approach each site from both sides**.
**Signature mechanic:** attackers spawn centrally and can split; a zipline connects the halves **[verify details]**.
**Why it works:**
- Defenders can't just face "forward" at a site, because pressure can arrive from behind.
- Pincer attacks become the default option rather than a rare flank.
**Principle to take:** *where the spawn sits relative to the sites is as strong a design tool as the sites themselves.*
**Measure it:** atk → A (each side) _ / _ s · atk → B (each side) _ / _ s · def → A _ s · def → B _ s

---

## Pearl

**Identity:** a two-site map with **no special mechanics**, a deliberately "fundamentals" map.
**Signature mechanic:** none. The layout itself carries the map.
**Why it works:**
- With no gimmicks, everything comes down to lane control, mid and timings. That makes it a good reference for pure layout quality.
**Principle to take:** *a map should still play well with its mechanic removed; test your own maps without it.*
**Measure it:** atk → A _ s · atk → B _ s · def → A _ s · def → B _ s · mid control timing _ s

---

## Lotus

**Identity:** a **three-site** map.
**Signature mechanics:** rotating doors, a destructible wall and a silent drop **[verify which sites]**.
**Why it works:**
- The rotating doors are slow and loud, so they act as noisy, interruptible shortcuts.
- The destructible wall changes the map's shape during a round. Once broken, it opens a new angle.
**Principle to take:** *mechanics that change the map mid-round create "phase 2" decisions.*
**Measure it:** def → A/B/C _ / _ / _ s · rotating-door transit time _ s · rotation with vs. without doors _ s

---

## Sunset

**Identity:** a two-site map (2023) with a contested mid **[verify details]**.
**Signature mechanic:** **[fill in]**
**Principle to take:** **[fill in after playing]**
**Measure it:** atk → A _ s · atk → B _ s · def → A _ s · def → B _ s · atk spawn → mid _ s

---

## Abyss

**Identity:** a two-site map with **no outer boundary walls**. You can fall off the map.
**Signature mechanic:** open edges (falling means death), plus ropes and drops **[verify]**.
**Why it works:**
- Edges act as both danger and cover. Knockback and careless movement get punished.
- Without boundary walls, the map reads differently: the "edge of the playable space" is a gameplay element.
**Principle to take:** *the boundary of a map can be a mechanic, not just a wall.*
**Measure it:** atk → A _ s · atk → B _ s · def → A _ s · def → B _ s

---

## Corrode

**[fill in]** I don't know this map well enough to comment reliably. Write the identity, mechanic and principle from your own play.
**Measure it:** atk → A _ s · atk → B _ s · def → A _ s · def → B _ s

---

## Summit

**[fill in]** I don't know this map. Write the identity, mechanic and principle from your own play.
**Measure it:** atk → A _ s · atk → B _ s · def → A _ s · def → B _ s

---

## Cross-map principles (the summary for posts and the portfolio)

1. **Rotation cost is the core balance lever.** Every map tunes how expensive it is to change your mind (Bind's loud teleporters, Breeze's distances, Haven's third site).
2. **Mechanics should create decisions, not shortcuts.** The good ones trade speed for information or exposure.
3. **Spawn position shapes everything** (Fracture).
4. **Verticality multiplies angles** (Split, Icebox). Every high position needs a counter.
5. **Scale is a meta lever** (Breeze vs. Split).
6. **A map should still work with its mechanic removed** (Pearl as the control case).
7. **The boundary can be a mechanic** (Abyss).

## Your data table (fill in as you measure)

| Map | atk→A | atk→B | def→A | def→B | def rotate | atk rotate | Notes |
|---|---|---|---|---|---|---|---|
| Ascent | | | | | | | |
| Bind | | | | | | | |
| Haven | | | | | | | |
| Split | | | | | | | |
| Icebox | | | | | | | |
| Breeze | | | | | | | |
| Fracture | | | | | | | |
| Pearl | | | | | | | |
| Lotus | | | | | | | |
| Sunset | | | | | | | |
| Abyss | | | | | | | |
| Corrode | | | | | | | |
| Summit | | | | | | | |
| Haven C / Lotus C | | | | | | | 3-site maps: add the C columns |

Once this table is filled in, compare it with `docs/design-rules.md` §5. Wherever the real maps disagree with our targets, update the targets and log why.
