#!/usr/bin/env python3
"""Pack build/print/*.stl into one 3MF per print plate (build/3mf/).

Multi-colour parts become ONE object whose components are the black and the yellow body (same
coordinates), so the slicer keeps them aligned. Every body carries its filament: black = 1, yellow = 2
(TPU plates have one filament). It is written the way Bambu Studio saves it, in
Metadata/model_settings.config: one <object> per printed object, one <part> per body with its "extruder".
The display colours (basematerials) stay for other slicers and the preview page. There are no print
settings in the file, so Bambu Studio keeps the selected printer, process and filament presets.
Plates with two colours keep the field TOWER free for the prime tower.

Every plate is read back after writing (verify): each body must be a part with the filament of its colour.
This checks the file, not the slicer: look at the object list in Bambu Studio before slicing (PRINT.md).
"""
import pathlib
import struct
import xml.etree.ElementTree as ET
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "build" / "print"
OUT = ROOT / "build" / "3mf"
BED = 256.0                      # plates are laid out for a 256 x 256 mm bed
BED_C = (BED / 2, BED / 2)
GAP = 3.0                        # minimum distance between objects on a plate
COLORS = {"black": "#141414FF", "yellow": "#FFC400FF", "tpu": "#FFC400FF"}
FILAMENT = {"black": 1, "yellow": 2, "tpu": 1}       # filament (extruder) of each colour; TPU prints alone
CONFIG = "Metadata/model_settings.config"
NS_CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
# Kept free on every plate with more than one colour: the prime tower goes here (bed coordinates, origin front left,
# brim included). 50 x 30 mm holds the default 35 mm tower with a 3 mm brim and up to 24 mm depth; x >= 20 and y >= 4
# stay clear of a front-left exclusion zone and the purge line at the front edge.
TOWER = (20.0, 4.0, 70.0, 34.0)

# plate -> list of objects; an object = (name, [(stl, colour)], target centre xy)
PLATES = {
    # frame left of the middle, vent coupon right of it; rim/latch, latch and hinge coupons above; colour coupon below
    "01_fit_test": [
        ("fit_frame", [("fit_frame", "black")], (-12, 0)),
        ("fit_base", [("fit_base", "black")], (-75, 100)),
        ("fit_lid", [("fit_lid", "black")], (-25, 100)),
        ("fit_latch", [("latch_x2_yellow", "yellow"), ("latch_x2_black", "black")], (12, 100)),
        ("fit_hinge_base", [("fit_hinge_base", "black")], (45, 100)),
        ("fit_hinge_lid", [("fit_hinge_lid", "black")], (85, 100)),
        ("tpu_gauge", [("tpu_gauge", "black")], (90, -100)),
        ("coupon", [("coupon_black", "black"), ("coupon_yellow", "yellow")], (0, -100)),
        ("fit_vent", [("fit_vent", "black"), ("fit_vent_yellow", "yellow")], (103, 0)),
        ("fit_handle", [("fit_handle", "black")], (103, 50)),
        ("fit_saddle", [("handle_clip", "black")], (103, -45)),
        ("fit_pin", [("handle_plug", "black")], (116, 100)),
    ],
    "02_base": [
        ("base", [("base_black", "black"), ("base_yellow", "yellow")], (0, 0)),
    ],
    "03_lid": [
        ("lid", [("lid_split_black", "black"), ("lid_split_yellow", "yellow")], (0, 0)),
    ],
    "04_latches_vault": [
        ("latch_1", [("latch_x2_yellow", "yellow"), ("latch_x2_black", "black")], (-25, 0)),
        ("latch_2", [("latch_x2_yellow", "yellow"), ("latch_x2_black", "black")], (0, 0)),
        ("vault_cover", [("vault_cover", "yellow")], (30, 0)),
    ],
    # TPU (95A): print the coupons first, measure, then tray and lid insert
    "05_tpu_coupons": [
        ("coupon_hex", [("tpu_coupon_hex", "tpu")], (-45, 0)),
        ("coupon_ring", [("tpu_coupon_ring", "tpu")], (0, 0)),
        ("coupon_chev", [("tpu_coupon_chev", "tpu")], (40, 0)),
        ("coupon_rim", [("tpu_coupon_rim", "tpu")], (0, -50)),
    ],
    "06_tpu_tray": [
        ("tpu_tray", [("tpu_tray", "tpu")], (0, 0)),
    ],
    "07_tpu_lid": [
        ("tpu_lid", [("tpu_lid", "tpu")], (0, 0)),
    ],
    # optional accessory: stand handle for one strap lug (matte PLA, underside on the bed)
    "08_handle": [
        ("handle", [("handle_black", "black"), ("handle_yellow", "yellow")], (0, 0)),
        ("saddle", [("handle_clip", "black")], (-66, 0)),     # holds the handle on the lug, printed on its side
        ("pin_1", [("handle_plug", "black")], (-66, 36)),     # locks the latch, on its side; pin_2 is a spare
        ("pin_2", [("handle_plug", "black")], (-66, -36)),
    ],
}


def read_stl(path):
    data = path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    verts, index, tris = [], {}, []
    for i in range(n):
        f = struct.unpack("<12f", data[84 + i * 50: 84 + i * 50 + 48])
        t = []
        for k in range(3):
            v = f[3 + 3 * k: 6 + 3 * k]
            if v not in index:
                index[v] = len(verts)
                verts.append(v)
            t.append(index[v])
        tris.append(t)
    return verts, tris


def mesh_xml(verts, tris):
    vs = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in verts)
    ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    return f"<mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh>"


def multi_colour(objects):
    return len({colour for _, parts, _ in objects for _, colour in parts}) > 1


def build_plate(name, objects):
    res, items, config, expect, oid = [], [], [], {}, 2
    cache = {}
    boxes = [("prime tower", TOWER)] if multi_colour(objects) else []
    for oname, parts, (cx, cy) in objects:
        meshes = []
        for stl, colour in parts:
            if stl not in cache:
                cache[stl] = read_stl(SRC / f"{stl}.stl")
            meshes.append((stl, colour, cache[stl]))
        # bounding box of the whole multi-part object -> centre it on the target, keep z on the bed
        allv = [v for _, _, (vs, _) in meshes for v in vs]
        lo = [min(v[i] for v in allv) for i in range(3)]
        hi = [max(v[i] for v in allv) for i in range(3)]
        dx = BED_C[0] + cx - (lo[0] + hi[0]) / 2
        dy = BED_C[1] + cy - (lo[1] + hi[1]) / 2
        dz = -lo[2]
        box = (lo[0] + dx, lo[1] + dy, hi[0] + dx, hi[1] + dy)
        assert box[0] >= 0 and box[1] >= 0 and box[2] <= BED and box[3] <= BED, f"{name}/{oname} leaves the bed: {box}"
        for other, ob in boxes:
            sep = max(ob[0] - box[2], box[0] - ob[2], ob[1] - box[3], box[1] - ob[3])
            assert sep >= GAP, f"{name}: {oname} and {other} are only {sep:.1f} mm apart"
        boxes.append((oname, box))
        comp_ids, parts_cfg = [], []
        for stl, colour, (vs, ts) in meshes:
            pindex = list(COLORS).index(colour)
            res.append(f'<object id="{oid}" name="{oname}_{colour}" type="model" pid="1" pindex="{pindex}">'
                       f'{mesh_xml(vs, ts)}</object>')
            parts_cfg.append(
                f'<part id="{oid}" subtype="normal_part"><metadata key="name" value="{oname}_{colour}"/>'
                '<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>'
                f'<metadata key="extruder" value="{FILAMENT[colour]}"/>'
                f'<mesh_stat face_count="{len(ts)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                'facets_reversed="0" backwards_edges="0"/></part>')
            expect[f"{oname}_{colour}"] = FILAMENT[colour]
            comp_ids.append(oid)
            oid += 1
        comps = "".join(f'<component objectid="{c}"/>' for c in comp_ids)
        res.append(f'<object id="{oid}" name="{oname}" type="model"><components>{comps}</components></object>')
        items.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {dx:.4f} {dy:.4f} {dz:.4f}"/>')
        config.append(f'<object id="{oid}"><metadata key="name" value="{oname}"/>'
                      f'<metadata key="extruder" value="{FILAMENT[parts[0][1]]}"/>{"".join(parts_cfg)}</object>')
        oid += 1
    mats = "".join(f'<base name="{k}" displaycolor="{v}"/>' for k, v in COLORS.items())
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             f'<model unit="millimeter" xml:lang="en-US" xmlns="{NS_CORE}" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
             f'<metadata name="Title">uConsole Hardcase - {name}</metadata>'
             # not "BambuStudio-...": that would make Bambu Studio expect its full project settings
             '<metadata name="Application">uconsole-hardcase make_3mf.py</metadata>'
             f'<resources><basematerials id="1">{mats}</basematerials>{"".join(res)}</resources>'
             f'<build>{"".join(items)}</build></model>')
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{name}.3mf"
    files = {
        "[Content_Types].xml":
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
            '<Default Extension="config" ContentType="text/xml"/>'
            '</Types>',
        "_rels/.rels":
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        "3D/3dmodel.model": model,
        CONFIG: f'<?xml version="1.0" encoding="UTF-8"?>\n<config>{"".join(config)}</config>\n',
    }
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for fname, text in files.items():      # fixed date: the same parts give the same file
            info = zipfile.ZipInfo(fname, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)
    verify(out, expect)
    tower = "  prime tower field free" if multi_colour(objects) else ""
    fil = ", ".join(f"{c}={FILAMENT[c]}" for c in dict.fromkeys(c for _, parts, _ in objects for _, c in parts))
    print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB  objects={len(objects)}  filament {fil}{tower}")


def verify(path, expect):
    """Read a plate back: every body ({object}_{colour} -> filament) is a mesh, a component of its object and a
    part of that object in model_settings.config with that filament; nothing else is in the file."""
    with zipfile.ZipFile(path) as z:
        model = ET.fromstring(z.read("3D/3dmodel.model"))
        cfg = ET.fromstring(z.read(CONFIG))
    ns = {"m": NS_CORE}
    meshes = {o.get("id"): o.get("name") for o in model.iterfind("m:resources/m:object", ns) if o.find("m:mesh", ns) is not None}
    groups = {o.get("id"): [c.get("objectid") for c in o.iterfind("m:components/m:component", ns)]
              for o in model.iterfind("m:resources/m:object", ns) if o.find("m:components", ns) is not None}
    built = [i.get("objectid") for i in model.iterfind("m:build/m:item", ns)]
    assert sorted(built) == sorted(groups), f"{path.name}: build items {built} are not the objects {list(groups)}"
    found = {}
    for obj in cfg.iterfind("object"):
        oid = obj.get("id")
        assert oid in groups, f"{path.name}: {CONFIG} names object {oid}, which is not an object of the model"
        ids = [part.get("id") for part in obj.iterfind("part")]
        assert ids == groups[oid], f"{path.name}: parts {ids} of object {oid} are not its components {groups[oid]}"
        for part in obj.iterfind("part"):
            meta = {m.get("key"): m.get("value") for m in part.iterfind("metadata")}
            assert meshes[part.get("id")] == meta["name"], f"{path.name}: part {part.get('id')} is named {meta['name']}"
            found[meta["name"]] = int(meta["extruder"])
    assert found == expect, f"{path.name}: filaments {found}, expected {expect}"


assert 0 < TOWER[0] < TOWER[2] < BED and 0 < TOWER[1] < TOWER[3] < BED, TOWER

if __name__ == "__main__":
    for plate, objs in PLATES.items():
        build_plate(plate, objs)
