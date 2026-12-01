# uConsole Hardcase

Repository: https://github.com/konstantindenerz/uconsole-hardcase · 3D viewer: https://konstantin-denerz.com/uconsole-hardcase/

A flat (50 mm) cyberpunk hard case for the ClockworkPi uConsole (any core module), in matte black and yellow, with
removable printed TPU inserts instead of foam. The lid reads `0V3RR1D3.`, after Crash Override in *Hackers* (1995).
The model is a parametric OpenSCAD file. All dimensions are parameters at the top of `src/uconsole_case.scad` (shell) and `src/tpu_inserts.scad` (inserts).

Not affiliated with or endorsed by ClockworkPi. uConsole is a product of ClockworkPi.

<p align="center"><img src="docs/renders/open/device.jpg" width="800" alt="Open case with the uConsole in the tray"></p>

<table>
<tr>
<td><img src="docs/renders/case/iso.jpg" width="260" alt="Closed"><br><sub>Closed</sub></td>
<td><img src="docs/renders/case/bottom.jpg" width="260" alt="Bottom"><br><sub>Bottom</sub></td>
<td><img src="docs/renders/case/latch.jpg" width="260" alt="Latch"><br><sub>Latch</sub></td>
</tr>
<tr>
<td><img src="docs/renders/open/empty.jpg" width="260" alt="Open, empty"><br><sub>Open, empty</sub></td>
<td><img src="docs/renders/tpu/exploded.jpg" width="260" alt="TPU inserts"><br><sub>TPU inserts</sub></td>
<td><img src="docs/renders/vault/open.jpg" width="260" alt="microSD vault"><br><sub>microSD vault</sub></td>
</tr>
<tr>
<td><img src="docs/renders/handle/case.jpg" width="260" alt="Handle clipped on"><br><sub>Handle clipped on</sub></td>
<td><img src="docs/renders/handle/case_stand.jpg" width="260" alt="uConsole in the stand"><br><sub>uConsole in the stand</sub></td>
<td><img src="docs/renders/handle/hang.jpg" width="260" alt="On the wall"><br><sub>On the wall</sub></td>
</tr>
</table>

All pictures: [docs/renders](docs/renders). Interactive model: [3D viewer](https://konstantin-denerz.com/uconsole-hardcase/).

## Build

```sh
tools/build.sh                 # STLs -> build/print (print orientation), build/asm (assembly), build/meta.json
blender -b -P tools/to_glb.py  # build/asm -> build/case.glb (viewer model)
cp build/case.glb docs/models/case.glb  # Pages site model (tools/build.sh also copies an existing build/case.glb)
python3 -m http.server -d docs 8765     # local viewer at http://127.0.0.1:8765
```

All checks (collisions, latch detent, print parts, patterns of the base, cushion calculation, inserts vs the real device mesh):

```sh
tools/check.sh                 # exits non-zero on any failure
tools/shots.sh                 # build/shots: pictures of the base and the closed case from every side (Blender)
python3 tools/make_3mf.py      # build/print -> build/3mf (one 3MF per plate with the filament of every part, asserts no overlaps, 256 mm bed)
BUILD=v1.0.0 tools/release.sh  # after the three above: release/ plates and release/stl/
```

## Key dimensions

| | mm |
|---|---|
| Case closed | 216.8 × 162.8 × 50.0 |
| With lugs, hinge and latches | 232.0 × 186.8 |
| With the stand handle on one lug | 309.1 × 186.8 |
| Interior | 212 × 158 × 46 |
| Device bay | 196 × 158 |
| DATA//VAULT | 14 × 158 × 35 (32.2 under the cover) |
| uConsole with folded metal stand (from the official model) | 174.5 × 137.6 × 33.1 |

The device levels the inserts use are measured on the official mesh, above the device underside (battery block and the
two rails of the folded stand): plate of the folded stand 8.4 mm (72 cm²), back plate 11.0 mm, flat rim around the front
28.5 mm (4.5 mm wide on the long sides, 11 mm at the ends), screen frame and keyboard plate 29.5 mm, keys up to 33.05 mm.
The display lies 3.5 mm below the rim; nothing touches it. The left end is set back by 9.5 mm below a 4 mm top edge (ports).
To use the real mesh in the viewer and in `tools/tpucheck.py`, copy the official ClockworkPi model (OBJ, GPL-3.0)
to `ref/uconsole.obj` (gitignored).

## Print

Needs a bed of at least 235 × 185 mm (largest part 232 × 180), a 0.4 mm nozzle and no supports. The plates are laid
out for 256 × 256 mm; on a smaller bed re-arrange them in the slicer. Two colours need a multi-material setup of any
kind (AMS, MMU, tool changer, IDEX). A manual colour change at a layer is not enough: some inlays are vertical (hazard
band on the base front, floor of the vent slits, shell of the handle bar).

Tested on a Bambu Lab P3C (tool changer).

**Files.** `release/uconsole-hardcase_v1.0.0_NN_<plate>.3mf` are the plates. Colour pairs are grouped as one object
with parts, and every part carries its filament (black = 1, yellow = 2) in `Metadata/model_settings.config`, which
Bambu Studio and OrcaSlicer read (`tools/make_3mf.py` reads every plate back). That this is taken over on import has
not been checked in the slicer: before slicing, look at the object list (`…_yellow` on filament 2) and at the sliced
preview. For PrusaSlicer, Cura and others use `release/stl/`: every printed part in print orientation. Load each
`*_black` + `*_yellow` pair as one multi-part object and set the filament per part.

**One colour.** Print `base_black.stl` and `lid_split_black.stl` alone. The yellow areas are inlays 1 mm deep; without
them the lid text stays an engraving. Use `latch_x2_mono.stl` (latch with its inlay joined) and `handle_mono.stl` (full
bar, logo and text engraved 0.8 mm) instead of their colour pairs. `vault_cover.stl` is single-colour anyway. The yellow
parts of the coupons and fit test can be skipped.

On every two-colour plate (01–04, 08) the field X 20–70, Y 4–34 mm (bed coordinates, origin front left) is kept free for
the prime tower and its brim (`TOWER` in `tools/make_3mf.py`, asserted): drag the tower there.

| Plate | Contents | Material |
|---|---|---|
| `01_fit_test` | outline frame, rim/latch sections of base and lid + one latch, hinge knuckle pair, colour coupon, vent coupon (honeycomb underside, yellow slits), hook, saddle and pin of the stand handle, gauge blocks for the TPU coupons | black + yellow |
| `02_base` | base: honeycomb grip field on the underside, yellow hazard inlay on the front, vent slits with a yellow floor in both side walls | black + yellow |
| `03_lid` | lid (layout A), printed top face down | black + yellow |
| `04_latches_vault` | 2 latches (yellow + black inlay), vault cover | PLA yellow + black |
| `05_tpu_coupons` | honeycomb, ring-wall and chevron coupons, rim piece for the snap test | TPU 95A |
| `06_tpu_tray` | tray for the base (196 × 158 × 34) | TPU 95A |
| `07_tpu_lid` | lid insert (212 × 158 × 12), skin on the bed | TPU 95A |
| `08_handle` | stand handle for one strap lug (optional): frame printed underside down, saddle and two pins on their sides | matte PLA black + yellow |

**Material.** Everything prints in PLA and TPU. Shells in PLA Basic or PLA Tough+. Matte PLA prints fine but has
about half the impact strength across layers (Bambu data sheets: 6.6 vs 13.8 kJ/m²) and softens from about 55 °C, so
don't leave the case in a parked car. The lid top prints on the textured plate and comes out matte in any material.
The latches are rigid levers, printed on their side so the strands follow the hook; the spring of the lock is the
lid, not the latch, so PLA carries them (Tough+ if at hand). Under the constant preload PLA relaxes over the months:
the snap gets softer, the 5° undercut keeps holding. The stand handle is laid out for matte PLA, the weakest of them:
what carries is a saddle printed on its side, loaded along its strands (see Stand handle).

**Settings** (0.4 mm nozzle): textured PEI plate, 0.2 mm layers with a 0.2 mm first layer at 15–20 mm/s (the lid
inlays are 5 layers deep and start on the plate), 6 wall loops (walls are 2.4 mm), 5 top/bottom layers, 15 % gyroid,
prime tower on, **no supports**. `tools/printcheck.py` verifies this: every downward face flatter than 20° must be a
bridge anchored at both ends (≤ 25 mm) or overhang at most 0.8 mm. The lid knuckles stand on the bed for that, and the
latch groove is closed at its ends so its ledge prints as a bridge.

**Order:** fit test first.
1. Lay the uConsole (stand folded) into `fit_frame`: it should drop in with about 0.8 mm play (confirmed on a print).
2. Join `fit_base` and `fit_lid` with the latch and an M3 × 35: the lip seats without force, the latch snaps shut and
   needs a little push on the lid to open. Tune `preload` if it is too loose or too tight.
3. Join the hinge pair with an M3 × 35: it must turn freely with the nut snug.
4. Colour coupon: scan both QR codes (inverted 0.86 mm modules as on the lid, plain 0.8 mm tile) with an iPhone and an
   Android phone, and compare the yellow patches (0.6 / 1.0 / 1.4 mm deep, engraved 6 / 10 / 14) with the 1.0 mm text.
   Set `inlay` and `qr_inverted` from the result.

Then print plates 02–04, then the TPU coupons (see TPU inserts), and the two inserts last. Plate 08 (stand handle) is
optional; try `fit_handle` with `fit_saddle` and `fit_pin` on a strap lug of the printed base first (see Stand handle).

**Checks before a release:** `tools/check.sh` (collisions at lid 0–180° and all latch angles, latch detent, stand handle
on its lug and the device mesh standing in it, manifold,
bed fit, unsupported ceilings, the patterns of the base, cushion calculation with its gates, inserts vs device mesh),
`python3 tools/make_3mf.py` packs the plates, `BUILD=v1.0.0 tools/release.sh` writes them and the STLs to `release/`. `tools/patterncheck.py` measures the underside on the exported mesh:
every island of the grip field must be a regular hexagon with its flats towards six equally distant neighbours
(hexagons turned against their grid print as stars), and the yellow body must show in the vent slits and on the front.
The checks measure, they do not look: render `tools/shots.sh` and look at the pictures before releasing.

## Assembly

1. Hinge: push an M3 × 35 through the knuckles from the left (the plain shank then runs in the lid knuckle), nyloc nut on
   the right, snug only (the lid must still swing freely). For heavy use a 3 mm steel pin with a press fit in the outer
   knuckles wears less than the screw thread.
2. Latches: hold a latch between its two ears, M3 × 35 through ears and barrel (3.2 mm bore, snug on the screw), nyloc snug.
3. Vault: glue 2 magnets into the posts and 2 into the cover (check polarity first), lay in the SIM/microSD cards.
4. TPU: drop the tray into the base. Press the lid insert into the lid, skin against the roof, until its rim snaps
   behind the eight beads all round. Both come out again without tools; nothing is glued.
5. Optional: stick-on bumpers into the four recesses (Ø 13.5 × 1 mm), 25 mm strap through the side lugs.
6. Optional: stand handle on one lug (see below).

Shut the uConsole down before packing it: it has no hardware power switch and drains its cells within a day when left on.

## Stand handle

An optional part (`src/handle.scad`, plate `08_handle`) for one strap lug: a frame, a saddle and a locking pin, all in
matte PLA. On the case it is a side handle:
the case is carried upright by its short end or hung on a peg. Flat on the desk, still on the case, it is a
stand: the uConsole stands on its keyboard edge in a groove and leans back 20° against two posts. The other lug
stays free for a strap. Once fitted it stays on the case.

- **Fit:** push the case over the edge of a desk, put the saddle onto the lug from above (its leg goes through the
  strap slot, its back lies on the case wall) and hold it down. Push the frame up over the two tongues of the saddle
  until the hooks click and it stays up. Last, push the pin in between the tongues from below, slotted end first, until it snaps
  in and its foot sits in the mouth of the cavity. Do not carry the case without the pin. **Remove:** push the pin
  out from above through the small hole in the saddle (about 29 N) with a flat-ended 3 mm rod or a 2.5 mm hex key (not
  a ball end or a point: that goes into the slot of the head and locks it), pull it down by its foot, squeeze the
  tongues together with pointed pliers and take the frame off. That last step is fiddly.
- **How it holds:** three things, each on its own. (1) Carrying does not go through the latch: the saddle prints
  lying on its side, so its strands run around every corner, and its lip hooks over the far edge of the beam and
  takes the pull. (2) Two tongues (2.2 mm) hang from the saddle into a cavity of the beam. Each ends in a hook with a
  flat back (0.8 mm, 0.6 mm under its ledge); a ledge on each wall of the cavity rides up over it and cannot come
  back; they have 0.25 mm of air under it, so they click even if the ledge prints low. The tongues bend in the
  plane of their strands. (3) The pin sits between the tongues: beside the hooks it fits closely (0.05 mm of air,
  the tongue tips can give there), and its foot sits in the mouth of the cavity, so a loaded hook can retreat by
  0.15 mm nominally and by 0.3 mm of its 0.6 mm at most. The pin itself snaps into a chamber of the saddle block with the two legs of
  its slotted head (0.6 mm catches, 0.4 mm on their shoulders) and cannot drop out. Should it be missing, the hooks
  hold by their shape and by friction only: do not rely on that.
  The saddle lies on the beam with two hard lands, inside and outside the cavity (0.15 mm of air), so a levered grip
  goes from part to part. Nothing is preloaded: frame against saddle has 0.15 to 0.4 mm of play, the pair on the
  lug 0.25 to 0.35 mm, about 2 to 3 mm at the grip in all. It is held by form, not clamped, and it will feel a
  little loose.
  The frame brings a block under the 45° underside of the bar and reaches the side wall on two pads beside the lug
  (0.25 mm of air), 52 mm apart up to the top of the lug and 88 mm low down, below the vent slits. The back of the
  saddle runs up the wall to 2 mm below the parting line: levered up, the handle leans on the wall there and spares
  the leg.
- **Stand:** the frame (112 mm long, 18 mm high, reaching 84.7 mm from the case wall, flat underside) lies on the desk. The grip is the front lip of the
  groove; the side rails carry a step for the battery bulge (11 mm proud from 15 mm up) and a post that supports the
  back up to 35 mm. The groove is 18.2 mm wide for the 17.6 mm edge. The device leans towards the hook, so its weight
  stays inside the frame. Calculated for 650 g: it takes about 1.1 N at the top edge of the screen to tip the stand
  alone backwards and 1.8 N forwards; on the case it cannot tip backwards. With stick-on bumpers under the case the
  handle hangs 2.5 mm above the desk (4.5 mm with 5 mm bumpers); the device then stands on a handle that is held by
  its hooks and the block under the bar.
- **Colour:** the grip is yellow like the latches, but only as a 1.6 mm jacket (1.0 mm on top and underneath) around
  a black core that runs through the whole frame. No colour boundary crosses the section that carries the load. Black
  inlays in the jacket: the logo on top, readable from the grip side like the display, and 電脳空間 CYBERSPACE
  DIVISION on the front, under the screen. The post flanks carry hazard stripes. Around the groove, which cuts deeper
  than the jacket, the grip stays black.
- **Print:** matte PLA (black + yellow), underside on the bed, 35 mm high, no supports (frame, pads and hook block
  stand on the bed, the posts grow out of the rails, the cavity is open to the bed and its two ledges overhang by
  0.8 mm). Both colours are in almost every layer. The saddle and two pins (one is a spare) print beside it lying
  on their sides, 26 mm high: do not turn them, their strength and their springs depend on that pose.
- **Test before use:** `fit_handle` on plate 01 is the hook with cavity and wall pads, `fit_saddle` a saddle (part
  `handle_clip`), `fit_pin` a pin (part `handle_plug`). On a lug of the printed base the saddle must drop onto the bar without force, the hook must slide up
  over its tongues, click, stay up and not come back; the pin must snap in and stay when the hook is shaken.
  If the hooks do not click, raise `hd_hook[2]` (air under the ledges); if the saddle binds on the bar, raise
  `hd_air`; if the pin is too tight, lower `hd_pin[0]` (body) or `hd_pin[4]` (beside the hooks). Then hang the case from the handle with 3 kg for ten minutes. Sized for
  1.5 kg with a factor of 3 and for the loaded case held level by the handle (1.6 Nm); the data sheet of PLA Matte
  gives 53 ± 2 MPa along the strands (the model takes 45) and 32 ± 3 MPa across (the model takes 29).
  - Lug bar of the case: about 8 MPa in bending when carried upright. Levered up with the saddle leaning on the wall,
    the model puts 56 N on its lower edge; how the load really splits between the wall pads and the saddle is not
    known, so treat the bar as the limit and do not jerk the case up by the handle.
  - Leg of the saddle (26.2 × 3.4 mm): 9 MPa carrying, 23 MPa at 1.6 Nm. Lip: 3 MPa carrying.
  - Tongues: 0.99 % strain while a ledge passes (asserted at 1.0 %). Levered with 1.5 × 1.6 Nm, the frame turns on
    one land and one hook carries 291 N: 41 MPa in its tongue (tension and bending, notch factor 1.5 at the root,
    asserted at 45), 19 MPa bearing, 17 MPa in the ledge of the frame.
  - Pin: its legs see 0.95 % strain while they snap in (asserted at 1.0 %); it takes about 29 N to push it out.
    Give the pins a brim in the slicer if they do not stick: they stand 26 mm tall on a narrow profile.

  All of this is calculated, not measured. The fit of the device in the groove is checked against its 3D model
  (0.2 mm closest), not against a printed part.

## Hardware

- 4 × M3 × 35 socket head (DIN 912): two for the hinge, two for the latch pivots. Both packages are 30.0 mm, so the
  screw shows 1 mm (2 threads) past the 4 mm nyloc.
- 4 × M3 nyloc nut (DIN 985). Tighten until snug only, so the knuckles still turn.
- 4 × neodymium magnet 6 × 2 mm (vault posts and cover; check polarity before gluing)
- 4 × round stick-on bumper up to Ø 13 mm (optional). Checked at Globus Baumarkt on 2026-11-28: Hettich Anschlagpuffer
  3.0 × 13.0 mm (round, 16 pcs) fits and stays low; 5.0 × 11.0 mm (round, 6 pcs) also fits. The 2.0 × 10.0 mm one is square.
- TPU 95A, about 230 g (tray 163 g, lid insert 54 g, coupons 13 g)
- Optional: soft foam up to 12 mm thick, 46 × 96 mm, glued to the flat land of the lid insert over the display

## TPU inserts

Two removable parts, printed flat without supports and without infill; every wall is modelled as a multiple of a 0.45 mm line.

- **Tray** (in the base). The device stands on a honeycomb field (12 mm cells, 0.9 mm walls) under the plate of its
  folded stand and on two loop walls under the back plate; the battery block and the stand rails hang free 4.7 mm above
  the floor skin. An inner liner follows the device with 0.4 mm clearance (it also reaches into the set-back left end),
  chevron struts connect it to the outer wall. Two finger scoops in the long sides, notches for the stand pivots.
- **Lid insert**. A roof skin with a snap rim. Ring walls stand 0.5 mm above the device rim and take impacts towards the
  lid. A leaning lip on the screen frame holds the device down with about 9 N, so the lid closes easily. Nothing is over
  the keys except the skin (6.6 mm above the highest key). The flat land over the display takes optional foam.

**Sizing** (`python3 tools/tpucalc.py`; geometry is read from the model). A flat drop from 50 cm, device 650 g, case
stopped dead by a rigid floor, TPU 95A with a secant modulus of 26 MPa (data sheets range from 9 to 48 MPa):

| Direction | Springs | Peak | Travel used | Peak fibre strain |
|---|---|---|---|---|
| down | honeycomb + 2 loop walls | 159 g | 3.4 of 4.7 mm | 25 % |
| up (towards the lid) | ring walls, 870 mm | 155 g | 4.2 of 6.6 mm | 35 % |
| front / back | 20 chevrons per side | 136 g | 5.9 of 8.8 mm | 49 % |
| right end | 24 chevrons | 192 g | 4.8 of 6.0 mm | 50 % |
| left end | 17 long struts into the recess + corners | 192 g | 4.3 of 6.0 mm | 47 % |

Ring walls and chevrons come from a 2D beam FEM (corotational, displacement controlled; `--selftest` checks it against
the Euler loads and the elastica within 1 %). The honeycomb uses plate buckling of its walls; that the force stays at
the buckling value afterwards is an assumption. The gates in `tools/check.sh`: at most 85 % of the free travel, at most
35 % strain across the layers and 60 % within them, the cushion resultant on the centre of gravity (assumed 5 mm right
of the device centre, ± 8 mm), lip force between 1.2 × the device weight and 15 N.

**What the numbers do not cover.** With the low end of the modulus range every direction bottoms out at 50 cm; with the
high end and impact-rate stiffening the peaks are 2 to 3 times higher. No allowable deceleration is documented for the
uConsole. Corner and edge impacts, shell flex and the share of the load that the liner spreads down the struts
(`load_spread`, `lip_share`) are not modelled. So calibrate before printing the inserts:

1. Print plate `05_tpu_coupons` and the gauge blocks (PLA, on plate 01).
2. Put a coupon on a bathroom scale, its two gauge blocks beside it, and press a flat board down until it rests on the
   blocks (honeycomb and ring walls: 2.0 mm compression; chevrons, standing on the long wall: 3.0 mm). Read the scale.
3. `python3 tools/tpucalc.py --fit hex=<N> ring=<N> chev=<N>` (N = kg × 9.81). At 26 MPa the coupons read about 17.4,
   13.1 and 15.7 kg. The tool prints the modulus of your filament and the factor for `hex_l`, `ring_t` and `chev_t`.
4. Snap the rim piece into `fit_lid`: it should hold when shaken and come out with a fingernail. Tune `bead` otherwise.
5. Weigh the device and balance it on an edge across its length; set `MASS` in `tools/tpucalc.py` and `dev_cg_x`.

**Print settings (TPU 95A, 0.4 mm nozzle).** Feed past the AMS. 0.2 mm layers, 0.45 mm line width, 4 wall loops, no
infill needed (nothing is wider than 5 lines), 4 top and bottom layers, 225–235 °C, about 3 mm³/s for a standard 95A
(a high-flow grade prints several times faster), retraction short. Textured PEI at 35–45 °C with glue stick as a release
layer. Dry the spool (70 °C, 8 h). Both inserts together are about 180 cm³, so 15 to 17 hours at 3 mm³/s. A softer 85A
needs thicker walls for the same force (`python3 tools/tpucalc.py --85A` shows the current geometry with 85A).

## Mechanics

- The hinge has 2 × 3 knuckles on an M3 axis, 5.3 mm behind the back wall. Collision-free from 0 to 180°; there is no
  stop, the lid swings to about 190° and then rests on the table.
- The latch is a lever on an M3 pivot in the base. Its hook bears on a ledge in the lid boss over 2.2 mm of flat face,
  1.8–4.0 mm outboard of the pivot, and both faces rise outward by 5°: load on the lid pulls the hook further in.
  Closing pulls the lid down by 0.25 mm (`preload`); opening needs the lid to give about 0.55 mm, which is
  the snap you feel. Press the lid lightly when closing.
- The base holds the device up to its rim (parting line at 37 mm), the lid is 13 mm tall. Its catch boss hangs down 0.2 mm in front of
  the base wall and swings forward and up when the lid opens. The alignment lip (1.0 mm, 0.3 mm clearance) has a 0.5 mm
  lead-in chamfer.

Lid texts: `// HACK THE PLANET //`, `> ssh zerocool@0v3rr1d3`, and `30 56 33 52 52 31 44 33` (0V3RR1D3 in ASCII hex). None of them depend on the core module.
The QR code (25 × 25 mm, version 3, 29 modules of 25/29 ≈ 0.86 mm) encodes `HTTPS://GITHUB.COM/KONSTANTINDENERZ/UCONSOLE-HARDCASE` (set via `tools/qr_scad.py`); the address is not printed as text. It is inverted: yellow
modules on the black lid. Check it on the colour coupon before printing the lid; set `qr_inverted = false` for a yellow tile
with dark modules if a scanner does not read inverted codes. `layout = "split"` (A: text left, QR right) is the chosen arrangement;
`idcard` (framed ID panel) and `stack` (centred) remain available via `-D layout=...`. The row 電脳空間 // CYBERSPACE DIVISION sits on top (`jp_label`).
Colour inlays are 1.0 mm deep (5 layers) so the yellow stays saturated over black; engravings are 0.6 mm (3 layers).

The latch (`latch_style = "cyber"`) has a hex window through the arm, a black hazard inlay, engraved chevrons and an
angled visor tab with grip ridges. Ears and hinge knuckles are octagonal.
Regenerate the QR code with `uv run --with segno python tools/qr_scad.py [URL] [ECC]`; it writes `src/qr_site.scad`.
The lid also carries `BUILD <hash>`: `tools/build.sh` stamps the short hash of `HEAD`, with `+` appended if `src/` or `fonts/` have uncommitted changes; `BUILD=v1.0.0 tools/build.sh` stamps a release name instead (no `+`). Commit first, then build, so the print matches a commit.

## License

The case model, tools and documentation are licensed under CC BY-NC-SA 4.0 (`LICENSE`).
uConsole 3D model © ClockworkPi, GPL-3.0, used for measurements and the viewer only and not part of this repository;
pass the GPL notice on when you share the viewer model with the embedded mesh (`build/case.glb`, `docs/models/case.glb`).
Fonts: Orbitron (static Black instance), Share Tech Mono and a 6-glyph subset of Noto Sans JP Black, all under the
SIL Open Font License (`fonts/OFL*.txt`).
