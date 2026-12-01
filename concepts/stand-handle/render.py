"""Blender headless: pictures of the two stand variants with the real device mesh."""
import math, os
import bpy
from mathutils import Matrix, Vector

S = os.path.dirname(os.path.abspath(__file__))
ASM = os.path.join(S, "..", "..", "build", "asm")
STL, OUT = S + "/stl", S + "/img"
SCALE = float(os.environ.get("SCALE", "1"))
RES = (int(1600 * SCALE), int(1200 * SCALE))
ONLY = os.environ.get("SHOTS", "").split(",") if os.environ.get("SHOTS") else None
XO = 108.4
MATS = {"black": ((0.035, 0.035, 0.038), 0.55, 0.0), "yellow": ((1.0, 0.62, 0.0), 0.5, 0.0), "steel": ((0.55, 0.56, 0.58), 0.3, 1.0),
        "floor": ((0.40, 0.40, 0.41), 0.9, 0.0), "device": ((0.16, 0.17, 0.19), 0.42, 0.85)}
CASE = [("base", "black"), ("base_yellow", "yellow"), ("lid_split", "black"), ("lid_yellow_split", "yellow"), ("latch_0", "yellow"),
        ("latch_1", "yellow"), ("latch_black_0", "black"), ("latch_black_1", "black"), ("hardware", "steel")]
FLIP = Matrix(((1, 0, 0, -XO), (0, -1, 0, 0), (0, 0, -1, 26), (0, 0, 0, 1)))
FILL = Vector((0.9, -0.5, 0.45))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 128; sc.cycles.use_denoising = True
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "METAL"; pr.get_devices()
    for d in pr.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception as e:
    print("GPU not used:", e)
sc.render.resolution_x, sc.render.resolution_y = RES
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.8, 0.82, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
sc.world = w
mats = {}
for n, (col, rough, metal) in MATS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    mats[n] = m
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 85; cam.data.sensor_width = 36; cam.data.clip_start, cam.data.clip_end = 10, 20000
sc.collection.objects.link(cam); sc.camera = cam
suns = []
for e, ang in ((3.2, 0.10), (0.7, 0.4)):
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = e; sun.data.angle = ang
    sc.collection.objects.link(sun); suns.append(sun)

def frame(x, y, z, o):
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = o; return m
def aim(ob, d, o):
    z = Vector(d).normalized(); x = z.orthogonal().normalized(); ob.matrix_world = frame(x, z.cross(x), z, Vector(o))
def build(parts, floor=0.0, hang=False):
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]: bpy.data.objects.remove(ob, do_unlink=True)
    obs = []
    for path, mat, flip in parts:
        bpy.ops.wm.stl_import(filepath=path)
        ob = bpy.context.selected_objects[0]
        ob.data.materials.clear(); ob.data.materials.append(mats[mat]); ob.select_set(False)
        if flip: ob.matrix_world = FLIP @ ob.matrix_world
        obs.append(ob)
    if hang:                                   # +x up, case bottom against a wall, peg under the grip
        rot = Matrix.Rotation(math.radians(-90), 4, "Y")
        for ob in obs: ob.matrix_world = rot @ ob.matrix_world
        bpy.ops.mesh.primitive_plane_add(size=9000); fl = bpy.context.active_object
        fl.matrix_world = frame(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)), Vector((2, 0, 0)))
        bpy.ops.mesh.primitive_cylinder_add(radius=4, depth=60, vertices=48); peg = bpy.context.active_object
        peg.matrix_world = frame(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((-28, 0, XO + 68.7 - 4.5)))
        peg.data.materials.append(mats["steel"]); peg.select_set(False)
    else:
        bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, floor)); fl = bpy.context.active_object
    fl.data.materials.append(mats["floor"]); fl.select_set(False)
    return obs
def shoot(obs, name, direction, target=None, width=None, key=(-0.55, -0.45, 1.0)):
    if ONLY and name not in ONLY: return
    z = Vector(direction).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x)
    pts = [ob.matrix_world @ Vector(c) for ob in obs for c in ob.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = Vector(target) if target else (lo + hi) / 2
    th = cam.data.sensor_width / 2 / cam.data.lens; tv = th * RES[1] / RES[0]
    dist = width / 2 / th if width else max(max((p - c).dot(z) + abs((p - c).dot(x)) / th, (p - c).dot(z) + abs((p - c).dot(y)) / tv) for p in pts) * 1.07
    cam.matrix_world = frame(x, y, z, c + z * dist)
    aim(suns[0], key, c); aim(suns[1], FILL, c)
    sc.render.filepath = os.path.join(OUT, name + ".jpg"); bpy.ops.render.render(write_still=True)
    print("SHOT", name)

os.makedirs(OUT, exist_ok=True)
case = [(os.path.join(ASM, n + ".stl"), m, False) for n, m in CASE]
st = lambda n, m: (os.path.join(STL, n + ".stl"), m, False)
R = (0.5, -0.5, 1.0)
for v in "ab":
    h = [st(v + "_black", "black"), st(v + "_yellow", "yellow")]
    obs = build(h + [st("dev", "device")], floor=0.5)
    shoot(obs, v + "_solo", (1.0, -0.9, 0.42), key=R)
    shoot(obs, v + "_side", (0.02, -1, 0.05), target=(XO + 42, 0, 88), width=300, key=(0.4, -1, 0.6))
    shoot(obs, v + "_detail", (0.9, -1, 0.45), target=(XO + 52, -56, 20), width=130, key=R)
    obs = build(h, floor=0.5)
    shoot(obs, v + "_handle", (0.9, -0.75, 0.75), key=R)
    shoot(obs, v + "_top", (0.45, 0, 1), target=(XO + 46, 0, 18), width=175, key=(0.3, -0.6, 1.0))
    obs = build(case + h + [st("dev", "device")])
    shoot(obs, v + "_case", (0.95, -1, 0.5), key=R)
    obs = build(case + h)
    shoot(obs, v + "_carry", (0.9, -1, 0.7), key=R)
    obs = build(case + h, hang=True)
    shoot(obs, v + "_hang", (-1, -0.75, 0.2), key=(-0.9, -0.5, 0.8))
