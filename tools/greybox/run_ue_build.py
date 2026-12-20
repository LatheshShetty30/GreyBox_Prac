"""One command, start to finish: compile, validate, render, build in UE5, capture, verify.

    python tools/greybox/run_ue_build.py                      # everything, all 11 maps
    python tools/greybox/run_ue_build.py 03_observatory       # just these maps
    python tools/greybox/run_ue_build.py --capture-only       # skip the UE build, re-export PNGs
    python tools/greybox/run_ue_build.py --offline-only       # mapgen + validate + floor plans, no UE
    python tools/greybox/run_ue_build.py --verify-only        # just check the existing ue_topdown.png files
    python tools/greybox/run_ue_build.py --3d                 # lit, walkable 3D levels L_<id>_3D with crate props
    python tools/greybox/run_ue_build.py --3d --reel          # + a captioned showreel video per map (levels must exist)
    python tools/greybox/run_ue_build.py --3d --pov           # first-person runs spawn -> each site, with HUD

What it does:
  1. offline: mapgen.py -> validate_spec.py (stops on errors) -> render_floorplan.py
  2. launches UnrealEditor.exe on Unreal/GreyboxLab with GB_BOOT set; the project's
     Content/Python/init_unreal.py hook then runs build_all_maps.py --quit (build each level,
     save, wait for shaders, capture, close)
  3. checks every renders/ue_topdown.png against its spec:
       - the dark (wall) areas must line up with the spec's walls (IoU >= 0.80);
       - if a flipped or rotated copy lines up better, it reports an ORIENTATION bug;
       - a blank or grey capture (shaders not ready) is retried once with --capture-only;
       - the floor and wall greys are compared with the palette (#f7f7f7 / #3a3a3a).
  4. writes renders/ue_check.png per map (expected vs captured) and a contact sheet of all
     captures at portfolio/images/ue_contact_sheet.png.

--3d builds the 3D versions instead (build_3d.py) and leaves the floor-plan levels alone:
  1. makes the crate / wedge props in Blender (blender_props.py) if the FBX files are missing or older
     than the script, 2. launches UE with build_all_maps.py --3d (import props, build, height probes,
     captures), 3. checks every ue_3d_hero.png / ue_3d_top.png is fresh and not blank and that every
     height probe matched, 4. writes portfolio/images/ue_3d_contact_sheet.png.

The UE editor must be CLOSED for the project first (two editors on one project fight over
files). The script refuses to start if UnrealEditor.exe already has it open.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # pov.py, analysis.py

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools", "greybox")
UPROJECT = os.path.join(ROOT, "Unreal", "GreyboxLab", "GreyboxLab.uproject")
LAUNCHER_DAT = r"C:\ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat"
# UE runs Content/Python/init_unreal.py every time the editor starts. Ours does nothing unless
# GB_BOOT is set, which only this driver does. (-ExecutePythonScript can't be used: UE quits
# the editor as soon as that script returns, before any tick-based work or shader compiling.)
INIT_UNREAL = os.path.join(ROOT, "Unreal", "GreyboxLab", "Content", "Python", "init_unreal.py")
INIT_UNREAL_SRC = '''"""Greybox Lab automation hook (installed by tools/greybox/run_ue_build.py).
Does nothing in a normal editor session: it only acts when GB_BOOT names a boot script,
which run_ue_build.py sets for the editor it launches."""
import os
import runpy

_boot = os.environ.get("GB_BOOT")
if _boot and os.path.exists(_boot):
    runpy.run_path(_boot, run_name="__main__")
'''

IOU_PASS = 0.80
DARK_MAX = 90            # captured pixel < this counts as wall/outline (dash #777 and cover #9c9c9c stay light)
DOWNSAMPLE = 8
FLOOR_EXPECT, WALL_EXPECT = 0xF7, 0x3A
TONE_TOL = 14
BLENDER_CANDIDATES = [r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
                      r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe",
                      r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"]
PROPS = ["SM_GB_Crate_100", "SM_GB_Crate_160", "SM_GB_Crate_200", "SM_GB_Wedge"]


def say(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ offline steps
def run_py(args):
    return subprocess.run([sys.executable, *args], cwd=ROOT).returncode


def floorplan_specs(only):
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "maps", "[0-9][0-9]_*", "spec.json"))):
        with open(p, encoding="utf-8") as f:
            spec = json.load(f)
        if "camera" in spec and (not only or spec["id"] in only):
            out.append((spec["id"], p, spec))
    return out


def offline(only):
    say("== 1/4 offline: mapgen, validate, floor plans")
    designs = sorted(glob.glob(os.path.join(ROOT, "maps", "[0-9][0-9]_*", "design.py")))
    designs = [d for d in designs if not only or os.path.basename(os.path.dirname(d)) in only]
    for d in designs:
        if run_py([os.path.join(TOOLS, "mapgen.py"), d]) != 0:
            sys.exit(f"mapgen failed for {d}")
    bad = []
    for map_id, p, _ in floorplan_specs(only):
        if run_py([os.path.join(TOOLS, "validate_spec.py"), p]) != 0:
            bad.append(map_id)
    if bad:
        sys.exit(f"validation errors in: {', '.join(bad)}. Fix them before building in UE.")
    for _, p, _ in floorplan_specs(only):
        run_py([os.path.join(TOOLS, "render_floorplan.py"), p])


# ------------------------------------------------------------------ UE launch
def find_editor(explicit=None):
    if explicit:
        return explicit
    with open(UPROJECT, encoding="utf-8") as f:
        assoc = json.load(f).get("EngineAssociation", "5.6")
    candidates = []
    try:
        with open(LAUNCHER_DAT, encoding="utf-8") as f:
            for item in json.load(f).get("InstallationList", []):
                if item.get("AppName") == f"UE_{assoc}":
                    candidates.append(item["InstallLocation"])
    except OSError:
        pass
    candidates.append(rf"C:\Program Files\Epic Games\UE_{assoc}")
    for c in candidates:
        exe = os.path.join(c, "Engine", "Binaries", "Win64", "UnrealEditor.exe")
        if os.path.exists(exe):
            return exe
    sys.exit(f"UnrealEditor.exe for UE {assoc} not found. Pass --editor <path to UnrealEditor.exe>.")


def editor_has_project_open():
    """True if any running UnrealEditor.exe was started on this .uproject."""
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name='UnrealEditor.exe'\" | "
             "Select-Object -ExpandProperty CommandLine"],
            capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return False
    lines = [l for l in out.splitlines() if l.strip()]
    if not lines:
        return False
    proj = os.path.normcase(os.path.normpath(UPROJECT))
    for l in lines:
        if proj in os.path.normcase(l.replace("/", "\\")):
            return True
    # An editor started from the Epic launcher / project browser may not carry the path on its
    # command line, so treat any running editor as a possible owner of the project.
    return True


def launch_ue(editor, map_ids, capture_only, wait_s, timeout_s, three_d=False, extra=(), on_poll=None):
    work = tempfile.mkdtemp(prefix="gb_ue_")
    report = os.path.join(work, "report.json")
    ue_log = os.path.join(work, "ue.log")
    script = os.path.join(TOOLS, "build_all_maps.py")
    args = [*map_ids, f"--wait={wait_s:g}", f"--report={report}", "--quit"]
    if capture_only:
        args.append("--capture-only")
    if three_d:
        args.append("--3d")
    args += list(extra)
    boot = os.path.join(work, "gb_boot.py")
    with open(boot, "w", encoding="utf-8") as f:
        f.write("import runpy, sys\n"
                f"sys.argv = [{script!r}] + {args!r}\n"
                f"runpy.run_path({script!r}, run_name='__main__')\n")
    install_init_hook()
    cmd = [editor, UPROJECT, "-unattended", "-nosplash", "-nopause", "-NoSound", f"-ABSLOG={ue_log}"]
    env = dict(os.environ, GB_BOOT=boot)
    say(f"   launching UE ({'3D, ' if three_d else ''}{'capture only' if capture_only else 'build + capture'}, "
        f"{len(map_ids) or 'all'} map(s)); this opens an editor window and closes it when done")
    t0 = time.time()
    proc = subprocess.Popen(cmd, cwd=ROOT, env=env)
    seen = 0
    try:
        while proc.poll() is None:
            time.sleep(2)
            seen = echo_greybox_lines(ue_log, seen)
            if on_poll:
                on_poll()
            if time.time() - t0 > timeout_s:
                say(f"   UE did not finish within {timeout_s} s; stopping the editor this script started")
                proc.kill()
                break
    finally:
        echo_greybox_lines(ue_log, seen)
    say(f"   UE exited with code {proc.returncode} after {time.time() - t0:.0f} s (log: {ue_log})")
    if not os.path.exists(report):
        return None
    with open(report, encoding="utf-8") as f:
        return json.load(f)


def install_init_hook():
    current = None
    if os.path.exists(INIT_UNREAL):
        with open(INIT_UNREAL, encoding="utf-8") as f:
            current = f.read()
    if current == INIT_UNREAL_SRC:
        return
    if current is not None and "GB_BOOT" not in current:
        sys.exit(f"{INIT_UNREAL} already exists and is not ours; merge the GB_BOOT hook into it by hand.")
    os.makedirs(os.path.dirname(INIT_UNREAL), exist_ok=True)
    with open(INIT_UNREAL, "w", encoding="utf-8") as f:
        f.write(INIT_UNREAL_SRC)
    say(f"   installed UE startup hook: {INIT_UNREAL}")


def echo_greybox_lines(path, seen):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError:
        return seen
    for l in lines[seen:]:
        if "[greybox]" in l:
            say("   UE | " + l.split("[greybox]", 1)[1].strip())
    return len(lines)


# ------------------------------------------------------------------ verification
def expected_masks(spec, shape):
    """Dark (wall + outline) and ground-floor masks on the capture's pixel grid."""
    cam = spec["camera"]
    h, w = shape
    s = cam["ortho_width"] / w                       # cm per pixel, same on both axes
    cx, cy = cam["center"]
    X = cx + (np.arange(h) + 0.5 - h / 2) * s        # screen down  = +X
    Y = cy - (np.arange(w) + 0.5 - w / 2) * s        # screen right = -Y
    dark = np.zeros(shape, bool)
    floor0 = np.zeros(shape, bool)
    covered = np.zeros(shape, bool)
    for b in spec["blocks"]:
        x1, y1, x2, y2 = b["rect"]
        m = ((X >= x1) & (X < x2))[:, None] & ((Y >= y1) & (Y < y2))[None, :]
        if b["type"] in ("wall", "outline"):
            dark |= m
        elif b["type"] == "floor" and b["z"][1] <= 0 and not b.get("style"):
            floor0 |= m
        else:
            covered |= m
    return dark, floor0 & ~dark & ~covered


def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def verify(map_id, spec_path, spec, since=None):
    png = os.path.join(os.path.dirname(spec_path), "renders", "ue_topdown.png")
    res = {"id": map_id, "png": png, "status": "missing", "detail": ""}
    if not os.path.exists(png):
        res["detail"] = "no ue_topdown.png"
        return res
    if since and os.path.getmtime(png) < since - 5:
        res.update(status="stale", detail="ue_topdown.png is older than this run")
        return res
    img = Image.open(png).convert("L")
    want_px = tuple(spec["camera"]["px"])
    if img.size != want_px:
        res["detail"] = f"size {img.size} != {want_px}; "
    small = img.resize((max(1, img.width // DOWNSAMPLE), max(1, img.height // DOWNSAMPLE)), Image.BOX)
    a = np.asarray(small, dtype=np.float32)
    dark_exp, floor_exp = expected_masks(spec, a.shape)
    dark_got = a < DARK_MAX
    if a.std() < 4:
        res.update(status="blank", detail=res["detail"] + f"image is flat (mean {a.mean():.0f}); "
                   "shaders were probably still compiling")
        return res
    def score_all(dg):
        variants = {"as-is": dg, "mirrored left-right": dg[:, ::-1],
                    "mirrored top-bottom": dg[::-1, :], "rotated 180": dg[::-1, ::-1]}
        return {k: iou(v, dark_exp) for k, v in variants.items()}

    scores = score_all(dark_got)
    adaptive = False
    if max(scores.values()) < IOU_PASS:
        # Greys may be off (exposure / tone curve). Retry with a threshold taken from the image.
        lo, hi = np.percentile(a, 2), np.percentile(a, 98)
        dg2 = a < lo + 0.35 * (hi - lo)
        s2 = score_all(dg2)
        if max(s2.values()) >= IOU_PASS:
            scores, dark_got, adaptive = s2, dg2, True
    best = max(scores, key=scores.get)
    if abs(scores["mirrored left-right"] - scores["as-is"]) < 0.02:
        res["detail"] += "(map is left-right symmetric: a mirror bug cannot be seen here) "
    res["iou"] = round(scores["as-is"], 3)
    floor_v = float(np.median(a[floor_exp])) if floor_exp.any() else float("nan")
    wall_v = float(np.median(a[dark_exp & dark_got])) if (dark_exp & dark_got).any() else float("nan")
    res["floor"] = round(floor_v) if floor_v == floor_v else None
    res["wall"] = round(wall_v) if wall_v == wall_v else None
    if best != "as-is" and scores[best] >= IOU_PASS:
        res.update(status="orientation",
                   detail=res["detail"] + f"capture matches the spec only when {best} "
                   f"(IoU {scores[best]:.2f} vs {scores['as-is']:.2f} as-is)")
    elif scores["as-is"] >= IOU_PASS:
        res["status"] = "ok"
        tone = ["layout is right but greys are far off (exposure / tone curve)"] if adaptive else []
        if floor_v == floor_v and abs(floor_v - FLOOR_EXPECT) > TONE_TOL:
            tone.append(f"floor grey {floor_v:.0f} (want {FLOOR_EXPECT})")
        if wall_v == wall_v and abs(wall_v - WALL_EXPECT) > TONE_TOL:
            tone.append(f"wall grey {wall_v:.0f} (want {WALL_EXPECT})")
        if tone:
            res.update(status="tone", detail=res["detail"] + "; ".join(tone))
    else:
        res.update(status="mismatch", detail=res["detail"] + f"walls line up poorly (IoU {scores['as-is']:.2f}); "
                   "default materials or an unfinished render?")
    write_check_image(spec_path, a, dark_exp, dark_got)
    return res


def write_check_image(spec_path, a, dark_exp, dark_got):
    """renders/ue_check.png: left = captured, right = agreement (black = both dark,
    red = expected wall missing, blue = unexpected dark)."""
    h, w = a.shape
    left = np.repeat(a.astype(np.uint8)[:, :, None], 3, axis=2)
    right = np.full((h, w, 3), 255, np.uint8)
    right[dark_exp & dark_got] = (0, 0, 0)
    right[dark_exp & ~dark_got] = (220, 40, 40)
    right[~dark_exp & dark_got] = (40, 90, 220)
    out = np.concatenate([left, np.full((h, 6, 3), 255, np.uint8), right], axis=1)
    Image.fromarray(out).save(os.path.join(os.path.dirname(spec_path), "renders", "ue_check.png"))


def contact_sheet(results):
    paths = [r["png"] for r in results if r["status"] in ("ok", "tone")]
    if not paths:
        return None
    thumbs = []
    for p in paths:
        im = Image.open(p).convert("L")
        im.thumbnail((700, 700))
        thumbs.append(im)
    cols = 4
    rows = (len(thumbs) + cols - 1) // cols
    W = max(t.width for t in thumbs)
    H = max(t.height for t in thumbs)
    sheet = Image.new("L", (cols * W, rows * H), 255)
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * W, (i // cols) * H))
    out = os.path.join(ROOT, "portfolio", "images", "ue_contact_sheet.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    return out


def verify_all(jobs, since):
    say("== 3/4 verify captures against the specs")
    results = [verify(i, p, s, since) for i, p, s in jobs]
    for r in results:
        extra = f" IoU {r['iou']:.2f}, floor {r.get('floor') if r.get('floor') is not None else 'n/a (no ground-level floor)'}, wall {r.get('wall')}" if "iou" in r else ""
        say(f"   {r['id']:<16} {r['status'].upper():<12}{extra}  {r['detail']}")
    return results


# ------------------------------------------------------------------ 3D
GRID_PNG = os.path.join(ROOT, "assets", "textures", "T_GB3D_Grid.png")
GRID_SPEC = {"px": 512, "major": 20, "minor": 6, "major_v": 120, "minor_v": 215}   # 1 m tile: 4 cm / 1.2 cm lines


def make_grid_texture():
    """assets/textures/T_GB3D_Grid.png: one 1 m tile, white with a 4 cm line on its edges and a
    faint line at 50 cm. (v1 drew 1.2 cm lines; mipmapping erased them in every capture.)"""
    n, M, m = GRID_SPEC["px"], GRID_SPEC["major"], GRID_SPEC["minor"]
    a = np.full((n, n), 255, np.uint8)
    h = n // 2
    a[:, h - m // 2:h + m // 2] = GRID_SPEC["minor_v"]
    a[h - m // 2:h + m // 2, :] = GRID_SPEC["minor_v"]
    for sl in (slice(0, M // 2), slice(n - M // 2, n)):
        a[:, sl] = GRID_SPEC["major_v"]
        a[sl, :] = GRID_SPEC["major_v"]
    os.makedirs(os.path.dirname(GRID_PNG), exist_ok=True)
    new = Image.fromarray(a).convert("RGB")
    if os.path.exists(GRID_PNG) and np.array_equal(np.asarray(Image.open(GRID_PNG).convert("RGB")), np.asarray(new)):
        return
    new.save(GRID_PNG)
    say(f"   wrote {GRID_PNG}")


def ensure_props(blender=None):
    """Run blender_props.py headless when an FBX is missing or older than the script."""
    script = os.path.join(TOOLS, "blender_props.py")
    out = os.path.join(ROOT, "assets", "props")
    fbx = [os.path.join(out, f"{n}.fbx") for n in PROPS]
    if all(os.path.exists(f) and os.path.getmtime(f) >= os.path.getmtime(script) for f in fbx):
        say(f"   props up to date ({out})")
        return True
    exe = blender or next((c for c in BLENDER_CANDIDATES if os.path.exists(c)), None)
    if not exe:
        say("   Blender not found (pass --blender <path>); UE will fall back to plain boxes")
        return False
    say(f"   making props in Blender: {exe}")
    r = subprocess.run([exe, "-b", "--factory-startup", "-P", script, "--", out],
                       cwd=ROOT, capture_output=True, text=True)
    for l in r.stdout.splitlines():
        if l.startswith("[props]"):
            say("   " + l)
    ok = r.returncode == 0 and all(os.path.exists(f) for f in fbx)
    if not ok:
        say(f"   Blender failed (exit {r.returncode}):\n{r.stderr[-1500:]}")
    return ok


def verify_3d(jobs, since, report):
    say("== 3/4 verify 3D captures and height probes")
    maps = (report or {}).get("maps", {})
    results = []
    for map_id, spec_path, spec in jobs:
        rd = os.path.join(os.path.dirname(spec_path), "renders")
        res = {"id": map_id, "status": "ok", "detail": "", "png": os.path.join(rd, "ue_3d_hero.png")}
        notes = []
        for name in ("ue_3d_hero.png", "ue_3d_top.png"):
            p = os.path.join(rd, name)
            if not os.path.exists(p):
                res["status"] = "missing"; notes.append(f"no {name}")
                continue
            if since and os.path.getmtime(p) < since - 5:
                res["status"] = "stale"; notes.append(f"{name} older than this run")
                continue
            a = np.asarray(Image.open(p).convert("L").resize((256, 144)), dtype=np.float32)
            if a.std() < 8:
                res["status"] = "blank"; notes.append(f"{name} is flat (mean {a.mean():.0f})")
        pr = maps.get(map_id, {}).get("probes")
        if pr:
            res["probes"] = f"{pr['n'] - pr['bad']}/{pr['n']}"
            if pr["bad"]:
                res["status"] = "probes"; notes.append(f"height probes off: {pr['worst']}")
        elif report is not None:
            notes.append("no probe result in the report")
        for e in maps.get(map_id, {}).get("errors", []):
            if "probe" not in e:
                notes.append(e)
        res["detail"] = "; ".join(notes)
        say(f"   {map_id:<16} {res['status'].upper():<9} probes {res.get('probes', 'n/a'):<9} {res['detail']}")
        results.append(res)
    return results


def contact_sheet_3d(results):
    paths = [r["png"] for r in results if r["status"] == "ok"]
    if not paths:
        return None
    thumbs = [Image.open(p).convert("RGB").resize((640, 360), Image.LANCZOS) for p in paths]
    cols = 3
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 640, rows * 360), (255, 255, 255))
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * 640, (i // cols) * 360))
    out = os.path.join(ROOT, "portfolio", "images", "ue_3d_contact_sheet.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    return out


# ------------------------------------------------------------------ showreels
REEL_FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
REEL_FONT = r"C:\Windows\Fonts\segoeui.ttf"


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        from shutil import which
        return which("ffmpeg")


def _font(path, size):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def caption_frame(img, spec, meta, i):
    """Title card over the opening shot (fades out), a caption pill bottom-left per shot, and a
    small credit bottom-right."""
    from PIL import ImageDraw
    fps = meta["fps"]
    w, h = img.size
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    t = i / fps
    title_a = 1.0 if t < 2.2 else max(0.0, 1.0 - (t - 2.2) / 0.6)
    if title_a > 0:
        sites = sorted(z.get("letter", "") for z in spec["zones"] if z.get("kind") == "site")
        bu, bv = spec["bounds_m"]["u"], spec["bounds_m"]["v"]
        sub = (f"{spec['id'][:2]}  ·  {spec['theme'].split(':')[0]}  ·  {len(sites)} sites  ·  "
               f"{bu[1] - bu[0]:.0f} x {bv[1] - bv[0]:.0f} m")
        f1, f2 = _font(REEL_FONT_B, 96), _font(REEL_FONT, 34)
        a = int(255 * title_a)
        d.rounded_rectangle([60, 56, 60 + max(d.textlength(spec["name"].upper(), font=f1),
                                               d.textlength(sub, font=f2)) + 70, 56 + 190],
                            radius=14, fill=(20, 20, 20, int(170 * title_a)))
        d.text((95, 66), spec["name"].upper(), font=f1, fill=(255, 255, 255, a))
        d.text((97, 186), sub, font=f2, fill=(230, 230, 230, a))
    cap = meta["captions"][i]
    if cap:
        f3 = _font(REEL_FONT_B, 44)
        tw = d.textlength(cap.upper(), font=f3)
        d.rounded_rectangle([60, h - 140, 60 + tw + 60, h - 60], radius=12, fill=(20, 20, 20, 175))
        d.text((90, h - 132), cap.upper(), font=f3, fill=(255, 255, 255, 255))
    f4 = _font(REEL_FONT, 24)
    credit = "AI Greybox Lab  ·  original layout  ·  Unreal Engine 5.6"
    d.text((w - 60 - d.textlength(credit, font=f4), h - 52), credit, font=f4, fill=(255, 255, 255, 200))
    return Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")


def encode_reel(frames_dir, spec_path, spec):
    """Caption the frames, encode renders/showreel.mp4 (1080p) and portfolio/case-study/video/<id>.mp4
    (720p, for the page), then delete the frames. Returns the 1080p path or None."""
    meta_p = os.path.join(frames_dir, "reel.json")
    if not os.path.exists(meta_p):
        return None
    with open(meta_p, encoding="utf-8") as f:
        meta = json.load(f)
    ff = ffmpeg_exe()
    if not ff:
        say("   no ffmpeg (pip install imageio-ffmpeg); frames left in " + frames_dir)
        return None
    for i in range(meta["count"]):
        src = os.path.join(frames_dir, f"f_{i:04d}.png")
        if not os.path.exists(src):
            say(f"   {spec['id']}: frame {i} missing; skipping the encode")
            return None
        caption_frame(Image.open(src), spec, meta, i).save(os.path.join(frames_dir, f"j_{i:04d}.jpg"), quality=93)
        os.remove(src)
    out = os.path.join(os.path.dirname(spec_path), "renders", "showreel.mp4")
    web = os.path.join(ROOT, "portfolio", "case-study", "video", f"{spec['id']}.mp4")
    os.makedirs(os.path.dirname(web), exist_ok=True)
    common = [ff, "-y", "-loglevel", "error", "-framerate", str(meta["fps"]), "-i", os.path.join(frames_dir, "j_%04d.jpg"),
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-preset", "slow"]
    r1 = subprocess.run(common + ["-crf", "23", out], capture_output=True, text=True)
    r2 = subprocess.run(common + ["-vf", "scale=1280:-2", "-crf", "27", web], capture_output=True, text=True)
    if r1.returncode or r2.returncode:
        say(f"   ffmpeg failed: {r1.stderr[-400:]} {r2.stderr[-400:]}")
        return None
    poster = os.path.join(os.path.dirname(web), f"{spec['id']}.jpg")
    Image.open(os.path.join(frames_dir, "j_0000.jpg")).resize((1280, 720), Image.LANCZOS).save(poster, quality=85)
    import shutil
    shutil.rmtree(frames_dir, ignore_errors=True)
    say(f"   {spec['id']}: showreel {meta['count'] / meta['fps']:.1f} s -> {out} "
        f"({os.path.getsize(out) / 1e6:.1f} MB; web {os.path.getsize(web) / 1e6:.1f} MB)")
    return out


def concat_reels(paths):
    """portfolio/images/collection_showreel.mp4: every map's reel back to back."""
    ff = ffmpeg_exe()
    if not ff or not paths:
        return None
    lst = os.path.join(tempfile.mkdtemp(prefix="gb_cat_"), "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p_ in paths:
            f.write(f"file '{p_}'\n")
    out = os.path.join(ROOT, "portfolio", "images", "collection_showreel.mp4")
    r = subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out],
                       capture_output=True, text=True)
    return out if r.returncode == 0 else None


def main_reel(a, only):
    jobs = floorplan_specs(only)
    if editor_has_project_open():
        sys.exit("Unreal Editor is running. Save your work and close it, then run this again.")
    frames_root = tempfile.mkdtemp(prefix="gb_reel_")
    say(f"== showreels: rendering frames in UE into {frames_root} (each map is encoded as soon as it is done)")
    done = {}

    def poll():
        for map_id, p_, spec in jobs:
            if map_id not in done and os.path.exists(os.path.join(frames_root, map_id, "reel.json")):
                done[map_id] = encode_reel(os.path.join(frames_root, map_id), p_, spec)

    launch_ue(find_editor(a.editor), sorted(only), True, 5, a.timeout, three_d=True,
              extra=[f"--reel={frames_root}", "--reel-only"], on_poll=poll)
    poll()
    made = [done[m] for m, _, _ in jobs if done.get(m)]
    missing = [m for m, _, _ in jobs if not done.get(m)]
    sheet = concat_reels(made) if len(made) == len(jobs) and not only else None
    say(f"== showreels: {len(made)} made, {len(missing)} missing" + (f" ({', '.join(missing)})" if missing else ""))
    if sheet:
        say(f"   all maps back to back: {sheet}")
    return 0 if not missing else 1


def encode_pov(frames_dir, spec_path, spec, plan, ras):
    """HUD on every frame, then renders/gameplay.mp4 (1080p) + portfolio/case-study/video/<id>_pov.mp4 (720p)."""
    import pov as P
    meta_p = os.path.join(frames_dir, "reel.json")
    if not os.path.exists(meta_p):
        return None
    ff = ffmpeg_exe()
    fonts = (_font(REEL_FONT_B, 84), _font(REEL_FONT_B, 34), _font(REEL_FONT, 24), _font(REEL_FONT_B, 50))
    mm = P.minimap(spec, ras)
    n = len(plan["frames"])
    for i in range(n):
        src = os.path.join(frames_dir, f"f_{i:04d}.png")
        if not os.path.exists(src):
            say(f"   {spec['id']}: frame {i} missing; skipping the encode")
            return None
        P.draw_hud(Image.open(src), spec, ras, mm, plan, i, fonts).save(
            os.path.join(frames_dir, f"j_{i:04d}.jpg"), quality=93)
        os.remove(src)
    out = os.path.join(os.path.dirname(spec_path), "renders", "gameplay.mp4")
    web = os.path.join(ROOT, "portfolio", "case-study", "video", f"{spec['id']}_pov.mp4")
    os.makedirs(os.path.dirname(web), exist_ok=True)
    common = [ff, "-y", "-loglevel", "error", "-framerate", str(plan["fps"]), "-i", os.path.join(frames_dir, "j_%04d.jpg"),
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-preset", "slow"]
    r1 = subprocess.run(common + ["-crf", "23", out], capture_output=True, text=True)
    r2 = subprocess.run(common + ["-vf", "scale=1280:-2", "-crf", "27", web], capture_output=True, text=True)
    if r1.returncode or r2.returncode:
        say(f"   ffmpeg failed: {r1.stderr[-400:]} {r2.stderr[-400:]}")
        return None
    # poster: a third of the way into the first run
    first_run = [i for i, hrow in enumerate(plan["hud"]) if hrow[0] == 0 and hrow[1] == 1]
    pick = first_run[len(first_run) // 3] if first_run else 0
    Image.open(os.path.join(frames_dir, f"j_{pick:04d}.jpg")).resize((1280, 720), Image.LANCZOS).save(
        web[:-4] + ".jpg", quality=85)
    import shutil
    shutil.rmtree(frames_dir, ignore_errors=True)
    say(f"   {spec['id']}: gameplay run {n / plan['fps']:.1f} s -> {out} ({os.path.getsize(out) / 1e6:.1f} MB; "
        f"web {os.path.getsize(web) / 1e6:.1f} MB)")
    return out


def main_pov(a, only):
    import analysis as AN
    import pov as P
    jobs = floorplan_specs(only)
    if editor_has_project_open():
        sys.exit("Unreal Editor is running. Save your work and close it, then run this again.")
    frames_root = tempfile.mkdtemp(prefix="gb_pov_")
    plans, rasters = {}, {}
    for map_id, p_, spec in jobs:
        rasters[map_id] = AN.Raster(spec)
        plans[map_id] = P.plan(spec, rasters[map_id])
        os.makedirs(os.path.join(frames_root, map_id), exist_ok=True)
        with open(os.path.join(frames_root, map_id, "pov.json"), "w", encoding="utf-8") as f:
            json.dump(plans[map_id], f)
        runs_txt = ", ".join(f"{r['site']} {r['validator_s']} s" for r in plans[map_id]["runs"])
        say(f"   {map_id}: {len(plans[map_id]['frames'])} frames ({runs_txt})")
    say(f"== gameplay runs: rendering in UE into {frames_root}")
    done = {}

    def poll():
        for map_id, p_, spec in jobs:
            if map_id not in done and os.path.exists(os.path.join(frames_root, map_id, "reel.json")):
                done[map_id] = encode_pov(os.path.join(frames_root, map_id), p_, spec, plans[map_id], rasters[map_id])

    launch_ue(find_editor(a.editor), sorted(only), True, 5, a.timeout, three_d=True,
              extra=[f"--reel={frames_root}", "--reel-only"], on_poll=poll)
    poll()
    made = [done[m] for m, _, _ in jobs if done.get(m)]
    missing = [m for m, _, _ in jobs if not done.get(m)]
    say(f"== gameplay runs: {len(made)} made, {len(missing)} missing" + (f" ({', '.join(missing)})" if missing else ""))
    if len(made) == len(jobs) and not only:
        ff = ffmpeg_exe()
        lst = os.path.join(frames_root, "list.txt")
        with open(lst, "w", encoding="utf-8") as f:
            for p_ in made:
                f.write(f"file '{p_}'\n")
        out = os.path.join(ROOT, "portfolio", "images", "collection_gameplay.mp4")
        subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
        say(f"   all maps back to back: {out}")
    return 0 if not missing else 1


def main_3d(a, only):
    if a.pov:
        return main_pov(a, only)
    if a.reel:
        return main_reel(a, only)
    jobs = floorplan_specs(only)
    if not jobs:
        sys.exit("no collection maps matched")
    report, since = None, None
    if not a.verify_only:
        say("== 1/4 props (Blender) and grid texture")
        ensure_props(a.blender)
        make_grid_texture()
        say("== 2/4 build the 3D levels in Unreal Engine")
        if editor_has_project_open():
            sys.exit("Unreal Editor is running. Save your work and close it, then run this again.")
        since = time.time()
        report = launch_ue(find_editor(a.editor), sorted(only), a.capture_only, max(a.wait, 30), a.timeout,
                           three_d=True)
        if report is None:
            say("   UE wrote no report: the script may not have run. Check the log path above.")
    results = verify_3d(jobs, since, report)
    # retry only maps UE actually built: a capture-only pass on an unbuilt level just shoots an
    # empty level (seen when the first 3D run crashed before building anything)
    built = {k for k, v in ((report or {}).get("maps") or {}).items() if v.get("built")}
    retry = [r["id"] for r in results if r["status"] in ("blank", "missing", "stale") and r["id"] in built]
    if retry and not a.verify_only and a.retries:
        say(f"== retry: capture only, longer shader wait, for {', '.join(retry)}")
        since = time.time()
        rep2 = launch_ue(find_editor(a.editor), retry, True, 60, a.timeout, three_d=True)
        again = verify_3d([j for j in jobs if j[0] in retry], since, rep2 or report)
        results = [r for r in results if r["id"] not in retry] + again
    results.sort(key=lambda r: r["id"])
    sheet = contact_sheet_3d(results)
    bad = [r for r in results if r["status"] != "ok"]
    say("== 4/4 summary")
    say(f"   {len(results) - len(bad)} ok, {len(bad)} failed")
    if sheet:
        say(f"   contact sheet: {sheet}")
    for r in bad:
        say(f"   FAILED {r['id']}: {r['status']} - {r['detail']}")
    return 0 if not bad else 1


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("maps", nargs="*", help="map ids (default: every floor-plan map)")
    ap.add_argument("--capture-only", action="store_true")
    ap.add_argument("--offline-only", action="store_true")
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument("--skip-offline", action="store_true")
    ap.add_argument("--editor", help="path to UnrealEditor.exe (default: found from the launcher)")
    ap.add_argument("--wait", type=float, default=20.0, help="seconds to let shaders compile before capturing")
    ap.add_argument("--timeout", type=int, default=1800, help="give up on UE after this many seconds")
    ap.add_argument("--retries", type=int, default=1, help="capture-only retries for blank/mismatched captures")
    ap.add_argument("--3d", dest="three_d", action="store_true",
                    help="build the lit, walkable 3D levels (L_<id>_3D) with Blender crate props")
    ap.add_argument("--blender", help="path to blender.exe (default: found under Program Files)")
    ap.add_argument("--reel", action="store_true", help="with --3d: render a captioned showreel video per map")
    ap.add_argument("--pov", action="store_true",
                    help="with --3d: render first-person runs spawn -> each site at 675 cm/s (renders/gameplay.mp4)")
    a = ap.parse_args()
    only = set(a.maps)
    if a.three_d:
        return main_3d(a, only)

    if not a.verify_only and not a.skip_offline and not a.capture_only:
        offline(only)
    if a.offline_only:
        say("offline steps done (--offline-only)")
        return 0

    jobs = floorplan_specs(only)
    if not jobs:
        sys.exit("no floor-plan maps matched")
    since = None
    if not a.verify_only:
        say("== 2/4 build in Unreal Engine")
        if editor_has_project_open():
            sys.exit("Unreal Editor is running. Save your work and close it, then run this again.\n"
                     "(Or, inside the open editor, run build_all_maps.py from the Output Log and "
                     "then: python tools/greybox/run_ue_build.py --verify-only)")
        editor = find_editor(a.editor)
        since = time.time()
        report = launch_ue(editor, sorted(only), a.capture_only, a.wait, a.timeout)
        if report is None:
            say("   UE wrote no report: the script may not have run. Check the log path above.")

    results = verify_all(jobs, since)
    retry_ids = [r["id"] for r in results if r["status"] in ("blank", "mismatch", "missing", "stale")]
    for n in range(a.retries if not a.verify_only else 0):
        if not retry_ids:
            break
        say(f"== retry {n + 1}: capture only, longer shader wait, for {', '.join(retry_ids)}")
        since = time.time()
        launch_ue(find_editor(a.editor), retry_ids, True, max(a.wait, 45), a.timeout)
        again = verify_all([j for j in jobs if j[0] in retry_ids], since)
        results = [r for r in results if r["id"] not in retry_ids] + again
        retry_ids = sorted(r["id"] for r in again if r["status"] in ("blank", "mismatch", "missing", "stale"))

    results.sort(key=lambda r: r["id"])
    sheet = contact_sheet(results)
    say("== 4/4 summary")
    good = [r["id"] for r in results if r["status"] == "ok"]
    tone = [r["id"] for r in results if r["status"] == "tone"]
    bad = [r for r in results if r["status"] not in ("ok", "tone")]
    say(f"   {len(good)} ok, {len(tone)} ok but greys off, {len(bad)} failed")
    if sheet:
        say(f"   contact sheet: {sheet}")
    say("   per-map comparison images: maps/<id>/renders/ue_check.png")
    for r in bad:
        say(f"   FAILED {r['id']}: {r['status']} - {r['detail']}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
