"""Spatial checks on a compiled spec: a height raster, eye-height sightlines, shortest walking
paths and a layout signature for comparing maps.

Used by validate_spec.py (spawn safety) and collection_check.py (variety across the collection).
Rules and thresholds: docs/design-rules.md §9 and §10. Constants live in specio.py.

Raster orientation matches the UE Top viewport and the floor plans: row = +X (down the page),
column = -Y (right on the page). One cell = CELL cm.
"""
import heapq
import math

import numpy as np

import specio as S

CELL = 50.0
VOID = 1.0e5          # height given to cells with no geometry: treated as solid


class Raster:
    def __init__(self, spec):
        blocks = [b for b in spec.get("blocks", []) if b.get("type") != "outline"]
        self.x0 = min(b["rect"][0] for b in blocks)
        self.x1 = max(b["rect"][2] for b in blocks)
        self.y0 = min(b["rect"][1] for b in blocks)
        self.y1 = max(b["rect"][3] for b in blocks)
        self.rows = int(round((self.x1 - self.x0) / CELL))
        self.cols = int(round((self.y1 - self.y0) / CELL))
        top = np.full((self.rows, self.cols), VOID)
        walk = np.zeros((self.rows, self.cols), bool)
        for b in sorted((b for b in blocks if b["type"] in ("floor", "platform")), key=lambda b: b["z"][1]):
            r0, r1, c0, c1 = self.idx(b["rect"])
            top[r0:r1, c0:c1] = b["z"][1]
            walk[r0:r1, c0:c1] = True
        for b in (b for b in blocks if b["type"] == "ramp"):
            r0, r1, c0, c1 = self.idx(b["rect"])
            for r in range(r0, r1):
                for c in range(c0, c1):
                    x, y = self.center(r, c)
                    top[r, c] = _ramp_height(b, x, y)
            walk[r0:r1, c0:c1] = True
        self.floor = walk.copy()                          # walkable before cover: used for widths
        for b in (b for b in blocks if b["type"] in S.BLOCKING_TYPES):
            r0, r1, c0, c1 = self.idx(b["rect"])
            sub = top[r0:r1, c0:c1]
            base = np.where(sub >= VOID, b["z"][0], sub)
            tall = (b["z"][1] - base) > 50                    # <= 50 cm can be stepped over
            top[r0:r1, c0:c1] = np.where(sub >= VOID, b["z"][1], np.maximum(sub, b["z"][1]))
            walk[r0:r1, c0:c1] &= ~tall
        self.top, self.walk = top, walk

    def idx(self, rect):
        x1, y1, x2, y2 = rect
        r0 = int(round((x1 - self.x0) / CELL)); r1 = int(round((x2 - self.x0) / CELL))
        c0 = int(round((self.y1 - y2) / CELL)); c1 = int(round((self.y1 - y1) / CELL))
        return max(r0, 0), min(r1, self.rows), max(c0, 0), min(c1, self.cols)

    def center(self, r, c):
        return self.x0 + (r + 0.5) * CELL, self.y1 - (c + 0.5) * CELL

    def to_xy(self, rc):
        return self.center(*rc)

    def zone_mask(self, zone):
        m = np.zeros_like(self.walk)
        r0, r1, c0, c1 = self.idx(zone["rect"])
        m[r0:r1, c0:c1] = True
        return m & self.walk

    # ------------------------------------------------------------------ sightlines
    def eye_points(self, mask, step=2):
        """Standing eye positions on a grid every `step` cells inside mask: (n, 3) of row, col, z."""
        rr, cc = np.nonzero(mask)
        keep = (rr % step == 0) & (cc % step == 0)
        rr, cc = rr[keep], cc[keep]
        return np.stack([rr + 0.5, cc + 0.5, self.top[rr, cc] + S.EYE_HEIGHT], axis=1)

    def sight_pairs(self, A, B, chunk=24):
        """Boolean (len(A), len(B)): True where the eye-to-eye line clears every solid cell."""
        out = np.zeros((len(A), len(B)), bool)
        if not len(A) or not len(B):
            return out
        span = np.hypot(B[None, :, 0] - A[:, None, 0], B[None, :, 1] - A[:, None, 1]).max()
        n = int(math.ceil(span * 3)) + 2                      # 3 samples per cell
        t = np.linspace(0.0, 1.0, n)[1:-1]
        for i in range(0, len(A), chunk):
            a = A[i:i + chunk][:, None, None, :]
            b = B[None, :, None, :]
            p = a + (b - a) * t[None, None, :, None]
            r = np.clip(p[..., 0].astype(int), 0, self.rows - 1)
            c = np.clip(p[..., 1].astype(int), 0, self.cols - 1)
            out[i:i + chunk] = (self.top[r, c] < p[..., 2]).all(axis=-1)
        return out

    # ------------------------------------------------------------------ paths
    def distance_from(self, src_mask, blocked=None, max_dist=np.inf):
        """Walking distance (cm) from any cell of src_mask, 8-connected, no corner cutting,
        height steps up to STEP_MAX between neighbouring cells (ramps are continuous).
        `blocked` cells are treated as solid; the search stops beyond `max_dist` cm.
        Returns (dist, parent) where parent holds the flat index of the previous cell."""
        R, C = self.rows, self.cols
        dist = np.full(R * C, np.inf)
        parent = np.full(R * C, -1, dtype=np.int64)
        walk, top = self.walk.ravel(), self.top.ravel()
        if blocked is not None:
            walk = walk & ~blocked.ravel()
        heap = []
        for k in np.flatnonzero(src_mask.ravel() & walk):
            dist[k] = 0.0
            heap.append((0.0, int(k)))
        heapq.heapify(heap)
        steps = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
                 (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
        while heap:
            d, k = heapq.heappop(heap)
            if d > dist[k] or d > max_dist:
                continue
            r, c = divmod(k, C)
            for dr, dc, w in steps:
                rr, cc = r + dr, c + dc
                if not (0 <= rr < R and 0 <= cc < C):
                    continue
                kk = rr * C + cc
                if not walk[kk] or abs(top[kk] - top[k]) > S.STEP_MAX:
                    continue
                if dr and dc and not (walk[r * C + cc] and walk[rr * C + c]):
                    continue
                nd = d + w * CELL
                if nd < dist[kk]:
                    dist[kk] = nd
                    parent[kk] = k
                    heapq.heappush(heap, (nd, kk))
        return dist.reshape(R, C), parent

    def path_to(self, parent, target_mask, dist):
        """Cells (row, col) of the shortest path to the nearest cell of target_mask."""
        d = np.where(target_mask, dist, np.inf)
        if not np.isfinite(d).any():
            return []
        k = int(np.argmin(d))
        out = []
        while k >= 0:
            out.append(divmod(k, self.cols))
            k = int(parent[k])
        return out[::-1]


def _ramp_height(b, x, y):
    x1, y1, x2, y2 = b["rect"]
    z0, z1 = b["z"]
    t = {"+x": (x - x1) / (x2 - x1), "-x": (x2 - x) / (x2 - x1),
         "+y": (y - y1) / (y2 - y1), "-y": (y2 - y) / (y2 - y1)}[b.get("rise", "+x")]
    return z0 + max(0.0, min(1.0, t)) * (z1 - z0)


# ---------------------------------------------------------------------- routes
def _snap(ras, rc, radius=8):
    r, c = rc
    if 0 <= r < ras.rows and 0 <= c < ras.cols and ras.walk[r, c]:
        return rc
    best = None
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            rr, cc = r + dr, c + dc
            if 0 <= rr < ras.rows and 0 <= cc < ras.cols and ras.walk[rr, cc]:
                d = dr * dr + dc * dc
                if best is None or d < best[0]:
                    best = (d, (rr, cc))
    return best[1] if best else None


def _astar(ras, s, g):
    R, C = ras.rows, ras.cols
    walk, top = ras.walk, ras.top
    def h(r, c):
        dr, dc = abs(r - g[0]), abs(c - g[1])
        return (max(dr, dc) + 0.4142 * min(dr, dc))
    dist = {s: 0.0}
    parent = {s: None}
    heap = [(h(*s), 0.0, s)]
    steps = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
             (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
    while heap:
        _, d, (r, c) = heapq.heappop(heap)
        if (r, c) == g:
            out, k = [], g
            while k is not None:
                out.append(k)
                k = parent[k]
            return out[::-1]
        if d > dist[(r, c)]:
            continue
        for dr, dc, w in steps:
            rr, cc = r + dr, c + dc
            if not (0 <= rr < R and 0 <= cc < C) or not walk[rr, cc]:
                continue
            if abs(top[rr, cc] - top[r, c]) > S.STEP_MAX:
                continue
            if dr and dc and not (walk[r, cc] and walk[rr, c]):
                continue
            nd = d + w
            if nd < dist.get((rr, cc), np.inf):
                dist[(rr, cc)] = nd
                parent[(rr, cc)] = (r, c)
                heapq.heappush(heap, (nd + h(rr, cc), nd, (rr, cc)))
    return None


def _clear(ras, a, b):
    """Straight walk from cell a to cell b stays on walkable cells with no step > STEP_MAX
    (checked on the centre line and 10 cm either side, so it does not graze wall corners)."""
    pa, pb = np.array(a, float) + 0.5, np.array(b, float) + 0.5
    L = float(np.hypot(*(pb - pa)))
    if L == 0:
        return True
    n = int(L * 4) + 2
    t = np.linspace(0.0, 1.0, n)[:, None]
    perp = np.array([-(pb - pa)[1], (pb - pa)[0]]) / L
    for off in (0.0, 0.2, -0.2):
        p = pa + t * (pb - pa) + off * perp
        r = np.clip(p[:, 0].astype(int), 0, ras.rows - 1)
        c = np.clip(p[:, 1].astype(int), 0, ras.cols - 1)
        if not ras.walk[r, c].all() or (np.abs(np.diff(ras.top[r, c])) > S.STEP_MAX).any():
            return False
    return True


def route_polyline(ras, waypoints_xy, legs=None):
    """Shortest walkable path through the waypoints (spec x/y, cm), string-pulled into a
    polyline. Returns (points, problem): points as [x, y] lists, or None with a reason.
    If `legs` is a list, one (waypoint_a, waypoint_b, walk_cm, straight_cm) tuple per leg is
    appended to it, so callers can flag legs whose shortest walk is a big detour."""
    cells = []
    for x, y in waypoints_xy:
        rc = (int((x - ras.x0) // CELL), int((ras.y1 - y) // CELL))
        snapped = _snap(ras, rc)
        if snapped is None:
            return None, f"waypoint ({x:.0f}, {y:.0f}) is not near any walkable floor"
        cells.append(snapped)
    path = [cells[0]]
    for a, b in zip(cells, cells[1:]):
        seg = _astar(ras, a, b)
        if seg is None:
            return None, f"no walkable path between ({ras.center(*a)[0]:.0f}, {ras.center(*a)[1]:.0f}) " \
                         f"and ({ras.center(*b)[0]:.0f}, {ras.center(*b)[1]:.0f})"
        if legs is not None:
            walk = sum(math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(seg, seg[1:])) * CELL
            (ax, ay), (bx, by) = ras.center(*a), ras.center(*b)
            legs.append((ras.center(*a), ras.center(*b), walk, math.hypot(ax - bx, ay - by)))
        path += seg[1:]
    keep = [0]
    i = 0
    while i < len(path) - 1:
        j = i + 1
        while j + 1 < len(path) and _clear(ras, path[i], path[j + 1]):
            j += 1
        keep.append(j)
        i = j
    pts = [list(map(lambda v: round(v, 1), ras.center(*path[k]))) for k in keep]
    return pts, None


# ---------------------------------------------------------------------- spawn safety
def spawn_safety(spec, raster=None):
    """Spawn-to-spawn sightlines and spawn-to-site walking times. Returns a dict, or None when
    the spec has no attacker + defender spawn zones (e.g. the metrics gym)."""
    zones = spec.get("zones", [])
    sp = {k: [z for z in zones if z.get("kind") == k] for k in ("spawn_atk", "spawn_def")}
    sites = [z for z in zones if z.get("kind") == "site"]
    if not sp["spawn_atk"] or not sp["spawn_def"]:
        return None
    ras = raster or Raster(spec)
    speed = S.run_speed(spec)
    atk, dfn = ras.zone_mask(sp["spawn_atk"][0]), ras.zone_mask(sp["spawn_def"][0])
    A, B = ras.eye_points(atk), ras.eye_points(dfn)
    vis = ras.sight_pairs(A, B)
    lines = [(tuple(A[i, :2]), tuple(B[j, :2])) for i, j in zip(*np.nonzero(vis))]
    res = {"raster": ras, "spawn_lines": lines, "spawn_pairs": int(vis.size),
           "site_times": [], "atk_sees_site": []}
    for team, mask in (("def", dfn), ("atk", atk)):
        dist, parent = ras.distance_from(mask)
        for s in sites:
            sm = ras.zone_mask(s)
            d = float(np.where(sm, dist, np.inf).min())
            res["site_times"].append({"team": team, "site": s.get("label", s["id"]),
                                      "seconds": d / speed if np.isfinite(d) else None,
                                      "path": ras.path_to(parent, sm, dist)})
    for s in sites:
        v = ras.sight_pairs(A, ras.eye_points(ras.zone_mask(s), step=3))
        if v.any():
            res["atk_sees_site"].append(s.get("label", s["id"]))
    res["entrances"] = site_entrances(spec, ras) or {}
    res["site_zones"] = sites
    return res


def safety_problems(res):
    """(errors, warnings) from spawn_safety()."""
    errors, warnings = [], []
    if res is None:
        return errors, warnings
    ras = res["raster"]
    if res["spawn_lines"]:
        (a, b) = res["spawn_lines"][0]
        xa, ya = ras.center(int(a[0]), int(a[1]))
        xb, yb = ras.center(int(b[0]), int(b[1]))
        errors.append(f"spawn sightline: the spawns can see each other ({len(res['spawn_lines'])} of "
                      f"{res['spawn_pairs']} eye-height sample pairs), e.g. ({xa:.0f}, {ya:.0f}) to "
                      f"({xb:.0f}, {yb:.0f})")
    for st in res["site_times"]:
        lim = S.MIN_DEF_SPAWN_TO_SITE_S if st["team"] == "def" else S.MIN_ATK_SPAWN_TO_SITE_S
        if st["seconds"] is None:
            errors.append(f"spawn access: {st['site']} is unreachable from the {st['team']} spawn")
        elif st["seconds"] < lim:
            errors.append(f"spawn access: {st['team']} spawn reaches {st['site']} in {st['seconds']:.1f} s "
                          f"(min {lim:.1f} s); a spawn must not open straight onto a site")
    for s in res["atk_sees_site"]:
        errors.append(f"spawn sightline: the attacker spawn can see into {s}")
    for site, ents in res.get("entrances", {}).items():
        atk = [e for e in ents if e["attacker"]]
        if len(atk) < S.MIN_ATTACK_ENTRANCES:
            via = ", ".join(e["near"] for e in atk) or "none"
            errors.append(f"site entrances: {site} has {len(atk)} attacker entrance(s) ({via}); every site needs "
                          f"at least {S.MIN_ATTACK_ENTRANCES}, at least {S.ENTRANCE_GROUP_M:.0f} m apart, or the "
                          f"defence only has to watch one door")
    return errors, warnings


# ---------------------------------------------------------------------- layout signature
def layout_mask(raster, size=48):
    """Walkable mask cropped to its bounding box and resampled to size x size (aspect dropped)."""
    w = raster.walk
    rr, cc = np.nonzero(w)
    w = w[rr.min():rr.max() + 1, cc.min():cc.max() + 1].astype(float)
    ri = (np.arange(size) + 0.5) * w.shape[0] / size
    ci = (np.arange(size) + 0.5) * w.shape[1] / size
    return w[ri.astype(int)][:, ci.astype(int)] > 0.5


def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def symmetry(raster):
    """Mirror symmetry of the walkable area: IoU with its own left-right and top-bottom mirror."""
    w = raster.walk
    rr, cc = np.nonzero(w)
    w = w[rr.min():rr.max() + 1, cc.min():cc.max() + 1]
    return {"left-right": iou(w, w[:, ::-1]), "top-bottom": iou(w, w[::-1, :])}


def similarity(ma, mb):
    """Best IoU of two layout masks over the 8 rotations / mirrors."""
    best = 0.0
    for k in range(4):
        r = np.rot90(mb, k)
        best = max(best, iou(ma, r), iou(ma, r[:, ::-1]))
    return best


def anchors(spec, raster):
    """Normalised (0-1, page orientation) centres of the spawns and sites."""
    rr, cc = np.nonzero(raster.walk)
    r0, r1, c0, c1 = rr.min(), rr.max() + 1, cc.min(), cc.max() + 1
    out = {}
    for z in spec.get("zones", []):
        if z.get("kind") in ("spawn_atk", "spawn_def", "site"):
            a, b, c, d = raster.idx(z["rect"])
            out[z.get("label", z["id"])] = (((a + b) / 2 - r0) / (r1 - r0), ((c + d) / 2 - c0) / (c1 - c0))
    return out


# ---------------------------------------------------------------------- site entrances
def _components(mask):
    """8-connected components of a boolean mask -> list of (rows, cols) index arrays."""
    seen = np.zeros_like(mask)
    out = []
    R, C = mask.shape
    for r0, c0 in zip(*np.nonzero(mask)):
        if seen[r0, c0]:
            continue
        stack, cells = [(r0, c0)], []
        seen[r0, c0] = True
        while stack:
            r, c = stack.pop()
            cells.append((r, c))
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < R and 0 <= cc < C and mask[rr, cc] and not seen[rr, cc]:
                        seen[rr, cc] = True
                        stack.append((rr, cc))
        a = np.array(cells)
        out.append((a[:, 0], a[:, 1]))
    return out


def _nearest_label(ras, labels, rr, cc, blocked, xy):
    """Callout for an opening: the label nearest by walking (outside the sites, within 40 m), so an
    opening is named after the corridor it belongs to, not a room on the other side of a wall."""
    if not labels:
        return ""
    m = np.zeros_like(ras.walk); m[rr, cc] = True
    d, _ = ras.distance_from(m, blocked=blocked, max_dist=4000)
    best, name = np.inf, None
    for text, at in labels:
        x, y = at[0], at[1]
        r = int((x - ras.x0) // CELL); c = int((ras.y1 - y) // CELL)
        if 0 <= r < ras.rows and 0 <= c < ras.cols and d[r, c] < best:
            best, name = d[r, c], text
    return name or min(labels, key=lambda l: math.hypot(l[1][0] - xy[0], l[1][1] - xy[1]))[0]


def site_entrances(spec, raster=None):
    """Every way into every site. An entrance is a group of openings in the site edge; openings
    less than ENTRANCE_GROUP_M apart (in a straight line, or walking outside the sites) are one
    entrance: a pillar in a doorway, or two doors side by side, is one front for a defender. For each entrance: the attackers' shortest
    walk (sites and the defender spawn closed) and the defenders' (sites closed), in seconds.
    An entrance is an attacker entrance when attackers can reach it and get there no more than
    ATTACK_ENTRANCE_MAX_LEAD_S after the defenders and within ATTACK_ENTRANCE_MAX_S of spawning;
    otherwise it is the defenders' own way in (or too far round to be a real option).
    Returns {site label: [entrance dicts]} or None without both spawns."""
    zones = spec.get("zones", [])
    sp = {k: [z for z in zones if z.get("kind") == k] for k in ("spawn_atk", "spawn_def")}
    sites = [z for z in zones if z.get("kind") == "site"]
    if not sp["spawn_atk"] or not sp["spawn_def"] or not sites:
        return None
    ras = raster or Raster(spec)
    speed = S.run_speed(spec)
    atk, dfn = ras.zone_mask(sp["spawn_atk"][0]), ras.zone_mask(sp["spawn_def"][0])
    masks = {s["label"]: ras.zone_mask(s) for s in sites}
    any_site = np.zeros_like(ras.walk)
    for m in masks.values():
        any_site |= m
    d_atk, p_atk = ras.distance_from(atk, blocked=any_site | dfn)
    d_def, _ = ras.distance_from(dfn, blocked=any_site)
    labels = [(l["text"], l["at"]) for l in spec.get("labels", []) if l.get("text")]
    walk, top = ras.walk, ras.top
    out = {}
    for name, sm in masks.items():
        # walkable cells outside every site that touch this site with a walkable step
        edge = np.zeros_like(walk)
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sh = np.zeros_like(sm); st = np.full(top.shape, np.nan)
            src_r = slice(max(0, -dr), sm.shape[0] - max(0, dr)); dst_r = slice(max(0, dr), sm.shape[0] - max(0, -dr))
            src_c = slice(max(0, -dc), sm.shape[1] - max(0, dc)); dst_c = slice(max(0, dc), sm.shape[1] - max(0, -dc))
            sh[dst_r, dst_c] = sm[src_r, src_c]; st[dst_r, dst_c] = top[src_r, src_c]
            edge |= sh & walk & ~any_site & (np.abs(np.nan_to_num(st, nan=1e9) - top) <= S.STEP_MAX)
        comps = _components(edge)
        # merge openings that are close together outside the sites
        parent = list(range(len(comps)))
        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]; i = parent[i]
            return i
        gap = S.ENTRANCE_GROUP_M * 100 / CELL          # in cells
        for i, (rr, cc) in enumerate(comps):
            m = np.zeros_like(walk); m[rr, cc] = True
            d, _ = ras.distance_from(m, blocked=any_site, max_dist=S.ENTRANCE_GROUP_M * 100)
            for j in range(i + 1, len(comps)):
                r2, c2 = comps[j]
                straight = np.hypot(rr[:, None] - r2[None, :], cc[:, None] - c2[None, :]).min()
                walked = d[r2, c2].min()
                if straight < gap or walked <= S.ENTRANCE_GROUP_M * 100:
                    parent[find(j)] = find(i)
        groups = {}
        for i, comp in enumerate(comps):
            groups.setdefault(find(i), []).append(comp)
        def qualifies(ta, td):
            return (math.isfinite(ta) and ta <= S.ATTACK_ENTRANCE_MAX_S
                    and (not math.isfinite(td) or ta - td <= S.ATTACK_ENTRANCE_MAX_LEAD_S))
        ents = []
        for members in groups.values():
            # judge each opening on its own walks, so a defenders' door beside an attackers' door
            # does not hide it; the group is an attacker entrance if any of its openings is one
            per = [(float(d_atk[m].min()) / speed, float(d_def[m].min()) / speed) for m in members]
            ok = [(a, d) for a, d in per if qualifies(a, d)]
            atk_ok = [a for a, d in ok]
            ta = min(atk_ok) if atk_ok else min(p[0] for p in per)
            td = min(d for a, d in ok) if ok else min(p[1] for p in per)   # defenders' walk to the same opening
            rr = np.concatenate([m[0] for m in members]); cc = np.concatenate([m[1] for m in members])
            # place and name the entrance by its attackers' opening, when it has one
            show = [m for m, (a, d) in zip(members, per) if qualifies(a, d)] or members
            sr = np.concatenate([m[0] for m in show]); sc = np.concatenate([m[1] for m in show])
            cx, cy = ras.center(float(sr.mean()), float(sc.mean()))
            near = _nearest_label(ras, labels, sr, sc, any_site, (cx, cy))
            # vertical: the attackers' last 8 m into this opening changes height by >= 1 m
            vertical = False
            for m, (a, d) in zip(members, per):
                if not qualifies(a, d):
                    continue
                k = int(np.ravel_multi_index((m[0], m[1]), d_atk.shape)[np.argmin(d_atk[m])])
                z0, zs, steps = float(top.flat[k]), [], 0
                while k >= 0 and steps < int(S.VERTICAL_ENTRANCE_LOOKBACK_M * 100 / CELL):
                    zs.append(float(top.flat[k])); k = int(p_atk.flat[k]); steps += 1
                if zs and max(abs(z - z0) for z in zs) >= S.VERTICAL_ENTRANCE_DZ:
                    vertical = True
            ents.append({"near": near, "at": (round(cx), round(cy)), "width_m": round(len(rr) * CELL / 100, 1),
                         "atk_s": round(ta, 1) if math.isfinite(ta) else None,
                         "def_s": round(td, 1) if math.isfinite(td) else None,
                         "attacker": bool(atk_ok), "vertical": vertical})
        out[name] = sorted(ents, key=lambda e: (not e["attacker"], e["atk_s"] if e["atk_s"] is not None else 1e9))
    return out


# ---------------------------------------------------------------------- v4 layout rules (design-rules §11)
def floor_levels(spec):
    """Distinct walkable floor heights (cm), ignoring ramps and cover; heights within LEVEL_MIN_DZ merge."""
    zs = sorted({b["z"][1] for b in spec.get("blocks", []) if b["type"] in ("floor", "platform")})
    out = []
    for z in zs:
        if not out or z - out[-1] >= S.LEVEL_MIN_DZ:
            out.append(z)
    return out


def width_field(ras):
    """Per floor cell: the shorter of its horizontal and vertical floor runs, in metres.
    A 6 m corridor reads 6; a junction or courtyard reads its smaller span."""
    f = ras.floor
    def runs(mask):
        out = np.zeros(mask.shape, float)
        for i, row in enumerate(mask):
            j = 0
            n = len(row)
            while j < n:
                if not row[j]:
                    j += 1; continue
                k = j
                while k < n and row[k]:
                    k += 1
                out[i, j:k] = (k - j) * CELL / 100
                j = k
        return out
    return np.where(f, np.minimum(runs(f), runs(f.T).T), 0.0)


def width_shares(spec, ras=None):
    """Share of corridor floor (outside sites and spawns) that is narrow (<= NARROW_M wide)
    and open (>= OPEN_M wide)."""
    ras = ras or Raster(spec)
    w = width_field(ras)
    m = ras.floor.copy()
    for z in spec.get("zones", []):
        if z.get("kind") in ("site", "spawn_atk", "spawn_def"):
            r0, r1, c0, c1 = ras.idx(z["rect"])
            m[r0:r1, c0:c1] = False
    tot = m.sum()
    if not tot:
        return None
    return {"narrow": float(((w <= S.NARROW_M) & m).sum() / tot), "open": float(((w >= S.OPEN_M) & m).sum() / tot)}


def site_raised(spec, ras=None):
    """For each site: does it have a raised position, i.e. walkable cells inside the site or within
    RAISED_BAND_M of it, at least LEVEL_MIN_DZ above the site's main floor, that can see the site floor?"""
    ras = ras or Raster(spec)
    out = {}
    band = int(S.RAISED_BAND_M * 100 / CELL)
    for z in spec.get("zones", []):
        if z.get("kind") != "site":
            continue
        r0, r1, c0, c1 = ras.idx(z["rect"])
        sm = np.zeros_like(ras.walk); sm[r0:r1, c0:c1] = True
        sm &= ras.walk
        vals, counts = np.unique(ras.top[sm], return_counts=True)
        base = float(vals[np.argmax(counts)])                      # the site's main floor
        near = np.zeros_like(ras.walk)
        near[max(0, r0 - band):r1 + band, max(0, c0 - band):c1 + band] = True
        high = near & ras.walk & (ras.top >= base + S.LEVEL_MIN_DZ) & (ras.top < VOID)
        low_floor = sm & (np.abs(ras.top - base) < 1)
        ok = False
        if high.any() and low_floor.any():
            v = ras.sight_pairs(ras.eye_points(high, step=2), ras.eye_points(low_floor, step=4))
            ok = bool(v.any())
        out[z["label"]] = {"base_cm": base, "raised": ok,
                           "max_above_m": round(float((ras.top[high] - base).max()) / 100, 1) if high.any() else 0.0}
    return out


def callout_stats(spec):
    """Callout labels (not sites or spawns): word counts."""
    words = [len(l["text"].split()) for l in spec.get("labels", []) if l.get("text")]
    return {"n": len(words), "one": sum(w == 1 for w in words), "long": sum(w >= 3 for w in words),
            "long_names": [l["text"] for l in spec.get("labels", []) if len(l.get("text", "").split()) >= 3]}


def plant_checks(spec, ras=None):
    """Per site: its plant spot and post-plant positions. A post-plant position must stand on walkable
    floor and see the plant point (eye height to 30 cm above the plant floor)."""
    ras = ras or Raster(spec)
    zones = spec.get("zones", [])
    sites = {z["label"]: z for z in zones if z.get("kind") == "site"}
    out = {}
    for name, sz in sites.items():
        plants = [z for z in zones if z.get("kind") == "plant" and z.get("site") == name]
        posts = [z for z in zones if z.get("kind") == "post" and z.get("site") == name]
        res = {"plant": None, "posts": [], "problems": []}
        if not plants:
            res["problems"].append("no plant spot")
            out[name] = res
            continue
        pz = plants[0]
        r0, r1, c0, c1 = ras.idx(pz["rect"])
        sr0, sr1, sc0, sc1 = ras.idx(sz["rect"])
        if not (sr0 <= r0 and r1 <= sr1 and sc0 <= c0 and c1 <= sc1):
            res["problems"].append("plant spot is not inside the site")
        if not ras.walk[r0:r1, c0:c1].all():
            res["problems"].append("plant spot is not all walkable floor")
        pr, pc = (r0 + r1) / 2, (c0 + c1) / 2
        target = np.array([[pr, pc, ras.top[int(pr), int(pc)] + 30.0]])
        res["plant"] = (pr, pc)
        for q in posts:
            q0, q1, k0, k1 = ras.idx(q["rect"])
            m = np.zeros_like(ras.walk); m[q0:q1, k0:k1] = True
            on = bool((m & ras.walk).any())
            eyes = ras.eye_points(m & ras.walk, step=1)
            sees = bool(len(eyes)) and bool(ras.sight_pairs(eyes, target).any())
            inside = sr0 <= q0 and q1 <= sr1 and sc0 <= k0 and k1 <= sc1
            res["posts"].append({"label": q.get("label", q["id"]), "at": ((q0 + q1) / 2, (k0 + k1) / 2),
                                 "walkable": on, "sees_plant": sees, "outside_site": not inside})
        good = [p for p in res["posts"] if p["walkable"] and p["sees_plant"]]
        for j, p in enumerate(res["posts"]):
            if not p["walkable"]:
                res["problems"].append(f"post-plant {j + 1} does not stand on clear floor (cover on it?)")
            elif not p["sees_plant"]:
                res["problems"].append(f"post-plant {j + 1} cannot see the plant spot (a marker that lies)")
        if len(good) < S.MIN_POST_PLANT:
            res["problems"].append(f"{len(good)} post-plant position(s) that see the plant (need {S.MIN_POST_PLANT})")
        if not any(p["outside_site"] for p in good):
            res["problems"].append("no post-plant position outside the site")
        if len(good) >= 2:
            far = max(math.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1]) for a in good for b in good) * CELL / 100
            if far < S.POST_PLANT_SPREAD_M:
                res["problems"].append(f"post-plant positions only {far:.0f} m apart (need {S.POST_PLANT_SPREAD_M:.0f})")
        out[name] = res
    return out


def layout_rules(spec, safety=None):
    """design-rules §11 (v4): levels, raised site positions, width contrast, entrance variety, callouts,
    plant spots. Returns (errors, warnings, report)."""
    errors, warnings = [], []
    if not any(z.get("kind") == "spawn_atk" for z in spec.get("zones", [])):
        return errors, warnings, None
    ras = safety["raster"] if safety else Raster(spec)
    rep = {"levels": floor_levels(spec), "widths": width_shares(spec, ras), "raised": site_raised(spec, ras),
           "callouts": callout_stats(spec), "plants": plant_checks(spec, ras)}
    if len(rep["levels"]) < S.MIN_LEVELS:
        errors.append(f"levels: one floor level only ({rep['levels'][0] / 100:g} m); a map needs at least "
                      f"{S.MIN_LEVELS} levels at least {S.LEVEL_MIN_DZ / 100:g} m apart")
    for site, r in rep["raised"].items():
        if not r["raised"]:
            errors.append(f"raised position: {site} has no position {S.LEVEL_MIN_DZ / 100:g} m+ above its floor "
                          f"(inside or within {S.RAISED_BAND_M:g} m) that can see the site")
    w = rep["widths"]
    if w and w["narrow"] < S.MIN_NARROW_SHARE:
        errors.append(f"width contrast: only {w['narrow']:.0%} of corridor floor is {S.NARROW_M:g} m wide or less "
                      f"(need {S.MIN_NARROW_SHARE:.0%})")
    if w and w["open"] < S.MIN_OPEN_SHARE:
        errors.append(f"width contrast: only {w['open']:.0%} of corridor floor is {S.OPEN_M:g} m wide or more "
                      f"(need {S.MIN_OPEN_SHARE:.0%})")
    ents = (safety or {}).get("entrances") or site_entrances(spec, ras) or {}
    rich = [s for s, es in ents.items()
            if sum(e["attacker"] for e in es) >= 3 or any(e["attacker"] and e.get("vertical") for e in es)]
    rep["rich_sites"] = rich
    if ents and not rich:
        errors.append("entrance variety: no site has a third attacker entrance or a vertical one "
                      "(at least one site per map needs one)")
    c = rep["callouts"]
    if c["long"]:
        errors.append(f"callouts: {c['long']} of {c['n']} are three words or more ({', '.join(c['long_names'])})")
    if c["n"] and c["one"] / c["n"] < S.MIN_ONE_WORD_SHARE:
        errors.append(f"callouts: only {c['one']} of {c['n']} are one word (need {S.MIN_ONE_WORD_SHARE:.0%})")
    for site, r in rep["plants"].items():
        for prob in r["problems"]:
            errors.append(f"plant: {site}: {prob}")
    return errors, warnings, rep
