#!/usr/bin/env python3
"""Pre-print checks for build/print/*.stl (pure Python, no dependencies).

Per part:
  * closed 2-manifold mesh (every edge shared by exactly two triangles, consistently oriented)
  * sits on the bed (min z = 0); colour inlays may instead sit on their partner part
  * fits the bed (256 mm, the bed the plates are laid out for)
  * no unsupported ceilings. A "ceiling" is a downward face flatter than CEIL_DEG above the first layer.
    Connected ceilings form a patch. Each boundary edge of a patch is ANCHORED when the neighbouring
    face runs down from it (a wall that is printed before the ceiling) and FREE when it runs up
    (the edge of an overhanging slab). Sample points of the patch must either lie on a BRIDGE
    (a straight line through the point that ends on anchored edges at both sides, length <= MAX_BRIDGE)
    or within MAX_CANTILEVER of an anchored edge. Ceilings that rest on the partner colour body
    (*_black / *_yellow inlays) count as supported.
"""
import math
import pathlib
import struct
import sys

BED = 256.0
CEIL_DEG = 20.0          # downward faces flatter than this (from horizontal) need a bridge or an anchor
STEEP_DEG = 40.0         # 20..40° faces are only reported (printable with overhang settings)
MAX_BRIDGE = 25.0        # mm, bridging distance Bambu prints cleanly
MAX_CANTILEVER = 0.8     # mm, horizontal overhang off an anchored edge (about 2 line widths)
FIRST_LAYER = 0.25       # ceilings below this are the bed / first layer


def triangles(path):
    data = path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    return [struct.unpack("<12f", data[84 + i * 50: 84 + i * 50 + 48])[3:12] for i in range(n)]


def tri_pts(t):
    return (t[0:3], t[3:6], t[6:9])


def normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    l = math.sqrt(nx * nx + ny * ny + nz * nz)
    return (nx / l, ny / l, nz / l, l / 2) if l > 0 else None


def in_tri2(p, a, b, c, eps=1e-6):
    d1 = (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])
    d2 = (p[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (p[1] - c[1])
    d3 = (p[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (p[1] - a[1])
    neg = d1 < -eps or d2 < -eps or d3 < -eps
    pos = d1 > eps or d2 > eps or d3 > eps
    return not (neg and pos)


class UpFaces:
    """Spatial hash of upward faces of a partner body: is a point supported at height z?"""
    def __init__(self, tris, cell=2.0):
        self.cell, self.grid = cell, {}
        lim = math.cos(math.radians(CEIL_DEG))
        for t in tris:
            a, b, c = tri_pts(t)
            n = normal(a, b, c)
            if not n or n[2] < lim:
                continue
            xs, ys = (a[0], b[0], c[0]), (a[1], b[1], c[1])
            for i in range(int(math.floor(min(xs) / cell)), int(math.floor(max(xs) / cell)) + 1):
                for j in range(int(math.floor(min(ys) / cell)), int(math.floor(max(ys) / cell)) + 1):
                    self.grid.setdefault((i, j), []).append((a, b, c))

    def supports(self, p):
        for a, b, c in self.grid.get((int(math.floor(p[0] / self.cell)), int(math.floor(p[1] / self.cell))), ()):
            if in_tri2(p, a, b, c):
                n = normal(a, b, c)
                z = a[2] - (n[0] * (p[0] - a[0]) + n[1] * (p[1] - a[1])) / n[2]
                if abs(z - p[2]) < 0.05:
                    return True
        return False


def ray_hit(p, d, segs):
    """Nearest intersection of the ray p + t*d (t > 0) with 2D segments: (t, anchored) or None."""
    best = None
    for (ax, ay), (bx, by), anchored in segs:
        ex, ey = bx - ax, by - ay
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12:
            continue
        t = ((ax - p[0]) * ey - (ay - p[1]) * ex) / den
        s = ((ax - p[0]) * d[1] - (ay - p[1]) * d[0]) / den
        if t > 1e-6 and -1e-6 <= s <= 1 + 1e-6 and (best is None or t < best[0]):
            best = (t, anchored)
    return best


def seg_dist(p, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]
    l2 = ex * ex + ey * ey
    t = 0 if l2 == 0 else max(0, min(1, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / l2))
    return math.hypot(p[0] - a[0] - t * ex, p[1] - a[1] - t * ey)


DIRS = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (0, 30, 60, 90, 120, 150)]


def point_ok(p, segs):
    for d in DIRS:
        f = ray_hit(p, d, segs)
        b = ray_hit(p, (-d[0], -d[1]), segs)
        if f and b and f[1] and b[1] and f[0] + b[0] <= MAX_BRIDGE:
            return 0.0
    anchors = [s for s in segs if s[2]]
    return min((seg_dist(p, a, b) for a, b, _ in anchors), default=1e9)


def ceilings(tris, zmin, partner):
    """Unsupported ceiling patches: list of dicts (z, centre, size, worst cantilever)."""
    lim = math.cos(math.radians(CEIL_DEG))
    edges = {}
    for i, t in enumerate(tris):
        a, b, c = tri_pts(t)
        for e in ((a, b), (b, c), (c, a)):
            edges.setdefault(frozenset(e), []).append(i)
    ceil = {}
    held = set()          # ceilings resting on the partner body: count as anchors for their neighbours
    steep = 0.0
    for i, t in enumerate(tris):
        a, b, c = tri_pts(t)
        n = normal(a, b, c)
        if not n:
            continue
        zc = (a[2] + b[2] + c[2]) / 3
        if n[2] < -lim and zc > zmin + FIRST_LAYER:
            cen = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, zc)
            if partner and partner.supports(cen):
                held.add(i)
                continue
            ceil[i] = n
        elif n[2] < -math.cos(math.radians(STEEP_DEG)) and zc > zmin + FIRST_LAYER:
            steep += n[3]
    # connected patches
    parent = {i: i for i in ceil}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e, ts in edges.items():
        cs = [t for t in ts if t in ceil]
        if len(cs) == 2:
            parent[find(cs[0])] = find(cs[1])
    patches = {}
    for i in ceil:
        patches.setdefault(find(i), []).append(i)
    bad = []
    for members in patches.values():
        mset = set(members)
        segs = []
        for i in members:
            a, b, c = tri_pts(tris[i])
            nx, ny, nz, _ = ceil[i]
            for e in ((a, b), (b, c), (c, a)):
                ts = edges[frozenset(e)]
                other = [t for t in ts if t not in mset]
                if not other:
                    continue
                o = tri_pts(tris[other[0]])
                third = [v for v in o if v != e[0] and v != e[1]]
                if not third:                      # degenerate sliver (two corners coincide in float32): no information
                    continue
                third = third[0]
                zp = a[2] - (nx * (third[0] - a[0]) + ny * (third[1] - a[1])) / nz   # ceiling plane at the third vertex
                segs.append(((e[0][0], e[0][1]), (e[1][0], e[1][1]), other[0] in held or third[2] < zp - 1e-4))
        worst = 0.0
        for i in members:
            a, b, c = tri_pts(tris[i])
            cen = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)
            for p in (cen, ((a[0] + cen[0]) / 2, (a[1] + cen[1]) / 2), ((b[0] + cen[0]) / 2, (b[1] + cen[1]) / 2),
                      ((c[0] + cen[0]) / 2, (c[1] + cen[1]) / 2)):
                worst = max(worst, point_ok(p, segs))
            if worst > 50:
                break
        if worst > MAX_CANTILEVER:
            vs = [v for i in members for v in tri_pts(tris[i])]
            lo = [min(v[k] for v in vs) for k in range(3)]
            hi = [max(v[k] for v in vs) for k in range(3)]
            bad.append(dict(z=round((lo[2] + hi[2]) / 2, 2), at=(round((lo[0] + hi[0]) / 2, 1), round((lo[1] + hi[1]) / 2, 1)),
                            size=(round(hi[0] - lo[0], 1), round(hi[1] - lo[1], 1)), cantilever=round(min(worst, 99), 1)))
    return bad, steep


def check(path, partner_path=None):
    tris = triangles(path)
    edges = {}
    for t in tris:
        a, b, c = tri_pts(t)
        for e in ((a, b), (b, c), (c, a)):
            edges[e] = edges.get(e, 0) + 1
    bad_edges = sum(1 for e, n in edges.items() if n != 1 or edges.get((e[1], e[0]), 0) != 1)
    vs = [v for t in tris for v in tri_pts(t)]
    lo = [min(v[k] for v in vs) for k in range(3)]
    hi = [max(v[k] for v in vs) for k in range(3)]
    partner = UpFaces(triangles(partner_path)) if partner_path else None
    bad, steep = ceilings(tris, lo[2], partner)
    size = [hi[k] - lo[k] for k in range(3)]
    return dict(name=path.name, tris=len(tris), manifold=bad_edges == 0, bad_edges=bad_edges, on_bed=abs(lo[2]) < 1e-3,
                size=size, fits=size[0] <= BED and size[1] <= BED and size[2] <= BED, ceilings=bad, steep=steep)


def partner_of(p, names):
    for a, b in (("_yellow", "_black"), ("_black", "_yellow")):
        if a in p.name and p.name.replace(a, b) in names:
            return p.with_name(p.name.replace(a, b))
    if p.stem + "_yellow.stl" in names:               # coupon.stl <-> coupon_yellow.stl
        return p.with_name(p.stem + "_yellow.stl")
    if p.stem.endswith("_yellow") and p.stem[:-7] + ".stl" in names:
        return p.with_name(p.stem[:-7] + ".stl")
    return None


def main():
    root = pathlib.Path(__file__).resolve().parent.parent / "build" / "print"
    files = sorted(root.glob("*.stl")) if len(sys.argv) < 2 else [pathlib.Path(x) for x in sys.argv[1:]]
    names = {p.name for p in files}
    ok = True
    for p in files:
        partner = partner_of(p, names)
        r = check(p, partner)
        inlay = partner is not None and not r["on_bed"]
        flag = r["manifold"] and (r["on_bed"] or inlay) and r["fits"] and not r["ceilings"]
        ok &= flag
        print(f"{'OK  ' if flag else 'FAIL'} {r['name']:24s} tris={r['tris']:6d} manifold={r['manifold']} "
              f"on_bed={r['on_bed'] or ('partner' if inlay else False)} size={r['size'][0]:.1f}x{r['size'][1]:.1f}x{r['size'][2]:.1f} "
              f"unsupported={len(r['ceilings'])} steep{CEIL_DEG:.0f}-{STEEP_DEG:.0f}°={r['steep']:.0f}mm²")
        for c in r["ceilings"][:5]:
            print(f"       unsupported ceiling z={c['z']} at {c['at']} size {c['size']} -> {c['cantilever']} mm off an anchor")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
