#!/usr/bin/env python3
"""Cushion calculation for the printed TPU inserts (pure Python, no dependencies).

    python3 tools/tpucalc.py              report + design gates (exit 1 if a gate fails)
    python3 tools/tpucalc.py -D ring_t=1.2   try a model parameter without editing the SCAD file
    python3 tools/tpucalc.py --selftest   beam FEM against Euler load and the elastica
    python3 tools/tpucalc.py --fit hex=41.0 ring=9.5 chev=22.0
                                          coupon forces in N (bathroom scale: kg x 9.81) at the gauge
                                          compression -> effective modulus and what to change

Geometry comes from the SCAD model (META echo), so model and calculation cannot drift apart.

Model
  * Material: linear elastic with a secant modulus E (TPU is nonlinear; E is the value that fits the
    coupons at working strain). Wide walls are in plane strain: E' = E / (1 - nu^2).
  * Ring walls (lid) and chevron struts (tray sides): 2D corotational Euler-Bernoulli beam FEM,
    displacement controlled. Output: force-travel curve up to self contact, peak fibre strain.
  * Honeycomb field (tray floor), loaded along the cell axis: each wall is a plate held along its
    vertical edges; it buckles at  sigma = k pi^2 E' t^2 / (12 b^2)  (b = wall width, k from the
    aspect ratio, K_EDGE between simply supported and clamped; Gibson & Ashby, Cellular Solids,
    out-of-plane elastic buckling). After buckling the force is ASSUMED to stay at HEX_POST x that
    value: this is the least certain part and the reason for the hex coupon.
  * Drop: the case stops dead (rigid shell on a rigid floor), the device (mass M) keeps v = sqrt(2 g h)
    and is stopped by the cushion on that side:  M x'' = M g - RATE * F(x).  Flat impacts only.
"""
import json
import math
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
G = 9.81
NU = 0.48                      # TPU is nearly incompressible
K_EDGE = 5.0                   # plate buckling coefficient of a honeycomb wall (4 = hinged edges, 6.97 = clamped)
HEX_POST = 1.0                 # ASSUMPTION: post-buckling force / buckling force of the honeycomb
MASS = 0.65                    # kg, uConsole with cells and stand (613 g + 20 g, one forum scale); weigh yours
DROP = 0.50                    # m, design drop height
CG_TOL = 8.0                   # mm, uncertainty of the centre of gravity along the device (not measured)
# Secant modulus in MPa: nominal, low, high.  95A: Ultimaker 26 (printed), Filaflex 31, BASF 48, Bambu 9-10 (TDS).
# 85A: NinjaFlex 12, Filaflex 82A 13, Siraya 13, Ultrafuse 20-27.
MATERIALS = {"95A": (26.0, 12.0, 45.0), "85A": (13.0, 8.0, 24.0)}
RATE = (1.0, 2.0)              # stiffening at impact rates vs. the static coupon (no number in the literature)
STRAIN_Z, STRAIN_XY = 0.35, 0.60   # allowed fibre strain at the design drop: bending across / within the layers (break: ~190 % / > 500 %)
TRAVEL_USE = 0.85              # share of the free travel the design drop may use (nominal E, static)
CLOSE_MAX = 15.0               # N, force to close the lid against the hold-down lips


# ------------------------------------------------------------------ beam FEM
def _solve(K, r, bw):
    """Gaussian elimination with partial pivoting inside the band (K is modified)."""
    n = len(r)
    for i in range(n):
        hi = min(n, i + bw + 1)
        p = max(range(i, hi), key=lambda k: abs(K[k][i]))
        if abs(K[p][i]) < 1e-13:
            raise ZeroDivisionError("singular tangent")
        if p != i:
            K[i], K[p] = K[p], K[i]
            r[i], r[p] = r[p], r[i]
        Ki, cols = K[i], range(i, min(n, i + 2 * bw + 1))
        for k in range(i + 1, hi):
            f = K[k][i] / Ki[i]
            if f:
                Kk = K[k]
                for j in cols:
                    Kk[j] -= f * Ki[j]
                r[k] -= f * r[i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = r[i]
        Ki = K[i]
        for j in range(i + 1, min(n, i + 2 * bw + 1)):
            s -= Ki[j] * x[j]
        x[i] = s / Ki[i]
    return x


def beam_curve(nodes, E, t, top="pin", bottom="clamp", sway=False, d_max=None, steps=120, width=1.0):
    """Compress a chain of beam elements (nodes: [(x, y)], bottom first) along -y.

    top / bottom: "clamp" or "pin". sway: the top may move sideways. Returns a list of
    (travel, force, peak strain, contact) with force for `width` mm of wall (E is already E').
    contact is True from the step where the wall touches itself or folds past its end planes.
    """
    n = len(nodes)
    A, I = t * width, width * t ** 3 / 12.0
    x0 = [p[0] for p in nodes]
    y0 = [p[1] for p in nodes]
    L0 = [math.hypot(x0[i + 1] - x0[i], y0[i + 1] - y0[i]) for i in range(n - 1)]
    height = y0[-1] - y0[0]
    d_max = d_max if d_max is not None else 0.7 * height
    fixed = {0: 0.0, 1: 0.0}
    if bottom == "clamp":
        fixed[2] = 0.0
    ty = 3 * (n - 1) + 1
    if not sway:
        fixed[ty - 1] = 0.0
    if top == "clamp":
        fixed[ty + 1] = 0.0
    fixed[ty] = 0.0
    free = [i for i in range(3 * n) if i not in fixed]
    d = [0.0] * (3 * n)
    out = [(0.0, 0.0, 0.0, False)]

    def assemble(want_k=True):
        f = [0.0] * (3 * n)
        K = [[0.0] * (3 * n) for _ in range(3 * n)] if want_k else None
        strain = 0.0
        for e in range(n - 1):
            a, b = 3 * e, 3 * e + 3
            dx0, dy0 = x0[e + 1] - x0[e], y0[e + 1] - y0[e]
            dx, dy = dx0 + d[b] - d[a], dy0 + d[b + 1] - d[a + 1]
            ln, l0 = math.hypot(dx, dy), L0[e]
            c, s = dx / ln, dy / ln
            rot = math.atan2(dx0 * dy - dy0 * dx, dx0 * dx + dy0 * dy)     # rigid rotation of the element
            t1, t2 = d[a + 2] - rot, d[b + 2] - rot
            N = E * A * (ln - l0) / l0
            M1 = E * I / l0 * (4 * t1 + 2 * t2)
            M2 = E * I / l0 * (2 * t1 + 4 * t2)
            strain = max(strain, max(abs(M1), abs(M2)) / (E * I) * t / 2 + abs(N) / (E * A))
            rv = (-c, -s, 0.0, c, s, 0.0)
            zv = (s, -c, 0.0, -s, c, 0.0)
            b2 = [-zv[k] / ln for k in range(6)]
            b3 = b2[:]
            b2[2] += 1.0
            b3[5] += 1.0
            idx = (a, a + 1, a + 2, b, b + 1, b + 2)
            for i in range(6):
                f[idx[i]] += rv[i] * N + b2[i] * M1 + b3[i] * M2
            if want_k:
                c11, c22, c23 = E * A / l0, 4 * E * I / l0, 2 * E * I / l0
                g1, g2 = N / ln, (M1 + M2) / (ln * ln)
                for i in range(6):
                    Ki = K[idx[i]]
                    for j in range(6):
                        Ki[idx[j]] += (rv[i] * c11 * rv[j] + b2[i] * (c22 * b2[j] + c23 * b3[j]) + b3[i] * (c23 * b2[j] + c22 * b3[j])
                                       + g1 * zv[i] * zv[j] + g2 * (rv[i] * zv[j] + zv[i] * rv[j]))
        return f, K, strain

    def contact():
        ys = [y0[i] + d[3 * i + 1] for i in range(n)]
        xs = [x0[i] + d[3 * i] for i in range(n)]
        if min(ys[1:-1]) < ys[0] - 1e-6 or max(ys[1:-1]) > ys[-1] + 1e-6:
            return True
        gap = max(2, int(math.ceil(3 * t / (sum(L0) / len(L0)))))          # nodes closer than this along the wall never count
        for i in range(n):
            for j in range(i + gap, n):
                if math.hypot(xs[i] - xs[j], ys[i] - ys[j]) < t and sum(L0[i:j]) > 3 * t:
                    return True
        return False

    def newton():
        for _ in range(60):
            f, K, _ = assemble()
            r = [-f[i] for i in free]
            if max(abs(v) for v in r) < 1e-9 * max(1e-9, max(abs(v) for v in f)) + 1e-11:
                return True
            try:
                du = _solve([[K[i][j] for j in free] for i in free], r, 6)
            except ZeroDivisionError:
                return False
            big = max(abs(v) for v in du)
            damp = min(1.0, height / 20 / big) if big > 0 else 1.0       # limit a Newton step to height/20
            for k, i in enumerate(free):
                d[i] += damp * du[k]
        return False

    def stable():
        """Equilibrium is stable when the tangent is positive definite (no negative pivot)."""
        _, K, _ = assemble()
        m = len(free)
        Kf = [[K[i][j] for j in free] for i in free]
        for i in range(m):
            if Kf[i][i] <= 0:
                return False
            for k in range(i + 1, min(m, i + 7)):
                f = Kf[k][i] / Kf[i][i]
                if f:
                    for j in range(i, min(m, i + 7)):
                        Kf[k][j] -= f * Kf[i][j]
        return True

    side = 1.0 if sum(x0) - n * x0[0] >= 0 else -1.0                      # nudge towards the pre-bend
    step, travel, touched = d_max / steps / 60, 0.0, False                # creep up to the buckling point, then grow
    while travel < d_max - 1e-9:
        saved = d[:]
        target = min(d_max, travel + step)
        d[ty] = -target
        ok = newton()
        if ok and not stable():                                           # converged on an unstable branch: push it off sideways
            d = saved[:]
            d[ty] = -target
            for i in range(1, n - 1):
                d[3 * i] += side * 0.03 * t * math.sin(math.pi * i / (n - 1))
            ok = newton() and stable()
        if not ok:
            d = saved
            step /= 2
            if step < d_max / steps / 4000:
                break
            continue
        travel = target
        f, _, strain = assemble(False)
        touched = touched or contact()
        out.append((travel, abs(f[ty]), strain, touched))
        step = min(d_max / steps, step * 1.4)
    return out


def bowed_wall(height, bow, n=28):
    """Wall of `height` with a half-sine bow (the designed pre-bend, also the buckling trigger)."""
    return [(bow * math.sin(math.pi * i / n), height * i / n) for i in range(n + 1)]


def chevron(span, apex, n=28, fillet=0.15):
    """V strut across `span`: the apex is `apex` off the straight line, rounded over `fillet` of the span."""
    pts = []
    for i in range(n + 1):
        s = i / n
        v = 1 - abs(2 * s - 1)                       # tent 0..1..0
        m = fillet
        if abs(s - 0.5) < m / 2:                     # parabola through the tip
            q = (s - 0.5) / (m / 2)
            v = 1 - m / 2 - m / 2 * q * q
        pts.append((apex * v, span * s))
    return pts


def curve_at(curve, x):
    """Linear interpolation of a (travel, force, ...) curve; holds the last value beyond its end."""
    if x <= 0:
        return 0.0
    for i in range(1, len(curve)):
        if curve[i][0] >= x:
            a, b = curve[i - 1], curve[i]
            return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    return curve[-1][1]


def usable(curve):
    """Travel up to self contact (or the end of the computed curve)."""
    for p in curve:
        if p[3]:
            return p[0]
    return curve[-1][0]


# ------------------------------------------------------------------ honeycomb, loaded along the cells
def plate_k(height, b):
    """Buckling coefficient of a wall (height x b, held on the vertical edges), relative to K_EDGE for a long plate."""
    best = min((m * b / height + height / (m * b)) ** 2 for m in range(1, 8))
    return K_EDGE * best / 4.0


def hex_walls(cells, l):
    """Unique walls of a set of flat-top hexagonal cells (centres, edge l): list of (midpoint, length)."""
    seen = {}
    for cx, cy in cells:
        v = [(cx + l * math.cos(math.radians(60 * k)), cy + l * math.sin(math.radians(60 * k))) for k in range(6)]
        for k in range(6):
            a, b = v[k], v[(k + 1) % 6]
            seen[(round((a[0] + b[0]) / 2, 2), round((a[1] + b[1]) / 2, 2))] = l
    return list(seen.items())


def hex_field(cells, l, t, height, E):
    """(buckling force N, axial stiffness N/mm, centroid x) of a honeycomb field. E is E'."""
    walls = hex_walls(cells, l)
    b = l - t / math.sqrt(3)                         # clear wall width between the node cores
    f1 = plate_k(height, b) * math.pi ** 2 * E * t ** 3 / (12 * b)
    stiff = E * (1 - NU * NU) * t * l * len(walls) / height
    cx = sum(m[0] for m, _ in walls) / len(walls)
    return f1 * len(walls) * HEX_POST, stiff, cx, len(walls)


# ------------------------------------------------------------------ drop
def drop(force, limit, mass=MASS, h=DROP, rate=1.0, dt=2e-6):
    """Integrate the impact. force(x) in N (static), limit = free travel in mm.
    Returns (peak g, travel mm, bottomed, residual energy J at the stop)."""
    v, x, peak = math.sqrt(2 * G * h), 0.0, 0.0
    lim = limit / 1000.0
    while v > 0:
        F = rate * force(x * 1000.0)
        peak = max(peak, F)
        if x >= lim:
            return peak / (mass * G), limit, True, 0.5 * mass * v * v
        v += (G - F / mass) * dt
        x += v * dt
    return peak / (mass * G), x * 1000.0, False, 0.0


# ------------------------------------------------------------------ model data
def load_meta(defs=()):
    """META echo of the model; defs = extra OpenSCAD overrides like "ring_t=1.2" (-D on the command line)."""
    cmd = ["openscad", "--backend=manifold", "--export-format", "binstl", "-D", 'part="uconsole_env"']
    for d in defs:
        cmd += ["-D", d]
    out = subprocess.run(cmd + ["-o", "/dev/null", str(ROOT / "src" / "uconsole_case.scad")], capture_output=True, text=True)
    txt = out.stdout + out.stderr
    if "META" not in txt:
        sys.exit("tpucalc: no META echo from the model\n" + txt[-800:])
    return json.loads(txt.split("META", 1)[1].rsplit("META", 1)[0])


class Design:
    """Force-travel curves of the four cushion directions for one modulus."""

    def __init__(self, tpu, E):
        self.t, self.E = tpu, E
        Ep = E / (1 - NU * NU)
        T = tpu
        # --- floor (device moves down): honeycomb under the stand plate + loop walls under the back plate
        self.hex_F, self.hex_k, self.hex_x, self.hex_n = hex_field(T["hex_cells"], T["hex_l"], T["hex_t"], T["hex_h"], Ep)
        self.loops = []
        for lp in T["loops"]:                        # {len, h, t, bow, x}
            c = beam_curve(bowed_wall(lp["h"], lp["bow"]), Ep, lp["t"], top="pin", d_max=min(0.6 * lp["h"], T["down"] + 1.5), steps=60)
            self.loops.append((lp, c))
        # --- lid (device moves up): ring walls after the hold-down gap
        self.rings = []
        for rg in T["rings"]:                        # {len, h, t, bow, x}
            c = beam_curve(bowed_wall(rg["h"], rg["bow"]), Ep, rg["t"], top="pin", d_max=min(0.62 * rg["h"], T["up"] + 1.0), steps=60)
            self.rings.append((rg, c))
        # --- hold-down lip: leaning cantilever wall, tip slides on the screen frame (small deflection)
        lp = T["lip"]
        a = math.radians(lp["lean"])
        self.lip_force = Ep * lp["t"] ** 3 / (4 * (lp["h"] / math.cos(a)) ** 3 * math.sin(a) ** 2) * lp["int"] * lp["len"]
        # --- sides: chevron struts between liner and outer wall (both ends built in)
        self.chev = {}
        for side, cv in T["chev"].items():           # {gap, travel, groups: [{n, span, apex, t, width}]}
            d_max = cv["travel"] - cv["gap"] + 0.6
            self.chev[side] = (cv, [(g, beam_curve(chevron(g["span"], g["apex"]), Ep, g["t"], top="clamp",
                                                   d_max=min(0.7 * g["span"], d_max), steps=60)) for g in cv["groups"]])

    # static force (N) at travel x (mm) of the device
    def down(self, x):
        f = min(self.hex_k * x, self.hex_F)
        return f + sum(lp["len"] * curve_at(c, x) for lp, c in self.loops)

    def up(self, x):
        g = self.t["ring_gap"]
        return self.lip_force + sum(rg["len"] * curve_at(c, x - g) for rg, c in self.rings)

    def side(self, name, x):
        cv, groups = self.chev[name]
        return sum(g["n"] * g["width"] * curve_at(c, x - cv["gap"]) for g, c in groups)

    def centre_down(self, x):
        """x position of the resultant of the floor cushion at travel x."""
        parts = [(min(self.hex_k * x, self.hex_F), self.hex_x)] + [(lp["len"] * curve_at(c, x), lp["x"]) for lp, c in self.loops]
        tot = sum(p[0] for p in parts)
        return sum(p[0] * p[1] for p in parts) / tot if tot else 0.0

    def centre_up(self, x):
        g = self.t["ring_gap"]
        parts = [(rg["len"] * curve_at(c, x - g), rg["x"]) for rg, c in self.rings]
        tot = sum(p[0] for p in parts)
        return sum(p[0] * p[1] for p in parts) / tot if tot else 0.0


def strain_at(curve, x):
    best = 0.0
    for p in curve:
        if p[0] <= x + 1e-9:
            best = p[2]
    return best


def tilt_extra(moment_arm, force, travel, half_len, mass=MASS, h=DROP):
    """Extra travel at the device end when the cushion resultant misses the centre of gravity by moment_arm (mm)."""
    inertia = mass * (2 * half_len / 1000.0) ** 2 / 12.0
    t = 2 * (travel / 1000.0) / math.sqrt(2 * G * h)
    return 0.5 * (force * moment_arm / 1000.0 / inertia) * t * t * half_len


# ------------------------------------------------------------------ report
def report(meta, hardness="95A"):
    T = meta["tpu"]
    En, Elo, Ehi = MATERIALS[hardness]
    fail = []
    print(f"TPU {hardness}: E = {En:g} MPa nominal ({Elo:g}..{Ehi:g}), device {MASS * 1000:.0f} g, drop {DROP * 100:.0f} cm "
          f"= {MASS * G * DROP:.2f} J, v = {math.sqrt(2 * G * DROP):.2f} m/s")
    D = Design(T, En)
    print(f"  floor  honeycomb {D.hex_n} walls x {T['hex_l']} mm, t {T['hex_t']}, h {T['hex_h']}: buckles at {D.hex_F:.0f} N"
          f" after {D.hex_F / D.hex_k:.2f} mm; loops: " + ", ".join(f"{lp['len']:.0f} mm t {lp['t']} -> {lp['len'] * curve_at(c, 2.0):.0f} N" for lp, c in D.loops))
    print("  lid    rings: " + ", ".join(f"{rg['len']:.0f} mm t {rg['t']} h {rg['h']} -> {rg['len'] * curve_at(c, 2.0):.0f} N at 2 mm" for rg, c in D.rings)
          + f"; gap {T['ring_gap']} mm, lip {D.lip_force:.1f} N")
    for s, (cv, groups) in D.chev.items():
        for g, c in groups:
            print(f"  side {s:2s} {g['n']:g} chevrons t {g['t']} span {g['span']:.2f} apex {g['apex']} loaded over {g['width']} mm"
                  f" -> {g['n'] * g['width'] * curve_at(c, 2.0):.0f} N at 2 mm" + (f", self contact at {usable(c):.1f} mm" if usable(c) < c[-1][0] else ""))
    cases = [("-z floor", D.down, T["down"], None), ("+z lid", D.up, T["up"], None)]
    cases += [(f"{s} side", (lambda x, s=s: D.side(s, x)), D.chev[s][0]["travel"], s) for s in D.chev]
    print(f"\n  {'direction':10s} {'peak':>7s} {'travel':>8s} {'free':>6s} {'used':>5s} {'strain':>7s}   E low / high x rate {RATE[1]:g}")
    for name, fn, limit, side in cases:
        g, x, hit, _ = drop(fn, limit)
        if name.startswith("-z"):
            eps, lim_eps = max([strain_at(c, x) for _, c in D.loops] + [0.0]), STRAIN_Z
        elif name.startswith("+z"):
            eps, lim_eps = max(strain_at(c, x - T["ring_gap"]) for _, c in D.rings), STRAIN_Z
        else:
            cv, groups = D.chev[side]
            eps, lim_eps = max(strain_at(c, x - cv["gap"]) for _, c in groups), STRAIN_XY
            limit = min([limit] + [usable(c) + cv["gap"] for _, c in groups if usable(c) < c[-1][0]])     # struts fold flat or touch themselves
        used = x / limit
        lo = drop(_dir(Design(T, Elo), name, side), limit)
        hi = drop(_dir(Design(T, Ehi), name, side), limit, rate=RATE[1])
        ok = not hit and used <= TRAVEL_USE and eps <= lim_eps
        print(f"  {'OK  ' if ok else 'FAIL'} {name:8s} {g:5.0f} g {x:6.2f} mm {limit:5.2f} {used * 100:4.0f}% {eps * 100:5.0f} %"
              f"   {lo[0]:4.0f} g{' BOTTOMS' if lo[2] else ''} / {hi[0]:4.0f} g")
        if not ok:
            fail.append(name)
    # balance: resultant vs centre of gravity
    gd, xd, _, _ = drop(D.down, T["down"])
    gu, xu, _, _ = drop(D.up, T["up"])
    for name, cx, g, x, lim in (("floor", D.centre_down(xd), gd, xd, T["down"]), ("lid", D.centre_up(xu), gu, xu, T["up"])):
        arm = abs(cx - T["cg_x"]) + CG_TOL
        extra = tilt_extra(arm, g * MASS * G, x, T["dev_half"])
        ok = x + extra <= lim
        print(f"  {'OK  ' if ok else 'FAIL'} {name} resultant at x = {cx:.1f} (centre of gravity assumed {T['cg_x']:.1f} ± {CG_TOL:g}):"
              f" tilt adds up to {extra:.2f} mm at the device end -> {x + extra:.2f} of {lim:.2f} mm")
        if not ok:
            fail.append(name + " tilt")
    # statics
    sag = MASS * G / D.hex_k
    ok = 1.2 * MASS * G <= D.lip_force <= CLOSE_MAX
    print(f"  {'OK  ' if ok else 'FAIL'} static: device sinks {sag * 1000:.0f} µm into the floor field; the lip holds it with {D.lip_force:.1f} N"
          f" ({D.lip_force / (MASS * G):.1f} x its weight, limit {CLOSE_MAX:g} N to close the lid)")
    if not ok:
        fail.append("lips")
    print("\n  Not covered: corner and edge impacts, shell flex, strain-rate data for this filament, the honeycomb after buckling"
          f"\n  (HEX_POST = {HEX_POST:g} assumed). Print the coupons and run --fit before printing the inserts.")
    return fail


def _dir(D, name, side):
    if name.startswith("-z"):
        return D.down
    if name.startswith("+z"):
        return D.up
    return lambda x: D.side(side, x)


# ------------------------------------------------------------------ coupon fit
def fit(meta, args):
    """Coupon force measured at the gauge compression -> effective modulus (force is linear in E)."""
    T = meta["tpu"]
    C = T["coupon"]
    En = MATERIALS["95A"][0]
    D = Design(T, En)
    Ep = En / (1 - NU * NU)
    pred = {}
    f, k, _, n = hex_field(C["hex_cells"], T["hex_l"], T["hex_t"], T["hex_h"], Ep)
    pred["hex"] = min(k * C["hex_d"], f)
    rg = T["rings"][0]
    pred["ring"] = C["ring_len"] * curve_at(D.rings[0][1], C["ring_d"])
    pred["chev"] = C["chev_n"] * C["chev_w"] * curve_at(D.chev["y"][1][0][1], C["chev_d"])
    print(f"Prediction at E = {En:g} MPa: " + ", ".join(f"{k} {v:.1f} N ({v / G:.1f} kg on the scale)" for k, v in pred.items()))
    es = {}
    for a in args:
        k, v = a.split("=")
        es[k] = En * float(v) / pred[k]
        print(f"  {k}: measured {float(v):.1f} N -> E = {es[k]:.1f} MPa ({float(v) / pred[k] * 100:.0f} % of nominal)")
    if es:
        print("Scale to the design force (force ~ E): honeycomb  hex_l x (E/26)^(1/3) at fixed t;"
              "  rings  ring_t x (26/E)^(1/3);  chevrons  chev_t x (26/E)^(1/3)")
        for k, e in es.items():
            print(f"  {k}: factor {(e / En) ** (1 / 3):.3f}" + ("  (hex_l multiply)" if k == "hex" else "  (thickness divide)"))


# ------------------------------------------------------------------ self test
def _ellip(k):
    """Complete elliptic integrals K(k), E(k) by the arithmetic-geometric mean."""
    a, b, c, s, p = 1.0, math.sqrt(1 - k * k), k, k * k / 2, 1.0
    while abs(c) > 1e-15:
        a, b, c = (a + b) / 2, math.sqrt(a * b), (a - b) / 2
        p *= 2
        s += p * c * c / 2
    K = math.pi / (2 * a)
    return K, K * (1 - s)


def elastica(shortening):
    """Pinned-pinned elastica: P / P_euler at a relative end shortening."""
    lo, hi = 1e-6, 0.999
    for _ in range(80):
        k = (lo + hi) / 2
        K, E = _ellip(k)
        if 2 - 2 * E / K < shortening:
            lo = k
        else:
            hi = k
    K, _ = _ellip((lo + hi) / 2)
    return (2 * K / math.pi) ** 2


def selftest():
    E, t, L = 30.0, 1.0, 20.0
    I = t ** 3 / 12
    ok = True
    pin = beam_curve(bowed_wall(L, 0.002, 40), E, t, top="pin", bottom="pin", d_max=0.4 * L, steps=80)
    pe = math.pi ** 2 * E * I / L ** 2
    for sh in (0.01, 0.1, 0.2, 0.4):
        f, ref = curve_at(pin, sh * L), pe * elastica(sh)
        err = f / ref - 1
        ok &= abs(err) < 0.01
        print(f"{'OK  ' if abs(err) < 0.01 else 'FAIL'} pinned column, shortening {sh:4.2f} L: FEM {f:.4f} N, elastica {ref:.4f} N ({err * 100:+.2f} %)")
    for top, bottom, coef, name in (("clamp", "clamp", 4.0, "clamped-clamped"), ("pin", "clamp", 2.0457, "clamped-pinned")):
        c = beam_curve(bowed_wall(L, 0.002, 40), E, t, top=top, bottom=bottom, d_max=0.02 * L, steps=40)
        f, ref = curve_at(c, 0.01 * L), coef * pe
        err = f / ref - 1
        ok &= abs(err) < 0.02
        print(f"{'OK  ' if abs(err) < 0.02 else 'FAIL'} {name} Euler load: FEM {f:.4f} N at 1 % shortening, theory {ref:.4f} N ({err * 100:+.2f} %)")
    c = beam_curve([(0.0, L * i / 20) for i in range(21)], E, t, top="clamp", sway=True, d_max=0.001 * L, steps=4)
    f, ref = curve_at(c, 0.001 * L), E * t * 0.001
    ok &= abs(f / ref - 1) < 1e-3
    print(f"{'OK  ' if abs(f / ref - 1) < 1e-3 else 'FAIL'} axial stiffness: FEM {f:.5f} N, EA·eps {ref:.5f} N")
    k = plate_k(40.0, 10.0)
    ok &= abs(k - K_EDGE) < 0.05 * K_EDGE
    print(f"{'OK  ' if abs(k - K_EDGE) < 0.05 * K_EDGE else 'FAIL'} long plate coefficient {k:.2f} (K_EDGE {K_EDGE:g})")
    g, x, hit, _ = drop(lambda x: 500.0, 10.0, mass=0.5, h=0.5)
    ref = 0.5 * G * 0.5 / (500.0 - 0.5 * G) * 1000
    ok &= abs(x / ref - 1) < 0.01
    print(f"{'OK  ' if abs(x / ref - 1) < 0.01 else 'FAIL'} drop on a constant force: travel {x:.3f} mm, energy balance {ref:.3f} mm")
    return ok


def main():
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    meta = load_meta([sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == "-D"])
    if "--fit" in sys.argv:
        fit(meta, [a for a in sys.argv[sys.argv.index("--fit") + 1:] if "=" in a])
        return
    hardness = "85A" if "--85A" in sys.argv else "95A"
    fail = report(meta, hardness)
    print("== TPU GATES " + ("PASSED" if not fail else "FAILED: " + ", ".join(fail)))
    sys.exit(1 if fail and hardness == "95A" else 0)


if __name__ == "__main__":
    main()
