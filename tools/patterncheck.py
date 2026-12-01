#!/usr/bin/env python3
"""Checks what the patterns of the base look like, measured on the exported meshes (pure Python).

  python3 tools/patterncheck.py [dir]        dir = build/print

1. Honeycomb on the underside (base_black.stl). The engraving cuts the bed face (z = 0) into islands.
   Every island of the field must be a regular hexagon, all of one size, each with neighbours at one
   distance in directions 60° apart, and its flats (not its corners) must face those neighbours: that is
   what makes hexagons a honeycomb. The limits come from the geometry of a regular hexagon, not from the
   parameters of the model. Hexagons turned by 30° against their grid overlap at the corners and leave
   triangles between them (a star pattern); this check fails on that.
2. Yellow on the walls (base_yellow.stl against base_black.stl): the yellow body must show on both side
   walls (the floor of the vent slits) and on the front (hazard band).
"""
import math
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT_BAND = 16.0          # |y| below this is the text band of the underside: letter islands are not cells
HEX_Q = math.pi * math.sqrt(3) / 6      # 4 pi A / P^2 of a regular hexagon (0.9069); a triangle has 0.6046
MIN_GROOVE = 0.8          # mm: two lines of a 0.4 mm nozzle; narrower grooves close up on the first layer
MIN_CELLS = 100


def triangles(path):
    data = path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    out = []
    for i in range(n):
        f = struct.unpack("<12f", data[84 + i * 50: 84 + i * 50 + 48])
        out.append((f[3:6], f[6:9], f[9:12]))
    return out


def key(p):
    return (round(p[0], 4), round(p[1], 4))


def islands(tris, z=0.0, tol=1e-5):
    """Connected patches of the faces lying in the plane z: [(area, perimeter, centroid, corners, boundary points)]"""
    faces = [(key(a), key(b), key(c)) for a, b, c in tris if all(abs(p[2] - z) < tol for p in (a, b, c))]
    faces = [f for f in faces if len(set(f)) == 3]              # drop faces that collapse at this resolution
    parent = list(range(len(faces)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    edge_face = {}
    for i, f in enumerate(faces):
        for k in range(3):
            e = frozenset((f[k], f[(k + 1) % 3]))
            if e in edge_face:
                parent[find(i)] = find(edge_face[e])
            else:
                edge_face[e] = i
    groups = {}
    for i in range(len(faces)):
        groups.setdefault(find(i), []).append(i)
    out = []
    for members in groups.values():
        area = cx = cy = 0.0
        count = {}
        for i in members:
            a, b, c = faces[i]
            ar = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
            area += ar
            cx += ar * (a[0] + b[0] + c[0]) / 3
            cy += ar * (a[1] + b[1] + c[1]) / 3
            for k in range(3):
                e = frozenset((faces[i][k], faces[i][(k + 1) % 3]))
                count[e] = count.get(e, 0) + 1
        boundary = [tuple(e) for e, n in count.items() if n == 1]
        per = sum(math.dist(p, q) for p, q in boundary)
        nbrs = {}
        for p, q in boundary:
            nbrs.setdefault(p, []).append(q)
            nbrs.setdefault(q, []).append(p)
        corners = []
        for p, qs in nbrs.items():
            if len(qs) != 2:
                corners.append(p)
                continue
            (ax, ay), (bx, by) = ((qs[0][0] - p[0], qs[0][1] - p[1]), (qs[1][0] - p[0], qs[1][1] - p[1]))
            sin = abs(ax * by - ay * bx) / (math.hypot(ax, ay) * math.hypot(bx, by))
            if sin > math.sin(math.radians(2)):
                corners.append(p)
        if area > 1e-9:
            out.append((area, per, (cx / area, cy / area), corners))
    return out


def mod60(deg):
    """distance of an angle to the nearest multiple of 60°, 0..30"""
    r = deg % 60
    return min(r, 60 - r)


def check_honeycomb(path):
    isl = islands(triangles(path))
    if not isl:
        return [f"{path.name}: no faces on the bed"], ""
    isl.sort(key=lambda t: -t[0])
    cells = [t for t in isl[1:] if abs(t[2][1]) > TEXT_BAND]      # isl[0] = the frame around the field
    errors = []
    if len(cells) < MIN_CELLS:
        return [f"only {len(cells)} islands in the field (expected a honeycomb of at least {MIN_CELLS} cells)"], ""
    tri = [c for c in cells if len(c[3]) == 3]
    if tri:
        errors.append(f"{len(tri)} triangular islands between the cells (side {tri[0][1] / 3:.2f} mm): "
                      "the hexagons are turned against their grid and overlap, this prints as stars")
    not6 = [c for c in cells if len(c[3]) not in (3, 6)]
    if not6:
        errors.append(f"{len(not6)} islands are not hexagons (e.g. {len(not6[0][3])} corners at "
                      f"x={not6[0][2][0]:.1f} y={not6[0][2][1]:.1f})")
    hexes = [c for c in cells if len(c[3]) == 6]
    if not hexes:
        return errors + ["no hexagonal island at all"], ""
    odd = [c for c in hexes if abs(4 * math.pi * c[0] / c[1] ** 2 - HEX_Q) > 0.005]
    if odd:
        errors.append(f"{len(odd)} six-cornered islands are not regular hexagons")
    a0 = sorted(c[0] for c in hexes)[len(hexes) // 2]
    uneven = [c for c in hexes if abs(c[0] - a0) > 0.01 * a0]
    if uneven:
        errors.append(f"{len(uneven)} cells differ in size from the others ({uneven[0][0]:.2f} vs {a0:.2f} mm²)")
    flats = math.sqrt(2 * a0 / math.sqrt(3))                      # across the flats of a regular hexagon
    cen = [c[2] for c in hexes]
    pitch = min(math.dist(cen[0], q) for q in cen[1:])
    bad_dir = bad_face = 0
    for c in hexes:
        near = [q for q in cen if 0 < math.dist(c[2], q) < 1.2 * pitch]
        if any(abs(math.dist(c[2], q) - pitch) > 0.01 * pitch for q in near):
            bad_dir += 1
            continue
        ang = [math.degrees(math.atan2(q[1] - c[2][1], q[0] - c[2][0])) for q in near]
        if any(mod60(a - ang[0]) > 1 for a in ang):
            bad_dir += 1
        # a corner of the cell must point between two neighbours (30° off), so a flat faces each neighbour
        corner = math.degrees(math.atan2(c[3][0][1] - c[2][1], c[3][0][0] - c[2][0]))
        if near and abs(mod60(corner - ang[0]) - 30) > 1:
            bad_face += 1
    if bad_dir:
        errors.append(f"{bad_dir} cells have neighbours at uneven distances or directions")
    if bad_face:
        errors.append(f"{bad_face} cells point a corner at their neighbours instead of a flat")
    groove = pitch - flats
    if groove < MIN_GROOVE:
        errors.append(f"groove between the cells is {groove:.2f} mm, below {MIN_GROOVE} mm")
    info = f"{len(hexes)} cells, {flats:.2f} mm across the flats, pitch {pitch:.2f} mm, grooves {groove:.2f} mm"
    return errors, info


def plane_area(tris, axis, value, sign, tol=1e-3):
    """area of the faces in the plane axis = value whose normal points along sign * axis"""
    u, v = [i for i in range(3) if i != axis]
    total = 0.0
    for a, b, c in tris:
        if all(abs(p[axis] - value) < tol for p in (a, b, c)):
            n = [0, 0, 0]
            n[axis] = ((b[u] - a[u]) * (c[v] - a[v]) - (c[u] - a[u]) * (b[v] - a[v])) * (1 if axis != 1 else -1)
            if n[axis] * sign > 0:
                total += abs(n[axis]) / 2
    return total


def check_yellow(black_path, yellow_path):
    black, yellow = triangles(black_path), triangles(yellow_path)
    errors, info = [], []
    xs = [p[0] for t in yellow for p in t]
    ys = [p[1] for t in yellow for p in t]
    # a yellow face shows where no black face lies against it in the same plane
    for name, axis, value, sign in (("left wall", 0, min(xs), -1), ("right wall", 0, max(xs), 1), ("front", 1, min(ys), -1)):
        shown = plane_area(yellow, axis, value, sign) - plane_area(black, axis, value, -sign)
        info.append(f"{name} {shown:.0f} mm²")
        if shown < 100:
            errors.append(f"yellow does not show on the {name} (visible area {shown:.1f} mm²)")
    if min(xs) > -50 or max(xs) < 50:
        errors.append("the yellow body does not reach the side walls: the vent slits have no yellow")
    return errors, "yellow visible: " + ", ".join(info)


def main():
    d = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build" / "print"
    fail = 0
    for title, (errors, info) in (("honeycomb underside", check_honeycomb(d / "base_black.stl")),
                                  ("yellow inlays", check_yellow(d / "base_black.stl", d / "base_yellow.stl"))):
        if errors:
            fail = 1
            for e in errors:
                print(f"FAIL {title}: {e}")
        else:
            print(f"OK   {title}: {info}")
    sys.exit(fail)


if __name__ == "__main__":
    main()
