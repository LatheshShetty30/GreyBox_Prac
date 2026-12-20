# AI Greybox Lab — case study site

_Design notes that came with the redesign (ai-greybox-lab-site.zip, 2026-12-20, exported from Claude Design), kept as documentation. The page before the redesign is in `archive/index_2026-12-20_greyscale.html`._

A single static page: a level-design portfolio case study (eleven original 5v5 maps, Unreal Engine 5.6 + Python + Claude). Exported from a Claude Design canvas, then flattened to plain HTML/CSS. There is no build step, no framework and no JavaScript.

## Files

- `index.html` — the whole page. All styles are inline `style="…"` attributes plus one `<style>` block in `<head>` for shared classes, hover states, the marquee animation and `prefers-reduced-motion`.
- `img/` — floor plans, check images, map captures (`01_foundry.webp` … `11_canal.webp`), before/after pairs, the metrics gym.
- `video/` — poster stills for the 11 showreels (`NN_name.jpg`) and 11 first-person runs (`NN_name_pov.jpg`).

## Videos (action needed)

Each reel is a `<video>` whose source is `video/NN_name.mp4` (showreels) or `video/NN_name_pov.mp4` (runs). The mp4 files are **not included**. Until they are added, each player shows its poster still. Drop the 22 mp4s into `video/` with those exact names and they will play.

## Design system

- Fonts (Google Fonts, loaded in `<head>`): **Bungee** for headings, stat numbers and labels on cards; **Bricolage Grotesque** for body; **JetBrains Mono** for tags, kickers and table headers.
- Colours:
  - `#121019` page ground (dark), `#1D1A27` dark panels, `#3A3550` dark borders and lines
  - `#F4EEDF` cream "paper" sections, `#15121C` ink on cream, `#D9CFB8` cream rules
  - `#CBFF3B` lime accent, `#FF4FA0` hot pink accent
  - `#B0145F` / `#E0167A` darker pink for text and dots on cream (pink `#FF4FA0` fails contrast as text on cream)
  - Muted text: `#C9C3D8` / `#A9A3B8` on dark, `#5E5869` / `#6B6578` on cream
- Motifs: pink 4–5 px offset `text-shadow` on Bungee headings, 3 px borders with hard offset `box-shadow`, slightly rotated stat "stickers", speech-bubble blockquotes, dark and cream bands that alternate, numbered `NN / Section` kickers.
- Layout: content max-width 1240 px, fluid grids with `repeat(auto-fit, minmax(min(100%, Npx), 1fr))`, so the page reflows to phone width without media queries.

## Data-driven parts (pre-rendered)

These were generated from data and are now static markup. If you need to change many entries, regenerate them rather than hand-editing:
- Timing dot chart (`#timings`): 83 routes, x position = `time / 27 s`, placed with absolute `left: %`.
- The 83-route table inside `<details>`.
- Spawn → site chart (`#review`): v1 rings and v2 dots, x = `time / 15 s`.
- Map cards (`#maps`), reels (`#threed`), runs (`#runs`), failure list (`#broke`).

The original data arrays (routes, spawn walks, maps, failures) are in the earlier version of this page (`AI Greybox Lab case study`, `index.html`, in its `<script>`).

## Conventions to keep

- Every layout is original. Don't add images of shipped maps.
- Quotes in the review sections are the author's verbatim words, typos included. Don't correct them.
- Keep alt text on every image and the `aria-label` on both charts.
