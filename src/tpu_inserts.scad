// =====================================================================
//  0V3RR1D3 // uConsole Cyberpunk Hardcase: removable TPU inserts
//  Included by uconsole_case.scad (shares its parameters and 2D helpers).
//
//  tpu_tray  drops into the base. The device stands on a honeycomb field (under the plate of its
//            folded stand) and on two loop walls (under the back plate). Chevron struts between
//            an inner liner and the outer wall take side impacts.
//  tpu_lid   snaps into the lid behind the beads. Ring walls sit 0.5 mm above the device rim and
//            take impacts towards the lid; a leaning lip on the screen frame holds the device down.
//  All walls are multiples of a 0.45 mm line. Print both parts flat (skin on the bed), no supports,
//  no infill needed. Sizing: tools/tpucalc.py (reads the META echo of this model).
// =====================================================================

/* [TPU inserts] */
tpu_skin   = 0.8;               // floor / roof skin (4 layers)
tpu_wall   = 0.9;               // outer wall and liner (2 lines)
tray_clr   = 0.25;              // tray to shell, per side
dev_clr    = 0.4;               // liner to device, per side
dev_cg_x   = -3;                // ASSUMED centre of gravity of the device along X (case coordinates); balance yours on an edge
// floor: honeycomb under the stand plate (flat-top cells, columns along Y)
hex_l      = 12;                // cell edge
hex_t      = 0.9;
hex_c      = [-43, 0];          // field centre
hex_rows   = [5, 4, 5];         // cells per column
// floor: loop walls under the back plate [centreline x0, x1], [y0, y1], wall
loops      = [[[68.5, 76.5], [-50, 50], 1.8], [[-6.5, 1.5], [-58, 58], 1.5]];   // the right one ends before the corner screws
loop_bow   = 0.4;               // designed pre-bend (outwards): sets the buckling direction, no force peak
// sides: chevron struts
chev_t     = 1.35;              // 3 lines
chev_apex  = [1.8, 2.5];        // V depth: long sides, short ends
chev_pitch = [7.4, 5.2, 4.0];   // long sides, right end, left end
// Left end of the device: below its 4 mm top edge the middle is set back (ports). The liner follows it, long struts reach in.
recess     = [[-49.5, 33.5], 9.45, 24.5];   // [y0, y1] (connectors stand proud above y = 36), depth, height above the underside
chev_mid   = [2.25, 2.0, 5.2];  // struts into the recess: wall (5 lines), V depth, pitch
lip_share  = 0.4;               // ASSUMED share of a short left-end strut that only the device's top edge loads
scoop_w    = 26;                // finger scoops in the long sides
scoop_d    = 14;
// lid insert
lid_clr    = 0.2;               // insert to lid wall
lid_rim    = [2.4, 2.0];        // snap rim: width, thickness
ring_t     = 1.3;               // ring walls on the device rim
ring_bow   = 0.3;
ring_gap   = 0.5;               // rings clear the device by this much: the lid closes against the lip only
ring_in    = 2.25;              // ring centreline inside the device edge (rim is 4.5 mm wide on the long sides)
ring_ends  = [[-1, 6.75, 50], [1, 6.75, 42], [1, 10.2, 42]];   // extra walls on the 11 mm wide rim at the ends: [end, inset, half length]; balanced on dev_cg_x
hold_t      = 0.9;
hold_lean   = 22;                // degrees from vertical
hold_int    = 1.0;               // lip is this much longer than the gap to the screen frame
bezel      = [[-80, -14], [-58, 58]];   // centreline of the raised screen frame (case coordinates, from the mesh)
relief     = [8, 0.9, 1.2];     // decorative honeycomb ribs under the roof skin: edge, width, height
logo_box   = [[4, 66], [-8, 8]];        // cut-through logo over the keyboard
disp_land  = [[-70, -24], [-48, 48]];   // flat roof area over the display: glue optional foam here (up to 12 mm)

// ---------------------------------------------------------------- derived
tray_top  = dev_z0 + dev_rim_z;                  // tray ends flush with the device rim
liner_z0  = dev_z0 + dev_back_z;                 // the device has a side face from its back plate up
load_spread = 4;                                 // ASSUMED: the liner spreads the load this far down the struts
hex_z1    = dev_z0 + dev_stand_z;                // honeycomb top = plate of the folded stand
loop_z1   = dev_z0 + dev_back_z;                 // loop top = back plate
skin_z    = floor_t + tpu_skin;
hex_h     = hex_z1 - skin_z;
loop_h    = loop_z1 - skin_z;
roof_skin = roof_in - tpu_skin;                  // underside of the lid insert's skin
ring_z0   = dev_z0 + dev_rim_z + ring_gap;       // lower end of the ring walls
ring_h    = roof_skin - ring_z0;
hold_z0    = dev_z0 + dev_bezel_z - hold_int;      // free lip tip
hold_h     = roof_skin - hold_z0;
dev_x1    = dev_x0 + dev.x;
dev_yh    = dev_body.y / 2;
liner_o   = dev_clr + tpu_wall;                  // device edge to the outer face of the liner
span_y    = (Yi - tray_clr - tpu_wall) - (dev_yh + liner_o);    // clear strut span, long sides
span_x    = (bay_x1 - tray_clr - tpu_wall) - (dev_x1 + liner_o);
travel_dn = dev_z0 - skin_z;                     // battery block down to the floor skin
travel_up = roof_skin - (dev_z0 + dev.z);                      // keys up to the roof skin (no relief ribs over the keys)
notch     = [dev_x0 + dev_piv[0][0] - 2.2, dev_x0 + dev_piv[0][1] + 2.2];   // stand pivots pass here
scoop     = [bay_cx - scoop_w/2, bay_cx + scoop_w/2];

hex_cells = [for (i = [0:len(hex_rows)-1]) for (j = [0:hex_rows[i]-1])
  [hex_c.x + (i - (len(hex_rows)-1)/2) * 1.5 * hex_l, hex_c.y + (j - (hex_rows[i]-1)/2) * sqrt(3) * hex_l]];

// strut positions: evenly spaced, one at each end of a run
function run(a, b, pitch) = let(n = max(1, ceil((b - a) / pitch))) [for (i = [0:n]) a + (b - a) * i / n];
chev_xs   = concat(run(dev_x0 + 6, notch[0] - chev_t/2, chev_pitch[0]), run(notch[1] + chev_t/2, scoop[0] - chev_t/2, chev_pitch[0]),
                   run(scoop[1] + chev_t/2, dev_x1 - 6, chev_pitch[0]));   // none at the pivots and in the finger scoops
chev_yr   = run(-dev_yh + 6, dev_yh - 6, chev_pitch[1]);
ear_y     = 52;                                  // left end: the device has a full side face only outside |y| > ear_y
chev_yl   = concat(run(-dev_yh + 6, recess[0][0] - 2, chev_pitch[2]), run(recess[0][1] + 2, dev_yh - 6, chev_pitch[2]));   // short struts beside the recess
chev_ym   = run(recess[0][0] + 2, recess[0][1] - 2, chev_mid[2]);                                                        // long struts into it
rec_z1    = dev_z0 + recess[2];                  // top of the liner inside the recess (0.5 mm under the device's top edge)
span_m    = span_x + recess[1];
n_y   = len(chev_xs);
n_xr  = len(chev_yr);
n_xl  = len([for (y = chev_yl) if (abs(y) >= ear_y) y]) + lip_share * len([for (y = chev_yl) if (abs(y) < ear_y) y]);
n_xm  = len(chev_ym);

function rr_len(r) = 2 * (r[0][1] - r[0][0]) + 2 * (r[1][1] - r[1][0]) - 8 * rr_r(r) + 2 * PI * rr_r(r);   // centreline length
function rr_r(r)   = min(min(r[0][1] - r[0][0], r[1][1] - r[1][0]) / 2 - 0.05, 4);   // a racetrack keeps a 0.1 mm core
ring_loop = [[dev_x0 + ring_in, dev_x1 - ring_in], [-dev_yh + ring_in, dev_yh - ring_in]];
function ring_end_x(e) = e[0] < 0 ? dev_x0 + e[1] : dev_x1 - e[1];
hold_base  = [[bezel[0][0] + hold_h * tan(hold_lean), bezel[0][1] - hold_h * tan(hold_lean)],
             [bezel[1][0] + hold_h * tan(hold_lean), bezel[1][1] - hold_h * tan(hold_lean)]];

// ---------------------------------------------------------------- 2D helpers
module rr2d(r, d=0) let(q = rr_r(r)) offset(r = q + d) offset(delta = -q) rect2d(r);     // rounded rectangle [[x0,x1],[y0,y1]]
module dev2d(d=0) translate([dev_x0, -dev_yh]) offset(r = 6 + d) offset(delta = -6) square(dev_body);
module tray2d() offset(delta = -tray_clr) bay2d();
module shell2d(t) difference() { children(); offset(delta = -t) children(); }
module hexagon(l) circle(r = l, $fn = 6);                                                 // flat-top
module hexring2d(l, t) difference() { offset(delta = t/2) hexagon(l); offset(delta = -t/2) hexagon(l); }
module hexgrid2d(l) for (i = [-16:16]) for (j = [-10:10]) translate([i * 1.5 * l, (j + (i % 2 == 0 ? 0 : 0.5)) * sqrt(3) * l]) children();

// V strut from p0 to p1, apex pushed sideways by `apex` (to the left of p0 -> p1)
module chev2d(p0, p1, apex, t) let(v = p1 - p0, L = norm(v), m = (p0 + p1) / 2 + apex * [-v.y, v.x] / L)
  for (s = [[p0, m], [m, p1]]) hull() for (p = s) translate(p) circle(d = t, $fn = 12);

// wall on a closed centreline (children = filled outline), bowed outwards by a half sine over its height
function bowf(i, n, bow) = bow * sin(180 * (i + 0.5) / n);
module bowed_loop(z0, h, t, bow) let(n = ceil(h / 0.5))
  for (i = [0:n-1]) translate([0, 0, z0 + i * h / n]) linear_extrude(h / n + (i < n-1 ? eps : 0))
    difference() { offset(delta = t/2 + bowf(i, n, bow)) children(); offset(delta = -t/2 + bowf(i, n, bow)) children(); }
// straight wall along Y at x, bowed towards dir (+1 / -1 along X)
module bowed_wall_y(x, y0, y1, z0, h, t, bow, dir) let(n = ceil(h / 0.5))
  for (i = [0:n-1]) translate([x + dir * bowf(i, n, bow) - t/2, y0, z0 + i * h / n]) cube([t, y1 - y0, h / n + (i < n-1 ? eps : 0)]);
// leaning lip on a closed outline: children = outline at the tip, the wall leans inwards going up
module lean_loop(z_tip, h, t, lean) let(n = ceil(h / 0.5))
  for (i = [0:n-1]) let(d = -tan(lean) * (i + 0.5) * h / n) translate([0, 0, z_tip + i * h / n]) linear_extrude(h / n + (i < n-1 ? eps : 0))
    difference() { offset(delta = d + t/2) children(); offset(delta = d - t/2) children(); }

// ---------------------------------------------------------------- tray
module devc2d(d=0) offset(delta = d) difference() {                        // device outline below its top edge: with the recess
  dev2d(0);
  translate([dev_x0 - 1, recess[0][0]]) square([recess[1] + 1, recess[0][1] - recess[0][0]]);
}
module liner2d() difference() { dev2d(liner_o); dev2d(dev_clr); }
module liner_lo2d() difference() { devc2d(liner_o); devc2d(dev_clr); }
module strut_zone2d() difference() { offset(delta = -tpu_wall/2) tray2d(); dev2d(dev_clr + tpu_wall/2); }
module strut_zone_lo2d() difference() { offset(delta = -tpu_wall/2) tray2d(); devc2d(dev_clr + tpu_wall/2); }
module struts_mid2d() for (y = chev_ym) chev2d([dev_x0 + recess[1] - dev_clr, y], [bay_x0 + tray_clr, y], -chev_mid[1], chev_mid[0]);
// distance from a device corner centre to the tray outline along the direction a (degrees)
function ray_len(c, a) = let(dx = cos(a), dy = sin(a), X1 = bay_x1 - tray_clr, X0 = bay_x0 + tray_clr, Y = Yi - tray_clr,
    ci = corner_ch - wall * (2 - sqrt(2)) - tray_clr * (2 - sqrt(2)),
    cand = [dx > 0 ? (X1 - c.x) / dx : 1e9, dx < 0 ? (X0 - c.x) / dx : 1e9, dy > 0 ? (Y - c.y) / dy : 1e9, dy < 0 ? (-Y - c.y) / dy : 1e9,
            dx < 0 ? ((-X0 + Y - ci) - (-c.x + abs(c.y))) / (-dx + abs(dy)) : 1e9])
  min(cand);
module struts2d() intersection() {
  strut_zone2d();
  union() {
    for (s = [-1, 1]) for (x = chev_xs)                                    // long sides: the V points away from the pivot notch
      chev2d([x, s * (dev_yh + dev_clr)], [x, s * (Yi - tray_clr)], (x < notch[0] ? 1 : -1) * s * chev_apex[0], chev_t);
    for (y = chev_yr) chev2d([dev_x1 + dev_clr, y], [bay_x1 - tray_clr, y], chev_apex[1], chev_t);          // right end
    for (y = chev_yl) chev2d([dev_x0 - dev_clr, y], [bay_x0 + tray_clr, y], -chev_apex[1], chev_t);         // left end, beside the recess
    for (sx = [-1, 1]) for (sy = [-1, 1]) let(c = [sx > 0 ? dev_x1 - 6 : dev_x0 + 6, sy * (dev_yh - 6)])    // corners: radial
      let(a = sx > 0 ? sy * 45 : 180 - sy * 45, L = ray_len(c, a), d = [cos(a), sin(a)])
        chev2d(c + (6 + dev_clr) * d, c + L * d, 0.6, chev_t);
  }
}
// long struts: full height outside the device outline, up to the liner top inside the recess (one solid each)
module struts_mid3d() intersection() {
  translate([0, 0, floor_t]) linear_extrude(tray_top - floor_t) intersection() { strut_zone_lo2d(); struts_mid2d(); }
  union() {
    translate([bay_x0 - 1, -Yi, 0]) cube([bay.x + 2, 2 * Yi, rec_z1]);
    translate([0, 0, rec_z1 - eps]) linear_extrude(tray_top) strut_zone2d();
  }
}
module tray_skin2d() difference() {
  tray2d();
  difference() {                                                            // honeycomb windows under the battery block
    intersection() { rect2d([[dev_x0 + dev_batt[0][0] + 2, dev_x0 + dev_batt[0][1] - 2], [-dev_batt[1]/2 + 2, dev_batt[1]/2 - 2]]);
                     translate([dev_x0 + (dev_batt[0][0] + dev_batt[0][1]) / 2, 0]) hexgrid2d(5) hexagon(3.9); }
    translate([dev_x0 + (dev_batt[0][0] + dev_batt[0][1]) / 2, 0]) square([18, 84], center = true);
  }
  translate([dev_x0 + (dev_batt[0][0] + dev_batt[0][1]) / 2, 0]) rotate(90) text("0V3RR1D3", size = 8.4, font = F_MAIN, halign = "center", valign = "center");
}
module tray_hex3d() translate([0, 0, floor_t]) linear_extrude(hex_z1 - floor_t) for (c = hex_cells) translate(c) hexring2d(hex_l, hex_t);
module tray_loops3d() for (lp = loops) bowed_loop(floor_t, loop_z1 - floor_t, lp[2], loop_bow) rr2d([lp[0], lp[1]]);
module tpu_tray() difference() {
  union() {
    translate([0, 0, floor_t]) linear_extrude(tpu_skin) tray_skin2d();
    translate([0, 0, floor_t]) linear_extrude(tray_top - floor_t) shell2d(tpu_wall) tray2d();
    translate([0, 0, floor_t]) linear_extrude(rec_z1 - floor_t) liner_lo2d();                    // full height: no bridges
    translate([0, 0, rec_z1 - eps]) linear_extrude(tray_top - rec_z1 + eps) difference() {       // beside the recess up to the rim
      liner2d();
      translate([dev_x0 - 3, recess[0][0] - liner_o]) square([6, recess[0][1] - recess[0][0] + 2 * liner_o]);
    }
    translate([0, 0, floor_t]) linear_extrude(tray_top - floor_t) struts2d();
    struts_mid3d();
    tray_hex3d();
    tray_loops3d();
  }
  for (s = [-1, 1]) {
    translate([notch[0], s > 0 ? dev_yh - 1 : -dev_yh - dev_piv[1]/2 + dev_yh - 1.7, skin_z])              // stand pivots
      cube([notch[1] - notch[0], dev_piv[1]/2 - dev_yh + 2.7, 60]);
    translate([scoop[0], s > 0 ? dev_yh - 3 : -dev_yh - liner_o - 0.5, tray_top - scoop_d])                // finger scoops: liner only
      cube([scoop_w, liner_o + 3.5, 60]);
  }
}

// ---------------------------------------------------------------- lid insert (assembly pose: lid closed)
module lid_in2d() offset(delta = -lid_clr) inner2d();
module lid_skin2d() difference() {
  lid_in2d();
  translate([(logo_box[0][0] + logo_box[0][1]) / 2, 0]) mirror([0, 1])    // read from below with the lid open: front edge is up
    text("0V3RR1D3", size = 6.8, font = F_MAIN, halign = "center", valign = "center");   // 60 mm wide: clear of the ring walls
  intersection() { offset(delta = -lid_rim[0] - 1.5) lid_in2d(); translate([vault_x0 + 1, -50]) hazard2d([vault_w - 2, 100], sw = 4); }
}
module lid_relief2d() difference() {
  intersection() { offset(delta = -lid_rim[0]) lid_in2d(); translate([bay_cx, 0]) hexgrid2d(relief[0]) hexring2d(relief[0], relief[1]);
                   translate([bay_x0, -Yi]) square([dev_x0 + 83.1 - 3 - bay_x0, bay.y]); }      // screen half only: nothing over the keys
  rect2d(disp_land);
}
module tpu_lid_rings() {
  bowed_loop(ring_z0, ring_h, ring_t, ring_bow) rr2d(ring_loop);
  for (e = ring_ends) bowed_wall_y(ring_end_x(e), -e[2], e[2], ring_z0, ring_h, ring_t, ring_bow, e[0]);
}
module tpu_lid_lip() lean_loop(hold_z0, hold_h, hold_t, hold_lean) rr2d(bezel);
module tpu_lid_body() {
  translate([0, 0, roof_skin]) linear_extrude(tpu_skin) lid_skin2d();
  translate([0, 0, roof_in - lid_rim[1]]) linear_extrude(lid_rim[1]) shell2d(lid_rim[0]) lid_in2d();
  translate([0, 0, roof_skin - relief[2]]) linear_extrude(relief[2] + eps) lid_relief2d();
  translate([0, 0, roof_skin - 0.4]) linear_extrude(0.4 + eps) shell2d(0.9) rect2d(disp_land);     // outline of the foam land
  tpu_lid_rings();
}
module tpu_lid() { tpu_lid_body(); tpu_lid_lip(); }
module flip_ins() translate([0, 0, roof_in]) rotate([180, 0, 0]) children();
module foam_disp() translate([0, 0, roof_skin - 10]) linear_extrude(10) rect2d(disp_land, 1);    // optional soft foam on the display land

// ---------------------------------------------------------------- snap beads in the lid (hold the insert rim)
bead      = 0.6;                                                    // proud of the wall, 45° flanks: prints without supports
bead_len  = 22;
bead_zc   = roof_in - lid_rim[1] - 0.15 - bead;                     // apex height
module bead2d() polygon([[-0.1, -bead - 0.1], [0, -bead], [bead, 0], [0, bead], [-0.1, bead + 0.1]]);   // (inwards, z)
module lid_beads() {
  for (s = [-1, 1]) for (x = [-50, 50]) translate([x - bead_len/2, s * Yi, bead_zc]) rotate([90, 0, 90]) linear_extrude(bead_len)
    mirror([s > 0 ? 1 : 0, 0]) bead2d();
  for (s = [-1, 1]) for (y = [-35, 35]) translate([s * Xi, y + bead_len/2, bead_zc]) rotate([90, 0, 0]) linear_extrude(bead_len)
    mirror([s > 0 ? 1 : 0, 0]) bead2d();
}

// ---------------------------------------------------------------- coupons (the real cross sections) and PLA gauge blocks
cp_hex_cells = [[0, 0], [0, sqrt(3) * hex_l], [1.5 * hex_l, sqrt(3) * hex_l / 2], [1.5 * hex_l, sqrt(3) * hex_l * 1.5]];
cp_ring_len  = 60;                 // two walls of this length
cp_chev_n    = 5;
cp_d         = [2.0, 2.0, 3.0];    // gauge compression: hex, ring, chevron
chev_w       = tray_top - liner_z0 + load_spread;                   // strut height the device loads
module tpu_coupon_hex() {
  linear_extrude(tpu_skin) offset(r = 2) hull() for (c = cp_hex_cells) translate(c) hexagon(hex_l);
  linear_extrude(tpu_skin + hex_h) for (c = cp_hex_cells) translate(c) hexring2d(hex_l, hex_t);
}
module tpu_coupon_ring() {
  translate([-11, -2, 0]) cube([22, cp_ring_len + 4, tpu_skin]);
  for (s = [-1, 1]) bowed_wall_y(s * 7, 0, cp_ring_len, tpu_skin - eps, ring_h + eps, ring_t, ring_bow, s);
}
cp_chev_w    = 20;                                                   // coupon height: loaded over its full height
module tpu_coupon_chev() let(L = (cp_chev_n - 1) * chev_pitch[0] + 8) linear_extrude(cp_chev_w) {
  translate([-4, -tpu_wall]) square([L, tpu_wall]);
  translate([-4, span_y]) square([L, tpu_wall]);
  intersection() {                                                   // like struts2d(): struts end at the wall centrelines
    translate([-4, -tpu_wall/2]) square([L, span_y + tpu_wall]);
    for (i = [0:cp_chev_n-1]) chev2d([i * chev_pitch[0], -tpu_wall/2], [i * chev_pitch[0], span_y + tpu_wall/2], chev_apex[0], chev_t);
  }
}
// piece of the lid insert's rim: snaps into the fit_lid coupon (which carries one bead)
module tpu_coupon_rim() intersection() { tpu_lid_body(); translate([fit_box[0].x + 2, -Yi - 1, rim_z]) cube([fit_box[1].x - 4, 14, top_z]); }
gauge_h = [tpu_skin + hex_h - cp_d[0], tpu_skin + ring_h - cp_d[1], span_y + 2 * tpu_wall - cp_d[2]];
module tpu_gauge() for (i = [0:2]) for (k = [0, 1]) translate([i * 24 + k * 11, 0, 0]) difference() {     // PLA: two blocks per coupon
  cube([9, 30, gauge_h[i]]);
  translate([4.5, 15, gauge_h[i] - engrave]) linear_extrude(1) rotate(90) text(["HEX", "RING", "CHEV"][i], size = 5, font = F_MONO, halign = "center", valign = "center");
}

function tpu_meta() = str(
  "{\"hex_l\":", hex_l, ",\"hex_t\":", hex_t, ",\"hex_h\":", hex_h, ",\"hex_cells\":", hex_cells,
  ",\"loops\":[", join([for (lp = loops) str("{\"len\":", rr_len([lp[0], lp[1]]), ",\"h\":", loop_h, ",\"t\":", lp[2], ",\"bow\":", loop_bow,
     ",\"x\":", (lp[0][0] + lp[0][1]) / 2, ",\"rect\":", [lp[0], lp[1]], "}")]), "]",
  ",\"rings\":[{\"len\":", rr_len(ring_loop), ",\"h\":", ring_h, ",\"t\":", ring_t, ",\"bow\":", ring_bow, ",\"x\":", (ring_loop[0][0] + ring_loop[0][1]) / 2, ",\"rect\":", ring_loop, "}",
  join([for (e = ring_ends) let(x = ring_end_x(e)) str(",{\"len\":", 2 * e[2], ",\"h\":", ring_h, ",\"t\":", ring_t, ",\"bow\":", ring_bow, ",\"x\":", x, ",\"rect\":", [[x, x], [-e[2], e[2]]], "}")]), "]",
  ",\"ring_gap\":", ring_gap, ",\"ring_z0\":", ring_z0,
  ",\"lip\":{\"len\":", rr_len(bezel), ",\"t\":", hold_t, ",\"h\":", hold_h, ",\"lean\":", hold_lean, ",\"int\":", hold_int, ",\"rect\":", bezel, ",\"base\":", hold_base, "}",
  ",\"chev\":{\"y\":{\"gap\":", dev_clr, ",\"travel\":", dev_clr + span_y - 2 * chev_t, ",\"groups\":[", chev_meta(n_y, span_y, chev_apex[0], chev_t, chev_w), "]}",
  ",\"+x\":{\"gap\":", dev_clr, ",\"travel\":", dev_clr + span_x - 2 * chev_t, ",\"groups\":[", chev_meta(n_xr, span_x, chev_apex[1], chev_t, chev_w), "]}",
  ",\"-x\":{\"gap\":", dev_clr, ",\"travel\":", dev_clr + span_x - 2 * chev_t, ",\"groups\":[", chev_meta(n_xl, span_x, chev_apex[1], chev_t, chev_w), ",",
     chev_meta(n_xm, span_m, chev_mid[1], chev_mid[0], rec_z1 - liner_z0 + load_spread), "]}}",
  ",\"down\":", travel_dn, ",\"up\":", travel_up, ",\"cg_x\":", dev_cg_x, ",\"dev_half\":", dev.x / 2,
  ",\"skin_z\":", skin_z, ",\"hex_z1\":", hex_z1, ",\"loop_z1\":", loop_z1, ",\"roof_skin\":", roof_skin, ",\"relief\":", [relief[2], dev_x0 + 83.1 - 3],
  ",\"tray_top\":", tray_top, ",\"liner_z0\":", liner_z0, ",\"liner\":", [dev_clr, liner_o], ",\"notch\":", notch, ",\"recess\":", recess, ",\"rec_z1\":", rec_z1, ",\"lip_z0\":", hold_z0,
  ",\"disp_land\":", disp_land, ",\"logo_box\":", logo_box,
  ",\"coupon\":{\"hex_cells\":", cp_hex_cells, ",\"hex_d\":", cp_d[0], ",\"ring_len\":", 2 * cp_ring_len, ",\"ring_d\":", cp_d[1],
  ",\"chev_n\":", cp_chev_n, ",\"chev_w\":", cp_chev_w, ",\"chev_d\":", cp_d[2], ",\"gauge_h\":", gauge_h, "}}");
function chev_meta(n, span, apex, t, width) = str("{\"n\":", n, ",\"span\":", span, ",\"apex\":", apex, ",\"t\":", t, ",\"width\":", width, "}");
function join(v, i=0) = i >= len(v) ? "" : str(i > 0 && len(v[i]) > 0 && v[i][0] != "," ? "," : "", v[i], join(v, i + 1));
