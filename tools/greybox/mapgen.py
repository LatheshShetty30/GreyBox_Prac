"""Compile a map design (maps/<id>/design.py) into maps/<id>/spec.json.

Usage:
    python tools/greybox/mapgen.py maps/01_foundry/design.py      # one map
    python tools/greybox/mapgen.py --all                           # every maps/*/design.py

design.py holds ONE literal assignment, `MAP = {...}`. It is parsed with
ast.literal_eval and never executed.

Design units are METRES, in page axes: u -> right, v -> down. Defenders are usually at
the top of the page. The compiler converts to the spec's UE world coordinates in cm
(X = v, Y = -u), which is exactly how the UE Top viewport and the renders show the map.

What the compiler generates:
  * floor / platform slabs  (merged from the walkable areas, grouped by height + style)
  * solid masses            (everything inside the map bounds that is not walkable)
  * ramps, cover            (from the design lists)
  * outlines                (constant-width black strips on every edge between different
                             surfaces: walls, cover, drops; never across ramp joins)
  * zones, labels, camera, routes
It also checks that every walkable area is reachable from the attacker spawn.
"""
import argparse
import ast
import json
import os
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]

CELL_M = 0.5            # raster resolution (m); every design coordinate must be a multiple
MARGIN_M = 4.0          # solid border around the playable space
MASS_MIN_H = 600        # cm, height of solid masses
OUTLINE_W_M = 0.15      # outline strip width (m)
OUTLINE_T = 2           # outline strip thickness (cm), sits on top of the higher surface
FLOOR_BOTTOM = -20      # cm
STEP_MAX = 50           # cm, height difference walkable without a ramp
CAMERA_MARGIN_M = 6.0
CAPTURE_PX_W = 4096
DETOUR_MAX_RATIO = 1.8    # route leg: shortest walk / straight line between its waypoints
DETOUR_MIN_CM = 1000      # ignore legs shorter than 10 m

MASS, FLOOR, RAMP, COVER = 1, 2, 3, 4
STYLE_IDS = {"": 0, "site": 1, "spawn": 2}
STYLE_NAMES = {v: k for k, v in STYLE_IDS.items()}
KIND_STYLE = {"floor": "", "site": "site", "spawn_atk": "spawn", "spawn_def": "spawn"}
RISE_MAP = {"+u": "-y", "-u": "+y", "+v": "+x", "-v": "-x"}


# ----------------------------------------------------------------------------- io
def load_design(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "MAP" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit(f"{path}: no `MAP = {{...}}` literal found")


# ----------------------------------------------------------------------------- helpers
def runs_1d(row):
    padded = np.concatenate(([False], row, [False])).astype(np.int8)
    d = np.diff(padded)
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def merge_mask(mask):
    """Greedy merge of a boolean grid into rectangles (r0, c0, r1, c1), exclusive ends."""
    rects, active = [], {}
    for r in range(mask.shape[0]):
        cur = set(runs_1d(mask[r]))
        for span in [s for s in active if s not in cur]:
            rects.append((active.pop(span), span[0], r, span[1]))
        for span in cur:
            active.setdefault(span, r)
    for span, r0 in active.items():
        rects.append((r0, span[0], mask.shape[0], span[1]))
    return rects


def key_runs(k):
    """Runs of equal values in an int array; -1 means 'no edge'. Yields (start, end, key)."""
    n = len(k)
    change = np.flatnonzero(np.diff(k)) + 1
    starts = np.concatenate(([0], change))
    ends = np.concatenate((change, [n]))
    for s, e in zip(starts.tolist(), ends.tolist()):
        if k[s] != -1:
            yield s, e, int(k[s])


class Grid:
    def __init__(self, umin, vmin, umax, vmax):
        self.umin, self.vmin = umin, vmin
        self.cols = int(round((umax - umin) / CELL_M))
        self.rows = int(round((vmax - vmin) / CELL_M))
        self.umax = umin + self.cols * CELL_M
        self.vmax = vmin + self.rows * CELL_M

    def idx(self, rect):
        u1, v1, u2, v2 = rect
        c0 = int(round((u1 - self.umin) / CELL_M)); c1 = int(round((u2 - self.umin) / CELL_M))
        r0 = int(round((v1 - self.vmin) / CELL_M)); r1 = int(round((v2 - self.vmin) / CELL_M))
        return r0, r1, c0, c1

    def rect_m(self, r0, c0, r1, c1):
        return (self.umin + c0 * CELL_M, self.vmin + r0 * CELL_M,
                self.umin + c1 * CELL_M, self.vmin + r1 * CELL_M)


def uv_to_xy_rect(rect_m):
    """Design rect (u1,v1,u2,v2) in m -> spec rect [x1,y1,x2,y2] in cm."""
    u1, v1, u2, v2 = rect_m
    return [round(v1 * 100, 1), round(-u2 * 100, 1), round(v2 * 100, 1), round(-u1 * 100, 1)]


def uv_to_xy(p, z=0):
    return [round(p[1] * 100, 1), round(-p[0] * 100, 1), z]


def xy_to_uv(p):
    """Spec point (x, y) in cm -> design (u, v) in m."""
    return (-p[1] / 100, p[0] / 100)


def check_grid(name, rect):
    for val in rect:
        if abs(val / CELL_M - round(val / CELL_M)) > 1e-6:
            raise SystemExit(f"{name}: coordinate {val} is not on the {CELL_M} m grid")


# ----------------------------------------------------------------------------- compile
def compile_design(d):
    areas = d["areas"]
    ramps = d.get("ramps", [])
    covers = d.get("cover", [])
    errors, warnings = [], []

    for a in areas:
        check_grid(f"area '{a[0]}'", a[1])
    for r in ramps:
        check_grid("ramp", r[0])
    for c in covers:
        check_grid("cover", c[:4])

    all_rects = [a[1] for a in areas] + [r[0] for r in ramps]
    umin = min(r[0] for r in all_rects) - MARGIN_M
    vmin = min(r[1] for r in all_rects) - MARGIN_M
    umax = max(r[2] for r in all_rects) + MARGIN_M
    vmax = max(r[3] for r in all_rects) + MARGIN_M
    g = Grid(umin, vmin, umax, vmax)

    cls = np.full((g.rows, g.cols), MASS, dtype=np.int8)
    height = np.zeros((g.rows, g.cols), dtype=np.int32)
    style = np.zeros((g.rows, g.cols), dtype=np.int8)
    area_id = np.full((g.rows, g.cols), -1, dtype=np.int32)

    for i, (name, rect, h_m, kind) in enumerate(areas):
        if kind not in KIND_STYLE:
            raise SystemExit(f"area '{name}': unknown kind '{kind}'")
        r0, r1, c0, c1 = g.idx(rect)
        cls[r0:r1, c0:c1] = FLOOR
        height[r0:r1, c0:c1] = int(round(h_m * 100))
        style[r0:r1, c0:c1] = STYLE_IDS[KIND_STYLE[kind]]
        area_id[r0:r1, c0:c1] = i

    ramp_top = np.zeros((g.rows, g.cols), dtype=np.int32)
    for rect, z0, z1, rise in ramps:
        if rise not in RISE_MAP:
            raise SystemExit(f"ramp {rect}: rise must be one of {list(RISE_MAP)}")
        r0, r1, c0, c1 = g.idx(rect)
        cls[r0:r1, c0:c1] = RAMP
        ramp_top[r0:r1, c0:c1] = int(round(max(z0, z1) * 100))

    cover_top = np.zeros((g.rows, g.cols), dtype=np.int32)
    cover_blocks = []
    for i, c in enumerate(covers):
        u1, v1, u2, v2, h = c
        r0, r1, c0, c1 = g.idx((u1, v1, u2, v2))
        under = cls[r0:r1, c0:c1]
        if not np.all(under == FLOOR):
            errors.append(f"cover #{i} {c[:4]} is not fully on a floor")
        base = int(height[r0:r1, c0:c1].max()) if under.size else 0
        cls[r0:r1, c0:c1] = COVER
        cover_top[r0:r1, c0:c1] = base + h
        cover_blocks.append({"id": f"cover_{i:02d}", "type": "cover",
                             "rect": uv_to_xy_rect((u1, v1, u2, v2)), "z": [base, base + h]})

    max_walk = int(max(height.max(), ramp_top.max()))
    mass_h = max(MASS_MIN_H, max_walk + 400)

    blocks = []
    # floors / platforms grouped by (height, style)
    floor_mask = cls == FLOOR
    groups = sorted({(int(h), int(s)) for h, s in zip(height[floor_mask], style[floor_mask])})
    n = 0
    for h, s in groups:
        m = floor_mask & (height == h) & (style == s)
        for r0, c0, r1, c1 in merge_mask(m):
            b = {"id": f"floor_{n:03d}", "type": "floor" if h == 0 else "platform",
                 "rect": uv_to_xy_rect(g.rect_m(r0, c0, r1, c1)), "z": [FLOOR_BOTTOM, h if h else 0]}
            if s:
                b["style"] = STYLE_NAMES[s]
            blocks.append(b)
            n += 1
    # floor under cover cells (cover sits on top of a slab)
    cm = cls == COVER
    for r0, c0, r1, c1 in merge_mask(cm):
        h = int(height[r0:r1, c0:c1].max())
        s = int(style[r0:r1, c0:c1].max())
        b = {"id": f"floor_{n:03d}", "type": "floor" if h == 0 else "platform",
             "rect": uv_to_xy_rect(g.rect_m(r0, c0, r1, c1)), "z": [FLOOR_BOTTOM, h if h else 0]}
        if s:
            b["style"] = STYLE_NAMES[s]
        blocks.append(b)
        n += 1
    # ramps + the slab beneath their low end
    for i, (rect, z0, z1, rise) in enumerate(ramps):
        lo, hi = sorted((int(round(z0 * 100)), int(round(z1 * 100))))
        # spec ramps rise from z[0] to z[1] in the 'rise' direction
        spec_rise = RISE_MAP[rise] if z1 >= z0 else RISE_MAP[rise].translate(str.maketrans("+-", "-+"))
        blocks.append({"id": f"ramp_{i:02d}", "type": "ramp", "rect": uv_to_xy_rect(rect),
                       "z": [lo, hi], "rise": spec_rise})
        blocks.append({"id": f"ramp_{i:02d}_base", "type": "floor" if lo == 0 else "platform",
                       "rect": uv_to_xy_rect(rect), "z": [FLOOR_BOTTOM, lo]})
    blocks += cover_blocks
    # solid masses
    for i, (r0, c0, r1, c1) in enumerate(merge_mask(cls == MASS)):
        blocks.append({"id": f"mass_{i:03d}", "type": "wall",
                       "rect": uv_to_xy_rect(g.rect_m(r0, c0, r1, c1)), "z": [FLOOR_BOTTOM, mass_h]})

    # ---------------------------------------------------------------- outlines
    top = np.where(cls == MASS, mass_h,
                   np.where(cls == COVER, cover_top, np.where(cls == RAMP, ramp_top, height)))
    prio = np.where(cls == MASS, 3, np.where(cls == COVER, 2, np.where(cls == RAMP, 0, 1)))

    def edge_keys(a_cls, b_cls, a_top, b_top, a_pr, b_pr):
        same_floor = (a_cls == FLOOR) & (b_cls == FLOOR) & (a_top == b_top)
        both_mass = (a_cls == MASS) & (b_cls == MASS)
        ramp_join = ((a_cls == RAMP) & ((b_cls == FLOOR) | (b_cls == RAMP))) | \
                    ((b_cls == RAMP) & (a_cls == FLOOR))
        same_cover = (a_cls == COVER) & (b_cls == COVER) & (a_top == b_top)
        edge = ~(same_floor | both_mass | ramp_join | same_cover)
        b_higher = (b_top > a_top) | ((b_top == a_top) & (b_pr > a_pr))
        z = np.maximum(a_top, b_top)
        return np.where(edge, z * 2 + b_higher.astype(np.int32), -1)

    outlines = []
    w = OUTLINE_W_M
    # horizontal boundaries (between row r-1 and r)
    for r in range(1, g.rows):
        k = edge_keys(cls[r - 1], cls[r], top[r - 1], top[r], prio[r - 1], prio[r])
        vb = g.vmin + r * CELL_M
        for s, e, key in key_runs(k):
            z, b_higher = key // 2, key % 2
            u1, u2 = g.umin + s * CELL_M, g.umin + e * CELL_M
            rect = (u1, vb, u2, vb + w) if b_higher else (u1, vb - w, u2, vb)
            outlines.append((rect, z))
    # vertical boundaries (between col c-1 and c)
    for c in range(1, g.cols):
        k = edge_keys(cls[:, c - 1], cls[:, c], top[:, c - 1], top[:, c], prio[:, c - 1], prio[:, c])
        ub = g.umin + c * CELL_M
        for s, e, key in key_runs(k):
            z, b_higher = key // 2, key % 2
            v1, v2 = g.vmin + s * CELL_M, g.vmin + e * CELL_M
            rect = (ub, v1, ub + w, v2) if b_higher else (ub - w, v1, ub, v2)
            outlines.append((rect, z))
    # outer frame
    for rect in [(g.umin, g.vmin, g.umax, g.vmin + w), (g.umin, g.vmax - w, g.umax, g.vmax),
                 (g.umin, g.vmin, g.umin + w, g.vmax), (g.umax - w, g.vmin, g.umax, g.vmax)]:
        outlines.append((rect, mass_h))
    for i, (rect, z) in enumerate(outlines):
        blocks.append({"id": f"ol_{i:04d}", "type": "outline", "rect": uv_to_xy_rect(rect),
                       "z": [int(z), int(z) + OUTLINE_T]})

    # ---------------------------------------------------------------- connectivity
    walk = (cls == FLOOR) | (cls == RAMP)
    spawn_atk = [a for a in areas if a[3] == "spawn_atk"]
    if not spawn_atk:
        errors.append("no attacker spawn (kind 'spawn_atk')")
    else:
        r0, r1, c0, c1 = g.idx(spawn_atk[0][1])
        seen = np.zeros_like(walk)
        stack = [((r0 + r1) // 2, (c0 + c1) // 2)]
        seen[stack[0]] = True
        hgt = np.where(cls == RAMP, -1, height)
        while stack:
            r, c = stack.pop()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < g.rows and 0 <= cc < g.cols and walk[rr, cc] and not seen[rr, cc]:
                    if hgt[r, c] == -1 or hgt[rr, cc] == -1 or abs(int(hgt[r, c]) - int(hgt[rr, cc])) <= STEP_MAX:
                        seen[rr, cc] = True
                        stack.append((rr, cc))
        lost = walk & ~seen
        if lost.any():
            names = sorted({areas[i][0] for i in np.unique(area_id[lost]) if i >= 0})
            errors.append(f"unreachable from attacker spawn: {', '.join(names) or 'ramp cells'}")

    # ---------------------------------------------------------------- zones + labels
    zones, labels = [], []
    seen_names = set()
    biggest = {}
    for name, rect, h_m, kind in areas:
        area = (rect[2] - rect[0]) * (rect[3] - rect[1])
        if name not in biggest or area > biggest[name][0]:
            biggest[name] = (area, rect, h_m, kind)
    for name, rect, h_m, kind in areas:
        if name in seen_names:
            continue
        seen_names.add(name)
        _, brect, bh, bkind = biggest[name]
        h = int(round(bh * 100))
        zid = name.lower().replace(" ", "_")
        if kind == "site":
            zones.append({"id": zid, "kind": "site", "label": name, "letter": name.split()[0],
                          "rect": uv_to_xy_rect(brect), "z": [h, h + 400]})
        elif kind in ("spawn_atk", "spawn_def"):
            zones.append({"id": zid, "kind": kind, "label": name,
                          "rect": uv_to_xy_rect(brect), "z": [h, h + 400]})
        elif not name.startswith("_"):
            cu, cv = (brect[0] + brect[2]) / 2, (brect[1] + brect[3]) / 2
            labels.append({"text": name, "at": uv_to_xy((cu, cv), h + 5), "size": 150, "flat": True})
    def surface_cm(u, v):
        """Walkable surface height (cm) at (u, v): along the slope on a ramp, else the floor there."""
        for (u1, v1, u2, v2), z0, z1, rise in ramps:
            if u1 <= u < u2 and v1 <= v < v2:
                f = {"+u": (u - u1) / (u2 - u1), "-u": (u2 - u) / (u2 - u1),
                     "+v": (v - v1) / (v2 - v1), "-v": (v2 - v) / (v2 - v1)}[rise]
                return int(round((z0 + f * (z1 - z0)) * 100))
        r0, r1, c0, c1 = g.idx((u, v, u + 0.5, v + 0.5))        # the 0.5 m cell at the centre
        if r1 <= r0 or c1 <= c0:
            r0, r1, c0, c1 = g.idx((u - 0.5, v - 0.5, u + 0.5, v + 0.5))
        return int(height[r0:r1, c0:c1].max())

    # plant spots and post-plant positions (design-rules §11): "plants": {site: [plant_uv, [post_uv, ...]]}
    site_names = {a[0]: a for a in areas if a[3] == "site"}
    for site, (puv, posts) in d.get("plants", {}).items():
        if site not in site_names:
            errors.append(f"plants: '{site}' is not a site")
            continue
        h = int(round(site_names[site][2] * 100))
        sid = site.lower().replace(" ", "_")
        pu, pv = puv
        zones.append({"id": f"{sid}_plant", "kind": "plant", "site": site, "label": f"{site} plant",
                      "rect": uv_to_xy_rect((pu - 1, pv - 1, pu + 1, pv + 1)), "z": [h, h + 200]})
        for j, (qu, qv) in enumerate(posts):
            # a post can stand on a platform or a stair above the site floor: use the surface under its
            # centre, or the UE marker ends up hidden under the platform. On a ramp that is the slope's
            # height there, not the ramp's top (v4 used the top: markers floated 75 cm over the slope)
            qh = surface_cm(qu, qv)
            zones.append({"id": f"{sid}_post_{j + 1}", "kind": "post", "site": site, "label": f"{site} post-plant {j + 1}",
                          "rect": uv_to_xy_rect((qu - 1, qv - 1, qu + 1, qv + 1)), "z": [qh, qh + 200]})
    # a callout label sitting under a plant or post marker moves 2 m north so both stay readable
    marks = [((z["rect"][0] + z["rect"][2]) / 2, (z["rect"][1] + z["rect"][3]) / 2)
             for z in zones if z["kind"] in ("plant", "post")]
    for lab in labels:
        x, y = lab["at"][0], lab["at"][1]
        if any(abs(x - mx) < 150 and abs(y - my) < 300 for mx, my in marks):
            lab["at"][0] = x - 200
    for text, p in d.get("labels", []):
        labels.append({"text": text, "at": uv_to_xy(p, 5), "size": 150, "flat": True})

    routes = []
    for rid, team, pts, tgt in d.get("routes", []):
        routes.append({"id": rid, "team": team, "points": [uv_to_xy(p)[:2] for p in pts],
                       "target_s": tgt})

    cu, cv = (g.umin + g.umax) / 2, (g.vmin + g.vmax) / 2
    ow = (g.umax - g.umin + 2 * CAMERA_MARGIN_M) * 100
    oh = (g.vmax - g.vmin + 2 * CAMERA_MARGIN_M) * 100
    camera = {"center": uv_to_xy((cu, cv))[:2], "ortho_width": round(ow, 1), "ortho_height": round(oh, 1),
              "px": [CAPTURE_PX_W, int(round(CAPTURE_PX_W * oh / ow))],
              "note": "screen right = -Y (u), screen down = +X (v)"}

    if d.get("route_mode") == "shortest":
        # Routes are waypoints; the timed polyline is the shortest walkable path through them,
        # so timings come from the geometry instead of a hand-drawn line.
        import analysis as A
        ras = A.Raster({"blocks": blocks})
        for r in routes:
            legs = []
            pts, problem = A.route_polyline(ras, r["points"], legs)
            if pts is None:
                errors.append(f"route '{r['id']}': {problem}")
                continue
            r["points"] = pts
            if os.environ.get("GB_DETOUR_REPORT"):
                print(f"  detour {r['id']}: " + ", ".join(f"{w / max(st, 1):.2f}" for _, _, w, st in legs))
            # A leg whose shortest walk is far longer than the straight line between its two
            # waypoints usually means two floors that only meet at a corner (no doorway), so
            # the path goes the long way round. Caught Rail Yard, Canal and Monastery in v2.
            for (a, b, walk, straight) in legs:
                if straight >= DETOUR_MIN_CM and walk > DETOUR_MAX_RATIO * straight:
                    au, av = xy_to_uv(a); bu, bv = xy_to_uv(b)
                    warnings.append(f"route '{r['id']}': the walk from ({au:.0f}, {av:.0f}) to ({bu:.0f}, {bv:.0f}) m "
                                    f"is {walk / 100:.0f} m for a {straight / 100:.0f} m gap ({walk / straight:.1f}x): "
                                    f"missing doorway, or floors that meet only at a corner?")

    spec = {
        "id": d["id"], "name": d["name"], "version": d.get("version", 1),
        "generated_by": "tools/greybox/mapgen.py from design.py (do not edit by hand)",
        "theme": d.get("theme", ""), "identity": d.get("identity", ""),
        "run_speed": 675, "camera": camera,
        "bounds_m": {"u": [g.umin, g.umax], "v": [g.vmin, g.vmax]},
        "blocks": blocks, "zones": zones, "routes": routes, "labels": labels,
    }
    if warnings:
        spec["mapgen_warnings"] = list(warnings)   # validate_spec.py repeats these
    stats = {"floors": n, "masses": sum(b["type"] == "wall" for b in blocks),
             "outlines": len(outlines), "cover": len(cover_blocks), "ramps": len(ramps),
             "size_m": (g.umax - g.umin, g.vmax - g.vmin)}
    return spec, errors, warnings, stats


def compile_file(design_path):
    design_path = Path(design_path).resolve()
    d = load_design(design_path)
    spec, errors, warnings, stats = compile_design(d)
    out = design_path.parent / "spec.json"
    out.write_text(json.dumps(spec, indent=1) + "\n", encoding="utf-8")
    w, h = stats["size_m"]
    print(f"{d['id']}: {w:.0f} x {h:.0f} m | floors {stats['floors']}, masses {stats['masses']}, "
          f"cover {stats['cover']}, ramps {stats['ramps']}, outlines {stats['outlines']} -> {out.relative_to(REPO_ROOT)}")
    for e in errors:
        print(f"  ERROR  {e}")
    for wmsg in warnings:
        print(f"  warn   {wmsg}")
    return not errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design", nargs="?")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    paths = sorted((REPO_ROOT / "maps").glob("*/design.py")) if args.all else [args.design]
    if not paths or paths == [None]:
        ap.error("give a design.py or --all")
    ok = all([compile_file(p) for p in paths])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
