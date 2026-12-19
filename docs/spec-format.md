# Map spec format (`maps/<id>/spec.json`)

The spec is a single JSON file and the source of truth for a map's geometry.

- Units: **cm**
- Coordinates: **UE world space** (X forward, Y right, Z up)
- The preview draws +X up and +Y right, which matches the UE Top viewport

## Top level

```jsonc
{
  "id": "01_example",          // folder name
  "name": "Example",           // display name (original!)
  "version": 3,                // bump on every logged iteration
  "run_speed": 675,            // cm/s, optional (default 675)
  "player_start": [300, 300, 100],   // optional: PlayerStart for PIE testing
  "blocks": [ ... ],           // solid geometry
  "zones":  [ ... ],           // non-solid areas: sites, plant zones, spawns, named areas
  "routes": [ ... ],           // timed paths checked by the validator
  "labels": [ ... ]            // floating text (callouts, notes)
}
```

## blocks

Axis-aligned boxes. `rect` is `[x1, y1, x2, y2]` with `x1 < x2` and `y1 < y2`. `z` is `[bottom, top]`.

```jsonc
{ "id": "a_site_box_1", "type": "cover", "rect": [4000, 1200, 4200, 1400], "z": [0, 160] }
```

| type | Meaning | UE material colour |
|---|---|---|
| `floor` | Walkable ground slab (usually z = [-20, 0]) | mid grey |
| `platform` | Raised walkable area (heaven, balcony, elevated site) | blue-grey |
| `ramp` | Sloped walkway, needs `rise` | green-grey |
| `wall` | Tall blocking geometry (≥ 400) | dark grey |
| `cover` | Boxes, low walls (100 / 160 / 200) | tan |
| `ceiling` | Roof over tunnels/interiors | dark blue-grey |
| `mechanic` | Signature feature placeholder (door, rotating wall, teleporter pad) | orange |

Optional block fields:
- `"rise": "+x" | "-x" | "+y" | "-y"`: **ramps only**. The direction the ramp goes up. Its run length is the rect's extent along that axis, and its height is `z[1] - z[0]`.
- `"test": true`: suppresses metric warnings (gym/test geometry).
- `"note": "..."`: free text, shown nowhere, for humans.

## zones

Non-solid volumes. In UE they spawn as TriggerBoxes named after the zone, with a label.

```jsonc
{ "id": "a_site", "kind": "site", "label": "A Site", "rect": [3800, 800, 6200, 3000], "z": [0, 400] }
```

`kind` is one of `site`, `plant`, `spawn_atk`, `spawn_def`, `area`. Use `area` for named callout spaces like "A Main" or "Mid Courtyard".

## routes

Polylines measured in 3D. Time = length / run_speed.

```jsonc
{ "id": "def_spawn_to_a", "team": "def", "points": [[500, 4000, 0], [2000, 4000, 0], [2500, 3000, 200]], "target_s": [6, 10] }
```

- `team`: `atk`, `def`, or `neutral`.
- `points`: `[x, y]` or `[x, y, z]`. Follow the path a player would actually run, around corners, not through walls.
- `target_s`: `[min, max]` seconds. Use the targets in `design-rules.md` §5.

## labels

```jsonc
{ "text": "Heaven", "at": [4500, 2000, 450], "size": 120, "yaw": 0 }
```

`size` (world size in cm) and `yaw` (degrees) are optional.

## Tips for writing specs (for Claude)

- Lay out **floors first**: one floor slab per area, adjacent slabs touching exactly.
- Build walls as **segments with gaps**; the gaps are the doors and chokes. Keep gap widths on the design-rules table.
- Give every elevation change a ramp or an intentional jump spot.
- Write routes as soon as the floors exist, and check timings **before** detailing cover.
