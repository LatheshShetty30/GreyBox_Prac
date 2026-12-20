"""First-person "gameplay" runs: camera paths at eye height along the validator's routes.

Offline half of `run_ue_build.py --3d --pov`. For every attacker route that ends on a site
(atk_to_A_main, atk_to_B, ...), this finds the same shortest walk the validator times, keeps the
camera 75 cm or more off the walls, and samples it at the design run speed (675 cm/s, 24 fps).
UE renders the frames (build_3d.Reel reads <frames>/<id>/pov.json); the driver then draws the HUD
(stopwatch, route, minimap) with draw_hud() and encodes the video.

These are camera runs, not recorded play: no players, weapons or rounds exist in the greyboxes.

    python tools/greybox/pov.py maps/08_greenhouse/spec.json     # prints the runs it would render
"""
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A        # noqa: E402
import specio as S          # noqa: E402

FPS = 24
FOV = 90.0                  # horizontal degrees, a common shooter default
EYE_CM = 160.0              # camera above the floor (UE template character: capsule 96 + eye 64)
LOOK_AHEAD_CM = 300.0       # the view turns toward the path point this far ahead...
YAW_SMOOTH = 0.22           # ...eased per frame, so corners turn smoothly
CLEAR_CELLS = 1             # walls are grown by this many 50 cm cells (camera >= 75 cm from a wall)
READY_S = 1.0               # hold in the spawn before each run
ARRIVE_S = 1.6              # hold on site after each run, turning to face the plant spot
LIGHT_BOOST = {"GB_SkyLight": 2.0, "GB_Fill": 1.6}   # eye level sees mostly shadowed walls
SITE_ROUTE = re.compile(r"^atk_to_([A-Z])(_main)?$")


def _eroded(ras, n):
    """Copy of the raster with walls grown by n cells (8-neighbour), for camera clearance."""
    w = ras.walk.copy()
    for _ in range(n):
        g = w.copy()
        g[1:, :] &= w[:-1, :]; g[:-1, :] &= w[1:, :]
        g[:, 1:] &= w[:, :-1]; g[:, :-1] &= w[:, 1:]
        g[1:, 1:] &= w[:-1, :-1]; g[:-1, :-1] &= w[1:, 1:]
        g[1:, :-1] &= w[:-1, 1:]; g[:-1, 1:] &= w[1:, :-1]
        w = g
    out = A.Raster.__new__(A.Raster)
    out.__dict__.update(ras.__dict__)
    out.walk = w
    return out


def _length(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def _resample(pts, step):
    """Points every `step` cm along the polyline (first and last kept)."""
    out = [tuple(pts[0])]
    carry = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg == 0:
            continue
        d = step - carry
        while d <= seg:
            t = d / seg
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            d += step
        carry = seg - (d - step)
    if math.hypot(out[-1][0] - pts[-1][0], out[-1][1] - pts[-1][1]) > 1:
        out.append(tuple(pts[-1]))
    return out


def _floor_z(ras, x, y):
    r = int((x - ras.x0) // A.CELL)
    c = int((ras.y1 - y) // A.CELL)
    r = min(max(r, 0), ras.rows - 1)
    c = min(max(c, 0), ras.cols - 1)
    z = ras.top[r, c]
    return 0.0 if z >= A.VOID else float(z)


def runs(spec, ras=None):
    """One dict per site run: label, validator seconds, target, polyline, and per-sample x/y/z/yaw/pitch."""
    ras = ras or A.Raster(spec)
    cam = _eroded(ras, CLEAR_CELLS)
    out = []
    routes = [r for r in spec["routes"] if r["team"] == "atk" and SITE_ROUTE.match(r["id"])]
    routes.sort(key=lambda r: SITE_ROUTE.match(r["id"]).group(1))
    for r in routes:
        letter = SITE_ROUTE.match(r["id"]).group(1)
        base, problem = A.route_polyline(ras, r["points"])
        if base is None:
            print(f"  {spec['id']} {r['id']}: skipped ({problem})")
            continue
        validator_s = _length(base) / spec.get("run_speed", S.RUN_SPEED if hasattr(S, "RUN_SPEED") else 675)
        poly, problem = A.route_polyline(cam, r["points"])
        if poly is None:                        # a doorway too narrow for the clearance: walk the plain path
            poly = base
        speed = spec.get("run_speed", 675)
        pts = _resample(poly, speed / FPS)
        z = np.array([_floor_z(ras, x, y) for x, y in pts])
        k = 7                                   # ~2 m moving average: ramps and 50 cm steps read smoothly
        zp = np.pad(z, k, mode="edge")
        z = np.convolve(zp, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
        ahead = max(1, int(LOOK_AHEAD_CM / (speed / FPS)))
        yaws, pitches = [], []
        yaw = None
        for i, (x, y) in enumerate(pts):
            j = min(i + ahead, len(pts) - 1)
            if j == i:
                tx, ty = pts[i][0] + (pts[i][0] - pts[i - 1][0]), pts[i][1] + (pts[i][1] - pts[i - 1][1])
            else:
                tx, ty = pts[j]
            want = math.degrees(math.atan2(ty - y, tx - x))
            if yaw is None:
                yaw = want
            else:
                d = (want - yaw + 180) % 360 - 180
                yaw += d * YAW_SMOOTH
            dz = z[j] - z[i]
            dist = max(1.0, math.hypot(tx - x, ty - y))
            yaws.append(yaw)
            pitches.append(-4.0 + 0.6 * math.degrees(math.atan2(dz, dist)))
        out.append({"route": r["id"], "site": letter, "label": f"Attacker spawn  \u2192  {letter} site",
                    "validator_s": round(validator_s, 1), "target_s": r.get("target_s"),
                    "run_s": round((len(pts) - 1) / FPS, 1), "poly": [list(p) for p in poly],
                    "x": [p[0] for p in pts], "y": [p[1] for p in pts], "z": [float(v) for v in z],
                    "yaw": yaws, "pitch": pitches})
    return out


def plan(spec, ras=None):
    """pov.json for build_3d.Reel: frames [x, y, z, pitch, yaw] plus a HUD row per frame
    [run index, state (0 ready / 1 running / 2 arrived), elapsed s, x, y, yaw]."""
    ras = ras or A.Raster(spec)
    rs = runs(spec, ras)
    frames, hud = [], []
    for ri, r in enumerate(rs):
        n = len(r["x"])
        first = (r["x"][0], r["y"][0], r["z"][0] + EYE_CM, r["pitch"][0], r["yaw"][0])
        for _ in range(int(READY_S * FPS)):
            frames.append(first)
            hud.append([ri, 0, 0.0, r["x"][0], r["y"][0], r["yaw"][0]])
        for i in range(n):
            frames.append((r["x"][i], r["y"][i], r["z"][i] + EYE_CM, r["pitch"][i], r["yaw"][i]))
            hud.append([ri, 1, i / FPS, r["x"][i], r["y"][i], r["yaw"][i]])
        # arrive: ease the view round to the site's plant spot (or its centre)
        site = next((z for z in spec["zones"] if z.get("kind") == "site" and z.get("letter") == r["site"]), None)
        plant = next((z for z in spec["zones"] if z.get("kind") == "plant" and site and
                      site["rect"][0] <= (z["rect"][0] + z["rect"][2]) / 2 <= site["rect"][2] and
                      site["rect"][1] <= (z["rect"][1] + z["rect"][3]) / 2 <= site["rect"][3]), site)
        x, y, z_, p0, y0 = frames[-1]
        y1, p1 = y0, p0
        if plant:
            tx, ty = (plant["rect"][0] + plant["rect"][2]) / 2, (plant["rect"][1] + plant["rect"][3]) / 2
            if math.hypot(tx - x, ty - y) > 150:
                y1 = y0 + ((math.degrees(math.atan2(ty - y, tx - x)) - y0 + 180) % 360 - 180)
                tz = plant["z"][0] if "z" in plant else z_ - EYE_CM
                p1 = max(-35.0, math.degrees(math.atan2(tz - z_, math.hypot(tx - x, ty - y))))
        m = int(ARRIVE_S * FPS)
        for k in range(m):
            t = min(1.0, (k + 1) / (0.6 * m))
            t = t * t * (3 - 2 * t)
            yw, pt = y0 + (y1 - y0) * t, p0 + (p1 - p0) * t
            frames.append((x, y, z_, pt, yw))
            hud.append([ri, 2, (n - 1) / FPS, r["x"][-1], r["y"][-1], yw])
    return {"id": spec["id"], "fps": FPS, "fov": FOV, "light_boost": LIGHT_BOOST,
            "frames": [[round(v, 1) for v in f] for f in frames], "hud": hud,
            "runs": [{k: v for k, v in r.items() if k not in ("x", "y", "z", "yaw", "pitch")} for r in rs]}


# ------------------------------------------------------------------ HUD (driver side, PIL)
def minimap(spec, ras, box=360):
    """(RGBA image, scale px per cell): walkable floor light, walls dark, sites and spawns tinted,
    drawn like the floor plans (+X down, +Y left)."""
    from PIL import Image
    img = np.zeros((ras.rows, ras.cols, 4), np.uint8)
    img[...] = (40, 40, 40, 215)
    img[ras.floor] = (205, 205, 200, 230)
    tints = {"site": (226, 160, 130, 235), "spawn_atk": (240, 190, 80, 235), "spawn_def": (110, 160, 230, 235)}
    for z in spec["zones"]:
        if z.get("kind") in tints:
            r0, r1, c0, c1 = ras.idx(z["rect"])
            sub = img[r0:r1, c0:c1]
            m = ras.floor[r0:r1, c0:c1]
            sub[m] = tints[z["kind"]]
    k = box / max(ras.rows, ras.cols)
    im = Image.fromarray(img, "RGBA").resize((max(1, int(ras.cols * k)), max(1, int(ras.rows * k))), Image.NEAREST)
    return im, k


def to_px(ras, k, x, y):
    return ((ras.y1 - y) / A.CELL * k, (x - ras.x0) / A.CELL * k)


def draw_hud(img, spec, ras, mm, plan_, i, fonts):
    """Draw the HUD for frame i onto a 1920x1080 RGB frame and return it."""
    from PIL import Image, ImageDraw
    mm_img, k = mm
    w, h = img.size
    ri, state, t, x, y, yaw = plan_["hud"][i]
    run = plan_["runs"][ri]
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    f_big, f_mid, f_small, f_title = fonts
    # top-left: map + route
    d.rounded_rectangle([40, 36, 40 + max(d.textlength(spec["name"].upper(), font=f_title),
                                         d.textlength(run["label"], font=f_mid)) + 56, 36 + 122],
                        radius=12, fill=(20, 20, 20, 170))
    d.text((68, 42), spec["name"].upper(), font=f_title, fill=(255, 255, 255, 255))
    d.text((70, 108), run["label"], font=f_mid, fill=(235, 235, 235, 255))
    # top-centre: stopwatch
    sw = f"{t:4.1f} s" if state else "0.0 s"
    tw = d.textlength(sw, font=f_big)
    col = (255, 255, 255, 255) if state < 2 else (140, 230, 150, 255)
    d.rounded_rectangle([w / 2 - tw / 2 - 30, 36, w / 2 + tw / 2 + 30, 36 + 104], radius=12, fill=(20, 20, 20, 170))
    d.text((w / 2 - tw / 2, 34), sw, font=f_big, fill=col)
    tgt = run.get("target_s")
    sub = f"validator {run['validator_s']:.1f} s" + (f"  \u00b7  target {tgt[0]}\u2013{tgt[1]} s" if tgt else "")
    sw2 = d.textlength(sub, font=f_small)
    d.text((w / 2 - sw2 / 2, 146), sub, font=f_small, fill=(255, 255, 255, 230))
    if state == 0:
        msg = "READY"
    elif state == 2:
        msg = f"ON {run['site']} SITE  \u00b7  {t:.1f} s"
    else:
        msg = ""
    if msg:
        mw = d.textlength(msg, font=f_mid)
        d.rounded_rectangle([w / 2 - mw / 2 - 28, h / 2 + 90, w / 2 + mw / 2 + 28, h / 2 + 150], radius=10,
                            fill=(20, 20, 20, 175))
        d.text((w / 2 - mw / 2, h / 2 + 94), msg, font=f_mid, fill=col)
    # centre dot
    d.ellipse([w / 2 - 3, h / 2 - 3, w / 2 + 3, h / 2 + 3], fill=(255, 255, 255, 230), outline=(0, 0, 0, 160))
    # minimap, top-right
    mx0, my0 = w - 40 - mm_img.width, 36
    over.alpha_composite(mm_img, (int(mx0), my0))
    pts = [to_px(ras, k, px, py) for px, py in run["poly"]]
    d.line([(mx0 + a, my0 + b) for a, b in pts], fill=(30, 110, 220, 255), width=3)
    px, py = to_px(ras, k, x, y)
    px, py = mx0 + px, my0 + py
    a = math.radians(yaw)
    dx, dy = -math.sin(a), math.cos(a)               # world (cos, sin) -> image (-dy_world, dx_world)
    tip = (px + dx * 16, py + dy * 16)
    left = (px - dx * 7 - dy * 8, py - dy * 7 + dx * 8)
    right = (px - dx * 7 + dy * 8, py - dy * 7 - dx * 8)
    d.polygon([tip, left, right], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255))
    # credit
    credit = "AI Greybox Lab  \u00b7  first-person run at 675 cm/s along the validator's route  \u00b7  Unreal Engine 5.6"
    d.text((w - 40 - d.textlength(credit, font=f_small), h - 46), credit, font=f_small, fill=(255, 255, 255, 200))
    return Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")


if __name__ == "__main__":
    p = S.resolve_spec_path(sys.argv[1] if len(sys.argv) > 1 else None)
    spec = S.load_spec(p)
    pl = plan(spec)
    for r in pl["runs"]:
        print(f"{spec['id']} {r['route']}: validator {r['validator_s']} s, camera run {r['run_s']} s, target {r['target_s']}")
    print(f"{len(pl['frames'])} frames = {len(pl['frames']) / FPS:.1f} s")
