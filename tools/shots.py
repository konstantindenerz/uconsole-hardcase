"""Blender headless: pictures of the printed parts, straight on from every side (build/shots/*.png).

Run:  tools/shots.sh            (renders the section STLs first, then calls this script)

Orthographic camera, one raking key light from the upper left of every view: a 0.6 mm engraving does
not show in a straight-on view without shadows. The parts keep their print colours; the background is
transparent. Sets:
  base_*   the base as printed (build/print/base_black.stl + base_yellow.stl)
  cut_*    the base cut off at the height of the vent slits (build/shots/cut/*.stl)
  vent_*   the vent coupon of the fit test plate
  handle_* the stand handle as printed (build/print/handle_black.stl + handle_yellow.stl)
  case_*   the closed case (build/asm/*.stl)
  old_*    the base of an earlier build, if a directory with its STLs is given (before / after)
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(ROOT, "build", "shots")
OLD = ARGS[0] if ARGS else None
PRINT = os.path.join(ROOT, "build", "print")
ASM = os.path.join(ROOT, "build", "asm")
RES = (2000, 1500)
ONLY = os.environ.get("SHOTS", "").split(",") if os.environ.get("SHOTS") else None   # e.g. SHOTS=base_bottom,cut_slits

MATS = {
    "black":  dict(color=(0.035, 0.035, 0.038), rough=0.55, metal=0.0),
    "yellow": dict(color=(1.0, 0.62, 0.0), rough=0.50, metal=0.0),
    "steel":  dict(color=(0.55, 0.56, 0.58), rough=0.3, metal=1.0),
}
# view -> (direction from the part to the camera, up)
VIEWS = {
    "bottom":     ((0, 0, -1), (0, 1, 0)),
    "top":        ((0, 0, 1), (0, 1, 0)),
    "front":      ((0, -1, 0), (0, 0, 1)),
    "back":       ((0, 1, 0), (0, 0, 1)),
    "left":       ((-1, 0, 0), (0, 0, 1)),
    "right":      ((1, 0, 0), (0, 0, 1)),
    "iso":        ((-0.75, -1, 0.8), (0, 0, 1)),
    "iso_back":   ((0.75, 1, 0.8), (0, 0, 1)),
    "iso_bottom": ((-0.75, -1, -0.8), (0, 0, 1)),
}
KEY = (Vector((-0.6, 0.7, 0.55)), 4.0)     # towards the light, in camera axes (x right, y up, z to the viewer)
FILL = (Vector((0.7, -0.2, 0.7)), 1.0)


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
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
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.8, 0.8, 0.8, 1)
    bg.inputs[1].default_value = 0.5
    sc.world = world
    mats = {}
    for name, m in MATS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        b = mat.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*m["color"], 1)
        b.inputs["Roughness"].default_value = m["rough"]
        b.inputs["Metallic"].default_value = m["metal"]
        mats[name] = mat
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = 1, 6000
    sc.collection.objects.link(cam)
    sc.camera = cam
    suns = []
    for i, (_, energy) in enumerate((KEY, FILL)):
        sun = bpy.data.objects.new(f"sun{i}", bpy.data.lights.new(f"sun{i}", "SUN"))
        sun.data.energy = energy
        sun.data.angle = 0.03
        sc.collection.objects.link(sun)
        suns.append(sun)
    return sc, mats, cam, suns


def load(parts, mats):
    """parts: [(stl path, material)] -> objects; removes the previous set"""
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        bpy.data.objects.remove(ob, do_unlink=True)
    obs = []
    for path, mat in parts:
        bpy.ops.wm.stl_import(filepath=path)
        ob = bpy.context.selected_objects[0]
        ob.data.materials.clear()
        ob.data.materials.append(mats[mat])
        ob.select_set(False)
        obs.append(ob)
    return obs


def axes(view):
    d, up = (Vector(v).normalized() for v in VIEWS[view])
    x = up.cross(d).normalized()
    return x, d.cross(x), d


def frame(x, y, z, origin):
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = origin
    return m


def shoot(sc, cam, suns, obs, name, view, centre=None, width=None):
    if ONLY and name not in ONLY:
        return
    x, y, z = axes(view)
    pts = [ob.matrix_world @ Vector(c) for ob in obs for c in ob.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = Vector(centre) if centre else (lo + hi) / 2
    if width is None:
        w = max(p.dot(x) for p in pts) - min(p.dot(x) for p in pts)
        h = max(p.dot(y) for p in pts) - min(p.dot(y) for p in pts)
        width = max(w, h * RES[0] / RES[1]) * 1.08
    cam.data.ortho_scale = width
    cam.matrix_world = frame(x, y, z, c + z * 2000)
    for sun, (d, _) in zip(suns, (KEY, FILL)):
        to_light = (x * d.x + y * d.y + z * d.z).normalized()
        sx = to_light.orthogonal().normalized()
        sun.matrix_world = frame(sx, to_light.cross(sx), to_light, c)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name, f"{width:.0f} mm wide")


def main():
    os.makedirs(OUT, exist_ok=True)
    sc, mats, cam, suns = setup()
    two = lambda d, black="base_black", yellow="base_yellow": [
        (os.path.join(d, black + ".stl"), "black"), (os.path.join(d, yellow + ".stl"), "yellow")]
    honeycomb = dict(view="bottom", centre=(-52, 46, 0), width=70)      # a piece of the grip field
    slits = dict(view="left", centre=(-108, 42.5, 14), width=64)         # one group of vent slits

    obs = load(two(PRINT), mats)
    for v in ("bottom", "top", "front", "back", "left", "right", "iso", "iso_bottom"):
        shoot(sc, cam, suns, obs, f"base_{v}", v)
    shoot(sc, cam, suns, obs, "base_honeycomb", **honeycomb)
    shoot(sc, cam, suns, obs, "base_slits", **slits)

    cut = os.path.join(OUT, "cut")
    if os.path.exists(os.path.join(cut, "base_black.stl")):
        VIEWS["cut"] = ((-0.55, 0, 1), (0, 1, 0))
        obs = load(two(cut), mats)
        shoot(sc, cam, suns, obs, "cut_slits", "cut", centre=(-105.5, 42.5, 14), width=40)

    obs = load(two(PRINT, "fit_vent", "fit_vent_yellow"), mats)
    VIEWS["vent"] = ((-1, -0.55, 0.6), (0, 0, 1))
    shoot(sc, cam, suns, obs, "vent_iso", "vent")
    shoot(sc, cam, suns, obs, "vent_bottom", "bottom")

    obs = load(two(PRINT, "handle_black", "handle_yellow"), mats)       # stand handle as printed: top, front of the grip, hook side
    shoot(sc, cam, suns, obs, "handle_top", "top")
    shoot(sc, cam, suns, obs, "handle_front", "right")
    shoot(sc, cam, suns, obs, "handle_iso", "iso")

    case = [("base", "black"), ("base_yellow", "yellow"), ("lid_split", "black"), ("lid_yellow_split", "yellow"),
            ("latch_0", "yellow"), ("latch_1", "yellow"), ("latch_black_0", "black"), ("latch_black_1", "black"),
            ("hardware", "steel"), ("handle", "black"), ("handle_yellow", "yellow"), ("handle_clip", "black")]
    obs = load([(os.path.join(ASM, n + ".stl"), m) for n, m in case], mats)
    for v in ("top", "bottom", "front", "back", "left", "right", "iso", "iso_back"):
        shoot(sc, cam, suns, obs, f"case_{v}", v)

    if OLD:
        obs = load(two(OLD), mats)
        shoot(sc, cam, suns, obs, "old_bottom", "bottom")
        shoot(sc, cam, suns, obs, "old_honeycomb", **honeycomb)
        shoot(sc, cam, suns, obs, "old_slits", **slits)


main()
