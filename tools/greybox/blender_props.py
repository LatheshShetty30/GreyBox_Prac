"""Generate the greybox prop meshes in Blender and export them as FBX for Unreal.

Runs INSIDE Blender (tested with 4.5), headless:
    "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup \
        -P tools/greybox/blender_props.py -- assets/props

run_ue_build.py --3d calls this automatically when the FBX files are missing or older than this script.

Props (sizes in metres, pivot at the bottom centre, +X forward, Z up):
  SM_GB_Crate_100   2.0 x 2.0 x 1.0   one wide crate              (cover boxes 200 x 200 x 100 cm)
  SM_GB_Crate_160   2.0 x 2.0 x 1.6   one tall crate, mid band    (cover boxes 200 x 200 x 160 cm)
  SM_GB_Crate_200   2.0 x 2.0 x 2.0   two 1 m crates stacked      (cover boxes 200 x 200 x 200 cm)
  SM_GB_Wedge       1.0 x 1.0 x 1.0   solid ramp wedge rising to +X (scaled per ramp in Unreal)

Each crate's silhouette fills its full box exactly (the frame sits on the faces, it never sticks out),
so sightlines and collision match the spec's cover block. Two material slots: "Body" and "Trim";
Unreal assigns its own greybox materials to them. Collision is a UCX_ box (crates) or a UCX_ wedge.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

TRIM = 0.08      # frame beam thickness (m)
INSET = 0.03     # body panels sit this far inside the frame faces
BEVEL = 0.012


def out_dir():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    here = os.path.dirname(os.path.abspath(__file__))
    d = argv[0] if argv else os.path.join(here, "..", "..", "assets", "props")
    os.makedirs(d, exist_ok=True)
    return os.path.abspath(d)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0


def material(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    return m


def add_box(bm, cx, cy, cz, sx, sy, sz, mat_index):
    """Axis-aligned box centred at (cx, cy, cz) with full sizes (sx, sy, sz)."""
    res = bmesh.ops.create_cube(bm, size=1.0,
                                matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mat_index


def crate_layer(bm, w, d, z0, h, band=False):
    """One crate occupying [-w/2, w/2] x [-d/2, d/2] x [z0, z0 + h]: an inset body plus a frame of
    12 edge beams (and an optional horizontal mid band), all inside the outer box."""
    t = TRIM
    add_box(bm, 0, 0, z0 + h / 2, w - 2 * INSET, d - 2 * INSET, h - 2 * INSET, 0)   # body
    hx, hy = w / 2 - t / 2, d / 2 - t / 2
    for sx in (-1, 1):                      # vertical posts
        for sy in (-1, 1):
            add_box(bm, sx * hx, sy * hy, z0 + h / 2, t, t, h, 1)
    for zz in (z0 + t / 2, z0 + h - t / 2) + ((z0 + h / 2,) if band else ()):
        for sy in (-1, 1):                  # beams along X
            add_box(bm, 0, sy * hy, zz, w, t, t, 1)
        for sx in (-1, 1):                  # beams along Y
            add_box(bm, sx * hx, 0, zz, t, d, t, 1)
    # one diagonal brace on each side face, drawn as a thin slab rotated in the face plane
    for axis in ("x", "y"):
        for s in (-1, 1):
            L, H = (w if axis == "x" else d) - 2 * t, h - 2 * t
            if band:
                H = h / 2 - 1.5 * t
            ang = math.atan2(H, L)
            length = math.hypot(L, H)
            for zc in ((z0 + h / 2,) if not band else (z0 + h / 4, z0 + 3 * h / 4)):
                if axis == "x":
                    m = (Matrix.Translation((0, s * (d / 2 - INSET / 2), zc)) @ Matrix.Rotation(ang * s, 4, "Y")
                         @ Matrix.Diagonal((length, INSET * 0.9, t * 0.8, 1.0)))
                else:
                    m = (Matrix.Translation((s * (w / 2 - INSET / 2), 0, zc)) @ Matrix.Rotation(-ang * s, 4, "X")
                         @ Matrix.Diagonal((INSET * 0.9, length, t * 0.8, 1.0)))
                res = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
                for f in {f for v in res["verts"] for f in v.link_faces}:
                    f.material_index = 1


def mesh_object(name, build, mats):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    build(bm)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    return ob


def collision_box(name, w, d, h):
    me = bpy.data.meshes.new(f"UCX_{name}_00")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, h / 2)) @ Matrix.Diagonal((w, d, h, 1.0)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f"UCX_{name}_00", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bevel(ob):
    mod = ob.modifiers.new("bevel", "BEVEL")
    mod.width = BEVEL
    mod.segments = 1
    mod.limit_method = "ANGLE"


def export(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="X", axis_up="Z",
                             object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             bake_space_transform=True, add_leaf_bones=False, use_custom_props=False)
    print(f"[props] wrote {path}")


def wedge(bm):
    """Unit wedge: bottom face 1 x 1 at z = 0, centred on the origin; top slope rises from z = 0 at
    x = -0.5 to z = 1 at x = +0.5."""
    v = [bm.verts.new(p) for p in ((-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0),
                                   (0.5, -0.5, 1), (0.5, 0.5, 1))]
    for f in ((0, 3, 2, 1), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2), (0, 4, 5, 3)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def main():
    d = out_dir()
    reset()
    body = material("Body", (0.55, 0.36, 0.17))
    trim = material("Trim", (0.28, 0.17, 0.08))
    crates = {
        "SM_GB_Crate_100": lambda bm: crate_layer(bm, 2.0, 2.0, 0.0, 1.0),
        "SM_GB_Crate_160": lambda bm: crate_layer(bm, 2.0, 2.0, 0.0, 1.6, band=True),
        "SM_GB_Crate_200": lambda bm: (crate_layer(bm, 2.0, 2.0, 0.0, 1.0), crate_layer(bm, 2.0, 2.0, 1.0, 1.0)),
    }
    heights = {"SM_GB_Crate_100": 1.0, "SM_GB_Crate_160": 1.6, "SM_GB_Crate_200": 2.0}
    for name, build in crates.items():
        reset()
        body = material("Body", (0.55, 0.36, 0.17))
        trim = material("Trim", (0.28, 0.17, 0.08))
        ob = mesh_object(name, build, [body, trim])
        bevel(ob)
        col = collision_box(name, 2.0, 2.0, heights[name])
        export([ob, col], os.path.join(d, f"{name}.fbx"))

    reset()
    ramp = material("Body", (0.45, 0.55, 0.40))
    ob = mesh_object("SM_GB_Wedge", wedge, [ramp])
    col = mesh_object("UCX_SM_GB_Wedge_00", wedge, [])
    export([ob, col], os.path.join(d, "SM_GB_Wedge.fbx"))


main()
