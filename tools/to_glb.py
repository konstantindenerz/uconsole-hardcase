"""Blender headless: assemble build/asm/*.stl into build/case.glb for the viewer.

Run:  blender -b -P tools/to_glb.py
Units stay in millimetres (1 glTF unit = 1 mm). Moving parts get their origin
on their rotation axis so the viewer can animate them with a plain rotation.x.
"""
import json
import os

import bmesh
import bpy
from mathutils import Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASM = os.path.join(ROOT, "build", "asm")
META = json.load(open(os.path.join(ROOT, "build", "meta.json")))

HY, HZ = META["hinge"]
LPY, LPZ = META["latch_pivot"]
LX = META["latch_xs"]

MATS = {
    "black":  dict(color=(0.018, 0.018, 0.020), rough=0.88, metal=0.0),
    "yellow": dict(color=(1.0, 0.62, 0.0), rough=0.50, metal=0.0),
    "tpu":    dict(color=(1.0, 0.62, 0.0), rough=0.55, metal=0.0),
    "device": dict(color=(0.10, 0.105, 0.115), rough=0.45, metal=0.7),
    "screen": dict(color=(0.01, 0.03, 0.05), rough=0.15, metal=0.0, emit=(0.0, 0.25, 0.35)),
    "keys":   dict(color=(0.03, 0.03, 0.035), rough=0.7, metal=0.0),
    "steel":  dict(color=(0.55, 0.56, 0.58), rough=0.3, metal=1.0),
}

# name -> (material, pivot or None)
PARTS = {
    "base": ("black", None),
    "base_yellow": ("yellow", None),
    "vault_cover": ("yellow", None),
    "tpu_tray": ("tpu", None),
    "tpu_lid": ("tpu", (0, HY, HZ)),
    "hardware": ("steel", None),
    "handle": ("black", None),
    "handle_yellow": ("yellow", None),
    "handle_clip": ("black", None),
    "handle_plug": ("black", None),
    "latch_0": ("yellow", (LX[0], LPY, LPZ)),
    "latch_1": ("yellow", (LX[1], LPY, LPZ)),
    "latch_black_0": ("black", (LX[0], LPY, LPZ)),
    "latch_black_1": ("black", (LX[1], LPY, LPZ)),
}
for g in ("split",):   # chosen QR layout A
    PARTS[f"lid_{g}"] = ("black", (0, HY, HZ))
    PARTS[f"lid_yellow_{g}"] = ("yellow", (0, HY, HZ))


def make_mat(name, color, rough, metal, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 1.0
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
mats = {k: make_mat(k, **v) for k, v in MATS.items()}

for name, (mat, pivot) in PARTS.items():
    path = os.path.join(ASM, f"{name}.stl")
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    ob.name = ob.data.name = name
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.materials.clear()
    ob.data.materials.append(mats[mat])
    bpy.context.view_layer.objects.active = ob
    if pivot:
        bpy.context.scene.cursor.location = pivot
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    ob.select_set(False)

# ---- the real uConsole (official ClockworkPi model, GPL-3.0), placed like uconsole_env() in the SCAD
# OBJ axes: x = width, y = thickness (front +), z = length.  Case: X = length, Y = width, Z = up.
OBJ = os.path.join(ROOT, "ref", "uconsole.obj")
OBJ_Z0, OBJ_Y0, DEV_LEN = -81.22, 11.73, META["dev"][0]
DX = META["dev_pos"][0] - DEV_LEN / 2 - OBJ_Z0
DZ = META["dev_pos"][2] - OBJ_Y0
M = Matrix(((0, 0, 1, DX), (1, 0, 0, 0), (0, 1, 0, DZ), (0, 0, 0, 1)))
DEV_MATS = {"object_1": "keys", "object_2": "steel", "object_3": "steel", "object_4": "steel", "object_5": "steel"}
if os.path.exists(OBJ):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.obj_import(filepath=OBJ, forward_axis="Y", up_axis="Z")
    parts = list(bpy.context.selected_objects)
    for ob in parts:
        key = ob.name.split(".")[0]
        ob.matrix_world = M @ ob.matrix_world
        ob.data.materials.clear()
        ob.data.materials.append(mats[DEV_MATS.get(key, "device")])
        mod = ob.modifiers.new("dec", "DECIMATE")
        mod.ratio = 0.07 if len(ob.data.polygons) > 20000 else 0.5
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    dev = bpy.context.view_layer.objects.active
    dev.name = dev.data.name = "uconsole"
    # screen glass (not part of the model): 5" 16:9 window in the front panel
    bpy.ops.mesh.primitive_plane_add(size=1)
    scr = bpy.context.active_object
    scr.name = scr.data.name = "uconsole_screen"
    scr.scale = (66, 116, 1)
    scr.location = (-41 + DX, 0, 40.2 + DZ)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    scr.data.materials.append(mats["screen"])
else:
    print("WARNING: ref/uconsole.obj missing, viewer will show no device")

out = os.path.join(ROOT, "build", "case.glb")
# no normals: the viewer renders with flatShading (crisp hard-surface look, ~40 % smaller file)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True,
                          export_apply=True, use_selection=False, export_normals=False)
print("WROTE", out, os.path.getsize(out))
