// Concept: stand grip. Side grip for a strap lug; off the case (or on it) it props the uConsole up.
// Functional sizes taken from the stand in ~/Downloads (measured only): groove 18 wide / 15 deep, battery step 11, rest up to 35, 20 deg.
// (u, y, z): distance from the side wall, along the wall, height. Flat underside at z = 0.5 = print bed.
use <../../src/uconsole_case.scad>
use <../../fonts/NotoSansJP-Black-subset.ttf>
use <../../fonts/ShareTechMono-Regular.ttf>
use <../../fonts/Orbitron-Black.ttf>
part = "a_black";         // a_black a_yellow b_black b_yellow, print=true puts it in print orientation
print = false;
var = (part[0] == "a") ? "a" : "b";
$fn = 48;  eps = 0.01;
Xo = 108.4;  inlay = 1.0;
F_MAIN = "Orbitron:style=Black";  F_MONO = "Share Tech Mono";
// lug (src/uconsole_case.scad)
lug_len = 34;  lug_out = 7.6;  lug_slot = [4, 27];  lug_in = 0.6;  lug_z = [2, 22.5];
clr = 0.3;
// frame
z0 = 0.5;  z1 = 18.5;  ch = 1.5;  L = 56;  cor = 12;  rail = 12;  beam = 10;  skin = 1.6;
u0 = lug_out + clr;
// device: back edge of the standing edge at P, tilted th towards the wall
th = 20;  uP = 54;  zP = z0 + 6;  dc = 0.3;          // dc = clearance around the device
restb = 22;               // variant B: flat rest
dT = 17.6;  dBat = [15, 11];  rest = 35;  post = 11;   // edge thickness; battery from 15 mm, sticks out 11; rest up to 35; post thickness
function D(a, tb) = [uP + tb*cos(th) - a*sin(th), zP + tb*sin(th) + a*cos(th)];     // device coords -> (u, z)
function a_at(z, tb) = (z - zP - tb*sin(th)) / cos(th);
lip_u = D(a_at(z1, dT + dc), dT + dc)[0];              // inner top edge of the beam
out = lip_u + 16;                                      // outer edge of the beam

module prof(w) translate([Xo, w/2, 0]) rotate([90, 0, 0]) linear_extrude(w) children();
module bicone(c) { cylinder(h=c, r1=c, r2=0, $fn=8); mirror([0, 0, 1]) cylinder(h=c, r1=c, r2=0, $fn=8); }
module plate(za, zb, c) translate([0, 0, (za + zb)/2]) minkowski() { linear_extrude(zb - za - 2*c, center=true) offset(delta=-c) children(); bicone(c); }
module frame2d(d=0) translate([Xo, 0]) difference() {
  offset(delta=-d) polygon([[u0, -L + cor], [u0 + cor, -L], [out - cor, -L], [out, -L + cor], [out, L - cor], [out - cor, L], [u0 + cor, L], [u0, L - cor]]);
  let(a = u0 + beam, b = lip_u, h = L - rail, c = 6)
    offset(delta=d) polygon([[a, -h + c], [a + c, -h], [b - c, -h], [b, -h + c], [b, h - c], [b - c, h], [a + c, h], [a, h - c]]);
}
// on the side beams: battery step and rest
module riser2d() {
  s = D(dBat[0] - 0.5, -dc);  t = D(rest, -dBat[1] - dc);
  if (var == "a") polygon([[D(a_at(zr0, -dBat[1] - dc - post), -dBat[1] - dc - post)[0], zr0], D(rest - 3, -dBat[1] - dc - post), D(rest, -dBat[1] - dc - post + 3),
                           t, D(dBat[0] - 0.5, -dBat[1] - dc), s, [D(a_at(zr0, -dc), -dc)[0] + 2, zr0]]);
  else            polygon([[u0 + 1, zr0], D(restb, -dBat[1] - dc - 5), D(restb, -dBat[1] - dc), D(dBat[0] - 0.5, -dBat[1] - dc), s, [D(a_at(zr0, -dc), -dc)[0] + 2, zr0]]);
}
zr0 = z1 - 0.2;            // sits on the flat top, 2 mm back from the edges
module risers() intersection() {
  for (sg = [-1, 1]) translate([0, sg*(L - rail/2), 0]) prof(rail - 4) riser2d();
  linear_extrude(60) offset(delta=-2) frame2d();
}
// device envelope with clearance: edge, battery block, bezel and keys
module device2d() {
  polygon([D(-dc, -dc), D(-dc, dT + dc), D(90, dT + dc), D(90, -dc)]);
  polygon([D(dBat[0] - 0.5, -dBat[1] - dc), D(dBat[0] - 0.5, 0), D(90, 0), D(90, -dBat[1] - dc)]);
  polygon([D(11.5, dT), D(11.5, dT + 5), D(90, dT + 5), D(90, dT)]);
}
module device_cut() prof(150) device2d();
// hook under the bar, tongue in the slot, spring finger; nose underside at 45 deg so it prints without support and unclips
to = lug_in + lug_slot.x - clr;  ti = to - 3.1;  cz = clr*sqrt(2);  zr = lug_z[0] + to - cz;  zt = 26;  zn = lug_z[1] + clr;
function uo(z) = to - 0.5*(z - zr)/(zt - zr);
fng = [8, 2.0, 15];  slit = 0.8;  nw = lug_in + lug_slot.x - uo(zn) + 0.6;  zf = zt - fng[2];
module hook() {
  prof(lug_len) polygon([[lug_in + clr, z0], [u0 + 4, z0], [u0 + 4, 11], [u0, 11], [u0, lug_z[0] + u0 - cz], [lug_in + clr, lug_z[0] + lug_in + clr - cz]]);
  difference() {
    prof(lug_slot.y - 2*clr) polygon([[ti, 1], [to, 1], [to, zr], [uo(zt - 0.5), zt - 0.5], [uo(zt) - 0.5, zt], [ti + 0.5, zt], [ti, zt - 0.5]]);
    for (s = [-1, 1]) translate([Xo, s*(fng[0] + slit)/2 - slit/2, zf]) cube([lug_out, slit, fng[2] + 1]);
    let(uf = uo(zf + 1) - fng[1]) prof(fng[0] + 2*slit) polygon([[ti - 1, zf], [ti, zf], [uf, zf + uf - ti], [uo(zt) - fng[1], zt + 1], [ti - 1, zt + 1]]);
  }
  let(u = uo(zn), zb = zn - (lug_in + lug_slot.x - u))      // nose underside runs at 45 deg through the bar edge
    prof(fng[0]) polygon([[u - 0.5, zb - 0.5], [u, zb], [u + nw, zb + nw], [u + nw, zb + nw + 0.5], [u - 0.5, zb + 2*nw + 1]]);
}
module body() difference() {
  union() { plate(z0, z1, ch) frame2d(); risers(); hook(); }
  device_cut();
}
// ---- colours: beam is a yellow skin on a black core, logo black, base text yellow, accents on the rest
module art(ua) translate([Xo + ua, 0]) rotate(90) children();      // (s, t): s along +y, t towards the wall, so it reads from the beam side
module top(d) translate([0, 0, z1 - d]) linear_extrude(d + 1) children();
module logo2d() let(k = 7.5/18, w = 8.8187*7.5) {
  scale(k) for (g = [[-1, 6.0, 0], [6.0, 9.4, 2.4], [9.4, 17, 0]]) translate([g[2], 0]) intersection() {
    text("0V3RR1D3", size=18, font=F_MAIN, halign="center", valign="baseline");
    translate([-200, g[0] - 0.03]) square([400, g[1] - g[0] + 0.06]);
  }
  translate([w/2 + 1.4, 0]) square([3.4, 1.2]);
}
// ---- beam front (outer face, faces the user when standing): (p, q) = (y, z), black inlay 1 mm deep
front = "";               // f1 prompt | f2 hazard band | f3 glyphs | f4 scale
F_JP = "Noto Sans JP:style=Black";
qm = (z0 + z1)/2;
module chev(p, dir) for (s = [-1, 1]) hull() { translate([p, qm]) circle(d=1.6, $fn=8); translate([p + dir*3.2, qm + s*5]) circle(d=1.6, $fn=8); }
module front2d() {
  if (front == "f1") {
    translate([-41.7, qm]) text("> ssh zerocool@0v3rr1d3", size=4.6, font=F_MONO, valign="center");
    translate([-41.7 + 23*0.75*4.6 + 1.2, qm - 2.3]) square([2.8, 4.6]);
  }
  if (front == "f2") {
    translate([0, qm]) text("STAND//BY", size=6, font=F_MONO, halign="center", valign="center");
    for (i = [0:2]) { chev(-26 - i*5.5, -1); chev(26 + i*5.5, 1); }
  }
  if (front == "f3") {
    translate([-41.5, qm]) text("電脳空間", size=9, font=F_JP, valign="center");
    translate([11.5, qm + 3.2]) text("CYBERSPACE", size=4.0, font=F_MONO, valign="center");
    translate([11.5, qm - 3.2]) text("DIVISION", size=4.0, font=F_MONO, valign="center");
  }
  if (front == "f5")        // honeycomb: whole regular hexagons on a hex grid, smaller towards the centre (never rotated, no stars)
    for (i = [-9:9], j = [-1:1]) let(odd = abs(i) % 2, p = i*4.5, q = qm + (odd ? 0 : j*sqrt(3)*3), f = min(1, abs(p)/36), r = 2.4*(0.35 + 0.65*f))
      if (odd ? j == 0 : j != 0) translate([p, q]) circle(r=r, $fn=6);
  if (front == "f4") {
    for (i = [-21:21]) translate([i*2 - 0.4, z0 + 2]) square([0.8, (i % 5 == 0) ? 6 : 3]);
    translate([0, z1 - 5.2]) text("TILT 20°", size=5, font=F_MONO, halign="center", valign="center");
  }
}
module front_cut() if (front != "") multmatrix([[0, 0, 1, Xo + out - inlay], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]) linear_extrude(2) front2d();
module yvol() {
  difference() {
    translate([Xo + lip_u - 0.2, -100, -1]) cube([60, 200, 40]);
    plate(z0 + inlay, z1 - inlay, 1.0) frame2d(skin);
    top(inlay) art((lip_u + ch + out - ch)/2 + 3.75) translate([-1.8, 0]) logo2d();
    front_cut();
  }
  top(inlay) art(u0 + beam/2) text("// CARRY THE PLANET //", size=4.2, font=F_MONO, halign="center", valign="center");
  if (var == "a")       // hazard stripes on the outer flanks of the rests
    for (sg = [-1, 1]) translate([0, sg*(L - 2.5), 0]) prof(1 + 2*eps) intersection() {
      offset(delta=-1.2) riser2d();
      translate([D(rest, -dBat[1] - post)[0] - 6, z1 + 1.2]) hazard2d([40, 30], sw=3);
    }
  else {                // yellow back edge on the fins, 1.2 mm deep
    A = [u0 + 1, zr0];  B = D(restb, -dBat[1] - dc - 5);  d = (B - A)/norm(B - A);  n = [d[1], -d[0]];
    for (sg = [-1, 1]) translate([0, sg*(L - rail/2), 0]) prof(rail)
      polygon([A - 3*d - n, B + 3*d - n, B + 3*d + 1.2*n, A - 3*d + 1.2*n]);
  }
}
module black()  difference() { body(); yvol(); }
module yellow() intersection() { body(); yvol(); }
module flip() translate([0, 0, -z0]) children();
module go() { if (part[2] == "b") black(); else yellow(); }
if (print) flip() go(); else go();
echo(str("DIM lip_u=", lip_u, " out=", out, " P=", [uP, zP], " rest_top=", D(rest, -dBat[1] - dc), " post_back_top=", D(rest, -dBat[1] - dc - post)));
