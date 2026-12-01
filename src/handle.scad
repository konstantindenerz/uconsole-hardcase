// ================================================================ stand handle (optional accessory, plate 08)
// A two-colour frame, a saddle and a pin for ONE strap lug. On the case it is a side handle: the case is carried upright by its short
// end or hung on a peg. Lying flat (it stays on the case) it is a desk stand: the uConsole stands on its keyboard edge
// in a groove and leans back 20° against two posts.
//
// Two parts enclose the bar of the lug, and nothing joins them but their own shape. The saddle (hd_clip) drops onto
// the bar from above: one leg goes down through the strap slot, a block lies over the bar and over the base beam of
// the frame, a lip hooks down over the far edge of the beam, and two latch tongues hang down from the block. It
// prints lying on its side, so its strands run around every corner and the tongues bend in the plane of their
// strands. The frame (the stand) comes from below: a block reaches under the 45° underside of the bar, and a cavity
// in the base beam slides up over the two tongues. Each tongue ends in a hook with a flat back; a ledge on each wall
// of the cavity rides up over it and cannot come back. Then a pin (hd_plug) is pushed up between the two tongues:
// they can hardly give way any more. The pin is solid beside the hooks and fits closely there; its foot sits in the
// mouth of the cavity, its slotted head snaps with two catches into a chamber of the saddle block, so it cannot
// drop out. A small hole in the top of the saddle lets a 3 mm rod push it out again. The saddle lies on the beam with two hard lands (0.15 mm of air), so levering goes from
// part to part. The lip takes the pull when the case is carried, the hooks only hold the frame up. Nothing shows but
// the saddle. Its back runs up the case wall to just below the parting line: when the grip is levered up, the
// handle leans on the wall there, high above the lug, and the leg in the slot is spared. To take it off, push the
// pin out through the hole in the saddle and squeeze the tongues together. Everything is PLA.
// Beside the lug the frame reaches up to the side wall of the case on two pads.
//   fit:    saddle onto the bar from above and held there, frame up from below until it clicks twice, pin in from below
//   remove: pin out, tongues together, frame down
//
// Stand: the frame lies flat on the desk. The grip is the front lip of the groove, the side rails carry a step for
// the battery bulge and a post as the backrest. The device leans towards the hook, so its weight stays inside the
// frame; dimensions of the groove follow the device (edge 17.6 thick, battery 11 proud from 15 mm up).
//
// The grip is yellow like the latches, but only as a jacket: a black core runs through the whole frame, so no
// colour boundary crosses the section that carries the load.
//
// Printed underside down, no supports: frame, pads and hook block stand on the bed, the posts grow out of the
// rails, the cavity is open to the bed (its two ledges overhang by 0.8 mm). The clip prints on its side.
//
// Local frames: (u, y, z) = distance from the side wall, along the wall, height. Device coordinates (a, tb) = along
// the device from its keyboard edge, through its thickness from the back face; hd_D() maps them to (u, z).

/* [Handle] */
hd_clr  = 0.3;             // air between the frame and the outer face of the bar
hd_z    = [0.5, 18.5];     // frame plate; the underside is the print bed face
hd_ch   = 1.5;             // chamfer on all frame edges
hd_len  = 112;             // along the wall
hd_grip = 16;              // grip bar = front lip of the groove
hd_rail = 12;              // side rails
hd_cor  = 12;              // corner chamfer of the outline (as corner_ch of the case)
hd_skin = 1.6;             // yellow jacket on the faces of the grip (4 lines of 0.4)
hd_pad  = [0.25, 8, 7];    // wall pads beside the lug: air to the wall, width of the tall part (it reaches up to the top of the lug), height of the low part
/* [Saddle] */
hd_leg  = 3.4;             // thickness of its leg in the 4 mm slot
hd_air  = 0.25;            // air between leg and bar, and between saddle and the top of the bar
hd_brg  = 5;               // thickness of the saddle over the bar
hd_web  = 2.6;             // wall of the beam between the bar and the cavity
hd_fit  = 0.2;             // air of the saddle in the cavity at each end
hd_ow   = 3.0;             // wall of the beam outside the cavity
hd_hk   = [4.0, 4.5];      // lip over the far edge of the beam: thickness, depth
hd_tg   = [3.4, 2.2];      // latch tongues: gap between them (they bend into it, then the pin fills it), thickness
hd_back = [3.0, 0.25];     // back of the saddle on the case wall: thickness, air to the wall
hd_hook = [0.8, 55, 0.25]; // hook at the end of each tongue: depth, angle of its lead-in ramp (flat on top), air under its ledge
hd_pin  = [3.0, 0.8, 0.6, 8.5, 3.3];   // pin between the tongues: thickness (0.2 mm of air per side); its head: thickness of the two legs, height of
                           // their catches, length of the legs; thickness beside the hooks (0.05 mm of air: the tongue tips can give there)
hd_lz   = 3.9;             // ledges in the cavity: height of their flat underside (print height 3.4: on a layer)
hd_logo = 7.5;             // cap height of the logo on the grip
hd_txt  = 4.2;             // base beam text (>= 4.0: strokes stay >= 0.4 mm)
/* [Material: matte PLA] */
hd_E      = [2100, 2610];  // MPa, flexural modulus of matte PLA along the strands (Bambu PLA Matte data sheet: 2360 +- 250; across the layers 2040 +- 330). Low end for forces
hd_sxy    = 45;            // MPa, bending strength along the strands (data sheet: 53 +- 2), taken low
hd_carry  = 1.5 * 9.81 * 3;    // N on the hook: 1.5 kg carried upright, factor 3
hd_lever  = 1600;          // Nmm that lever the grip up or down: the loaded case held level by the handle
hd_eps    = 0.010;         // allowed strain of the latch tongue when the ledges pass (it bends along its strands)
hd_mu     = 0.3;           // friction PLA on PLA
/* [Stand] */
hd_th   = 20;              // the device leans back by this angle
hd_P    = [54, hd_z[0] + 6];   // back corner of the keyboard edge (u, z): 6 mm of frame stay under the groove
hd_dc   = 0.3;             // air around the device
hd_dT   = 17.6;            // thickness of the device at its keyboard edge
hd_bat  = [15, 11];        // battery bulge on the back: starts this far up, stands this far proud
hd_rest = 35;              // the backrest reaches this far up the device
hd_post = 11;              // thickness of the backrest posts
hd_jp   = 9.5;             // front of the grip: 電脳空間 (the characters are 1.39 x this high and wide)
hd_jpo  = 0.15;            //                    its strokes are thinned by this much
hd_sub  = 4.0;             //                    CYBERSPACE / DIVISION (0.75 x this per letter)
hd_sx   = 13;              //                    where these two lines start

hd_u0  = lug_out + hd_clr;                        // inner face of the frame, next to the bar
hd_L   = hd_len/2;
hd_cw  = lug_slot.y - 0.8;                        // width of the saddle (0.4 mm of air at each end of the slot)
hd_lo  = lug_in + lug_slot.x - hd_air;            // leg of the clip: its outer face, towards the bar
hd_li  = hd_lo - hd_leg;
hd_zs  = lug_z[1] + hd_air;                       // underside of the bridge
hd_ct  = hd_zs + hd_brg;                          // top of the clip
hd_ze  = lug_z[0] + lug_in + lug_slot.x;          // lower inner edge of the bar
hd_zb  = hd_z[1] + 0.15;                          // underside of the saddle over the beam: hard lands with 0.15 mm of air
hd_c0  = hd_u0 + hd_web;                          // cavity in the beam: inner and outer wall
hd_bl  = hd_c0 + 0.2 + hd_hook[0];                // inner tongue: its hook looks at the inner wall
hd_br  = hd_bl + hd_tg[1];
hd_al  = hd_br + hd_tg[0];                        // outer tongue: its hook looks at the outer wall
hd_ar  = hd_al + hd_tg[1];
hd_c1  = hd_ar + hd_hook[0] + 0.2;
hd_beam = hd_c1 - hd_u0 + hd_ow;                  // base beam at the lug
hd_hx  = hd_u0 + hd_beam + 0.2;                   // lip: its face towards the beam
hd_ld  = 0.8;                                     // ledges stand this far out of the cavity walls (the overhang that prints unsupported)
hd_lo2 = hd_ld - 0.2;                             // hook and ledge overlap by this much
hd_la  = [(hd_u0 + hd_ch + hd_c0)/2, (hd_c1 + hd_u0 + hd_beam - hd_ch)/2];   // the two lands of the beam under the saddle: inside and outside the cavity
hd_zk  = rim_z - 2;                               // top of the back of the saddle
hd_hh  = 0.3 + hd_hook[0] * tan(hd_hook[1]);      // height of a hook
hd_gl  = hd_zb - hd_lz;                           // bending length of a tongue
hd_ge  = 1.5 * (hd_lo2 + 0.05) * hd_tg[1] / pow(hd_gl, 2);   // strain of a tongue while a ledge passes
hd_pd  = hd_pin[2] - (hd_tg[0] - hd_pin[0])/2;    // a leg of the pin gives way by this much in the gap = overlap of its catch in the chamber
hd_ce  = hd_hx + hd_hk[0];                        // outer end of the saddle
function hd_D(a, tb) = [hd_P[0] + tb*cos(hd_th) - a*sin(hd_th), hd_P[1] + tb*sin(hd_th) + a*cos(hd_th)];
function hd_a(z, tb) = (z - hd_P[1] - tb*sin(hd_th)) / cos(hd_th);              // a where the line tb crosses z
hd_lip = hd_D(hd_a(hd_z[1], hd_dT + hd_dc), hd_dT + hd_dc)[0];                  // inner edge of the grip on top
hd_out = hd_lip + hd_grip;                        // outer edge of the grip from the wall
hd_zr0 = hd_z[1] - 0.2;                           // the posts stand on the flat top of the rails
hd_tb  = -hd_bat[1] - hd_dc;                      // face of the backrest
hd_qm  = (hd_z[0] + hd_z[1])/2;
// where the jacket of the inner grip face ends under the groove: one jacket thickness below the groove floor, on a 0.2 mm layer
hd_zy  = let(a = -hd_dc - hd_skin, tb = (hd_lip + hd_skin - hd_P[0] + a*sin(hd_th)) / cos(hd_th))
         hd_z[0] + 0.2 * ceil((hd_D(a, tb)[1] - hd_z[0]) / 0.2 - 0.001);

assert(hd_leg <= lug_slot.x - 0.4 && hd_li >= lug_in + 0.3, "handle: the leg of the saddle does not pass the slot");
assert(hd_ge <= hd_eps, "handle: the latch tongue is strained too much when the ledges pass");
assert(hd_ld <= 0.8 && hd_tg[0] >= 2 * (hd_lo2 + 0.2), "handle: ledges overhang too far, or the tongues have no room to give way");
// pin: the two legs of its head give way by hd_pd in the gap (along their strands) and spring back in the chamber
hd_pe  = 1.5 * hd_pd * hd_pin[1] / pow(hd_pin[3] - 1.4, 2);
hd_pk  = hd_E[0] * (hd_cw - 0.4) * pow(hd_pin[1], 3) / (4 * pow(hd_pin[3] - 1.4, 3));
hd_pf  = 2 * hd_pk * hd_pd * (1 + hd_mu) / (1 - hd_mu);       // push that takes the pin out (45° catches)
assert(hd_pin[0] <= hd_tg[0] - 0.3 && hd_pin[0] - 2*hd_pin[1] >= 2*hd_pd + 0.5 && hd_pd >= 0.35 && hd_pe <= hd_eps && hd_pf >= 10,
       "handle: the pin has too little air between the tongues, its legs cannot give way far enough or are strained too much, its catches overlap too little, or it comes out too easily");
assert(hd_c0 - hd_u0 - hd_ch >= 0.8 && hd_u0 + hd_beam - hd_ch - hd_c1 >= 0.8, "handle: the lands of the beam under the saddle are too narrow");
assert(hd_zk <= rim_z - 1.5 && hd_li - 0.1 >= hd_back[1], "handle: the back of the saddle reaches the parting line, or the leg sits closer to the wall than the back");
assert(hd_lz - hd_hook[2] - hd_hh - 0.6 >= hd_z[0] + 1.0 && abs((hd_lz - hd_z[0]) / 0.2 - round((hd_lz - hd_z[0]) / 0.2)) < 0.01, "handle: hooks below the frame, or ledges off the layer grid");
// leg of the saddle, along the strands, notch factor 1.3 at its filleted root. Carrying upright: the bar pushes on its
// whole face (hd_carry). Levering the grip up: the handle leans on the wall with the top of the back (hd_zk) and
// pulls on the lower edge of the bar with the leg; the leg root sees the moment of that pull
hd_lw  = hd_cw * pow(hd_leg, 2) / 6;
hd_ls  = 1.3 * hd_carry * (lug_z[1] - hd_ze) / 2 / hd_lw;
hd_lf  = hd_lever / (hd_zk - hd_ze);              // pull on the lower edge of the bar
hd_ll  = 1.3 * hd_lf * (hd_zs - hd_ze) / hd_lw;
assert(hd_ls <= hd_sxy && hd_ll <= hd_sxy, "handle: the leg of the saddle bends too hard");
// hooks: levered, the frame turns on one of its lands under the saddle and pulls on the hook that is further away;
// the other hook sits next to that land and carries little. Factor 1.5 on top. That hook: bearing on its ledge; its
// tongue in tension and, as the load sits beside the tongue, in bending (along the strands); the ledge as a short lip
// of the frame (across its strands). The lip of the saddle takes the carry pull
hd_gf  = 1.5 * hd_lever / min(hd_la[1] - (hd_bl + hd_br)/2, (hd_al + hd_ar)/2 - hd_la[0]);
hd_gt  = 1.5 * (hd_gf / (hd_cw * hd_tg[1]) + hd_gf * (hd_tg[1]/2 + hd_hook[0] - hd_lo2/2) / (hd_cw * pow(hd_tg[1], 2) / 6));   // notch factor 1.5 at the root
hd_gb  = hd_gf / (hd_cw * hd_lo2);
hd_gk  = hd_gf * (hd_ld - hd_lo2/2) / (hd_cw * pow(0.6 + hd_ld, 2) / 6);
hd_lps = 1.3 * hd_carry * (hd_hk[1]/2 + 1) / (hd_cw * pow(hd_hk[0], 2) / 6);
assert(hd_gt <= hd_sxy && hd_gb <= hd_sxy && hd_gk <= 29 && hd_lps <= hd_sxy, "handle: hooks, tongues, ledges or lip are loaded too hard");
echo(str("HANDLE saddle ", hd_cw, " wide, leg ", hd_leg, " mm: ", hd_ls, " MPa carrying (", hd_carry, " N), ", hd_ll, " MPa levered up (", hd_lever/1000,
         " Nm, ", hd_lf, " N on the lower edge of the bar), limit ", hd_sxy, "; tongues ", hd_tg[1], " x ", hd_gl, " mm: strain ", 100*hd_ge, " % while latching; levered down with 1.5 x ",
         hd_lever/1000, " Nm one hook takes ", hd_gf, " N: tongue ", hd_gt, " MPa, bearing ", hd_gb, " MPa, ledge ", hd_gk, " MPa (limit 29); lip ", hd_lps, " MPa carrying; overlap ", hd_lo2, " mm; pin: legs ", 100*hd_pe, " % while snapping in, pull-out ", hd_pf, " N; back up to z ", hd_zk,
         "; saddle ", hd_ct - lug_z[1], " mm above the lug, beam ", hd_beam, " mm, hand opening ", hd_lip - hd_u0 - hd_beam, " mm"));
assert(hd_rail - 2*hd_skin >= 6 && hd_skin >= 1.2, "handle: black core too thin or yellow jacket not opaque");
assert(hd_txt >= 4.0 && hd_sub >= 4.0, "handle: text too small for a 0.4 mm nozzle");
assert(hd_sx + 7.5*hd_sub <= hd_L - hd_cor - 0.5 && -42.5 + 4*1.39*hd_jp <= hd_sx - 2, "handle: the lettering does not fit the flat front of the grip");
assert(hd_D(hd_rest, hd_tb - hd_post)[0] >= hd_u0 + 2, "handle: the backrest reaches over the lug");
assert(hd_lip - hd_u0 - hd_beam >= 40, "handle: hand opening too narrow");

module hd_prof(w) translate([Xo, w/2, 0]) rotate([90, 0, 0]) linear_extrude(w) children();   // (u, z) profile along y
module hd_bicone(c) { cylinder(h=c, r1=c, r2=0, $fn=8); mirror([0, 0, 1]) cylinder(h=c, r1=c, r2=0, $fn=8); }
// plate z0..z1 from a 2D outline, every edge chamfered by c (works on outlines with holes)
module hd_plate(z0, z1, c) translate([0, 0, (z0 + z1)/2])
  minkowski() { linear_extrude(z1 - z0 - 2*c, center=true) offset(delta=-c) children(); hd_bicone(c); }
// frame outline in case XY; d shrinks it on every side (the core under the yellow jacket)
module hd_frame2d(d=0) translate([Xo, 0]) difference() {
  offset(delta=-d) polygon([[hd_u0, -hd_L + hd_cor], [hd_u0 + hd_cor, -hd_L], [hd_out - hd_cor, -hd_L], [hd_out, -hd_L + hd_cor],
                            [hd_out, hd_L - hd_cor], [hd_out - hd_cor, hd_L], [hd_u0 + hd_cor, hd_L], [hd_u0, hd_L - hd_cor]]);
  let(a = hd_u0 + hd_beam, b = hd_lip, h = hd_L - hd_rail, c = hd_cor/2)
    offset(delta=d) polygon([[a, -h + c], [a + c, -h], [b - c, -h], [b, -h + c], [b, h - c], [b - c, h], [a + c, h], [a, h - c]]);
}

module hd_hook() {
  // block under the bar: follows its 45° underside, stands on the bed in front of the base beam
  let(a = hd_lo + 0.4, c = 0.35)   // 0.35 mm below the bar, 0.4 mm from the leg of the clip
    hd_prof(lug_len) polygon([[a, hd_z[0]], [hd_u0 + 1, hd_z[0]], [hd_u0 + 1, lug_z[0] + hd_u0 - c], [hd_u0, lug_z[0] + hd_u0 - c], [a, lug_z[0] + a - c]]);
}
// cavity in the base beam for the two tongues, open to the bed, with chamfered mouths; a ledge on each wall for the
// hooks: flat underside (the 0.8 mm overhang prints unsupported), 45° on top
module hd_ledge2d(z) polygon([[-1, z], [hd_ld, z], [hd_ld, z + 0.6], [-0.2, z + 0.6 + hd_ld + 0.2], [-1, z + 0.6 + hd_ld + 0.2]]);
module hd_mouth(z, dz, c, cu) hull() {      // the cavity outline at z; at z + dz wider by c along the wall and by cu across
  translate([Xo + hd_c0, -hd_cw/2 - hd_fit, z]) cube([hd_c1 - hd_c0, hd_cw + 2*hd_fit, eps]);
  translate([Xo + hd_c0 - cu, -hd_cw/2 - hd_fit - c, z + dz]) cube([hd_c1 - hd_c0 + 2*cu, hd_cw + 2*hd_fit + 2*c, eps]);
}
module hd_cavity() {
  difference() {
    translate([Xo + hd_c0, -hd_cw/2 - hd_fit, -1]) cube([hd_c1 - hd_c0, hd_cw + 2*hd_fit, hd_z[1] + 2]);
    hd_prof(hd_cw + 1) { translate([hd_c0, 0]) hd_ledge2d(hd_lz); translate([hd_c1, 0]) mirror([1, 0]) hd_ledge2d(hd_lz); }
  }
  hd_mouth(hd_z[1] - 0.8, 0.8 + eps, 0.8, 0);     // where the tongues enter: lead-in at the ends only, the lands stay whole
  hd_mouth(hd_z[0] + 0.5, -0.5 - eps, 0.4, 0.4);  // bed side: a small lead-in for the foot of the pin
}
// wall pads: beside the lug the frame reaches up to the side wall. Up to the top of the lug next to it, low further out
// (below the vent slits of the wall, which stay open to the eye)
module hd_pads() for (s = [-1, 1]) let(y0 = lug_len/2 + 1, y1 = y0 + hd_pad[1], y2 = hd_L - hd_cor) {
  translate([Xo + hd_pad[0], min(s*y0, s*y1), hd_z[0]]) cube([hd_u0 + 1 - hd_pad[0], y1 - y0, lug_z[1] - 0.5 - hd_z[0]]);
  translate([Xo + hd_pad[0], min(s*y1, s*y2), hd_z[0]]) cube([hd_u0 + 1 - hd_pad[0], y2 - y1, hd_pad[2]]);
}
// ---- saddle, (u, z) profile: leg through the slot, block over bar and beam, lip over the far edge of the beam, two
// latch tongues into the cavity. Above the lug the leg is thicker towards the wall. At the root of the leg a round
// groove runs up into the block, so the corner is neither sharp nor in the way of the edge of the bar
module hd_hook2d() let(z = hd_lz - hd_hook[2]) polygon([[-eps, z], [hd_hook[0], z], [hd_hook[0], z - 0.3], [-eps, z - hd_hh]]);     // pointing +u from u = 0
module hd_tongue2d(l) let(z0 = hd_lz - hd_hook[2] - hd_hh - 0.6)
  polygon([[l, hd_zb + 0.5], [l, z0 + 0.5], [l + 0.5, z0], [l + hd_tg[1] - 0.5, z0], [l + hd_tg[1], z0 + 0.5], [l + hd_tg[1], hd_zb + 0.5]]);
module hd_clip2d() {
  difference() {
    polygon([[hd_li + 0.6, 1.5], [hd_lo - 0.6, 1.5], [hd_lo, 2.1], [hd_lo, hd_zs], [lug_out + 0.25, hd_zs], [lug_out + 0.25, hd_zb],
             [hd_hx, hd_zb], [hd_hx, hd_z[1] - hd_hk[1]], [hd_ce - 0.8, hd_z[1] - hd_hk[1]], [hd_ce, hd_z[1] - hd_hk[1] + 0.8],
             [hd_ce, hd_ct - 1.5], [hd_ce - 1.5, hd_ct], [hd_back[1] + hd_back[0] + 2, hd_ct], [hd_back[1] + hd_back[0], hd_ct + 2],
             [hd_back[1] + hd_back[0], hd_zk - 1], [hd_back[1] + hd_back[0] - 1, hd_zk], [hd_back[1] + 0.6, hd_zk], [hd_back[1], hd_zk - 0.6],
             [hd_back[1], lug_z[1] + 0.3 + hd_li - hd_back[1]], [hd_li, lug_z[1] + 0.3], [hd_li, 2.1]]);
    translate([hd_lo + 0.45, hd_zs + 0.1]) circle(r=0.45, $fn=32);
    translate([hd_hx - 0.25, hd_zb + 0.25]) circle(r=0.6, $fn=24);
    for (u = [hd_bl - 0.4, hd_ar + 0.4]) translate([u, hd_zb]) circle(r=0.4, $fn=24);      // fillets at the roots of the tongues
    hd_chamber2d();
  }
  hd_tongue2d(hd_bl);
  hd_tongue2d(hd_al);
  translate([hd_bl, 0]) mirror([1, 0]) hd_hook2d();
  translate([hd_ar, 0]) hd_hook2d();
}
// the hole in the top lets a 3 mm rod push the pin out of its chamber: it is wider than the slot of the head and
// presses on both legs
module hd_clip() difference() { hd_prof(hd_cw) hd_clip2d(); translate([Xo + hd_pc, 0, hd_pz[2] - 0.5]) cylinder(d=3.6, h=20, $fn=24); }
// the saddle prints on its side: the profile on the bed, the strands follow it
module hd_side() translate([-Xo, 0, 0]) rotate([90, 0, 0]) children();
module hd_clip_print()  translate([0, 0, hd_cw/2]) hd_side() hd_clip();
// frame and saddle as they sit on the case, for the collision checks
module hd_check() { hd_body(); hd_clip(); hd_plug(); }
// saddle and pin against the frame, pin against the saddle: free (hooks under their ledges, catches in their chamber)
module hd_check_parts() { intersection() { hd_body(); union() { hd_clip(); hd_plug(); } } intersection() { hd_clip(); hd_plug(); } }
// ---- pin between the tongues, (u, z) profile: pushed in from below after the frame has latched. Solid along the
// tongues, so they cannot give way; a foot that stops it under the tips of the tongues and fills the mouth of the
// cavity; a slotted head whose two legs snap with their catches into a chamber of the saddle
// block. It prints on its side like the saddle: the legs bend along their strands
hd_pz  = [hd_z[0] + 0.1, hd_lz - hd_hook[2] - hd_hh - 0.6 - 0.1, hd_zb + 4.0];     // underside, top of the foot, top
hd_pc  = (hd_br + hd_al)/2;                                           // its middle
hd_pzc = hd_pz[2] - 1.4;                                              // widest point of the catches
module hd_chamber2d() let(d = hd_pin[2] - (hd_tg[0] - hd_pin[0])/2 + 0.15, k = 0.2)      // slot up into the block, wider above: the catches sit on its 45° shoulders; rounded corners
  offset(r=0.4, $fn=24) offset(delta=-0.4) {
    translate([hd_br, hd_zb - 1]) square([hd_tg[0], hd_pz[2] - hd_zb + 1.3]);
    polygon([[hd_br, hd_pzc - d - k], [hd_br - d, hd_pzc - k], [hd_br - d, hd_pz[2] + 0.3], [hd_al + d, hd_pz[2] + 0.3], [hd_al + d, hd_pzc - k], [hd_al, hd_pzc - d - k]]);
  }
module hd_plug2d() let(c = hd_pc, t = hd_pin[0], tb = hd_pin[4], w = (hd_c1 - hd_c0 - 0.5)/2, zb = hd_lz + 1.5) difference() {
  union() {
    polygon([[c - w + 0.4, hd_pz[0]], [c + w - 0.4, hd_pz[0]], [c + w, hd_pz[0] + 0.4], [c + w, hd_pz[1]], [c + tb/2, hd_pz[1]], [c + tb/2, zb], [c + t/2, zb + 0.6],
             [c + t/2, hd_pz[2] - 0.5], [c + t/2 - 0.4, hd_pz[2]], [c - t/2 + 0.4, hd_pz[2]], [c - t/2, hd_pz[2] - 0.5],
             [c - t/2, zb + 0.6], [c - tb/2, zb], [c - tb/2, hd_pz[1]], [c - w, hd_pz[1]], [c - w, hd_pz[0] + 0.4]]);
    for (s = [-1, 1]) translate([c, 0]) scale([s, 1])       // catch: 45° below, ramp above
      polygon([[t/2 - eps, hd_pzc - hd_pin[2]], [t/2 + hd_pin[2], hd_pzc], [t/2 + hd_pin[2], hd_pzc + 0.2], [t/2 - eps, hd_pzc + 0.9]]);
  }
  hull() { translate([c, hd_pz[2] - hd_pin[3] + 0.6]) circle(d=t - 2*hd_pin[1], $fn=24); translate([c, hd_pz[2] + 1]) square([t - 2*hd_pin[1], eps], center=true); }   // slot of the head
}
module hd_plug() hd_prof(hd_cw - 0.4) hd_plug2d();
module hd_plug_print() translate([0, 0, (hd_cw - 0.4)/2]) hd_side() hd_plug();     // on its side

// ---- stand: step for the battery and backrest post on each side rail
module hd_riser2d() polygon([
  [hd_D(hd_a(hd_zr0, hd_tb - hd_post), hd_tb - hd_post)[0], hd_zr0], hd_D(hd_rest - 3, hd_tb - hd_post), hd_D(hd_rest, hd_tb - hd_post + 3),
  hd_D(hd_rest, hd_tb), hd_D(hd_bat[0] - 0.5, hd_tb), hd_D(hd_bat[0] - 0.5, -hd_dc), [hd_D(hd_a(hd_zr0, -hd_dc), -hd_dc)[0] + 2, hd_zr0]]);
// 2 mm inside the rail edges: clear of the edge chamfers, so every post starts on a flat face
module hd_risers() intersection() {
  for (s = [-1, 1]) translate([0, s*(hd_L - hd_rail/2), 0]) hd_prof(hd_rail - 4) hd_riser2d();
  linear_extrude(60) offset(delta=-2) hd_frame2d();
}
// the space of the device with its air: keyboard edge, battery bulge, bezel and keys
module hd_device2d() {
  polygon([hd_D(-hd_dc, -hd_dc), hd_D(-hd_dc, hd_dT + hd_dc), hd_D(90, hd_dT + hd_dc), hd_D(90, -hd_dc)]);
  polygon([hd_D(hd_bat[0] - 0.5, hd_tb), hd_D(hd_bat[0] - 0.5, 0), hd_D(90, 0), hd_D(90, hd_tb)]);
  polygon([hd_D(11.5, hd_dT), hd_D(11.5, hd_dT + 5), hd_D(90, hd_dT + 5), hd_D(90, hd_dT)]);
}

module hd_body() difference() {
  union() { hd_plate(hd_z[0], hd_z[1], hd_ch) hd_frame2d(); hd_risers(); hd_hook(); hd_pads(); }
  hd_prof(150) hd_device2d();
  hd_cavity();
}

// ---- colours
// (s, t) on the top face: s along the wall, t towards the wall. Reads upright from the grip side, like the display.
module hd_art(u) translate([Xo + u, 0]) rotate(90) children();
module hd_top(d) translate([0, 0, hd_z[1] - d]) linear_extrude(d + 1) children();          // d deep into the top face
// the grip: from just inside its inner face outwards. At the corners of the opening the boundary steps out at 45°,
// past the edge chamfer, so the chamfered corners stay black
module hd_grip_box() let(a = hd_lip - 0.2, b = hd_lip + hd_ch + 0.2, h = hd_L - hd_rail - hd_cor/2 - 0.35, k = h + b - a)
  translate([Xo, 0, -1]) linear_extrude(41) polygon([[a, -h], [b, -k], [b, -100], [a + 60, -100], [a + 60, 100], [b, 100], [b, k], [a, h]]);
// black core of the grip: 1 inlay below every face
module hd_core() hd_plate(hd_z[0] + inlay, hd_z[1] - inlay, 1.0) hd_frame2d(hd_skin);
// the lid logo in small, with its cursor block
module hd_logo2d() let(k = hd_logo/txt_size, w = text_w*k) translate([-1.8, 0]) {
  scale(k) for (g = glitch) translate([g[2], 0]) intersection() {
    main_text();
    translate([-200, g[0] - 0.03]) square([400, g[1] - g[0] + 0.06]);
  }
  translate([w/2 + 1.4, 0]) square([3.4, 1.2]);
}
module hd_logo_at() hd_art((hd_lip + hd_out)/2 + hd_logo/2) hd_logo2d();
// two halves, left and right of the saddle
module hd_text_at() hd_art(hd_u0 + hd_beam/2) for (t = [[-29, "// CARRY"], [29, "PLANET //"]])
  translate([t[0], 0]) text(t[1], size=hd_txt, font=F_MONO, halign="center", valign="center");
// front of the grip, towards the user when the device stands in it: (p, q) = (y, z)
// The front is a vertical wall. The strokes of the characters are thinned by hd_jpo, so the yellow gaps inside them
// stay at least a line long along the wall.
module hd_front2d() {
  translate([-42.5, hd_qm]) offset(delta=-hd_jpo) text("電脳空間", size=hd_jp, font=F_JP, valign="center");
  translate([hd_sx, hd_qm + 3.2]) text("CYBERSPACE", size=hd_sub, font=F_MONO, valign="center");
  translate([hd_sx, hd_qm - 3.2]) text("DIVISION", size=hd_sub, font=F_MONO, valign="center");
}
module hd_field2d() translate([-hd_L + hd_cor, hd_z[0] + hd_ch]) square([2*(hd_L - hd_cor), hd_z[1] - hd_z[0] - 2*hd_ch]);
// runs shorter than w along x (k = [1, 50]) or along y (k = [50, 1])
module hd_short(w, k) difference() { children(); scale([1/k.x, 1/k.y]) offset(delta=w/2) offset(delta=-w/2) scale(k) children(); }
module hd_front_cut() multmatrix([[0, 0, 1, Xo + hd_out - inlay], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]) linear_extrude(2) hd_front2d();
module hd_inlay3d() {
  difference() {                     // jacket of the grip, black logo on top, black lettering on the front
    hd_grip_box();
    hd_core();
    // the groove cuts deeper than the jacket: black around it, no yellow feather edge. Below the groove the black ends
    // on a layer, so it lies flat on the yellow of the inner face
    hd_prof(150) intersection() {
      union() {
        offset(delta=hd_skin) hd_device2d();
        let(c = hd_D(-hd_dc - hd_skin, hd_dT + hd_dc + hd_skin)) translate([0, hd_zy]) square([c[0], c[1] - hd_zy]);   // flat underside up to the front corner
      }
      translate([0, hd_zy]) square([200, 100]);
    }
    hd_top(inlay) hd_logo_at();
    hd_front_cut();
  }
  hd_top(inlay) hd_text_at();
  // hazard stripes on the outer flanks of the posts
  for (s = [-1, 1]) translate([0, s*(hd_L - 2.5), 0]) hd_prof(1 + 2*eps) intersection() {
    offset(delta=-1.2) hd_riser2d();
    translate([hd_D(hd_rest, -hd_bat[1] - hd_post)[0] - 6, hd_z[1] + 1.2]) hazard2d([40, 30], sw=3);
  }
}

module handle()        difference() { hd_body(); hd_inlay3d(); }
module handle_yellow() intersection() { hd_body(); hd_inlay3d(); }
// one colour: the full body, logo and text engraved 0.8 mm into the top instead of inlaid
module handle_mono() difference() { hd_body(); hd_top(0.8) { hd_logo_at(); hd_text_at(); } }
module hd_print() translate([0, 0, -hd_z[0]]) children();
// fit coupon: the hook with its wall pads and a piece of the base beam, to try on the lug (with a saddle) before the handle is printed
module fit_handle() let(w = lug_len + 2 + 2*hd_pad[1]) intersection() { hd_body(); translate([Xo, -w/2, -1]) cube([hd_u0 + hd_beam, w, 60]); }
// ---- yellow that is too narrow to print (must be empty but for corner residue)
module hd_ytop2d() {
  difference() {
    intersection() { translate([Xo + hd_lip, -100]) square([60, 200]); offset(delta=-hd_ch) hd_frame2d(); }
    hd_logo_at();
  }
  hd_text_at();
}
module hd_yfront2d() difference() { hd_field2d(); hd_front2d(); }
// top face: narrower than a line in any direction. Front (a vertical wall, moved aside): shorter than a line along
// the wall or lower than one layer.
module hd_thin2d() {
  difference() { hd_ytop2d(); offset(delta=0.2) offset(delta=-0.2) hd_ytop2d(); }
  translate([0, 200]) hd_short(0.4, [1, 50]) hd_yfront2d();
  translate([0, 400]) hd_short(0.2, [50, 1]) hd_yfront2d();
}
