#!/usr/bin/env bash
# Render all parts of the uConsole case.
#   build/print/*.stl  print orientation (load the *_black + *_yellow pairs as one multi-part object)
#   build/asm/*.stl    assembly pose for the 3D viewer
#   build/meta.json    key dimensions for the viewer
set -euo pipefail
cd "$(dirname "$0")/.."
SCAD=src/uconsole_case.scad
# Stamp the source commit on the lid; "+" marks uncommitted changes in the model or fonts.
# BUILD=v1.0.0 tools/build.sh overrides the stamp (releases); then no "+" is added.
if [ -n "${BUILD:-}" ]; then
  HASH=$BUILD
else
  HASH=$(git rev-parse --short HEAD 2>/dev/null || echo dev)
  git diff --quiet HEAD -- src fonts 2>/dev/null || HASH="$HASH+"
fi
OS=(openscad --backend=manifold --export-format binstl -D "build_hash=\"$HASH\"")
echo "== build $HASH"
mkdir -p build/print build/asm

# A part that fails to render must not leave its previous STL behind: the old file is removed first, and
# any OpenSCAD error, warning or missing result fails the build.
r() {  # r <outfile> <part> <orient> [extra -D ...]
  local out=$1 part=$2 orient=$3 log rc=0; shift 3
  rm -f "$out"
  log=$("${OS[@]}" -D "part=\"$part\"" -D "orient=\"$orient\"" "$@" -o "$out" "$SCAD" 2>&1) || rc=$?
  if [ $rc -ne 0 ] || [ ! -s "$out" ] || grep -qE "WARNING|ERROR" <<<"$log"; then
    echo "FAIL $out (part $part, rc=$rc)"; grep -E "WARNING|ERROR" <<<"$log" | head -5 | sed 's/^/     /'
    rm -f "$out"; return 1
  fi
  echo "  $out"
}
pids=()
bg() { r "$@" & pids+=($!); }          # render in the background
join() {                               # wait for all of them; one failure fails the build
  local bad=0 p
  for p in "${pids[@]}"; do wait "$p" || bad=1; done
  pids=()
  [ $bad -eq 0 ] || { echo "== BUILD FAILED"; exit 1; }
}

echo "== print"
bg build/print/base_black.stl      base         print
bg build/print/base_yellow.stl     base_yellow  print
for g in split; do   # chosen layout A; idcard / stack stay available via -D layout=...
  bg build/print/lid_${g}_black.stl  lid        print -D "layout=\"$g\""
  bg build/print/lid_${g}_yellow.stl lid_yellow print -D "layout=\"$g\""
done
bg build/print/latch_x2_yellow.stl latch       print
bg build/print/latch_x2_black.stl  latch_black print
bg build/print/vault_cover.stl     vault_cover  print
bg build/print/fit_frame.stl       fit_frame    print
bg build/print/fit_base.stl        fit_base     print
bg build/print/fit_lid.stl         fit_lid      print
bg build/print/fit_hinge_base.stl  fit_hinge_base print
bg build/print/fit_hinge_lid.stl   fit_hinge_lid  print
bg build/print/fit_vent.stl        fit_vent        print
bg build/print/fit_vent_yellow.stl fit_vent_yellow print
bg build/print/coupon_black.stl    coupon       print
bg build/print/coupon_yellow.stl   coupon_yellow print
bg build/print/tpu_gauge.stl       tpu_gauge      print
bg build/print/handle_black.stl    handle         print
bg build/print/handle_yellow.stl   handle_yellow  print
bg build/print/handle_clip.stl     handle_clip    print
bg build/print/handle_plug.stl     handle_plug    print
bg build/print/fit_handle.stl      fit_handle     print
bg build/print/latch_x2_mono.stl   latch_mono     print
bg build/print/handle_mono.stl     handle_mono    print
# TPU inserts and coupons (print flat, skin on the bed)
for p in tpu_tray tpu_lid tpu_coupon_hex tpu_coupon_ring tpu_coupon_chev tpu_coupon_rim; do
  bg build/print/$p.stl $p print
done
join

echo "== assembly"
bg build/asm/base.stl          base         assembly
bg build/asm/base_yellow.stl   base_yellow  assembly
for g in split; do
  bg build/asm/lid_$g.stl        lid        assembly -D "layout=\"$g\""
  bg build/asm/lid_yellow_$g.stl lid_yellow assembly -D "layout=\"$g\""
done
for i in 0 1; do
  bg build/asm/latch_$i.stl       latch       assembly -D latch_sel=$i
  bg build/asm/latch_black_$i.stl latch_black assembly -D latch_sel=$i
done
for p in vault_cover tpu_tray tpu_lid uconsole_env hardware handle handle_yellow handle_clip handle_plug; do
  bg build/asm/$p.stl $p assembly
done
join

"${OS[@]}" -D 'part="uconsole_env"' -o /dev/null "$SCAD" 2>&1 | sed -n 's/.*META\(.*\)META.*/\1/p' > build/meta.json
[ -s build/meta.json ] || { echo "== BUILD FAILED: no META from the model"; exit 1; }
echo "== meta: $(cat build/meta.json)"
# the GLB comes later from Blender (blender -b -P tools/to_glb.py); publish an existing one to the Pages site
if [ -s build/case.glb ]; then mkdir -p docs/models && cp build/case.glb docs/models/case.glb && echo "== docs/models/case.glb (from build/case.glb)"; fi
