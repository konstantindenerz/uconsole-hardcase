import base64, os
import bmesh, bpy
S = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(S, "..", "..")
MATS = {"black": ((0.018, 0.018, 0.020), 0.88, 0.0), "yellow": ((1.0, 0.62, 0.0), 0.5, 0.0), "steel": ((0.55, 0.56, 0.58), 0.3, 1.0), "device": ((0.16, 0.17, 0.19), 0.45, 0.8)}
bpy.ops.wm.read_factory_settings(use_empty=True)
mats = {}
for n, (c, r, m) in MATS.items():
    mt = bpy.data.materials.new(n); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m; mats[n] = mt
parts = [(R + "/build/asm/" + n + ".stl", "case_" + n, m) for n, m in (("base", "black"), ("base_yellow", "yellow"), ("lid_split", "black"),
         ("lid_yellow_split", "yellow"), ("latch_0", "yellow"), ("latch_1", "yellow"), ("latch_black_0", "black"), ("latch_black_1", "black"), ("hardware", "steel"))]
parts += [(S + "/stl/" + n + ".stl", n, m) for n, m in (("a_black", "black"), ("a_yellow", "yellow"), ("b_black", "black"), ("b_yellow", "yellow"))]
for path, name, mat in parts:
    bpy.ops.wm.stl_import(filepath=path); ob = bpy.context.selected_objects[0]; ob.name = ob.data.name = name
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(ob.data); bm.free()
    ob.data.materials.clear(); ob.data.materials.append(mats[mat]); ob.select_set(False)
bpy.ops.wm.obj_import(filepath=R + "/ref/uconsole.obj", forward_axis="Y", up_axis="Z")
dev = list(bpy.context.selected_objects)
for o in dev:
    o.data.materials.clear(); o.data.materials.append(mats["device"])
    md = o.modifiers.new("dec", "DECIMATE"); md.ratio = 0.07 if len(o.data.polygons) > 20000 else 0.5
bpy.context.view_layer.objects.active = dev[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join()
d = bpy.context.view_layer.objects.active; d.name = d.data.name = "device"
out = S + "/griff.glb"
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=False, export_apply=True, use_selection=False, export_normals=False)
open(S + "/site/griff.glb.js", "w").write('window.GRIFF_GLB_B64="' + base64.b64encode(open(out, "rb").read()).decode() + '";\n')
print("WROTE", os.path.getsize(S + "/site/griff.glb.js"))
