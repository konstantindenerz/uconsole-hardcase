"""Blender headless: the stand handle vs the real uConsole (official ClockworkPi mesh, GPL-3.0, not in the repo).

Run:  blender -b -P tools/standcheck.py          after tools/build.sh (reads build/asm/*.stl and ref/uconsole.obj)

The device is put into the groove of the handle as src/handle.scad assumes it: on its keyboard edge, leaning back
by hd_th, the back corner of that edge at hd_P with half the air hd_dc around it. Then, mesh against mesh:
  fit      no triangle of the device cuts the handle, the base or the lid; closest distance to the handle >= MIN_GAP
  control  the same device 0.5 mm lower must cut the handle (the check sees the groove floor)
  tipping  force at the top edge of the screen that tips the stand alone, from the weight and the support edges
           (calculated from an assumed centre of gravity, not measured)
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASM = os.path.join(ROOT, "build", "asm")
XO = 108.4                         # outer face of the side wall (Xo)
TH, P, DC = 20.0, (54.0, 6.5), 0.3  # hd_th, hd_P, hd_dc
BACK = 11.0                        # the battery stands this far proud of the back face (hd_bat[1])
OUT, Z0 = 84.68, 0.5               # hd_out, underside of the frame
MASS, LEN, CG = 0.65, 174.5, (82.25, 17.8)   # kg; length; centre of gravity (from the keyboard edge, from the battery face)
MIN_GAP = 0.1


def pose(dz=0.0):
    c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
    u0, z0 = P[0] + DC/2*(c - s), P[1] + DC/2*(s + c) + dz
    return Matrix([[0, c, s, XO + u0 - (YMIN + BACK)*c - ZMAX*s], [1, 0, 0, 0], [0, s, -c, z0 - (YMIN + BACK)*s + ZMAX*c], [0, 0, 0, 1]])


def tree(name):
    bpy.ops.wm.stl_import(filepath=os.path.join(ASM, name + ".stl"))
    ob = bpy.context.selected_objects[0]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    ob.select_set(False)
    return t


def device(m):
    bm = bmesh.new()
    bm.from_mesh(DEV.data)
    bm.transform(m)
    t = BVHTree.FromBMesh(bm)
    pts = [v.co.copy() for v in bm.verts][::5]
    bm.free()
    return t, pts


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=os.path.join(ROOT, "ref", "uconsole.obj"), forward_axis="Y", up_axis="Z")
obs = list(bpy.context.selected_objects)
bpy.context.view_layer.objects.active = obs[0]
bpy.ops.object.join()
DEV = bpy.context.view_layer.objects.active
YMIN = min(v.co.y for v in DEV.data.vertices)
ZMAX = max(v.co.z for v in DEV.data.vertices)
DEV.select_set(False)

fail = 0
handle = {n: tree(n) for n in ("handle", "handle_yellow", "handle_clip")}
case = {n: tree(n) for n in ("base", "lid_split")}
t, pts = device(pose())
for n, st in {**handle, **case}.items():
    cut = len(t.overlap(st))
    gap = min(st.find_nearest(p)[3] for p in pts)
    ok = cut == 0 and (gap >= MIN_GAP if n in handle else gap >= 5)
    fail |= not ok
    print(f"{'OK  ' if ok else 'FAIL'} stand: device vs {n}: {cut} cutting triangle pairs, closest {gap:.2f} mm")
low, _ = device(pose(-0.5))
cut = sum(len(low.overlap(st)) for st in handle.values())
fail |= cut == 0
print(f"{'OK  ' if cut else 'FAIL'} stand control: the device 0.5 mm lower cuts the handle ({cut} pairs)")

c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
top = P[1] + LEN*c - Z0
w = MASS*9.81
for da in (-8, 0, 8):                                   # centre of gravity 8 mm lower / as assumed / 8 mm higher
    u = P[0] + (CG[1] - BACK)*c - (CG[0] + da)*s
    back, front = w*(u - 0.9)/top, w*(OUT - 1.5 - u)/top   # support: hook block (u 0.9) to the grip (1.5 inside its edge)
    ok = back >= 0.9 and front >= 0.9
    fail |= not ok
    print(f"{'OK  ' if ok else 'FAIL'} stand alone, centre of gravity {da:+d} mm: tips back at {back:.2f} N, forward at {front:.2f} N on the screen top")
sys.exit(1 if fail else 0)
