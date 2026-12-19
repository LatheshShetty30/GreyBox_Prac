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

import specio as S


def _is_num_list(v, n):
    return isinstance(v, list) and len(v) == n and all(isinstance(x, (int, float)) for x in v)


def validate(spec):
    errors, warnings = [], []
    speed = S.run_speed(spec)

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
            elif any(v % S.GRID for v in item["rect"]) and not item.get("test"):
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

    if spec.get("player_start") is not None and not (
        isinstance(spec["player_start"], list) and len(spec["player_start"]) == 3
    ):
        errors.append("player_start must be [x, y, z]")

    return errors, warnings, route_rows


def bounds(spec):
    rects = [b["rect"] for b in spec.get("blocks", []) if _is_num_list(b.get("rect"), 4)]
    if not rects:
        return None
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[2] for r in rects), max(r[3] for r in rects))


def metrics_markdown(spec, errors, warnings, rows):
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
    errors, warnings, rows = validate(spec)

    print(f"{spec.get('name')} v{spec.get('version', '?')}  ({path})")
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
        out.write_text(metrics_markdown(spec, errors, warnings, rows), encoding="utf-8")
        print(f"  wrote {out}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
