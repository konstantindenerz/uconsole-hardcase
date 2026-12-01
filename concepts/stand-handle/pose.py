import json, math, os
import bpy, bmesh
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
S = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(S, "..", "..")
XO, BACK, TH, UP, ZP, DLT = 108.4, 11.0, 20.0, 54.0, 6.5, 0.15
CG_A, CG_T = 82.25, 17.8
V = np.array([[float(x) for x in l.split()[1:4]] for l in open(R + "/ref/uconsole.obj") if l.startswith("v ")])
zmax, ymin = V[:, 2].max(), V[:, 1].min()
c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
def M(du=0.0, dz=0.0):
    u0 = UP + DLT*(c - s) + du; z0 = ZP + DLT*(s + c) + dz
    return [[0, c, s, XO + u0 - (ymin + BACK)*c - zmax*s], [1, 0, 0, 0], [0, s, -c, z0 - (ymin + BACK)*s + zmax*c], [0, 0, 0, 1]]
bpy.ops.wm.read_factory_settings(use_empty=True)
def tree(path):
    bpy.ops.wm.stl_import(filepath=path); ob = bpy.context.selected_objects[0]
    bm = bmesh.new(); bm.from_mesh(ob.data); t = BVHTree.FromBMesh(bm); bm.free(); ob.select_set(False); return t
bpy.ops.wm.obj_import(filepath=R + "/ref/uconsole.obj", forward_axis="Y", up_axis="Z")
dev = list(bpy.context.selected_objects); bpy.ops.object.select_all(action="DESELECT")
for o in dev: o.select_set(True)
bpy.context.view_layer.objects.active = dev[0]; bpy.ops.object.join(); dev = bpy.context.view_layer.objects.active
def check(m, solids):
    bm = bmesh.new(); bm.from_mesh(dev.data); bm.transform(Matrix(m)); t = BVHTree.FromBMesh(bm); pts = [v.co.copy() for v in bm.verts][::5]; bm.free()
    return {n: dict(overlap=len(t.overlap(st)), min_dist=round(min(st.find_nearest(p)[3] for p in pts), 3)) for n, st in solids.items()}
case = {"base": tree(R + "/build/asm/base.stl"), "lid": tree(R + "/build/asm/lid_split.stl")}
out = {"M": M(), "th": TH}
for v in "ab":
    h = {v + "_black": tree(f"{S}/stl/{v}_black.stl"), v + "_yellow": tree(f"{S}/stl/{v}_yellow.stl")}
    out[v] = dict(fit=check(M(), {**h, **case}), control_down=check(M(dz=-0.5), h), control_back=check(M(du=-0.5), h),
                  handle_vs_case={n: len(h[k].overlap(case[n])) for k in h for n in case})
# tipping, handle alone on the desk (desk = z 0.5): support from the hook block (u 0.9) to the grip (out - 1.5)
cg = [UP + (CG_T - BACK)*c - a*s for a in (CG_A - 8, CG_A, CG_A + 8)]
cgz = ZP + (CG_T - BACK)*s + CG_A*c - 0.5
top = ZP + 174.5*c - 0.5
W = 0.65*9.81
out["tip"] = dict(cg_u=[round(x, 1) for x in cg], cg_h=round(cgz, 1), back_edge=0.9, front_edge=84.68 - 1.5, top_h=round(top, 1),
                  push_back_N=[round(W*(x - 0.9)/top, 2) for x in cg], push_front_N=[round(W*(84.68 - 1.5 - x)/top, 2) for x in cg])
md = dev.modifiers.new("dec", "DECIMATE"); md.ratio = 0.07
bpy.context.view_layer.objects.active = dev; bpy.ops.object.convert(target="MESH")
dev.matrix_world = Matrix(out["M"]); dev.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.wm.stl_export(filepath=S + "/stl/dev.stl", export_selected_objects=True)
json.dump(out, open(S + "/pose.json", "w"), indent=1)
for k in ("a", "b", "tip"): print("RES", k, out[k])
print("RES M", [[round(x, 4) for x in r] for r in out["M"][:3]])
