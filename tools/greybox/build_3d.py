"""Build the 3D version of a collection map in the open UE5 level: lit, walkable, with elevation and
crate props. Runs INSIDE Unreal Editor. The floor-plan levels (build_greybox.py) are not touched.

    py "D:/Valorant maps greybox/tools/greybox/build_3d.py" "D:/Valorant maps greybox/maps/08_greenhouse/spec.json"

Usually run for every map by run_ue_build.py --3d, which builds /Game/Maps/L_<id>_3D for each map.

What it builds from the same spec.json as the floor plan:
  * floors, platforms and wall masses at their real heights, with a world-aligned grid material,
    coloured by role (ground, each raised level, site, attacker / defender spawn, walls)
  * every ramp as a solid wedge (SM_GB_Wedge) instead of a thin slab
  * every cover block as a crate prop (SM_GB_Crate_100 / 160 / 200) of exactly the cover's size
  * site borders, site letters, plant spots, post-plant marks and callouts painted on the floor
  * sun, sky atmosphere, sky light, height fog and a fixed-exposure post-process volume
  * a PlayerStart in the attacker spawn, so PIE drops the template character there (Max Walk Speed
    675, the validator's run speed); no other gameplay, menus or interactivity
  * CAM_Overview, a perspective camera over the attackers' side, and two exported captures:
    renders/ue_3d_hero.png (perspective), renders/ue_3d_site.png (close-up of the first site) and
    renders/ue_3d_top.png (lit top-down)

The props are FBX files made by blender_props.py (assets/props). They are imported into
/Game/Greybox/Props when missing or when the FBX is newer than the last import.
"""
import importlib.util
import json
import math
import os
import sys

import unreal

REPO_ROOT_FALLBACK = r"D:\Valorant maps greybox"
PROPS_DIR = "/Game/Greybox/Props"
MAT3D_DIR = "/Game/Greybox/Materials3D"
GRID_MAT_NAME = "M_GB3D_Grid2"       # v1 used the engine grid texture: a coloured checker
OLD_GRID_MATS = ["M_GB3D_Grid"]
GRID_TEX_NAME = "T_GB3D_Grid"         # assets/textures/T_GB3D_Grid.png: 1 m lines + faint 50 cm lines
WAF_PATH = "/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture"
PROPS = ["SM_GB_Crate_100", "SM_GB_Crate_160", "SM_GB_Crate_200", "SM_GB_Wedge"]
CRATE_BY_HEIGHT = {100: "SM_GB_Crate_100", 160: "SM_GB_Crate_160", 200: "SM_GB_Crate_200"}

# linear RGB, lit greybox palette
COLORS = {
    "floor0": (0.32, 0.32, 0.32),
    "plat1": (0.30, 0.36, 0.44),
    "plat2": (0.24, 0.31, 0.43),
    "plat3": (0.19, 0.26, 0.40),
    "site": (0.46, 0.30, 0.23),
    "spawn_atk": (0.62, 0.30, 0.09),
    "spawn_def": (0.10, 0.24, 0.55),
    "ramp": (0.28, 0.40, 0.24),
    "wall": (0.44, 0.44, 0.43),
    "ground": (0.10, 0.10, 0.10),
    "crate_body": (0.50, 0.32, 0.14),
    "crate_trim": (0.22, 0.13, 0.06),
}
SUN_PITCH = -62.0         # high sun: the corridors between 6-8.5 m masses stay readable
SUN_YAW_OFFSET = -35.0      # sun travels roughly along the hero camera's view, so the faces it sees are lit
SUN_LUX = 7.0
FILL_LUX = 2.2            # about a third of the sun, from the opposite side, no shadows
FILL_PITCH = -35.0
SKY_CUBEMAP = "/Engine/MapTemplates/Sky/DaylightAmbientCubemap"
SKY_INTENSITY = 2.2
SKY_TINT = (1.0, 0.86, 0.72)   # warms the blue sky fill so shade reads grey, not navy
EXPOSURE_BIAS = -0.2
HERO_PX = (1920, 1080)
HERO_FOV = 50.0
HERO_PITCH = 60.0
HERO_AZIMUTH = 25.0       # camera bearing from the map centre; 0 = straight from +X (plan bottom)
GROUND_Z = -40.0
LABEL_MIN_SIZE = 70.0
MAX_LABEL_SHIFT = 400.0     # a label may slide this far (cm) to sit on open floor
CHAR_W = 0.62               # TextRender caps width per character, as a fraction of world size


def repo_root():
    try:
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    except NameError:
        return REPO_ROOT_FALLBACK


def log(msg):
    unreal.log(f"[greybox] {msg}")


def warn(msg):
    unreal.log_warning(f"[greybox] {msg}")


def _load_floorplan_builder():
    """build_greybox.py has the shared spawning helpers (tagging, cubes, labels, floor markings)."""
    if "build_greybox" in sys.modules and hasattr(sys.modules["build_greybox"], "spawn_cube"):
        return sys.modules["build_greybox"]
    # Keep the caller's flag: build_all_maps.py sets it while importing THIS file, and clearing it
    # here made build_3d.main() run during that import (first 3D test run).
    prev = getattr(sys, "_gb_no_autorun", False)
    sys._gb_no_autorun = True
    try:
        path = os.path.join(repo_root(), "tools", "greybox", "build_greybox.py")
        spec = importlib.util.spec_from_file_location("build_greybox", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        sys.modules["build_greybox"] = mod
        return mod
    finally:
        sys._gb_no_autorun = prev


gb = _load_floorplan_builder()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


# ---------------------------------------------------------------- props
_props = {}
_wedge_sign = None


def _stamp_path():
    return os.path.join(repo_root(), "Unreal", "GreyboxLab", "Saved", "gb_props_stamp.json")


def ensure_props(force=False):
    """Import the Blender FBX props that are missing or newer than the last import."""
    if _props and not force:
        return _props
    src = os.path.join(repo_root(), "assets", "props")
    try:
        with open(_stamp_path(), encoding="utf-8") as f:
            stamp = json.load(f)
    except (OSError, ValueError):
        stamp = {}
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    for name in PROPS:
        fbx = os.path.join(src, f"{name}.fbx")
        path = f"{PROPS_DIR}/{name}"
        if not os.path.exists(fbx):
            warn(f"prop {name}: {fbx} is missing (run blender_props.py); falling back to cubes")
            continue
        mtime = os.path.getmtime(fbx)
        need = force or not eal.does_asset_exist(path) or stamp.get(name) != mtime
        if need:
            task = unreal.AssetImportTask()
            task.set_editor_property("filename", fbx)
            task.set_editor_property("destination_path", PROPS_DIR)
            task.set_editor_property("destination_name", name)
            task.set_editor_property("automated", True)
            task.set_editor_property("replace_existing", True)
            task.set_editor_property("save", True)
            tools.import_asset_tasks([task])
            got = [str(p) for p in task.get_editor_property("imported_object_paths")]
            mesh_path = next((p for p in got if eal.does_asset_exist(p.split(".")[0])
                              and isinstance(eal.load_asset(p.split(".")[0]), unreal.StaticMesh)), None)
            if mesh_path and mesh_path.split(".")[0] != path:
                eal.rename_asset(mesh_path.split(".")[0], path)
            if not eal.does_asset_exist(path):
                warn(f"prop {name}: import produced {got}, no {path}")
                continue
            stamp[name] = mtime
            log(f"imported {path} from {fbx}")
        mesh = eal.load_asset(path)
        _fix_collision(name, mesh)
        _props[name] = mesh
    try:
        os.makedirs(os.path.dirname(_stamp_path()), exist_ok=True)
        with open(_stamp_path(), "w", encoding="utf-8") as f:
            json.dump(stamp, f, indent=1)
    except OSError:
        pass
    return _props


def _fix_collision(name, mesh):
    """Crates: one simple box (the UCX box from Blender, or a generated one). Wedge: use the
    render mesh as collision so the slope is exact."""
    try:
        sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        if name == "SM_GB_Wedge":
            bs = mesh.get_editor_property("body_setup")
            if bs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
                bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                eal.save_loaded_asset(mesh)
        elif sms.get_simple_collision_count(mesh) == 0:
            sms.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.BOX)
            eal.save_loaded_asset(mesh)
            log(f"{name}: no collision came with the FBX; added a box")
    except Exception as e:
        warn(f"{name} collision: {e}")


def mesh_box(mesh):
    """(min, size) of the mesh's local bounding box, in cm."""
    bb = mesh.get_bounding_box()
    mn, mx = bb.min, bb.max
    return (mn.x, mn.y, mn.z), (mx.x - mn.x, mx.y - mn.y, mx.z - mn.z)


def spawn_mesh_fit(map_id, label, folder, mesh, rect, z0, height, yaw, materials):
    """Spawn `mesh` scaled to fill rect (world X/Y, before yaw) x [z0, z0 + height], rotated by yaw
    about its vertical axis. Works whatever unit scale or pivot the import produced."""
    (mnx, mny, mnz), (sx, sy, sz) = mesh_box(mesh)
    x1, y1, x2, y2 = rect
    dx, dy = x2 - x1, y2 - y1
    if abs(yaw) % 180 == 90:                       # local X runs along world Y
        lx, ly = dy, dx
    else:
        lx, ly = dx, dy
    scale = unreal.Vector(lx / sx, ly / sy, height / sz)
    # local offset of the scaled bounding-box bottom centre from the pivot
    ox = (mnx + sx / 2) * scale.x
    oy = (mny + sy / 2) * scale.y
    oz = mnz * scale.z
    r = math.radians(yaw)
    wx = ox * math.cos(r) - oy * math.sin(r)
    wy = ox * math.sin(r) + oy * math.cos(r)
    cx, cy = (x1 + x2) / 2 - wx, (y1 + y2) / 2 - wy
    sub = gb.actor_subsystem()
    actor = sub.spawn_actor_from_object(mesh, unreal.Vector(cx, cy, z0 - oz), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    actor.set_actor_scale3d(scale)
    gb.tag_actor(actor, map_id, folder, label)
    smc = actor.get_editor_property("static_mesh_component")
    for slot, mat in materials.items():
        if mat is None:
            continue
        idx = mesh.get_material_index(slot) if isinstance(slot, str) else slot
        if isinstance(slot, str) and idx < 0:
            idx = {"Body": 0, "Trim": 1}.get(slot, 0)
        try:
            smc.set_material(idx, mat)
        except Exception:
            pass
    return actor


def trace_down_z(x, y, z_top, z_bottom):
    """Z of the first blocking surface straight below (x, y), or None."""
    hit = unreal.SystemLibrary.line_trace_single(
        gb.editor_world(), unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bottom),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    t = hit.to_tuple()
    if not t[0]:                                   # blocking_hit
        return None
    vec = next((v for v in t if isinstance(v, unreal.Vector)), None)
    return vec.z if vec is not None else None


def wedge_rises_to_plus_x():
    """The FBX axis conversion decides whether SM_GB_Wedge's slope rises toward local +X or -X.
    Measure it once with two line traces on a test wedge instead of assuming."""
    global _wedge_sign
    if _wedge_sign is not None:
        return _wedge_sign
    _wedge_sign = True
    mesh = _props.get("SM_GB_Wedge")
    if mesh is None:
        return _wedge_sign
    sub = gb.actor_subsystem()
    probe = None
    try:
        base = unreal.Vector(0.0, 0.0, -50000.0)
        probe = sub.spawn_actor_from_object(mesh, base, unreal.Rotator())
        (mnx, mny, mnz), (sx, sy, sz) = mesh_box(mesh)
        cx, cy = mnx + sx / 2, mny + sy / 2
        hits = []
        for fx in (0.3, -0.3):
            hits.append(trace_down_z(base.x + cx + fx * sx, base.y + cy,
                                     base.z + mnz + sz + 500, base.z + mnz - 500))
        if None not in hits:
            _wedge_sign = hits[0] > hits[1]
            log(f"wedge probe: top at local +X {hits[0] - base.z:.0f} cm, at -X {hits[1] - base.z:.0f} cm "
                f"-> rises toward {'+X' if _wedge_sign else '-X'}")
        else:
            warn(f"wedge probe: traces missed ({hits}); assuming the slope rises toward +X")
    except Exception as e:
        warn(f"wedge probe failed: {e}; assuming the slope rises toward +X")
    finally:
        if probe is not None:
            sub.destroy_actor(probe)
    return _wedge_sign


# ---------------------------------------------------------------- materials
_mi = {}


def grid_texture():
    """Import assets/textures/T_GB3D_Grid.png (made by run_ue_build.py) once."""
    path = f"{MAT3D_DIR}/{GRID_TEX_NAME}"
    png = os.path.join(repo_root(), "assets", "textures", f"{GRID_TEX_NAME}.png")
    try:
        with open(_stamp_path(), encoding="utf-8") as f:
            stamp = json.load(f)
    except (OSError, ValueError):
        stamp = {}
    if eal.does_asset_exist(path) and (not os.path.exists(png) or stamp.get(GRID_TEX_NAME) == os.path.getmtime(png)):
        return eal.load_asset(path)
    if not os.path.exists(png):
        raise RuntimeError(f"{png} is missing")
    task = unreal.AssetImportTask()
    for k, v in (("filename", png), ("destination_path", MAT3D_DIR), ("destination_name", GRID_TEX_NAME),
                 ("automated", True), ("replace_existing", True), ("save", True)):
        task.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not eal.does_asset_exist(path):
        raise RuntimeError(f"importing {png} made no {path}")
    log(f"imported {path}")
    stamp[GRID_TEX_NAME] = os.path.getmtime(png)
    try:
        with open(_stamp_path(), "w", encoding="utf-8") as f:
            json.dump(stamp, f, indent=1)
    except OSError:
        pass
    return eal.load_asset(path)


def grid_parent():
    """M_GB3D_Grid2: lit; Base Color = Color x lerp(0.72, 1, grid), where grid is our 1 m line
    texture projected in world space (WorldAlignedTexture), so every surface shows 1 m squares
    whatever the cube's scale. Falls back to the plain lit M_GB_Base if it can't be built."""
    if "parent" in _mi:
        return _mi["parent"]
    path = f"{MAT3D_DIR}/{GRID_MAT_NAME}"
    mat = None
    try:
        for old in OLD_GRID_MATS:
            if eal.does_asset_exist(f"{MAT3D_DIR}/{old}"):
                eal.delete_asset(f"{MAT3D_DIR}/{old}")
        tex_asset = grid_texture()                 # reimports the PNG when it changed
        if eal.does_asset_exist(path):
            mat = eal.load_asset(path)
        else:
            tools = unreal.AssetToolsHelpers.get_asset_tools()
            mat = tools.create_asset(GRID_MAT_NAME, MAT3D_DIR, unreal.Material, unreal.MaterialFactoryNew())
            col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, -200)
            col.set_editor_property("parameter_name", "Color")
            col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1.0))
            tex = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObject, -1400, 100)
            tex.set_editor_property("texture", tex_asset)
            size = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -1400, 300)
            size.set_editor_property("constant", unreal.LinearColor(100.0, 100.0, 100.0, 0.0))
            waf = mel.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, -1100, 150)
            waf.set_editor_property("material_function", eal.load_asset(WAF_PATH))
            if not mel.connect_material_expressions(tex, "", waf, "TextureObject"):
                raise RuntimeError("could not connect TextureObject")
            if not mel.connect_material_expressions(size, "", waf, "TextureSize"):
                raise RuntimeError("could not connect TextureSize")
            lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -650, 150)
            lerp.set_editor_property("const_a", 0.72)
            lerp.set_editor_property("const_b", 1.0)
            if not mel.connect_material_expressions(waf, "XYZ Texture", lerp, "Alpha"):
                raise RuntimeError("could not read 'XYZ Texture'")
            tint = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -350, 0)
            mel.connect_material_expressions(col, "", tint, "A")
            mel.connect_material_expressions(lerp, "", tint, "B")
            mel.connect_material_property(tint, "", unreal.MaterialProperty.MP_BASE_COLOR)
            rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -350, 250)
            rough.set_editor_property("r", 0.85)
            mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
            mel.recompile_material(mat)
            eal.save_asset(path)
            log(f"created {path}")
    except Exception as e:
        warn(f"grid material failed ({e}); using the plain lit material")
        try:
            if mat is not None and eal.does_asset_exist(path):
                eal.delete_asset(path)
        except Exception:
            pass
        mat = gb.get_parent_material(gb.BASE_MAT_NAME, False)
    _mi["parent"] = mat
    return mat


def mi3d(key):
    if key in _mi:
        return _mi[key]
    name = f"MI_GB3D_{key}"
    path = f"{MAT3D_DIR}/{name}"
    mi = None
    try:
        if eal.does_asset_exist(path):
            mi = eal.load_asset(path)
        else:
            mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                name, MAT3D_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, grid_parent())
        r, g, b = COLORS[key]
        mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(r, g, b, 1.0))
        eal.save_asset(path)
    except Exception as e:
        warn(f"material {name}: {e}")
    _mi[key] = mi
    return mi


# ---------------------------------------------------------------- geometry
def surface_key(b, zones):
    t, s = b["type"], b.get("style", "")
    if t == "wall":
        return "wall"
    if s == "site":
        return "site"
    if s == "spawn":
        x1, y1, x2, y2 = b["rect"]
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        for z in zones:
            if z.get("kind") in ("spawn_atk", "spawn_def"):
                zx1, zy1, zx2, zy2 = z["rect"]
                if zx1 <= cx <= zx2 and zy1 <= cy <= zy2:
                    return z["kind"]
        return "spawn_atk"
    top = b["z"][1]
    return "floor0" if top <= 0 else "plat1" if top <= 150 else "plat2" if top <= 300 else "plat3"


def build_block(map_id, b, zones):
    t = b["type"]
    if t == "outline":
        return None                                  # floor-plan ink only
    x1, y1, x2, y2 = b["rect"]
    z0, z1 = b["z"]
    folder = f"Greybox/{map_id}/{t}"
    label = f"GB_{b['id']}"
    if t == "ramp" and "SM_GB_Wedge" in _props:
        rise = b.get("rise", "+x")
        yaw = {"+x": 0.0, "-x": 180.0, "+y": 90.0, "-y": -90.0}[rise]
        if not wedge_rises_to_plus_x():
            yaw += 180.0
        return spawn_mesh_fit(map_id, label, folder, _props["SM_GB_Wedge"], b["rect"], z0, z1 - z0, yaw,
                              {0: mi3d("ramp")})
    if t == "ramp":                                  # no wedge prop: the floor plan's slab
        return gb.build_block(map_id, b, False)
    if t == "cover":
        h = int(round(z1 - z0))
        name = CRATE_BY_HEIGHT.get(h)
        if name in _props and abs((x2 - x1) - 200) < 1 and abs((y2 - y1) - 200) < 1:
            # quarter-turns only (square footprint), picked from the position so rebuilds match
            yaw = 90.0 * ((int(x1 // 100) * 7 + int(y1 // 100) * 3) % 4)
            return spawn_mesh_fit(map_id, label, folder, _props[name], b["rect"], z0, z1 - z0, yaw,
                                  {"Body": mi3d("crate_body"), "Trim": mi3d("crate_trim")})
        return gb.spawn_cube(map_id, label, folder, ((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2),
                             (x2 - x1, y2 - y1, z1 - z0), unreal.Rotator(), mi3d("crate_body"), True)
    return gb.spawn_cube(map_id, label, folder, ((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2),
                         (x2 - x1, y2 - y1, z1 - z0), unreal.Rotator(), mi3d(surface_key(b, zones)), True)


def walk_top(spec, x, y, types=("floor", "platform", "ramp", "wall", "cover")):
    """Highest top surface of the spec's solid blocks at (x, y); ramps interpolated along their rise."""
    best = None
    for b in spec["blocks"]:
        if b["type"] not in types:
            continue
        x1, y1, x2, y2 = b["rect"]
        if not (x1 <= x < x2 and y1 <= y < y2):
            continue
        z0, z1 = b["z"]
        top = z1
        if b["type"] == "ramp":
            rise = b.get("rise", "+x")
            f = (x - x1) / (x2 - x1) if rise[1] == "x" else (y - y1) / (y2 - y1)
            if rise[0] == "-":
                f = 1.0 - f
            top = z0 + f * (z1 - z0)
        best = top if best is None else max(best, top)
    return best


def open_run(spec, x, y, axis, floor_top, limit=4000.0, step=25.0):
    """(back, ahead): open floor from (x, y) along world axis 'x' or 'y' in each direction, walking
    out until something stands more than 15 cm above the label's floor."""
    out = []
    for sgn in (-1, 1):
        d = step
        while d < limit:
            px, py = (x + sgn * d, y) if axis == "x" else (x, y + sgn * d)
            top = walk_top(spec, px, py)
            if top is None or top > floor_top + 15:      # stop at walls, crates and ramp feet
                break
            d += step
        out.append(d - step)
    return out


def fit_label(spec, lab, floor_top):
    """(size, yaw, x, y) for a flat label so it lies on open floor. The floor plan's text runs along
    screen right (world -Y) at size 150; in narrow N-S corridors it ran under the walls, and where
    the open floor around the label point was lopsided it ran under ramps."""
    x, y = lab["at"][0], lab["at"][1]
    size = float(lab.get("size", 150))
    need = CHAR_W * len(lab["text"])                   # text length per unit of size
    best = None
    for axis, yaw in (("y", 0.0), ("x", -90.0)):
        back, ahead = open_run(spec, x, y, axis, floor_top)
        centred = 2 * min(back, ahead)                 # room if the label stays where it is
        s_here = min(size, 0.9 * centred / need)
        if s_here >= min(size, LABEL_MIN_SIZE * 1.4):
            cand = (s_here, yaw, x, y)
        else:                     # recentre on the open run, at most MAX_LABEL_SHIFT from the callout point
            shift = max(-MAX_LABEL_SHIFT, min(MAX_LABEL_SHIFT, (ahead - back) / 2))
            nx, ny = (x + shift, y) if axis == "x" else (x, y + shift)
            cand = (min(size, 0.9 * 2 * min(back + shift, ahead - shift) / need), yaw, nx, ny)
        if axis == "y" and cand[0] >= size * 0.999:    # the floor plan's layout fits: keep it
            return cand
        if best is None or cand[0] > best[0]:
            best = cand
    return (max(LABEL_MIN_SIZE, best[0]),) + best[1:]


def probe_points(spec):
    """(id, type, x, y, expected top) at the centre of every floor, platform and crate, and a
    quarter, half and three quarters up every ramp."""
    pts = []
    for b in spec["blocks"]:
        t = b["type"]
        if t not in ("floor", "platform", "cover", "ramp"):
            continue
        x1, y1, x2, y2 = b["rect"]
        if t == "ramp":
            rise = b.get("rise", "+x")
            for f in (0.25, 0.5, 0.75):
                if rise[1] == "x":
                    x, y = x1 + f * (x2 - x1), (y1 + y2) / 2
                else:
                    x, y = (x1 + x2) / 2, y1 + f * (y2 - y1)
                pts.append((b["id"], t, x, y))
        else:
            # 13 / 17 cm off centre: block centres often sit exactly on the seam between two
            # crates or floors, where "which one is under the probe" is a coin toss
            pts.append((b["id"], t, (x1 + x2) / 2 + 13, (y1 + y2) / 2 + 17))
    out = []
    for bid, t, x, y in pts:
        exp = walk_top(spec, x, y)
        if exp is not None:
            out.append((bid, t, x, y, exp))
    return out


PROBE_TOL = {"cover": 8.0, "ramp": 8.0}       # crate lid panels sit 3 cm below the frame
PROBE_TOL_DEFAULT = 6.0                       # floor markings and labels float 1-5 cm up


def probe_geometry(spec):
    """Line-trace the built level straight down at every probe point and compare the surface it
    hits with the spec. Proof that floors, platforms, crates and ramps stand at the heights the
    validator measured. Returns {"n", "bad", "by_type", "worst"}."""
    res = {"n": 0, "bad": 0, "by_type": {}, "worst": []}
    for bid, t, x, y, exp in probe_points(spec):
        got = trace_down_z(x, y, exp + 2000, exp - 2000)
        err = None if got is None else got - exp
        ok = err is not None and abs(err) <= PROBE_TOL.get(t, PROBE_TOL_DEFAULT)
        bt = res["by_type"].setdefault(t, [0, 0])
        bt[0] += 1
        res["n"] += 1
        if not ok:
            bt[1] += 1
            res["bad"] += 1
            res["worst"].append([bid, round(exp), None if got is None else round(got)])
    res["worst"].sort(key=lambda w: -(abs(w[2] - w[1]) if w[2] is not None else 1e9))
    res["worst"] = res["worst"][:8]
    summary = ", ".join(f"{k} {v[0] - v[1]}/{v[0]}" for k, v in sorted(res["by_type"].items()))
    (log if not res["bad"] else warn)(f"{spec['id']}: height probes {res['n'] - res['bad']}/{res['n']} "
                                      f"match the spec ({summary})"
                                      + (f"; worst: {res['worst']}" if res["bad"] else ""))
    return res


# ---------------------------------------------------------------- lighting
def lit_post_process(capture=False):
    """capture=True also switches Lumen off: a capture is a single frame, and Lumen's GI and sky light
    need many frames to converge, so every shadow came out pure black. Without it the sky light
    lights shadows directly. PIE keeps Lumen (the level's volume uses capture=False)."""
    pps = unreal.PostProcessSettings()
    extra = [("dynamic_global_illumination_method", unreal.DynamicGlobalIlluminationMethod.NONE),
             ("reflection_method", unreal.ReflectionMethod.NONE)] if capture else []
    for prop, val in extra + [("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                      ("auto_exposure_apply_physical_camera_exposure", False),
                      ("auto_exposure_bias", EXPOSURE_BIAS),
                      ("vignette_intensity", 0.0), ("film_grain_intensity", 0.0),
                      ("motion_blur_amount", 0.0), ("bloom_intensity", 0.2)]:
        if gb.try_set(pps, f"override_{prop}", True, "PostProcessSettings"):
            gb.try_set(pps, prop, val, "PostProcessSettings")
    return pps


def build_ground(map_id, spec):
    """A dark plane under and around the map, so the views show ground instead of sky below it."""
    x1, y1, x2, y2 = bounds_cm(spec)
    w, h = (x2 - x1) * 3, (y2 - y1) * 3
    return gb.spawn_cube(map_id, "GB_Ground", f"Greybox/{map_id}/lighting",
                         ((x1 + x2) / 2, (y1 + y2) / 2, GROUND_Z - 10), (w, h, 20), unreal.Rotator(),
                         mi3d("ground"), True)


def build_lighting(map_id, center, spec):
    sub = gb.actor_subsystem()
    folder = f"Greybox/{map_id}/lighting"
    cx, cy = center
    _, cam_rot = hero_pose(spec)
    sun_rot = unreal.Rotator(roll=0.0, pitch=SUN_PITCH, yaw=cam_rot.yaw + SUN_YAW_OFFSET)
    sun = sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(cx, cy, 3000), sun_rot)
    gb.tag_actor(sun, map_id, folder, "GB_Sun")
    lc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    gb.try_set(lc, "mobility", unreal.ComponentMobility.MOVABLE, "Sun")
    gb.try_set(lc, "intensity", SUN_LUX, "Sun")
    gb.try_set(lc, "atmosphere_sun_light", True, "Sun")
    gb.try_set(lc, "dynamic_shadow_distance_movable_light", 60000.0, "Sun")
    # Fill light: a weak, shadowless sun from the opposite side. The single-frame captures got no sky
    # light at all (Lumen off, and the sky light's capture is asynchronous): shade measured 0-13 of 255.
    fill = sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(cx, cy, 3200),
                                      unreal.Rotator(roll=0.0, pitch=FILL_PITCH, yaw=sun_rot.yaw + 180.0))
    gb.tag_actor(fill, map_id, folder, "GB_Fill")
    fl = fill.get_component_by_class(unreal.DirectionalLightComponent)
    gb.try_set(fl, "mobility", unreal.ComponentMobility.MOVABLE, "Fill")
    gb.try_set(fl, "intensity", FILL_LUX, "Fill")
    gb.try_set(fl, "cast_shadows", False, "Fill")
    gb.try_set(fl, "specular_scale", 0.0, "Fill")
    gb.try_set(fl, "atmosphere_sun_light", False, "Fill")
    gb.try_set(fl, "light_color", unreal.Color(r=200, g=215, b=255, a=255), "Fill")
    sky = sub.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(cx, cy, 0), unreal.Rotator())
    gb.tag_actor(sky, map_id, folder, "GB_SkyAtmosphere")
    sl = sub.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(cx, cy, 2000), unreal.Rotator())
    gb.tag_actor(sl, map_id, folder, "GB_SkyLight")
    slc = sl.get_component_by_class(unreal.SkyLightComponent)
    gb.try_set(slc, "mobility", unreal.ComponentMobility.MOVABLE, "SkyLight")
    gb.try_set(slc, "real_time_capture", False, "SkyLight")
    # a fixed engine cubemap, not a capture of the scene: captures are asynchronous, and a sky light
    # recaptured just before a SceneCapture lit every shadow black in the site close-ups
    cube = eal.load_asset(SKY_CUBEMAP) if eal.does_asset_exist(SKY_CUBEMAP) else None
    if cube is not None:
        gb.try_set(slc, "source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, "SkyLight")
        gb.try_set(slc, "cubemap", cube, "SkyLight")
    gb.try_set(slc, "lower_hemisphere_is_black", False, "SkyLight")
    gb.try_set(slc, "intensity", SKY_INTENSITY, "SkyLight")
    gb.try_set(slc, "light_color", unreal.Color(r=int(255 * SKY_TINT[0]), g=int(255 * SKY_TINT[1]),
                                               b=int(255 * SKY_TINT[2]), a=255), "SkyLight")
    fog = sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(cx, cy, -200), unreal.Rotator())
    gb.tag_actor(fog, map_id, folder, "GB_Fog")
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    gb.try_set(fc, "fog_density", 0.0015, "Fog")
    ppv = sub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(cx, cy, 0), unreal.Rotator())
    gb.tag_actor(ppv, map_id, folder, "GB_PostProcess")
    gb.try_set(ppv, "unbound", True)
    gb.try_set(ppv, "settings", lit_post_process())


# ---------------------------------------------------------------- cameras + captures
def bounds_cm(spec):
    """World X/Y extent of everything solid (walls included)."""
    bl = [b for b in spec["blocks"] if b["type"] != "outline"]
    return (min(b["rect"][0] for b in bl), min(b["rect"][1] for b in bl),
            max(b["rect"][2] for b in bl), max(b["rect"][3] for b in bl))


def hero_pose(spec):
    """Perspective pose from the floor plan's bottom edge (+X), 25 degrees round, looking at the
    map centre. Callouts are laid out to read from the top-down plan (screen up = -X); the first
    version looked from the attacker spawn, and on maps with the spawn at the top every callout
    read upside down."""
    x1, y1, x2, y2 = bounds_cm(spec)
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    ang = math.radians(HERO_AZIMUTH)
    radius = 0.5 * math.hypot(x2 - x1, y2 - y1)
    dist = radius / math.tan(math.radians(HERO_FOV / 2)) * 1.3
    pitch = math.radians(HERO_PITCH)
    px = cx + math.cos(ang) * dist * math.cos(pitch)
    py = cy + math.sin(ang) * dist * math.cos(pitch)
    pz = dist * math.sin(pitch)
    yaw = math.degrees(math.atan2(cy - py, cx - px))
    return unreal.Vector(px, py, pz), unreal.Rotator(roll=0.0, pitch=-HERO_PITCH, yaw=yaw)


def site_pose(spec, site=None):
    """Close-up of the first site, framed to fit with 4 m to spare, from the plan's bottom side: shows the
    crates, the plant spot and the raised position at a scale the overview can't."""
    if site is None:
        site = next((z for z in spec["zones"] if z.get("kind") == "site"), None)
    if site is None:
        return None, None
    x1, y1, x2, y2 = site["rect"]
    tx, ty, tz = (x1 + x2) / 2, (y1 + y2) / 2, site["z"][0]
    ang = math.radians(HERO_AZIMUTH)
    # fit the site plus 4 m each side into the 50 degree view, looking down at 60 degrees (above the
    # 6-8.5 m masses that ring every site)
    span = max(x2 - x1, y2 - y1) + 800.0
    d3 = (span / 2) / math.tan(math.radians(HERO_FOV / 2))
    dist, up = d3 * math.cos(math.radians(60)), d3 * math.sin(math.radians(60))
    px, py, pz = tx + math.cos(ang) * dist, ty + math.sin(ang) * dist, tz + up
    yaw = math.degrees(math.atan2(ty - py, tx - px))
    pitch = -math.degrees(math.atan2(up, dist))
    return unreal.Vector(px, py, pz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def build_overview_camera(map_id, spec):
    loc, rot = hero_pose(spec)
    sub = gb.actor_subsystem()
    cam = sub.spawn_actor_from_class(unreal.CameraActor, loc, rot)
    gb.tag_actor(cam, map_id, f"Greybox/{map_id}", "CAM_Overview")
    cc = cam.get_editor_property("camera_component")
    gb.try_set(cc, "field_of_view", HERO_FOV, "Camera")
    gb.try_set(cc, "aspect_ratio", HERO_PX[0] / HERO_PX[1], "Camera")
    return cam


def _capture(spec, out_png, w, h, loc, rot, ortho_width=None):
    world = gb.editor_world()
    sub = gb.actor_subsystem()
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
    try:
        comp = cap.get_editor_property("capture_component2d")
        rt = unreal.RenderingLibrary.create_render_target2d(
            world, w, h, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB, unreal.LinearColor(0, 0, 0, 1))
        if ortho_width:
            gb.try_set(comp, "projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC, "SceneCapture")
            gb.try_set(comp, "ortho_width", float(ortho_width), "SceneCapture")
        else:
            gb.try_set(comp, "fov_angle", HERO_FOV, "SceneCapture")
        gb.try_set(comp, "capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, "SceneCapture")
        gb.try_set(comp, "capture_every_frame", False, "SceneCapture")
        gb.try_set(comp, "capture_on_movement", False, "SceneCapture")
        gb.try_set(comp, "post_process_blend_weight", 1.0, "SceneCapture")
        gb.try_set(comp, "post_process_settings", lit_post_process(capture=True), "SceneCapture")
        gb.try_set(comp, "texture_target", rt, "SceneCapture")
        comp.capture_scene()
        out_dir, name = os.path.split(out_png)
        if os.path.exists(out_png):
            os.remove(out_png)
        unreal.RenderingLibrary.export_render_target(world, rt, out_dir, name)
        if not os.path.exists(out_png) and os.path.exists(out_png + ".png"):
            os.replace(out_png + ".png", out_png)
        if not os.path.exists(out_png):
            warn(f"capture wrote no {out_png}")
            return None
        log(f"captured {out_png} ({w}x{h})")
        return out_png
    except Exception as e:
        warn(f"capture {out_png} failed: {e}")
        return None
    finally:
        sub.destroy_actor(cap)


def capture_png(spec, spec_path):
    """Export renders/ue_3d_hero.png, ue_3d_site.png and ue_3d_top.png. Returns the hero path (or None)."""
    out_dir = os.path.join(os.path.dirname(os.path.abspath(spec_path)), "renders")
    os.makedirs(out_dir, exist_ok=True)
    loc, rot = hero_pose(spec)
    hero = _capture(spec, os.path.join(out_dir, "ue_3d_hero.png"), HERO_PX[0], HERO_PX[1], loc, rot)
    loc, rot = site_pose(spec)
    if loc is not None:
        _capture(spec, os.path.join(out_dir, "ue_3d_site.png"), HERO_PX[0], HERO_PX[1], loc, rot)
    cam = spec["camera"]
    w = 2048
    h = int(round(w * cam["ortho_height"] / cam["ortho_width"]))
    cx, cy = cam["center"]
    top = _capture(spec, os.path.join(out_dir, "ue_3d_top.png"), w, h,
                   unreal.Vector(cx, cy, gb.CAMERA_Z), gb.topdown_rotator(), cam["ortho_width"])
    return hero if (hero and top) else None


def no_marking_collision(map_id):
    """Floor markings (callout text, site borders, plant and post-plant marks) are paint, not
    geometry. TextRender collides by default, and set_collision_enabled alone did not stop line
    traces hitting the 1 cm marker cubes: the height probes found a post-plant mark 8 cm above a
    ramp (Quarry). The NoCollision profile does. Returns how many components were changed."""
    tag = f"gb:{map_id}"
    n = 0
    for a in gb.actor_subsystem().get_all_level_actors():
        if not any(str(t) == tag for t in a.tags):
            continue
        comp = None
        if isinstance(a, unreal.TextRenderActor):
            comp = a.get_component_by_class(unreal.TextRenderComponent)
        elif "/zones" in str(a.get_folder_path()) and isinstance(a, unreal.StaticMeshActor):
            comp = a.get_editor_property("static_mesh_component")
        if comp is None:
            continue
        comp.set_collision_profile_name("NoCollision")
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        n += 1
    return n


# ---------------------------------------------------------------- showreel
REEL_PX = (1920, 1080)
REEL_FPS = 24
REEL_MOVE_S = 3.0          # seconds to fly between two shots
REEL_HOLD_S = 0.7          # seconds to rest on each shot
REEL_TITLE_HOLD_S = 1.6    # the opening overview rests longer, under the title


def _look(pos, target):
    dx, dy, dz = target[0] - pos[0], target[1] - pos[1], target[2] - pos[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def frame_pose(rect, z, azimuth_deg, pad=800.0, pitch=65.0):
    """(position, target) of a camera on bearing azimuth_deg from the rect's centre, looking down at
    `pitch` degrees, far enough back that the rect plus `pad` on each side fills the 50 degree view."""
    x1, y1, x2, y2 = rect
    tx, ty = (x1 + x2) / 2, (y1 + y2) / 2
    span = max(x2 - x1, y2 - y1) + 2 * pad
    d3 = (span / 2) / math.tan(math.radians(HERO_FOV / 2))
    a, p_ = math.radians(azimuth_deg), math.radians(pitch)
    pos = (tx + math.cos(a) * d3 * math.cos(p_), ty + math.sin(a) * d3 * math.cos(p_), z + max(2000.0, d3 * math.sin(p_)))
    return pos, (tx, ty, z)


def reel_keys(spec):
    """Camera shots for the showreel, as (position, look-at target, caption, hold seconds):
    overview -> orbit -> over the attacker spawn -> every site in letter order -> top-down plan.
    Every shot stays 20 m or more above the ground, well over the 6-8.5 m wall masses, so a straight
    flight between two shots never passes through a wall."""
    x1, y1, x2, y2 = bounds_cm(spec)
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    radius = 0.5 * math.hypot(x2 - x1, y2 - y1)
    d_hero = radius / math.tan(math.radians(HERO_FOV / 2)) * 1.3
    keys = []

    def orbit(az, pitch, dist):
        a, p_ = math.radians(az), math.radians(pitch)
        return (cx + math.cos(a) * dist * math.cos(p_), cy + math.sin(a) * dist * math.cos(p_), dist * math.sin(p_))

    keys.append((orbit(HERO_AZIMUTH, HERO_PITCH, d_hero), (cx, cy, 0.0), "", REEL_TITLE_HOLD_S))
    keys.append((orbit(HERO_AZIMUTH - 55, 48, d_hero * 0.85), (cx, cy, 0.0), "", 0.2))
    atk = next((z for z in spec["zones"] if z.get("kind") == "spawn_atk"), None)
    if atk:
        # framed like a site, from the spawn's outer side looking into the map (v1 of the reel hung
        # 26 m up behind the spawn, and the outer wall masses filled the whole frame)
        ax, ay = (atk["rect"][0] + atk["rect"][2]) / 2, (atk["rect"][1] + atk["rect"][3]) / 2
        az = math.degrees(math.atan2(ay - cy, ax - cx))
        pos, tgt = frame_pose(atk["rect"], atk["z"][0], az, pad=1400.0, pitch=62.0)
        keys.append((pos, tgt, "Attacker spawn", REEL_HOLD_S))
    for site in sorted((z for z in spec["zones"] if z.get("kind") == "site"), key=lambda z: z.get("letter", "")):
        pos, tgt = frame_pose(site["rect"], site["z"][0], HERO_AZIMUTH, pad=500.0, pitch=66.0)
        keys.append((pos, tgt, f"{site.get('letter', '?')} site", REEL_HOLD_S))
    h = (radius * 1.05) / math.tan(math.radians(HERO_FOV / 2))
    keys.append(((cx + h * 0.04, cy, h), (cx, cy, 0.0), "Plan view", 1.2))
    return keys


def reel_frames(spec):
    """[(location, rotation, caption)] for every frame: eased flights between the shots, with the
    look-at target eased too, so the camera turns smoothly."""
    keys = reel_keys(spec)
    frames = []

    def ease(t):
        return t * t * (3 - 2 * t)

    for i, (pos, tgt, cap, hold) in enumerate(keys):
        for _ in range(int(round(hold * REEL_FPS))):
            frames.append((pos, tgt, cap))
        if i + 1 < len(keys):
            npos, ntgt, ncap, _ = keys[i + 1]
            n = int(round(REEL_MOVE_S * REEL_FPS))
            for k in range(1, n + 1):
                t = ease(k / n)
                p_ = tuple(a + (b - a) * t for a, b in zip(pos, npos))
                g_ = tuple(a + (b - a) * t for a, b in zip(tgt, ntgt))
                frames.append((p_, g_, ncap if t > 0.5 else cap))
    return [(unreal.Vector(*p_), _look(p_, g_), cap) for p_, g_, cap in frames]


class Reel:
    """Renders one map's showreel frames into out_dir (f_0000.png ...), a few per editor tick, with one
    SceneCapture2D and one render target reused for every frame. Writes reel.json when done:
    {"id", "name", "fps", "count", "captions": [...]} for the driver to caption and encode."""

    def __init__(self, spec, out_dir):
        self.spec, self.out_dir = spec, out_dir
        os.makedirs(out_dir, exist_ok=True)
        fov = HERO_FOV
        pov = os.path.join(out_dir, "pov.json")
        if os.path.exists(pov):                 # a first-person run planned offline by pov.py
            with open(pov, encoding="utf-8") as f:
                plan = json.load(f)
            fov = plan["fov"]
            self._boost_lights(plan.get("light_boost", {}))
            self.frames = [(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=p_, yaw=yw), "")
                           for x, y, z, p_, yw in plan["frames"]]
        else:
            self.frames = reel_frames(spec)
        self.i = 0
        world = gb.editor_world()
        self.world = world
        self.cap = gb.actor_subsystem().spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 5000),
                                                               unreal.Rotator())
        comp = self.cap.get_editor_property("capture_component2d")
        self.rt = unreal.RenderingLibrary.create_render_target2d(
            world, REEL_PX[0], REEL_PX[1], unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB,
            unreal.LinearColor(0, 0, 0, 1))
        for prop, val in (("fov_angle", fov),
                          ("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR),
                          ("capture_every_frame", False), ("capture_on_movement", False),
                          ("post_process_blend_weight", 1.0),
                          ("post_process_settings", lit_post_process(capture=True)),
                          ("texture_target", self.rt)):
            gb.try_set(comp, prop, val, "Reel")
        self.comp = comp

    def _boost_lights(self, boost):
        """Eye-level frames see mostly wall faces in shadow, lit only by the sky light: raise the sky
        and fill light for the run, and put the old values back in finish() (the level is not saved)."""
        self._restore = []
        comp_class = {"GB_SkyLight": unreal.SkyLightComponent, "GB_Fill": unreal.DirectionalLightComponent}
        for a in gb.actor_subsystem().get_all_level_actors():
            label = a.get_actor_label()
            if label in boost and label in comp_class:
                c = a.get_component_by_class(comp_class[label])
                if c:
                    old = c.get_editor_property("intensity")
                    c.set_intensity(old * boost[label])
                    self._restore.append((c, old))
        if self._restore:
            log(f"{self.spec['id']}: lights raised for the run ({', '.join(f'{k} x{v}' for k, v in boost.items())})")

    def step(self, n=3):
        """Render up to n frames. Returns True when the reel is finished."""
        for _ in range(n):
            if self.i >= len(self.frames):
                return self.finish()
            loc, rot, _ = self.frames[self.i]
            self.cap.set_actor_location_and_rotation(loc, rot, False, False)
            self.comp.capture_scene()
            unreal.RenderingLibrary.export_render_target(self.world, self.rt, self.out_dir, f"f_{self.i:04d}.png")
            self.i += 1
        return False

    def finish(self):
        try:
            gb.actor_subsystem().destroy_actor(self.cap)
        except Exception:
            pass
        for c, old in getattr(self, "_restore", []):
            c.set_intensity(old)
        with open(os.path.join(self.out_dir, "reel.json"), "w", encoding="utf-8") as f:
            json.dump({"id": self.spec["id"], "name": self.spec.get("name", self.spec["id"]), "fps": REEL_FPS,
                       "count": len(self.frames), "captions": [c for _, _, c in self.frames]}, f)
        log(f"{self.spec['id']}: showreel frames done ({len(self.frames)} frames, "
            f"{len(self.frames) / REEL_FPS:.1f} s)")
        return True


# ---------------------------------------------------------------- main
def build(spec_path, capture=True):
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    map_id = spec["id"]
    zones = spec.get("zones", [])
    log(f"building '{spec.get('name')}' v{spec.get('version', '?')} (3D) from {spec_path}")
    ensure_props()
    counts = {"blocks": 0, "zones": 0, "labels": 0}
    with unreal.ScopedEditorTransaction(f"Build 3D greybox {map_id}"):
        removed = gb.clear_previous(map_id)
        for b in spec.get("blocks", []):
            try:
                if build_block(map_id, b, zones) is not None:
                    counts["blocks"] += 1
            except Exception as e:
                warn(f"block {b.get('id')}: {e}")
        for z in zones:
            try:
                if z.get("kind") in ("spawn_atk", "spawn_def"):
                    text = z.get("label", z["id"])
                    room = z["rect"][3] - z["rect"][1]          # text runs along world -Y
                    z = dict(z, label_size=max(LABEL_MIN_SIZE, min(200.0, 0.85 * room / (CHAR_W * len(text)))))
                gb.build_zone_floorplan(map_id, z)       # painted borders, letters, plant marks
                counts["zones"] += 1
            except Exception as e:
                warn(f"zone {z.get('id')}: {e}")
        for lab in spec.get("labels", []):
            try:
                at = list(lab["at"])
                top = walk_top(spec, at[0], at[1], ("floor", "platform", "ramp"))
                extra = {}
                if top is not None:
                    at = [at[0], at[1], top + 5]
                    size, yaw, lx, ly = fit_label(spec, lab, top)
                    at = [lx, ly, top + 5]
                    extra = {"size": size, "flat_yaw": yaw}
                gb.build_label(map_id, dict(lab, at=at, display=lab["text"].upper(), **extra), color=gb.INK)
                counts["labels"] += 1
            except Exception as e:
                warn(f"label {lab.get('text')}: {e}")
        x1, y1, x2, y2 = bounds_cm(spec)
        build_lighting(map_id, ((x1 + x2) / 2, (y1 + y2) / 2), spec)
        build_ground(map_id, spec)
        atk = next((z for z in zones if z.get("kind") == "spawn_atk"), None)
        if atk:
            ax, ay = (atk["rect"][0] + atk["rect"][2]) / 2, (atk["rect"][1] + atk["rect"][3]) / 2
            yaw = math.degrees(math.atan2((y1 + y2) / 2 - ay, (x1 + x2) / 2 - ax))
            ps = gb.actor_subsystem().spawn_actor_from_class(
                unreal.PlayerStart, unreal.Vector(ax, ay, atk["z"][0] + 100), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            gb.tag_actor(ps, map_id, f"Greybox/{map_id}", "GB_PlayerStart")
        build_overview_camera(map_id, spec)
        no_marking_collision(map_id)
    log(f"removed {removed} old actors; spawned {counts['blocks']} blocks, {counts['zones']} zones, "
        f"{counts['labels']} labels (3D)")
    if capture:
        capture_png(spec, spec_path)
    return spec


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if "--reimport-props" in sys.argv:
        ensure_props(force=True)
    if not args:
        warn("usage: build_3d.py <spec.json> [--capture-only] [--reimport-props]")
        return
    if "--capture-only" in sys.argv:
        with open(args[0], encoding="utf-8") as f:
            capture_png(json.load(f), args[0])
        return
    build(args[0])


if not getattr(sys, "_gb_no_autorun", False):
    main()
