#!/usr/bin/env python3
"""Print bounding box, triangle count and volume of STL files (ASCII or binary)."""
import struct, sys

def tris(path):
    data = open(path, 'rb').read()
    if data[:5] == b'solid' and b'facet' in data[:300]:
        vs = [tuple(map(float, l.split()[1:4])) for l in data.decode().splitlines() if l.strip().startswith('vertex')]
        return [vs[i:i+3] for i in range(0, len(vs), 3)]
    n = struct.unpack('<I', data[80:84])[0]
    out = []
    for i in range(n):
        f = struct.unpack('<12f', data[84+i*50:84+i*50+48])
        out.append([f[3:6], f[6:9], f[9:12]])
    return out

for p in sys.argv[1:]:
    t = tris(p)
    if not t:
        print(f"{p}: empty"); continue
    xs = [v[0] for tr in t for v in tr]; ys = [v[1] for tr in t for v in tr]; zs = [v[2] for tr in t for v in tr]
    vol = sum((a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])) for a, b, c in t) / 6
    print(f"{p.split('/')[-1]}: tris={len(t)} vol={vol:.2f}mm3 "
          f"x[{min(xs):.2f},{max(xs):.2f}] y[{min(ys):.2f},{max(ys):.2f}] z[{min(zs):.2f},{max(zs):.2f}] "
          f"size=({max(xs)-min(xs):.2f},{max(ys)-min(ys):.2f},{max(zs)-min(zs):.2f})")
