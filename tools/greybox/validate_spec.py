"""Validate a map spec and compute metrics.

Usage:
    python tools/greybox/validate_spec.py [path/to/spec.json] [--no-write]

Prints errors, warnings, and a route timing table, and writes metrics.md next to
the spec (unless --no-write). Exit code 1 if there are errors.
"""
import argparse
import sys
from collections import Counter
from datetime import date

import numpy as np

import analysis as A
import specio as S


def _is_num_list(v, n):
    return isinstance(v, list) and len(v) == n and all(isinstance(x, (int, float)) for x in v)


def _rect_array(spec, types):
    rows = [b["rect"] + b["z"] for b in spec.get("blocks", [])
            if b.get("type") in types and _is_num_list(b.get("rect"), 4) and _is_num_list(b.get("z"), 2)]
    return np.array(rows, dtype=float).reshape(-1, 6)


def _ramp_height(b, x, y):
    x1, y1, x2, y2 = b["rect"]
    z0, z1 = b["z"]
    d = b.get("rise", "+x")
    t = {"+x": (x - x1) / (x2 - x1), "-x": (x2 - x) / (x2 - x1),
         "+y": (y - y1) / (y2 - y1), "-y": (y2 - y) / (y2 - y1)}[d]
    return z0 + max(0.0, min(1.0, t)) * (z1 - z0)


def route_walk_problems(spec, pts, step=25.0):
    """Sample a route every `step` cm. Every sample must stand on a walkable surface and not
    inside a wall/cover block; climbing more than 60 cm between samples needs a ramp."""
    walk = _rect_array(spec, {"floor", "platform"})
    block = _rect_array(spec, S.BLOCKING_TYPES)
    block = block[(block[:, 5] - block[:, 4]) > 50] if len(block) else block   # <= 50 cm can be stepped over
    ramps = [b for b in spec.get("blocks", []) if b.get("type") == "ramp"]
    if not len(walk) and not ramps:
        return []
    samples = []
    p3 = [S.point3(p) for p in pts]
    for a, b in zip(p3, p3[1:]):
        n = max(1, int(np.hypot(b[0] - a[0], b[1] - a[1]) // step))
        for i in range(n):
            f = i / n
            samples.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    samples.append(p3[-1][:2])
    P = np.array(samples)
    problems, prev_h, blocked_at, void_at = [], None, None, None
    for k, (x, y) in enumerate(P):
        h = None
        for rb in ramps:
            x1, y1, x2, y2 = rb["rect"]
            if x1 <= x <= x2 and y1 <= y <= y2:
                h = _ramp_height(rb, x, y)
                break
        if h is None and len(walk):
            m = (walk[:, 0] <= x) & (x <= walk[:, 2]) & (walk[:, 1] <= y) & (y <= walk[:, 3])
            if m.any():
                h = walk[m, 5].max()
        if len(block):
            inside = (block[:, 0] < x) & (x < block[:, 2]) & (block[:, 1] < y) & (y < block[:, 3])
            if inside.any() and blocked_at is None:
                blocked_at = (x, y)
        if h is None and void_at is None:
            void_at = (x, y)
        if h is not None and prev_h is not None and h - prev_h > 60:
            problems.append(f"climbs {h - prev_h:.0f} cm without a ramp near ({x:.0f}, {y:.0f})")
        prev_h = h if h is not None else prev_h
    if blocked_at:
        problems.append(f"passes through a wall/cover near ({blocked_at[0]:.0f}, {blocked_at[1]:.0f})")
    if void_at:
        problems.append(f"leaves the walkable floor near ({void_at[0]:.0f}, {void_at[1]:.0f})")
    return problems


def validate(spec):
    errors, warnings = [], []
    speed = S.run_speed(spec)
    warnings += [f"mapgen: {w}" for w in spec.get("mapgen_warnings", [])]

    for key in ("id", "name", "blocks"):
        if key not in spec:
            errors.append(f"missing top-level field '{key}'")

    ids = Counter()
    for kind in ("blocks", "zones"):
        for item in spec.get(kind, []):
            ids[item.get("id")] += 1
    for r in spec.get("routes", []):
        ids[r.get("id")] += 1
    for i, n in ids.items():
        if i is None:
            errors.append("an item is missing 'id'")
        elif n > 1:
            errors.append(f"duplicate id '{i}' ({n}x)")

    def check_box(item, where):
        ok = True
        if not _is_num_list(item.get("rect"), 4):
            errors.append(f"{where}: 'rect' must be [x1, y1, x2, y2]")
            ok = False
        else:
            x1, y1, x2, y2 = item["rect"]
            if not (x1 < x2 and y1 < y2):
                errors.append(f"{where}: rect needs x1<x2 and y1<y2, got {item['rect']}")
                ok = False
            elif any(v % S.GRID for v in item["rect"]) and not item.get("test") and item.get("type") != "outline":
                warnings.append(f"{where}: rect {item['rect']} is off the {S.GRID} cm grid")
        if not _is_num_list(item.get("z"), 2):
            errors.append(f"{where}: 'z' must be [bottom, top]")
            ok = False
        elif item["z"][0] >= item["z"][1]:
            errors.append(f"{where}: z bottom must be < top, got {item['z']}")
            ok = False
        return ok

    for b in spec.get("blocks", []):
        where = f"block '{b.get('id')}'"
        t = b.get("type")
        if t not in S.BLOCK_TYPES:
            errors.append(f"{where}: unknown type '{t}' (use {sorted(S.BLOCK_TYPES)})")
            continue
        if not check_box(b, where):
            continue
        h = b["z"][1] - b["z"][0]
        test = b.get("test", False)
        if t == "ramp":
            if b.get("rise") not in S.RISE_DIRS:
                errors.append(f"{where}: ramp needs 'rise' in {sorted(S.RISE_DIRS)}")
                continue
            ang = S.ramp_angle_deg(b)
            if ang > S.MAX_RAMP_DEG and not test:
                warnings.append(f"{where}: ramp angle {ang:.1f} deg > max {S.MAX_RAMP_DEG}")
        elif "rise" in b:
            warnings.append(f"{where}: 'rise' only applies to ramps")
        if t == "cover" and not test:
            if not any(abs(h - c) <= S.COVER_TOLERANCE for c in S.COVER_HEIGHTS):
                warnings.append(f"{where}: cover height {h} not in standard {S.COVER_HEIGHTS}")
        if t == "wall" and h < S.MIN_WALL_HEIGHT and not test:
            warnings.append(f"{where}: wall height {h} < {S.MIN_WALL_HEIGHT} (jump-peekable?)")

    for z in spec.get("zones", []):
        where = f"zone '{z.get('id')}'"
        if z.get("kind") not in S.ZONE_KINDS:
            errors.append(f"{where}: unknown kind '{z.get('kind')}' (use {sorted(S.ZONE_KINDS)})")
        check_box(z, where)

    route_rows = []
    for r in spec.get("routes", []):
        where = f"route '{r.get('id')}'"
        if r.get("team", "neutral") not in S.TEAMS:
            errors.append(f"{where}: unknown team '{r.get('team')}'")
        pts = r.get("points", [])
        if len(pts) < 2 or not all(isinstance(p, list) and len(p) in (2, 3) for p in pts):
            errors.append(f"{where}: needs >= 2 points of [x, y] or [x, y, z]")
            continue
        length = S.route_length(pts)
        t = length / speed
        status = "-"
        tgt = r.get("target_s")
        if tgt is not None:
            if not _is_num_list(tgt, 2):
                errors.append(f"{where}: target_s must be [min, max]")
            elif t < tgt[0]:
                status = "UNDER"
            elif t > tgt[1]:
                status = "OVER"
            else:
                status = "OK"
            if status in ("UNDER", "OVER"):
                warnings.append(f"{where}: {t:.1f}s is {status} target {tgt[0]}-{tgt[1]}s")
        route_rows.append((r.get("id"), r.get("team", "neutral"), length, t, tgt, status))
        for problem in route_walk_problems(spec, pts):
            errors.append(f"{where}: {problem}")

    if spec.get("player_start") is not None and not (
        isinstance(spec["player_start"], list) and len(spec["player_start"]) == 3
    ):
        errors.append("player_start must be [x, y, z]")

    safety = None
    if not errors:
        safety = A.spawn_safety(spec)
        e2, w2 = A.safety_problems(safety)
        errors += e2
        warnings += w2
        if safety is not None:
            e3, w3, rep = A.layout_rules(spec, safety)
            errors += e3
            warnings += w3
            safety["layout"] = rep

    return errors, warnings, route_rows, safety


def write_checks_png(safety, out):
    """renders/checks.png: walkable area, spawn-to-spawn sightlines (red) and the shortest
    spawn-to-site walks (orange = defenders, blue = attackers) with their times."""
    from PIL import Image, ImageDraw, ImageFont
    ras = safety["raster"]
    k = 4
    img = np.where(ras.walk, 240, 58).astype(np.uint8)
    im = Image.fromarray(img).convert("RGB").resize((ras.cols * k, ras.rows * k), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for z in safety.get("site_zones", []):
        r0, r1, c0, c1 = ras.idx(z["rect"])
        d.rectangle([c0 * k, r0 * k, c1 * k - 1, r1 * k - 1], outline=(120, 120, 120), width=3)
    lines = safety["spawn_lines"]
    for a, b in lines[:: max(1, len(lines) // 60)]:
        d.line([(a[1] * k, a[0] * k), (b[1] * k, b[0] * k)], fill=(220, 30, 30), width=2)
    for st in safety["site_times"]:
        col = (240, 120, 20) if st["team"] == "def" else (40, 110, 220)
        pts = [((c + 0.5) * k, (r + 0.5) * k) for r, c in st["path"]]
        if len(pts) > 1:
            d.line(pts, fill=col, width=3)
            d.text((pts[-1][0] + 4, pts[-1][1] + (4 if st["team"] == "def" else -14)),
                   f"{st['team']} {st['seconds']:.1f}s", fill=col)
    # plant spots (black X in a white square) and post-plant positions (green discs, line to the plant)
    lay = safety.get("layout") or {}
    for site, r in (lay.get("plants") or {}).items():
        if not r.get("plant"):
            continue
        pr, pc = r["plant"]
        for q in r["posts"]:
            qr, qc = q["at"]
            col = (30, 150, 70) if q["sees_plant"] and q["walkable"] else (220, 30, 30)
            d.line([(qc * k, qr * k), (pc * k, pr * k)], fill=col, width=2)
            d.ellipse([qc * k - 8, qr * k - 8, qc * k + 8, qr * k + 8], fill=col, outline=(255, 255, 255), width=2)
        d.rectangle([pc * k - 9, pr * k - 9, pc * k + 9, pr * k + 9], fill=(255, 255, 255), outline=(17, 17, 17), width=2)
        d.line([(pc * k - 6, pr * k - 6), (pc * k + 6, pr * k + 6)], fill=(17, 17, 17), width=3)
        d.line([(pc * k - 6, pr * k + 6), (pc * k + 6, pr * k - 6)], fill=(17, 17, 17), width=3)
    # site entrances: numbered blue disc = attacker entrance, orange square = defenders' door
    try:
        font = ImageFont.load_default(size=16)
    except TypeError:                                   # Pillow < 10.1
        font = ImageFont.load_default()
    for site, ents in safety.get("entrances", {}).items():
        n = 0
        for e in ents:
            r = (e["at"][0] - ras.x0) / A.CELL * k
            c = (ras.y1 - e["at"][1]) / A.CELL * k
            if e["attacker"]:
                n += 1
                d.ellipse([c - 13, r - 13, c + 13, r + 13], fill=(40, 110, 220),
                          outline=(17, 17, 17) if e.get("vertical") else (255, 255, 255), width=3 if e.get("vertical") else 2)
                d.text((c, r), str(n), fill=(255, 255, 255), font=font, anchor="mm")
            else:
                d.rectangle([c - 7, r - 7, c + 7, r + 7], fill=(240, 120, 20), outline=(255, 255, 255), width=2)
    im.save(out)


def safety_markdown(safety):
    if safety is None:
        return []
    n = len(safety["spawn_lines"])
    out = ["", "## Spawn safety", "",
           f"- Spawn-to-spawn sightlines: **{n}** of {safety['spawn_pairs']} eye-height sample pairs "
           f"({'FAIL' if n else 'none, OK'})",
           f"- Attacker spawn sees into: {', '.join(safety['atk_sees_site']) or 'no site (OK)'}",
           "", "| From | To | Shortest walk (s) | Minimum (s) | Status |", "|---|---|---|---|---|"]
    for st in safety["site_times"]:
        lim = S.MIN_DEF_SPAWN_TO_SITE_S if st["team"] == "def" else S.MIN_ATK_SPAWN_TO_SITE_S
        sec = st["seconds"]
        ok = sec is not None and sec >= lim
        out.append(f"| {st['team']} spawn | {st['site']} | {sec:.1f} | {lim:.1f} | {'OK' if ok else 'FAIL'} |"
                   if sec is not None else f"| {st['team']} spawn | {st['site']} | unreachable | {lim:.1f} | FAIL |")
    ents = safety.get("entrances") or {}
    if ents:
        out += ["", "## Site entrances", "",
                f"Attacker entrances need: at least {S.MIN_ATTACK_ENTRANCES} per site, openings "
                f"{S.ENTRANCE_GROUP_M:.0f} m or more apart, reached within {S.ATTACK_ENTRANCE_MAX_S:.0f} s and no more "
                f"than {S.ATTACK_ENTRANCE_MAX_LEAD_S:.0f} s after the defenders. Walks are measured with the other "
                "sites closed.", "",
                "| Site | Entrance (nearest callout) | Width (m) | Attackers (s) | Defenders (s) | Counts as |",
                "|---|---|---|---|---|---|"]
        for site, es in ents.items():
            for e in es:
                fa = f"{e['atk_s']:.1f}" if e["atk_s"] is not None else "-"
                fd = f"{e['def_s']:.1f}" if e["def_s"] is not None else "-"
                kind = ("attacker entrance" + (" (vertical)" if e.get("vertical") else "")) if e["attacker"] else "defenders’ door"
                out.append(f"| {site} | {e['near']} | {e['width_m']:.0f} | {fa} | {fd} | {kind} |")
    lay = safety.get("layout")
    if lay:
        w = lay["widths"] or {"narrow": 0, "open": 0}
        c = lay["callouts"]
        out += ["", "## Layout rules (design-rules §11)", "",
                f"- Floor levels: {len(lay['levels'])} ({', '.join(f'{z / 100:g} m' for z in lay['levels'])})",
                f"- Corridor width: {w['narrow']:.0%} narrow (≤ {S.NARROW_M:g} m), {w['open']:.0%} open (≥ {S.OPEN_M:g} m)",
                f"- Sites with a third or vertical attacker entrance: {', '.join(lay.get('rich_sites') or []) or 'none'}",
                f"- Callouts: {c['n']}, of which {c['one']} one-word and {c['long']} of three words or more", "",
                "| Site | Raised position | Height above site | Plant spot | Post-plant positions that see it |",
                "|---|---|---|---|---|"]
        for site, r in lay["raised"].items():
            pl = lay["plants"].get(site, {})
            good = [p for p in pl.get("posts", []) if p["walkable"] and p["sees_plant"]]
            out.append(f"| {site} | {'yes' if r['raised'] else 'no'} | {r['max_above_m']:g} m | "
                       f"{'yes' if pl.get('plant') else 'no'} | {len(good)} ({sum(p['outside_site'] for p in good)} outside the site) |")
    return out


def bounds(spec):
    rects = [b["rect"] for b in spec.get("blocks", []) if _is_num_list(b.get("rect"), 4)]
    if not rects:
        return None
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[2] for r in rects), max(r[3] for r in rects))


def metrics_markdown(spec, errors, warnings, rows, safety=None):
    speed = S.run_speed(spec)
    lines = [
        f"# Metrics: {spec.get('name')} (v{spec.get('version', '?')})",
        "",
        f"_Generated by `validate_spec.py` on {date.today().isoformat()}. Do not edit by hand._",
        "",
        f"- Run speed: {speed:.0f} cm/s",
    ]
    bb = bounds(spec)
    if bb:
        w, d = (bb[2] - bb[0]) / 100, (bb[3] - bb[1]) / 100
        lines.append(f"- Footprint: {w:.0f} m (X) x {d:.0f} m (Y)")
    counts = Counter(b.get("type") for b in spec.get("blocks", []))
    lines.append("- Blocks: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    lines.append(f"- Errors: {len(errors)}, warnings: {len(warnings)}")
    lines += ["", "## Route timings", "", "| Route | Team | Length (m) | Time (s) | Target (s) | Status |",
              "|---|---|---|---|---|---|"]
    for rid, team, length, t, tgt, status in rows:
        tgt_s = f"{tgt[0]}-{tgt[1]}" if tgt else "-"
        lines.append(f"| {rid} | {team} | {length / 100:.1f} | {t:.1f} | {tgt_s} | {status} |")
    lines += safety_markdown(safety)
    if warnings or errors:
        lines += ["", "## Issues", ""]
        lines += [f"- ERROR: {e}" for e in errors]
        lines += [f"- warning: {w}" for w in warnings]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="spec.json (default: tools/greybox/active_map.txt)")
    ap.add_argument("--no-write", action="store_true", help="don't write metrics.md")
    args = ap.parse_args()

    path = S.resolve_spec_path(args.spec)
    spec = S.load_spec(path)
    errors, warnings, rows, safety = validate(spec)

    print(f"{spec.get('name')} v{spec.get('version', '?')}  ({path})")
    if safety is not None:
        for st in safety["site_times"]:
            print(f"  spawn->site  {st['team']} -> {st['site']:<10} "
                  f"{st['seconds']:.1f} s" if st["seconds"] is not None else f"  {st['site']} unreachable")
        print(f"  spawn<->spawn sightlines: {len(safety['spawn_lines'])} of {safety['spawn_pairs']} pairs")
        for site, es in safety.get("entrances", {}).items():
            atk = [e for e in es if e["attacker"]]
            print(f"  entrances    {site:<14} attackers {len(atk)}: "
                  + ", ".join(f"{e['near']} {e['atk_s']:.1f}s" for e in atk))
    for e in errors:
        print(f"  ERROR    {e}")
    for w in warnings:
        print(f"  warning  {w}")
    if rows:
        print(f"\n  {'route':<28}{'team':<8}{'len m':>8}{'time s':>8}  {'target':<10}status")
        for rid, team, length, t, tgt, status in rows:
            tgt_s = f"{tgt[0]}-{tgt[1]}" if tgt else "-"
            print(f"  {rid:<28}{team:<8}{length / 100:>8.1f}{t:>8.1f}  {tgt_s:<10}{status}")
    print(f"\n  {len(errors)} error(s), {len(warnings)} warning(s)")

    if not args.no_write:
        out = path.parent / "metrics.md"
        out.write_text(metrics_markdown(spec, errors, warnings, rows, safety), encoding="utf-8")
        print(f"  wrote {out}")
        if safety is not None:
            png = path.parent / "renders" / "checks.png"
            png.parent.mkdir(exist_ok=True)
            write_checks_png(safety, png)
            print(f"  wrote {png}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
