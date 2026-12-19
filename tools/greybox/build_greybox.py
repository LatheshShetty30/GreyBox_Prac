"""Build a greybox in the currently open UE5 level from a map spec JSON.

Runs INSIDE Unreal Editor (Python Editor Script Plugin enabled). Two ways to run:

  1. Output Log, Cmd mode:
       py "D:/Valorant maps greybox/tools/greybox/build_greybox.py" "D:/Valorant maps greybox/maps/<id>/spec.json"
  2. Tools > Execute Python Script... -> this file (uses tools/greybox/active_map.txt)

Re-running deletes only the actors from the previous build of the same map id
(tag "gb:<id>"). The whole build is one transaction: Ctrl+Z undoes it.
Self-contained on purpose (no imports from the repo), because UE's Python path differs.
"""
import json
import math
import os
import sys

import unreal

REPO_ROOT_FALLBACK = r"D:\Valorant maps greybox"
CUBE_PATH = "/Engine/BasicShapes/Cube.Cube"                       # 100x100x100, pivot at centre
PARENT_MAT_PATH = "/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"
MAT_DIR = "/Game/Greybox/Materials"
RAMP_THICKNESS = 20.0

# Linear colours per block type (keep in step with specio.TYPE_COLORS roughly)
TYPE_RGB = {
    "floor": (0.45, 0.45, 0.45),
    "platform": (0.33, 0.40, 0.48),
    "ramp": (0.30, 0.45, 0.33),
    "wall": (0.10, 0.10, 0.11),
    "cover": (0.60, 0.42, 0.20),
    "ceiling": (0.15, 0.17, 0.24),
    "mechanic": (0.95, 0.40, 0.02),
}
ZONE_COLORS = {  # sRGB 0-255 for TriggerBox outline / labels
    "site": (224, 49, 49), "plant": (194, 37, 92), "spawn_atk": (217, 72, 15),
    "spawn_def": (25, 113, 194), "area": (92, 95, 102),
}


def repo_root():
    try:
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    except NameError:
        return REPO_ROOT_FALLBACK


def spec_path_from_args():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if args:
        return args[0]
    root = repo_root()
    with open(os.path.join(root, "tools", "greybox", "active_map.txt"), encoding="utf-8") as f:
        return os.path.join(root, f.read().strip())


def log(msg):
    unreal.log(f"[greybox] {msg}")


def warn(msg):
    unreal.log_warning(f"[greybox] {msg}")


# ---------------------------------------------------------------- materials
_mat_cache = {}


def get_material(block_type):
    if block_type in _mat_cache:
        return _mat_cache[block_type]
    name = f"MI_GB_{block_type}"
    path = f"{MAT_DIR}/{name}"
    eal = unreal.EditorAssetLibrary
    mi = None
    try:
        if eal.does_asset_exist(path):
            mi = eal.load_asset(path)
        else:
            parent = eal.load_asset(PARENT_MAT_PATH)
            if parent is None:
                warn(f"parent material not found: {PARENT_MAT_PATH}")
            else:
                tools = unreal.AssetToolsHelpers.get_asset_tools()
                mi = tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant,
                                        unreal.MaterialInstanceConstantFactoryNew())
                mel = unreal.MaterialEditingLibrary
                mel.set_material_instance_parent(mi, parent)
                r, g, b = TYPE_RGB.get(block_type, (0.5, 0.5, 0.5))
                ok = mel.set_material_instance_vector_parameter_value(
                    mi, "Color", unreal.LinearColor(r, g, b, 1.0))
                if not ok:
                    warn(f"{name}: parent has no 'Color' parameter; block colours will be default")
                mel.update_material_instance(mi)
                eal.save_asset(path)
    except Exception as e:  # cosmetic only, never block the build
        warn(f"material {name} failed: {e}")
        mi = None
    _mat_cache[block_type] = mi
    return mi


# ---------------------------------------------------------------- spawning
def actor_subsystem():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def tag_actor(actor, map_id, folder, label):
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    actor.set_editor_property("tags", [unreal.Name("greybox"), unreal.Name(f"gb:{map_id}")])


def clear_previous(map_id):
    sub = actor_subsystem()
    tag = f"gb:{map_id}"
    old = [a for a in sub.get_all_level_actors() if any(str(t) == tag for t in a.tags)]
    if old:
        sub.destroy_actors(old)
    return len(old)


def spawn_cube(map_id, label, folder, center, size, rotator, block_type):
    sub = actor_subsystem()
    mesh = unreal.EditorAssetLibrary.load_asset(CUBE_PATH)
    actor = sub.spawn_actor_from_object(mesh, unreal.Vector(*center), rotator)
    actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    tag_actor(actor, map_id, folder, label)
    mat = get_material(block_type)
    if mat is not None:
        actor.get_editor_property("static_mesh_component").set_material(0, mat)
    return actor


def build_block(map_id, b):
    x1, y1, x2, y2 = b["rect"]
    z0, z1 = b["z"]
    t = b["type"]
    folder = f"Greybox/{map_id}/{t}"
    label = f"GB_{b['id']}"

    if t != "ramp":
        center = ((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2)
        size = (x2 - x1, y2 - y1, z1 - z0)
        return spawn_cube(map_id, label, folder, center, size, unreal.Rotator(), t)

    # Ramp: a thin slab whose top surface runs from z0 (low edge) to z1 (high edge).
    rise_dir = b.get("rise", "+x")
    axis = rise_dir[1]
    run = (x2 - x1) if axis == "x" else (y2 - y1)
    width = (y2 - y1) if axis == "x" else (x2 - x1)
    height = z1 - z0
    pitch = math.degrees(math.atan2(height, run))
    slope_len = math.hypot(run, height)
    yaw = {"+x": 0.0, "-x": 180.0, "+y": 90.0, "-y": -90.0}[rise_dir]
    # Lower the slab by half its thickness (measured perpendicular) so its top sits on the slope line.
    drop = (RAMP_THICKNESS / 2) / max(math.cos(math.radians(pitch)), 1e-3)
    center = ((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2 - drop)
    size = (slope_len, width, RAMP_THICKNESS)
    return spawn_cube(map_id, label, folder, center, size,
                      unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), t)


def build_zone(map_id, z):
    x1, y1, x2, y2 = z["rect"]
    z0, z1 = z["z"]
    sub = actor_subsystem()
    center = unreal.Vector((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2)
    actor = sub.spawn_actor_from_class(unreal.TriggerBox, center, unreal.Rotator())
    tag_actor(actor, map_id, f"Greybox/{map_id}/zones", f"ZONE_{z['id']}")
    try:
        box = actor.get_component_by_class(unreal.BoxComponent)
        box.set_box_extent(unreal.Vector((x2 - x1) / 2, (y2 - y1) / 2, (z1 - z0) / 2))
        r, g, bl = ZONE_COLORS.get(z.get("kind"), (92, 95, 102))
        box.set_editor_property("shape_color", unreal.Color(r=r, g=g, b=bl, a=255))
    except Exception as e:
        warn(f"zone {z['id']}: {e}")
    label = z.get("label", z["id"])
    build_label(map_id, {"text": label, "at": [(x1 + x2) / 2, (y1 + y2) / 2, z1 + 50], "size": 120},
                f"LBL_zone_{z['id']}", color=ZONE_COLORS.get(z.get("kind")))
    return actor


def build_label(map_id, lab, label_name=None, color=None):
    at = lab["at"]
    pos = unreal.Vector(at[0], at[1], at[2] if len(at) > 2 else 200)
    sub = actor_subsystem()
    actor = sub.spawn_actor_from_class(unreal.TextRenderActor, pos,
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(lab.get("yaw", 0))))
    safe = "".join(c if c.isalnum() else "_" for c in lab["text"])[:40]
    tag_actor(actor, map_id, f"Greybox/{map_id}/labels", label_name or f"LBL_{safe}")
    try:
        tr = actor.get_component_by_class(unreal.TextRenderComponent)
        tr.set_text(lab["text"])
        tr.set_world_size(float(lab.get("size", 100)))
        tr.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
        tr.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        if color:
            tr.set_text_render_color(unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    except Exception as e:
        warn(f"label '{lab['text']}': {e}")
    return actor


def build_player_start(map_id, p):
    sub = actor_subsystem()
    actor = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(*p), unreal.Rotator())
    tag_actor(actor, map_id, f"Greybox/{map_id}", "GB_PlayerStart")


# ---------------------------------------------------------------- main
def main():
    path = spec_path_from_args()
    with open(path, encoding="utf-8") as f:
        spec = json.load(f)
    map_id = spec["id"]
    log(f"building '{spec.get('name')}' v{spec.get('version', '?')} from {path}")

    counts = {"blocks": 0, "zones": 0, "labels": 0}
    with unreal.ScopedEditorTransaction(f"Build greybox {map_id}"):
        removed = clear_previous(map_id)
        for b in spec.get("blocks", []):
            try:
                build_block(map_id, b)
                counts["blocks"] += 1
            except Exception as e:
                warn(f"block {b.get('id')}: {e}")
        for z in spec.get("zones", []):
            try:
                build_zone(map_id, z)
                counts["zones"] += 1
            except Exception as e:
                warn(f"zone {z.get('id')}: {e}")
        for lab in spec.get("labels", []):
            try:
                build_label(map_id, lab)
                counts["labels"] += 1
            except Exception as e:
                warn(f"label {lab.get('text')}: {e}")
        if spec.get("player_start"):
            build_player_start(map_id, spec["player_start"])

    log(f"removed {removed} old actors; spawned {counts['blocks']} blocks, "
        f"{counts['zones']} zones, {counts['labels']} labels")


main()
