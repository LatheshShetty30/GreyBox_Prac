"""Build a greybox in the currently open UE5 level from a map spec JSON.

Runs INSIDE Unreal Editor (Python Editor Script Plugin enabled). Two ways to run:

  1. Output Log, Cmd mode:
       py "D:/Valorant maps greybox/tools/greybox/build_greybox.py" "D:/Valorant maps greybox/maps/<id>/spec.json"
  2. Tools > Execute Python Script... -> this file (uses tools/greybox/active_map.txt)

Two modes, picked from the spec:

  * PLAYABLE (spec has no "camera", e.g. 00_metrics_gym): lit, coloured blocks, zones as
    TriggerBoxes, a PlayerStart. Used for walking timings in PIE.
  * FLOOR PLAN (spec has a "camera" block, i.e. compiled by mapgen.py): a static greyscale
    visualisation. Unlit greyscale materials, black outline strips (no collision), flat
    labels, an orthographic top-down CameraActor that PIE starts in, a game mode with NO
    pawn (no movement, no controls), and a SceneCapture2D that exports
    maps/<id>/renders/ue_topdown.png.

Extra args:  --capture-only   re-export ue_topdown.png without rebuilding (use after shaders finish).

Re-running deletes only the actors from the previous build of the same map id
(tag "gb:<id>"). The build is one transaction: Ctrl+Z undoes it.
Self-contained on purpose (no imports from the repo), because UE's Python path differs.
"""
import json
import math
import os
import sys

import unreal

REPO_ROOT_FALLBACK = r"D:\Valorant maps greybox"
CUBE_PATH = "/Engine/BasicShapes/Cube.Cube"                       # 100x100x100, pivot at centre
GB_DIR = "/Game/Greybox"
MAT_DIR = f"{GB_DIR}/Materials"
BASE_MAT_NAME = "M_GB_Base"          # lit: VectorParameter "Color" -> Base Color
FLAT_MAT_NAME = "M_GB_Flat"          # unlit: VectorParameter "Color" -> Emissive Color
TEXT_MAT_NAME = "M_GB_TextUnlit"     # unlit copy of the engine text material (flat labels)
GAME_MODE_NAME = "GM_StaticView"     # GameModeBase subclass with no default pawn
RAMP_THICKNESS = 20.0

# ---- PLAYABLE mode colours (linear), used by the metrics gym
TYPE_RGB = {
    "floor": (0.45, 0.45, 0.45),
    "platform": (0.33, 0.40, 0.48),
    "ramp": (0.30, 0.45, 0.33),
    "wall": (0.10, 0.10, 0.11),
    "cover": (0.60, 0.42, 0.20),
    "ceiling": (0.15, 0.17, 0.24),
    "mechanic": (0.95, 0.40, 0.02),
    "outline": (0.0, 0.0, 0.0),
}
ZONE_COLORS = {  # sRGB 0-255 for TriggerBox outline / labels
    "site": (224, 49, 49), "plant": (194, 37, 92), "spawn_atk": (217, 72, 15),
    "spawn_def": (25, 113, 194), "area": (92, 95, 102),
}

# ---- FLOOR PLAN palette (sRGB hex). Keep identical to render_floorplan.GREYS.
GREYS = {
    "paper": "#ffffff",
    "floor0": "#f7f7f7", "plat1": "#ececec", "plat2": "#e0e0e0", "plat3": "#d3d3d3",
    "site": "#e6e6e6", "spawn": "#f1f1f1", "ramp": "#dcdcdc",
    "cover": "#9c9c9c", "wall": "#3a3a3a", "outline": "#000000",
    "dash": "#777777",
}
INK = (17, 17, 17)            # callout text
SITE_LETTER = (170, 170, 170)  # big faint site letter
DASH_LEN, DASH_GAP, DASH_W = 100.0, 80.0, 12.0
PAPER_Z = (-80.0, -60.0)
CAMERA_Z = 20000.0


def repo_root():
    try:
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    except NameError:
        return REPO_ROOT_FALLBACK


def parse_args(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    flags = {a for a in argv if a.startswith("--")}
    args = [a for a in argv if not a.startswith("-")]
    if args:
        return args[0], flags
    root = repo_root()
    with open(os.path.join(root, "tools", "greybox", "active_map.txt"), encoding="utf-8") as f:
        return os.path.join(root, f.read().strip()), flags


def log(msg):
    unreal.log(f"[greybox] {msg}")


def warn(msg):
    unreal.log_warning(f"[greybox] {msg}")


def srgb_to_linear(hex_color):
    h = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def try_set(obj, prop, value, what=""):
    try:
        obj.set_editor_property(prop, value)
        return True
    except Exception as e:
        warn(f"{what or type(obj).__name__}.{prop}: {e}")
        return False


def editor_world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


# ---------------------------------------------------------------- materials
_parent_cache = {}
_mat_cache = {}


def get_parent_material(name, unlit):
    """M_GB_Base (lit, Color -> Base Color) or M_GB_Flat (unlit, Color -> Emissive)."""
    if name in _parent_cache:
        return _parent_cache[name]
    path = f"{MAT_DIR}/{name}"
    eal = unreal.EditorAssetLibrary
    if eal.does_asset_exist(path):
        mat = eal.load_asset(path)
    else:
        mel = unreal.MaterialEditingLibrary
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        mat = tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
        col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -500, 0)
        col.set_editor_property("parameter_name", "Color")
        col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1.0))
        if unlit:
            mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
            mel.connect_material_property(col, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        else:
            mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
            rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, 250)
            rough.set_editor_property("r", 0.85)
            mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.recompile_material(mat)
        eal.save_asset(path)
        log(f"created {path}")
    _parent_cache[name] = mat
    return mat


def get_material(key, rgb_linear, unlit):
    """MI_GB_<key> (lit) or MI_GBF_<key> (unlit). Parent and colour are re-applied every
    build, so instances made by older script versions get fixed automatically."""
    name = f"{'MI_GBF_' if unlit else 'MI_GB_'}{key}"
    if name in _mat_cache:
        return _mat_cache[name]
    path = f"{MAT_DIR}/{name}"
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    mi = None
    try:
        parent = get_parent_material(FLAT_MAT_NAME if unlit else BASE_MAT_NAME, unlit)
        if eal.does_asset_exist(path):
            mi = eal.load_asset(path)
        else:
            tools = unreal.AssetToolsHelpers.get_asset_tools()
            mi = tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant,
                                    unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, parent)
        r, g, b = rgb_linear
        # The setter's return value is unreliable in UE 5.6 (it returned False on every call
        # while the value was stored correctly), so check by reading the value back.
        mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(r, g, b, 1.0))
        got = mel.get_material_instance_vector_parameter_value(mi, "Color")
        if abs(got.r - r) > 1e-3 or abs(got.g - g) > 1e-3 or abs(got.b - b) > 1e-3:
            warn(f"{name}: 'Color' reads back as ({got.r:.3f}, {got.g:.3f}, {got.b:.3f}), "
                 f"wanted ({r:.3f}, {g:.3f}, {b:.3f})")
        mel.update_material_instance(mi)
        eal.save_asset(path)
    except Exception as e:  # cosmetic only, never block the build
        warn(f"material {name} failed: {e}")
        mi = None
    _mat_cache[name] = mi
    return mi


def get_text_material(template):
    """M_GB_TextUnlit: a copy of the engine's text material switched to Unlit, with whatever fed
    Base Color (the text colour) wired into Emissive. The default text material is lit, and the
    floor-plan levels have no lights, so every label rendered black whatever its colour."""
    if TEXT_MAT_NAME in _parent_cache:
        return _parent_cache[TEXT_MAT_NAME]
    path = f"{MAT_DIR}/{TEXT_MAT_NAME}"
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    mat = None
    try:
        if eal.does_asset_exist(path):
            mat = eal.load_asset(path)
            ok = (mat.get_editor_property("shading_model") == unreal.MaterialShadingModel.MSM_UNLIT
                  and mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_EMISSIVE_COLOR))
            if not ok:                       # left over from a failed attempt: rebuild it
                eal.delete_asset(path)
                mat = None
        if mat is None:
            src = template.get_path_name().split(".")[0]
            mat = eal.duplicate_asset(src, path)
            prop = unreal.MaterialProperty.MP_BASE_COLOR
            node = mel.get_material_property_input_node(mat, prop)
            if node is None:
                raise RuntimeError(f"{src} has nothing connected to Base Color")
            out_name = mel.get_material_property_input_node_output_name(mat, prop)
            mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
            if not mel.connect_material_property(node, out_name or "", unreal.MaterialProperty.MP_EMISSIVE_COLOR):
                raise RuntimeError("could not wire the text colour into Emissive")
            mel.recompile_material(mat)
            eal.save_asset(path)
            log(f"created {path} (unlit copy of {src})")
    except Exception as e:
        warn(f"unlit text material failed: {e}; labels will render black")
        mat = None
    _parent_cache[TEXT_MAT_NAME] = mat
    return mat


def floorplan_key(b):
    """Same rule as render_floorplan.surface_color."""
    t, s = b["type"], b.get("style", "")
    if t in ("floor", "platform"):
        if s in ("site", "spawn"):
            return s
        top = b["z"][1]
        return "floor0" if top <= 0 else "plat1" if top <= 150 else "plat2" if top <= 300 else "plat3"
    return t if t in GREYS else "wall"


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


def spawn_cube(map_id, label, folder, center, size, rotator, material, collide=True):
    sub = actor_subsystem()
    mesh = unreal.EditorAssetLibrary.load_asset(CUBE_PATH)
    actor = sub.spawn_actor_from_object(mesh, unreal.Vector(*center), rotator)
    actor.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    tag_actor(actor, map_id, folder, label)
    smc = actor.get_editor_property("static_mesh_component")
    if material is not None:
        smc.set_material(0, material)
    if not collide:
        smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        smc.set_editor_property("cast_shadow", False)
    return actor


def build_block(map_id, b, flat):
    x1, y1, x2, y2 = b["rect"]
    z0, z1 = b["z"]
    t = b["type"]
    folder = f"Greybox/{map_id}/{t}"
    label = f"GB_{b['id']}"
    if flat:
        key = floorplan_key(b)
        mat = get_material(key, srgb_to_linear(GREYS[key]), unlit=True)
    else:
        mat = get_material(t, TYPE_RGB.get(t, (0.5, 0.5, 0.5)), unlit=False)
    collide = t != "outline"

    if t != "ramp":
        center = ((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2)
        size = (x2 - x1, y2 - y1, z1 - z0)
        return spawn_cube(map_id, label, folder, center, size, unreal.Rotator(), mat, collide)

    # Ramp: a thin slab whose top surface runs from z0 (low edge) to z1 (high edge).
    rise_dir = b.get("rise", "+x")
    axis = rise_dir[1]
    run = (x2 - x1) if axis == "x" else (y2 - y1)
    width = (y2 - y1) if axis == "x" else (x2 - x1)
    height = z1 - z0
    pitch = math.degrees(math.atan2(height, run))
    slope_len = math.hypot(run, height)
    yaw = {"+x": 0.0, "-x": 180.0, "+y": 90.0, "-y": -90.0}[rise_dir]
    drop = (RAMP_THICKNESS / 2) / max(math.cos(math.radians(pitch)), 1e-3)
    center = ((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2 - drop)
    size = (slope_len, width, RAMP_THICKNESS)
    return spawn_cube(map_id, label, folder, center, size,
                      unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), mat, collide)


def build_label(map_id, lab, label_name=None, color=None):
    """One TextRender per label.
    Standing labels (gym): the text is two-sided, readable from the front and mirrored from
    behind (verified in UE 5.6); default yaw 180 faces -X, toward the spawn side.
    Flat labels ("flat": true): pitch 90 lays the text face-up so it reads correctly from the
    top-down camera (screen up = -X, screen right = -Y)."""
    at = lab["at"]
    pos = unreal.Vector(at[0], at[1], at[2] if len(at) > 2 else 200)
    safe = "".join(c if c.isalnum() else "_" for c in lab["text"])[:40]
    if lab.get("flat"):
        # "flat_yaw" (3D levels) turns the laid-down text in the floor plane; -90 reads bottom-to-top
        rot = unreal.Rotator(roll=0.0, pitch=90.0, yaw=float(lab.get("flat_yaw", 0.0)))
    else:
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(lab.get("yaw", 180)))
    sub = actor_subsystem()
    actor = sub.spawn_actor_from_class(unreal.TextRenderActor, pos, rot)
    tag_actor(actor, map_id, f"Greybox/{map_id}/labels", label_name or f"LBL_{safe}")
    try:
        tr = actor.get_component_by_class(unreal.TextRenderComponent)
        tr.set_text(lab.get("display", lab["text"]))
        tr.set_world_size(float(lab.get("size", 100)))
        tr.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_LEFT if lab.get("align") == "left"
                                    else unreal.HorizTextAligment.EHTA_CENTER)
        tr.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        if color:
            tr.set_text_render_color(unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        if lab.get("flat"):
            mat = get_text_material(tr.get_material(0))
            if mat is not None:
                tr.set_text_material(mat)
                if color:
                    # The unlit text material emits the vertex colour as LINEAR, and the sRGB
                    # capture then encodes it (sRGB 170 came out as 213). Pre-linearise so the
                    # PNG shows the palette value (8-bit steps: ink 17 lands at ~13).
                    lin = srgb_to_linear("#%02x%02x%02x" % tuple(color))
                    c = [int(round(v * 255)) for v in lin]
                    tr.set_text_render_color(unreal.Color(r=c[0], g=c[1], b=c[2], a=255))
    except Exception as e:
        warn(f"label '{lab['text']}': {e}")
    return actor


def build_zone_playable(map_id, z):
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


def dashes_along(a, b):
    """Split [a, b] into dash intervals."""
    out, p = [], a
    while p < b:
        out.append((p, min(p + DASH_LEN, b)))
        p += DASH_LEN + DASH_GAP
    return out


def build_zone_floorplan(map_id, z):
    """Sites and spawns: dashed border just above the floor, a big faint letter and a tag.
    Plant spots: an X in a square. Post-plant positions: a small dark square."""
    x1, y1, x2, y2 = z["rect"]
    floor_z = z["z"][0]
    kind = z.get("kind", "")
    mat = get_material("dash", srgb_to_linear(GREYS["dash"]), unlit=True)
    folder = f"Greybox/{map_id}/zones"
    zt = floor_z + 1.0
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    if kind == "plant":
        ink = get_material("ink", srgb_to_linear("#111111"), unlit=True)
        s_ = x2 - x1
        for i, (dx, dy) in enumerate(((s_, DASH_W), (s_, DASH_W), (DASH_W, s_), (DASH_W, s_))):
            off = [(0, -s_ / 2), (0, s_ / 2), (-s_ / 2, 0), (s_ / 2, 0)][i]
            spawn_cube(map_id, f"ZP_{z['id']}_{i}", folder, (cx + off[0], cy + off[1], zt + 2),
                       (dx, dy, 1.0), unreal.Rotator(), ink, collide=False)
        for i, yaw in enumerate((45.0, -45.0)):
            spawn_cube(map_id, f"ZP_{z['id']}_x{i}", folder, (cx, cy, zt + 2), (s_ * 1.2, DASH_W * 1.5, 1.0),
                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), ink, collide=False)
        return
    if kind == "post":
        ink = get_material("ink", srgb_to_linear("#111111"), unlit=True)
        spawn_cube(map_id, f"ZQ_{z['id']}", folder, (cx, cy, zt + 2), (90.0, 90.0, 1.0),
                   unreal.Rotator(), ink, collide=False)
        return
    n = 0
    for (a, c) in dashes_along(y1, y2):          # edges along Y at x1 and x2
        for x in (x1, x2):
            spawn_cube(map_id, f"ZD_{z['id']}_{n}", folder, (x, (a + c) / 2, zt),
                       (DASH_W, c - a, 1.0), unreal.Rotator(), mat, collide=False)
            n += 1
    for (a, c) in dashes_along(x1, x2):          # edges along X at y1 and y2
        for y in (y1, y2):
            spawn_cube(map_id, f"ZD_{z['id']}_{n}", folder, ((a + c) / 2, y, zt),
                       (c - a, DASH_W, 1.0), unreal.Rotator(), mat, collide=False)
            n += 1
    text = z.get("label", z["id"]).upper()
    if kind == "site":
        letter = z.get("letter") or text[:1]
        build_label(map_id, {"text": letter, "at": [cx, cy, floor_z + 3], "size": 1400, "flat": True},
                    f"LBL_site_letter_{z['id']}", color=SITE_LETTER)
        # tag in the top-left corner (screen): low X, high Y
        build_label(map_id, {"text": text, "at": [x1 + 110, y2 - 80, floor_z + 4], "size": 120,
                             "flat": True, "align": "left"}, f"LBL_site_tag_{z['id']}", color=INK)
    else:
        build_label(map_id, {"text": text, "at": [cx, cy, floor_z + 4], "size": z.get("label_size", 200),
                             "flat": True},
                    f"LBL_spawn_{z['id']}", color=INK)


def build_paper(map_id, cam):
    cx, cy = cam["center"]
    w = cam["ortho_width"] * 1.6
    h = cam["ortho_height"] * 1.6
    mat = get_material("paper", srgb_to_linear(GREYS["paper"]), unlit=True)
    # screen width runs along world Y, screen height along world X
    return spawn_cube(map_id, "GB_paper", f"Greybox/{map_id}", (cx, cy, sum(PAPER_Z) / 2),
                      (h, w, PAPER_Z[1] - PAPER_Z[0]), unreal.Rotator(), mat, collide=False)


def flat_post_process():
    """Post-process settings for the editor viewport and the PIE camera: manual exposure at 1.0,
    no filmic tone curve, neutral local exposure (the project template sets its contrast
    scales to 0.8), no gamut expansion or blue correction, no bloom / vignette / grain / blur.
    Close to neutral, not exact: the tonemapper still crushes the darkest greys a little.
    The exported PNG does not use this; see capture_png."""
    pps = unreal.PostProcessSettings()
    wanted = [
        ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
        ("auto_exposure_apply_physical_camera_exposure", False),
        ("auto_exposure_bias", 0.0),
        ("tone_curve_amount", 0.0),
        ("local_exposure_highlight_contrast_scale", 1.0),
        ("local_exposure_shadow_contrast_scale", 1.0),
        ("local_exposure_detail_strength", 1.0),
        ("expand_gamut", 0.0),
        ("blue_correction", 0.0),
        ("bloom_intensity", 0.0),
        ("vignette_intensity", 0.0),
        ("film_grain_intensity", 0.0),
        ("motion_blur_amount", 0.0),
        ("lens_flare_intensity", 0.0),
        ("ambient_occlusion_intensity", 0.0),
    ]
    for prop, val in wanted:
        if try_set(pps, f"override_{prop}", True, "PostProcessSettings"):
            try_set(pps, prop, val, "PostProcessSettings")
    return pps


def build_post_volume(map_id, pps):
    sub = actor_subsystem()
    ppv = sub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator())
    tag_actor(ppv, map_id, f"Greybox/{map_id}", "GB_FlatPostProcess")
    try_set(ppv, "unbound", True)
    try_set(ppv, "settings", pps)
    return ppv


def topdown_rotator():
    # pitch -90 looks straight down; yaw 180 puts -X at the top of the screen and -Y on the
    # right, the same orientation as the UE Top viewport and the 2D previews.
    return unreal.Rotator(roll=0.0, pitch=-90.0, yaw=180.0)


def build_camera(map_id, cam, pps):
    sub = actor_subsystem()
    cx, cy = cam["center"]
    actor = sub.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(cx, cy, CAMERA_Z), topdown_rotator())
    tag_actor(actor, map_id, f"Greybox/{map_id}", "CAM_TopDown")
    cc = actor.get_editor_property("camera_component")
    try_set(cc, "projection_mode", unreal.CameraProjectionMode.ORTHOGRAPHIC, "Camera")
    try_set(cc, "ortho_width", float(cam["ortho_width"]), "Camera")
    try_set(cc, "constrain_aspect_ratio", True, "Camera")
    try_set(cc, "aspect_ratio", float(cam["ortho_width"]) / float(cam["ortho_height"]), "Camera")
    for prop, val in (("auto_calculate_ortho_planes", False), ("ortho_near_clip_plane", 0.0),
                      ("ortho_far_clip_plane", CAMERA_Z * 2)):
        try:
            cc.set_editor_property(prop, val)
        except Exception:
            pass  # property names differ between engine versions; defaults are fine
    try_set(cc, "post_process_blend_weight", 1.0, "Camera")
    try_set(cc, "post_process_settings", pps, "Camera")
    # PIE starts looking through this camera (no pawn, no input: see ensure_static_game_mode)
    try_set(actor, "auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0, "CameraActor")
    return actor


def ensure_static_game_mode():
    """GM_StaticView: GameModeBase with no default pawn and no HUD. PIE then has nothing
    to move or control; the view comes from CAM_TopDown."""
    path = f"{GB_DIR}/{GAME_MODE_NAME}"
    eal = unreal.EditorAssetLibrary
    try:
        if eal.does_asset_exist(path):
            bp = eal.load_asset(path)
        else:
            factory = unreal.BlueprintFactory()
            factory.set_editor_property("parent_class", unreal.GameModeBase)
            bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                GAME_MODE_NAME, GB_DIR, unreal.Blueprint, factory)
        cls = unreal.BlueprintEditorLibrary.generated_class(bp)
        cdo = unreal.get_default_object(cls)
        try_set(cdo, "default_pawn_class", None, GAME_MODE_NAME)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_asset(path)
        ws = editor_world().get_world_settings()
        try_set(ws, "default_game_mode", cls, "WorldSettings")
    except Exception as e:
        warn(f"static game mode: {e} (PIE may spawn the default pawn; the static camera still works)")


def capture_png(spec, spec_path):
    """Render the top-down view with a SceneCapture2D and export renders/ue_topdown.png.
    Returns the PNG path, or None on failure."""
    cam = spec["camera"]
    map_id = spec["id"]
    world = editor_world()
    w_px, h_px = int(cam["px"][0]), int(cam["px"][1])
    out_dir = os.path.join(os.path.dirname(os.path.abspath(spec_path)), "renders")
    os.makedirs(out_dir, exist_ok=True)
    sub = actor_subsystem()
    cx, cy = cam["center"]
    cap = sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(cx, cy, CAMERA_Z), topdown_rotator())
    try:
        comp = cap.get_editor_property("capture_component2d")
        # Exact greys: post-processing off entirely (no exposure, tonemapper, vignette or local
        # exposure), so the unlit emissive values reach the target untouched, and an sRGB
        # target so they are encoded the same way as the palette. With a plain RGBA8 target
        # the linear values were stored as-is (site #e6e6e6 came out 202 instead of 230).
        rt = unreal.RenderingLibrary.create_render_target2d(
            world, w_px, h_px, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB,
            unreal.LinearColor(1, 1, 1, 1))
        try_set(comp, "projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC, "SceneCapture")
        try_set(comp, "ortho_width", float(cam["ortho_width"]), "SceneCapture")
        try_set(comp, "capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, "SceneCapture")
        try_set(comp, "capture_every_frame", False, "SceneCapture")
        try_set(comp, "capture_on_movement", False, "SceneCapture")
        try_set(comp, "show_flag_settings",
                [unreal.EngineShowFlagsSetting(show_flag_name="PostProcessing", enabled=False)],
                "SceneCapture")
        try_set(comp, "texture_target", rt, "SceneCapture")
        comp.capture_scene()
        target = os.path.join(out_dir, "ue_topdown.png")
        if os.path.exists(target):
            os.remove(target)
        unreal.RenderingLibrary.export_render_target(world, rt, out_dir, "ue_topdown.png")
        # Some engine versions append their own extension; normalise to ue_topdown.png.
        for extra in (target + ".png", os.path.join(out_dir, "ue_topdown.png.hdr"),
                      os.path.join(out_dir, "ue_topdown.hdr")):
            if not os.path.exists(target) and os.path.exists(extra):
                os.replace(extra, target if extra.endswith(".png") else extra)
        if not os.path.exists(target):
            warn(f"capture for {map_id}: export wrote no ue_topdown.png in {out_dir}")
            return None
        log(f"captured {target} ({w_px}x{h_px})")
        return target
    except Exception as e:
        warn(f"capture failed for {map_id}: {e}")
        return None
    finally:
        sub.destroy_actor(cap)


# ---------------------------------------------------------------- main
def build(spec_path, capture=True):
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    map_id = spec["id"]
    flat = "camera" in spec
    log(f"building '{spec.get('name')}' v{spec.get('version', '?')} "
        f"({'floor plan' if flat else 'playable'}) from {spec_path}")

    counts = {"blocks": 0, "zones": 0, "labels": 0}
    with unreal.ScopedEditorTransaction(f"Build greybox {map_id}"):
        removed = clear_previous(map_id)
        for b in spec.get("blocks", []):
            try:
                build_block(map_id, b, flat)
                counts["blocks"] += 1
            except Exception as e:
                warn(f"block {b.get('id')}: {e}")
        for z in spec.get("zones", []):
            try:
                if flat:
                    build_zone_floorplan(map_id, z)
                else:
                    build_zone_playable(map_id, z)
                counts["zones"] += 1
            except Exception as e:
                warn(f"zone {z.get('id')}: {e}")
        for lab in spec.get("labels", []):
            try:
                if flat:
                    lab = dict(lab, display=lab["text"].upper())
                build_label(map_id, lab, color=INK if flat else None)
                counts["labels"] += 1
            except Exception as e:
                warn(f"label {lab.get('text')}: {e}")
        if flat:
            pps = flat_post_process()
            build_paper(map_id, spec["camera"])
            build_post_volume(map_id, pps)
            build_camera(map_id, spec["camera"], pps)
            ensure_static_game_mode()
        elif spec.get("player_start"):
            sub = actor_subsystem()
            ps = sub.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(*spec["player_start"]),
                                            unreal.Rotator())
            tag_actor(ps, map_id, f"Greybox/{map_id}", "GB_PlayerStart")

    log(f"removed {removed} old actors; spawned {counts['blocks']} blocks, "
        f"{counts['zones']} zones, {counts['labels']} labels")
    if flat and capture:
        capture_png(spec, spec_path)
    return spec


def main():
    spec_path, flags = parse_args()
    if "--capture-only" in flags:
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        if "camera" not in spec:
            warn("--capture-only needs a floor-plan spec (one with a 'camera' block)")
            return
        capture_png(spec, spec_path)
        return
    build(spec_path)


# build_all_maps.py sets sys._gb_no_autorun before importing this file as a module.
if not getattr(sys, "_gb_no_autorun", False):
    main()
