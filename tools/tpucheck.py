#!/usr/bin/env python3
"""TPU inserts vs the real uConsole (official ClockworkPi mesh, GPL-3.0, not in the repo: ref/uconsole.obj).

The SCAD model places the springs on levels measured once from the mesh (stand plate, back plate, rim,
screen frame). This check rasterises the device top and underside on a 1 mm grid in the case pose (same
transform as tools/to_glb.py) and tests every spring footprint against the mesh itself:

  floor   honeycomb walls lie under the stand plate, loop walls under the back plate (device rests on them);
          nothing else of the device comes closer to the floor skin than the free travel
  lid     ring walls stand over the flat rim with their gap; the lip lands on the screen frame with its
          interference; keys keep their travel to the roof skin, the screen half to the relief ribs
  sides   no mesh vertex inside the liner (incl. the block in the left-end recess); pivots pass the notches
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tpucalc

ROOT = pathlib.Path(__file__).resolve().parent.parent
OBJ = ROOT / "ref" / "uconsole.obj"
OBJ_Z0, OBJ_Y0 = -81.22, 11.73          # mesh origin offsets, as in tools/to_glb.py
CELL = 1.0
FLAT = 0.4                               # mm, a spring footprint may deviate this much from its level


def rasterise(meta):
    """Top and underside height maps {(i, j): z} and the vertex list, in case coordinates."""
    dx = meta["dev_pos"][0] - meta["dev"][0] / 2 - OBJ_Z0
    dz = meta["dev_pos"][2] - OBJ_Y0
    verts, top, bot = [], {}, {}

    def put(k, z):
        if z > top.get(k, -1e9):
            top[k] = z
        if z < bot.get(k, 1e9):
            bot[k] = z
    for line in open(OBJ, errors="ignore"):
        if line.startswith("v "):
            x, y, z = map(float, line.split()[1:4])
            v = (z + dx, x, y + dz)
            verts.append(v)
            put((math.floor(v[0] / CELL), math.floor(v[1] / CELL)), v[2])
        elif line.startswith("f "):
            idx = [int(p.split("/")[0]) for p in line.split()[1:]]
            idx = [i - 1 if i > 0 else len(verts) + i for i in idx]
            for k in range(1, len(idx) - 1):
                a, b, c = verts[idx[0]], verts[idx[k]], verts[idx[k + 1]]
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-9:
                    continue
                i0 = math.floor(min(a[0], b[0], c[0]) / CELL); i1 = math.floor(max(a[0], b[0], c[0]) / CELL)
                j0 = math.floor(min(a[1], b[1], c[1]) / CELL); j1 = math.floor(max(a[1], b[1], c[1]) / CELL)
                for i in range(i0, i1 + 1):
                    px = (i + 0.5) * CELL
                    for j in range(j0, j1 + 1):
                        py = (j + 0.5) * CELL
                        l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / den
                        l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
                        l3 = 1 - l1 - l2
                        if l1 >= -1e-9 and l2 >= -1e-9 and l3 >= -1e-9:
                            put((i, j), l1 * a[2] + l2 * b[2] + l3 * c[2])
    return top, bot, verts


def cell(x, y):
    return (math.floor(x / CELL), math.floor(y / CELL))


def rect_path(r, step=1.0, rad=None):
    """Sample points on the centreline of a rounded rectangle [[x0, x1], [y0, y1]] (or a straight wall if x0 == x1)."""
    (x0, x1), (y0, y1) = r
    if x1 - x0 < 1e-6:
        return [(x0, y0 + i * step) for i in range(int((y1 - y0) / step) + 1)]
    q = min(min(x1 - x0, y1 - y0) / 2 - 0.05, 4) if rad is None else rad
    pts = []
    for i in range(int((x1 - x0 - 2 * q) / step) + 1):
        pts += [(x0 + q + i * step, y0), (x0 + q + i * step, y1)]
    for i in range(int((y1 - y0 - 2 * q) / step) + 1):
        pts += [(x0, y0 + q + i * step), (x1, y0 + q + i * step)]
    for cx, cy, a0 in ((x1 - q, y1 - q, 0), (x0 + q, y1 - q, 90), (x0 + q, y0 + q, 180), (x1 - q, y0 + q, 270)):
        pts += [(cx + q * math.cos(math.radians(a0 + a)), cy + q * math.sin(math.radians(a0 + a))) for a in (15, 45, 75)]
    return pts


def main():
    if not OBJ.exists():
        print("SKIP ref/uconsole.obj missing")
        return 0
    meta = tpucalc.load_meta()
    T, L = meta["tpu"], meta["dev_levels"]
    z0 = meta["dev_pos"][2]
    top, bot, verts = rasterise(meta)
    fail = False

    def line(ok, msg):
        nonlocal fail
        fail |= not ok
        print(f"{'OK  ' if ok else 'FAIL'} {msg}")

    def spread(points, hmap, level):
        """(min, max) of height - level over the footprint points that hit the device."""
        d = [hmap[cell(x, y)] - level for x, y in points if cell(x, y) in hmap]
        return (min(d), max(d), len(d), len(points)) if d else (0.0, 0.0, 0, len(points))

    # ---- floor: honeycomb walls under the stand plate, loops under the back plate
    hexpts = []
    for (mx, my), _ in tpucalc.hex_walls([tuple(c) for c in T["hex_cells"]], T["hex_l"]):
        hexpts.append((mx, my))
    for cx, cy in T["hex_cells"]:
        hexpts += [(cx + T["hex_l"] * math.cos(math.radians(60 * k)), cy + T["hex_l"] * math.sin(math.radians(60 * k))) for k in range(6)]
    lo, hi, n, m = spread(hexpts, bot, T["hex_z1"])
    line(n == m and -0.05 <= lo and hi <= FLAT, f"honeycomb ({m} wall points) under the stand plate: device underside {lo:+.2f}..{hi:+.2f} mm above the cell tops")
    for lp in T["loops"]:
        lo, hi, n, m = spread(rect_path(lp["rect"]), bot, T["loop_z1"])
        line(n == m and -0.05 <= lo and hi <= FLAT, f"loop wall at x = {lp['x']:.1f} under the back plate: device underside {lo:+.2f}..{hi:+.2f} mm above the wall top")
    low = min(bot.values()) - T["skin_z"]
    line(abs(low - T["down"]) < 0.1, f"lowest device point is {low:.2f} mm above the floor skin (free travel {T['down']:.2f} mm)")

    # ---- lid: rings over the rim, lip on the screen frame, keys and screen half
    rim = z0 + L["rim"]
    for rg in T["rings"]:
        lo, hi, n, m = spread(rect_path(rg["rect"], rad=3.75), top, rim)
        gap = T["ring_z0"] - (rim + hi)
        line(n == m and lo >= -FLAT and gap >= T["ring_gap"] - 0.15, f"ring wall at x = {rg['x']:.1f}: rim {lo:+.2f}..{hi:+.2f} mm around its level, gap to the wall {gap:.2f} mm")
    lo, hi, n, m = spread(rect_path(T["lip"]["rect"], rad=4), top, T["lip_z0"])
    line(n == m and lo >= 0.3 and hi <= 1.6, f"hold-down lip on the screen frame: pressed {lo:.2f}..{hi:.2f} mm")
    key_clear = T["roof_skin"] - max(top.values())
    line(key_clear >= T["up"] - 0.05, f"highest key is {key_clear:.2f} mm below the roof skin (free travel {T['up']:.2f} mm)")
    rib_z = T["roof_skin"] - T["relief"][0]
    rib_clear = min(rib_z - z for (i, j), z in top.items() if (i + 0.5) * CELL < T["relief"][1])
    need = tpucalc.drop(tpucalc.Design(T, tpucalc.MATERIALS["95A"][0]).up, T["up"])[1]
    line(rib_clear >= need + 0.5, f"screen half is {rib_clear:.2f} mm below the relief ribs (design drop uses {need:.2f} mm)")
    (dx0, dx1), (dy0, dy1) = T["disp_land"]
    disp = min(T["roof_skin"] - z for (i, j), z in top.items() if dx0 < (i + 0.5) * CELL < dx1 and dy0 < (j + 0.5) * CELL < dy1)
    print(f"     display land: {disp:.1f} mm between the display area and the roof skin (room for optional foam)")

    # ---- sides: vertices against the liner
    half_x, half_y, r = meta["dev"][0] / 2, 65.5, 6.0
    cx = meta["dev_pos"][0]
    clr = T["liner"][0]
    (ry0, ry1), rdepth, _ = T["recess"]
    worst, where, pivots, block = 1e9, None, 1e9, 1e9
    for x, y, z in verts:
        if not T["liner_z0"] + 0.3 < z < T["tray_top"]:
            continue
        if T["notch"][0] < x < T["notch"][1] and abs(y) > half_y + 0.2:      # stand pivots: must stay inside the notch
            pivots = min(pivots, (half_y + 5.0) - abs(y), x - T["notch"][0], T["notch"][1] - x)
            continue
        ax, ay = abs(x - cx), abs(y)
        if ax > half_x - r and ay > half_y - r:
            d = r - math.hypot(ax - (half_x - r), ay - (half_y - r))
        else:
            d = min(half_x - ax, half_y - ay)
        d += clr                                                             # distance to the liner face (negative = inside TPU)
        if z < T["rec_z1"] and ry0 + clr < y < ry1 - clr:                    # block in the recess
            b = (x - (cx - half_x + rdepth)) + clr
            block = min(block, b)
            d = min(d, b)
        if d < worst:
            worst, where = d, (round(x, 1), round(y, 1), round(z, 1))
    line(worst >= clr - 0.15, f"device sides: closest vertex is {worst:.2f} mm from the liner (nominal {clr} mm) at {where}")
    line(block >= clr - 0.15 and block < 1.5, f"left-end recess: device face is {block:.2f} mm from the liner block")
    line(pivots >= 1.0, f"stand pivots clear the notches by {pivots:.2f} mm")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
