"""Blender headless: product pictures for the site (docs/renders/<group>/<name>.jpg).

Run:  tools/render.sh          after tools/build.sh (reads build/asm/*.stl, build/meta.json, ref/uconsole.obj)
      SHOTS=case/top,vault/open tools/render.sh   renders only those

Perspective camera, grey studio floor, Cycles. Parts keep their print colours, TPU is shown yellow.
The device is placed like tools/to_glb.py (in the case) and tools/standcheck.py (in the stand).
"""
import json
import math
import os

import bpy
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASM = os.path.join(ROOT, "build", "asm")
OUT = os.path.join(ROOT, "docs", "renders")
META = json.load(open(os.path.join(ROOT, "build", "meta.json")))
RES = (1600, 1200)
ONLY = os.environ["SHOTS"].split(",") if os.environ.get("SHOTS") else None

HY, HZ = META["hinge"]
LPY, LPZ = META["latch_pivot"]
XO = META["outer"][0] / 2
VAULT_CX = META["inner"][0] / 2 - META["vault_w"] / 2
BLK_TOP = META["rim_z"] - 2.8 - 4          # cover_z - 4 in src/uconsole_case.scad

MATS = {
    "black":  ((0.020, 0.020, 0.022), 0.6, 0.0),
    "yellow": ((1.0, 0.62, 0.0), 0.5, 0.0),
    "tpu":    ((1.0, 0.62, 0.0), 0.55, 0.0),
    "steel":  ((0.55, 0.56, 0.58), 0.3, 1.0),
    "device": ((0.10, 0.105, 0.115), 0.45, 0.7),
    "keys":   ((0.03, 0.03, 0.035), 0.7, 0.0),
    "card":   ((0.06, 0.06, 0.065), 0.35, 0.0),
    "label":  ((0.75, 0.04, 0.04), 0.45, 0.0),
    "sim":    ((0.85, 0.85, 0.82), 0.4, 0.0),
    "floor":  ((0.40, 0.40, 0.41), 0.9, 0.0),
}
# name -> (material, hinge axis (y, z) or None)
PARTS = {
    "base": ("black", None), "base_yellow": ("yellow", None), "vault_cover": ("yellow", None),
    "hardware": ("steel", None), "tpu_tray": ("tpu", None), "tpu_lid": ("tpu", "lid"),
    "lid_split": ("black", "lid"), "lid_yellow_split": ("yellow", "lid"),
    "latch_0": ("yellow", "latch"), "latch_1": ("yellow", "latch"),
    "latch_black_0": ("black", "latch"), "latch_black_1": ("black", "latch"),
    "handle": ("black", None), "handle_yellow": ("yellow", None), "handle_clip": ("black", None), "handle_plug": ("black", None),
}
CASE = ["base", "base_yellow", "vault_cover", "hardware", "lid_split", "lid_yellow_split",
        "latch_0", "latch_1", "latch_black_0", "latch_black_1"]
TPU = ["tpu_tray", "tpu_lid"]
HANDLE = ["handle", "handle_yellow", "handle_clip", "handle_plug"]


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 128
    sc.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception as e:                      # no GPU: Cycles renders on the CPU
        print("GPU not used:", e)
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.8, 0.8, 0.82, 1)
    bg.inputs[1].default_value = 0.55
    sc.world = world
    mats = {}
    for name, (col, rough, metal) in MATS.items():
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        mats[name] = m
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens, cam.data.sensor_width = 85, 36
    cam.data.clip_start, cam.data.clip_end = 10, 20000
    sc.collection.objects.link(cam)
    sc.camera = cam
    suns = []
    for energy, angle in ((3.2, 0.10), (0.7, 0.4)):
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy, sun.data.angle = energy, angle
        sc.collection.objects.link(sun)
        suns.append(sun)
    bpy.ops.mesh.primitive_plane_add(size=9000)
    floor = bpy.context.active_object
    floor.name = "floor"
    floor.data.materials.append(mats["floor"])
    return sc, cam, suns, mats, floor


def mesh(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.select_set(False)
    return ob


def load_parts(mats):
    obs = {}
    for name, (mat, _) in PARTS.items():
        bpy.ops.wm.stl_import(filepath=os.path.join(ASM, name + ".stl"))
        obs[name] = mesh(bpy.context.selected_objects[0], mats[mat])
    return obs


def load_device(mats):
    """The official uConsole mesh in OBJ coordinates, decimated; None if ref/uconsole.obj is missing."""
    path = os.path.join(ROOT, "ref", "uconsole.obj")
    if not os.path.exists(path):
        print("WARNING: ref/uconsole.obj missing, no device in the pictures")
        return None
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.obj_import(filepath=path, forward_axis="Y", up_axis="Z")
    parts = list(bpy.context.selected_objects)
    for ob in parts:
        steel = ob.name.split(".")[0] in ("object_2", "object_3", "object_4", "object_5")
        keys = ob.name.split(".")[0] == "object_1"
        ob.data.materials.clear()
        ob.data.materials.append(mats["steel" if steel else "keys" if keys else "device"])
        if len(ob.data.polygons) > 20000:
            ob.modifiers.new("dec", "DECIMATE").ratio = 0.15
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    dev = bpy.context.view_layer.objects.active
    dev.select_set(False)
    return dev


def device_in_case(dev):
    obj_z0, obj_y0, length = -81.22, 11.73, META["dev"][0]      # same numbers as tools/to_glb.py
    dx = META["dev_pos"][0] - length / 2 - obj_z0
    dz = META["dev_pos"][2] - obj_y0
    return Matrix(((0, 0, 1, dx), (1, 0, 0, 0), (0, 1, 0, dz), (0, 0, 0, 1)))


def device_in_stand(dev):
    th, p, dc, back = 20.0, (54.0, 6.5), 0.3, 11.0              # same pose as tools/standcheck.py
    ymin = min(v.co.y for v in dev.data.vertices)
    zmax = max(v.co.z for v in dev.data.vertices)
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    u0, z0 = p[0] + dc / 2 * (c - s), p[1] + dc / 2 * (s + c)
    return Matrix([[0, c, s, XO + u0 - (ymin + back) * c - zmax * s], [1, 0, 0, 0],
                   [0, s, -c, z0 - (ymin + back) * s + zmax * c], [0, 0, 0, 1]])


def cards(mats):
    """4 microSD and 2 nano-SIM standing in the slots of the card block, plus the SIM pin."""
    obs = []

    def box(size, centre, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
        ob = bpy.context.active_object
        ob.scale = size
        bpy.ops.object.transform_apply(scale=True)
        obs.append(mesh(ob, mats[mat]))
    for y in (-1, 4, 9, 14):
        box((11.0, 0.8, 15.0), (VAULT_CX, y, BLK_TOP - 11 + 7.5), "card")
        box((9.0, 0.1, 3.5), (VAULT_CX, y - 0.42, BLK_TOP + 1.8), "label")    # printed face, so the cards read as cards
    for y in (-11, -7):
        box((12.3, 0.67, 8.8), (VAULT_CX, y, BLK_TOP - 5.5 + 4.4), "sim")
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=19, vertices=24, location=(VAULT_CX, -16, BLK_TOP - 15 + 9.5))
    obs.append(mesh(bpy.context.active_object, mats["steel"]))
    return obs


def pose(obs, lid=0.0, latch=0.0, explode=0.0):
    for name, (_, axis) in PARTS.items():
        ob = obs[name]
        ob.matrix_world = Matrix.Identity(4)
        if axis == "lid":
            ob.matrix_world = (Matrix.Translation((0, HY, HZ)) @ Matrix.Rotation(math.radians(-lid), 4, "X")
                               @ Matrix.Translation((0, -HY, -HZ)))
        elif axis == "latch":
            ob.matrix_world = (Matrix.Translation((0, LPY, LPZ)) @ Matrix.Rotation(math.radians(latch), 4, "X")
                               @ Matrix.Translation((0, -LPY, -LPZ)))
    if explode:
        for name, dz in (("tpu_tray", 45), ("lid_split", 150), ("lid_yellow_split", 150), ("tpu_lid", 110)):
            obs[name].matrix_world = Matrix.Translation((0, 0, dz)) @ obs[name].matrix_world


def show(all_obs, visible):
    for ob in all_obs:
        ob.hide_render = ob not in visible


def frame(x, y, z, origin):
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = origin
    return m


def aim(ob, d, origin):
    z = Vector(d).normalized()
    x = z.orthogonal().normalized()
    ob.matrix_world = frame(x, z.cross(x), z, Vector(origin))


def shoot(sc, cam, suns, visible, name, direction, target=None, width=None, key=(-0.55, -0.45, 1.0), up=(0, 0, 1)):
    if ONLY and name not in ONLY:
        return
    z = Vector(direction).normalized()
    x = Vector(up).cross(z).normalized()
    y = z.cross(x)
    pts = [ob.matrix_world @ Vector(c) for ob in visible for c in ob.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = Vector(target) if target else (lo + hi) / 2
    th = cam.data.sensor_width / 2 / cam.data.lens
    tv = th * RES[1] / RES[0]
    if width:
        dist = width / 2 / th
    else:
        dist = max(max((p - c).dot(z) + abs((p - c).dot(x)) / th, (p - c).dot(z) + abs((p - c).dot(y)) / tv)
                   for p in pts) * 1.08
    cam.matrix_world = frame(x, y, z, c + z * dist)
    aim(suns[0], key, c)
    aim(suns[1], (0.9, -0.5, 0.45), c)
    sc.render.filepath = os.path.join(OUT, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name)


def main():
    sc, cam, suns, mats, floor = setup()
    obs = load_parts(mats)
    dev = load_device(mats)
    card_obs = cards(mats)
    every = list(obs.values()) + card_obs + ([dev] if dev else [])
    dev_case = device_in_case(dev) if dev else None
    dev_stand = device_in_stand(dev) if dev else None
    devs = [dev] if dev else []
    part = lambda names: [obs[n] for n in names]
    s = lambda vis, *a, **k: (show(every, vis), shoot(sc, cam, suns, vis, *a, **k))

    floor.location.z = 0
    if dev:
        dev.matrix_world = dev_case
    # closed case
    pose(obs)
    closed = part(CASE)
    s(closed, "case/top", (0, -0.0001, 1), up=(0, 1, 0), key=(-0.5, 0.6, 1.0))
    s(closed, "case/iso", (-0.75, -1, 0.65))
    s(closed, "case/back", (0.6, 1, 0.45), key=(0.4, 0.9, 1.0))
    s(closed, "case/latch", (-0.35, -1, 0.35), target=(-62, -82, 22), width=80)
    flip = Matrix.Translation((0, 0, META["top_z"])) @ Matrix.Rotation(math.pi, 4, "Y")   # upside down on the floor
    for ob in closed:
        ob.matrix_world = flip @ ob.matrix_world
    s(closed, "case/bottom", (-0.5, -0.7, 1))

    # opened
    pose(obs, lid=110, latch=105)
    s(closed + part(TPU), "open/empty", (-0.6, -1, 0.95))
    s(closed + part(TPU) + devs, "open/device", (-0.6, -1, 0.95))
    pose(obs, lid=180, latch=105)
    s(closed + part(TPU) + devs, "open/flat", (-0.35, -0.6, 1))

    # TPU inserts
    pose(obs)
    s(part(["tpu_tray"]), "tpu/tray", (0, -0.0001, 1), up=(0, 1, 0), key=(-0.5, 0.6, 1.0))
    pose(obs, lid=180)
    s(part(["tpu_lid"]), "tpu/lid_insert", (-0.3, -0.5, 1), key=(-0.5, 0.6, 1.0))
    pose(obs, explode=1)
    s(part(["base", "base_yellow", "hardware"] + TPU + ["lid_split", "lid_yellow_split"]) + devs,
      "tpu/exploded", (-0.8, -1, 0.55))

    # DATA//VAULT
    pose(obs, lid=110, latch=105)
    s(closed + part(TPU), "vault/closed", (0.55, -0.8, 1), target=(VAULT_CX, -5, 34), width=150)
    vis = [o for o in closed if o is not obs["vault_cover"]] + part(TPU) + card_obs
    s(vis, "vault/open", (0.45, -0.75, 1), target=(VAULT_CX, -2, 30), width=85)

    # stand handle
    pose(obs)
    s(closed + part(HANDLE), "handle/case", (0.95, -1, 0.55), key=(0.5, -0.5, 1.0))
    s(part(HANDLE), "handle/solo", (0.9, -0.75, 0.75), key=(0.5, -0.5, 1.0))
    if dev:
        dev.matrix_world = dev_stand
        floor.location.z = 0.5
        s(part(HANDLE) + devs, "handle/stand", (1.0, -0.9, 0.42), key=(0.5, -0.5, 1.0))
        s(closed + part(HANDLE) + devs, "handle/case_stand", (0.95, -1, 0.5), key=(0.5, -0.5, 1.0))
        floor.location.z = 0

    # hanging on a wall peg by the handle: case bottom against the wall, +x up
    rot = Matrix.Rotation(math.radians(-90), 4, "Y")
    hang = closed + part(HANDLE)
    for ob in hang:
        ob.matrix_world = rot @ ob.matrix_world
    floor.location.z = -5000
    bpy.ops.mesh.primitive_plane_add(size=9000)
    wall = mesh(bpy.context.active_object, mats["floor"])
    wall.matrix_world = frame(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)), Vector((2, 0, 0)))
    bpy.ops.mesh.primitive_cylinder_add(radius=4, depth=60, vertices=48)
    peg = mesh(bpy.context.active_object, mats["steel"])
    peg.matrix_world = frame(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((-28, 0, XO + 68.7 - 4.5)))
    s(hang + [peg], "handle/hang", (-1, -0.75, 0.2), key=(-0.9, -0.5, 0.8))


main()
