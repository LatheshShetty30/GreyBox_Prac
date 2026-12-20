# Portfolio case study

Material for the portfolio page.

**Built 2026-12-19:** `case-study/index.html` (open it in a browser; images in `case-study/img/`, cut down from the UE captures, the Greenhouse floor plan, the gym preview and the grey-fix diagnostic). It covers sections 1–6 of the outline below; still missing are site/mechanic close-ups, a walkthrough video and the PIE timing check.

**Updated 2026-12-19 (v2):** new section "The review": the user's v1 critique verbatim, the before/after table, a v1-vs-v2 spawn → site walk chart, Greenhouse `checks.png` before/after and the v1/v2 walkable-mask sheets. Map images, timings and failures now show v2.

**Updated 2026-12-19 (v3):** new section "Second review": the user's one-entrance critique verbatim, the per-map table of single-front sites and fixes, and Greenhouse `checks.png` v2/v3 with entrance markers. Map cards, hero, timings (v3 routes) and the 2D-vs-UE pair now show v3; hero stat "25 / 25 sites with two attacker entrances".

**Updated 2026-12-19 (v4):** new section "Third review": the Valorant comparison (principles only), the user's "all" verbatim, the v3 → v4 rule table, and Greenhouse floor plans v3/v4. Map cards, hero, timings (v4 routes) and the 2D-vs-UE pair now show v4; three new "what broke" items (blind post-plant markers, a second wrong diagnosis, markers hidden under platforms). Source write-up: `docs/reference-study/collection-vs-valorant.md`.

**Updated 2026-12-20 (3D):** new section "The same specs, built in 3D": the 3D request verbatim, two overview shots (Greenhouse, Quarry), two site close-ups (Foundry A, Monastery A), the height-probe numbers, and the templated-crate finding. Two new "what broke" items (markers floating over ramps, upside-down callouts). Full set: `images/ue_3d_contact_sheet.png` and each map's `renders/ue_3d_*.png`.

**Updated 2026-12-20 (showreels):** the 3D section now has all eleven maps, each with a 20–24 s showreel (`case-study/video/<id>.mp4`, 720p, poster `.jpg`; 1080p masters in `maps/<id>/renders/showreel.mp4`). All eleven back to back: `images/collection_showreel.mp4` (3 min 50 s, 117 MB: too big for the page, fine for upload to YouTube or LinkedIn). The walkthrough video in the checklist below is covered by these.

**Updated 2026-12-20 (gameplay runs):** new section "Runs" after the 3D section: the prompt verbatim ("now make gameplay videos") and all eleven first-person runs (`case-study/video/<id>_pov.mp4`, 720p, 2.8–5.1 MB each, 39 MB in all, poster `_pov.jpg`; 1080p masters in `maps/<id>/renders/gameplay.mp4`). That's 25 runs, spawn to each site at 675 cm/s with a stopwatch and minimap, 10.5–15.8 s each. They are camera runs, not recorded play. All eleven back to back: `images/collection_gameplay.mp4` (6 min 30 s, 175 MB: for YouTube or LinkedIn, not the page). Two design notes came out of them: Rail Yard B is a 15 s tunnel, and the Harbor B Loft blocks the main entrance's view of the plant spot.

**Redesigned 2026-12-20:** the page now uses the design the user supplied (`ai-greybox-lab-site.zip`, exported from Claude Design): dark and cream bands, Bungee headings, Bricolage Grotesque body, lime `#CBFF3B` and pink `#FF4FA0` accents, static HTML with no JavaScript. Content is unchanged from the previous page, including the Runs section. Design system notes: `case-study/DESIGN.md`. The old greyscale page is kept at `case-study/archive/index_2026-12-20_greyscale.html`.

## Page outline
1. **Hero**: final UE top-down of the best map + one-line pitch
2. **The challenge**: designing competitive 5v5 maps with an AI collaborator
3. **Pipeline**: brief → spec → validator/preview → UE5 builder → playtest (diagram)
4. **Design rules**: the metrics table and how the gym calibrated it
5. **Maps**: per map, concept, signature mechanic, timing table, preview vs UE, 1 failure → fix
6. **Reflection**: where AI helped, where human judgement was essential
7. **Links**: posts, repo

## Assets checklist
- [ ] Pipeline diagram
- [ ] Gym screenshots
- [ ] Per map: top-down, 2 site shots, mechanic shot, preview.png, timing table
- [ ] Short walkthrough video (PIE capture, 30–60 s)
