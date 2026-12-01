#!/usr/bin/env bash
# All pre-print checks. Exits non-zero on any failure.
#   1. collisions (lid 0..180°, latches, device envelope, stand handle): overlap volume must be < 0.01 mm³.
#      An empty intersection is OK; any OpenSCAD error (or a missing result for another reason) is a FAIL.
#   2. build/print/*.stl: closed 2-manifold, on the bed (inlays on their partner), fits the bed,
#      no unsupported ceilings (tools/printcheck.py). A build older than the sources is a FAIL.
#   3. patterns of the base, measured on the meshes: the underside is a honeycomb, yellow shows in the
#      vent slits and on the front (tools/patterncheck.py)
#   4. TPU inserts: beam FEM self test and the design gates (tools/tpucalc.py)
#   5. TPU inserts vs the real device mesh, if ref/uconsole.obj is present (tools/tpucheck.py)
#   6. stand handle vs the real device mesh: the device stands in the groove without cutting it (tools/standcheck.py)
# The checks measure; they do not look. Render the pictures (tools/shots.sh) and look at them before a release.
set -uo pipefail
cd "$(dirname "$0")/.."
SCAD=src/uconsole_case.scad
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
fail=0

render_overlap() {  # render_overlap <part> <lid_angle> <latch_angle> <lid_press>  -> sets $vol, returns 1 on OpenSCAD failure
  local out="$TMP/c.stl" log="$TMP/c.log" rc
  rm -f "$out"; vol=""
  openscad --backend=manifold -D "part=\"$1\"" -D preload=0 -D "lid_angle=$2" -D "latch_angle=$3" -D "lid_press=$4" -o "$out" "$SCAD" >"$log" 2>&1
  rc=$?
  if grep -q "ERROR" "$log" || { [ $rc -ne 0 ] && ! grep -qi "top level object is empty" "$log"; }; then
    echo "FAIL $1 lid=$2 latch=$3 (OpenSCAD failed, rc=$rc)"; grep -m3 -E "ERROR|WARNING" "$log" | sed 's/^/     /'; return 1
  fi
  if [ -f "$out" ]; then
    vol=$(python3 tools/stlinfo.py "$out" | sed -n 's/.*vol=\(-\{0,1\}[0-9.]*\)mm3.*/\1/p')
  elif grep -qi "top level object is empty" "$log"; then
    vol=0
  else
    echo "FAIL $1 lid=$2 latch=$3 (no result)"; return 1
  fi
}

overlap() {  # overlap <part> <lid_angle> <latch_angle> [lid_press]: must be free
  render_overlap "$1" "$2" "$3" "${4:-0}" || { fail=1; return; }
  local tag="$1 lid=$2 latch=$3${4:+ press=$4}"
  if python3 -c "import sys; sys.exit(0 if abs(float('${vol:-nan}')) < 0.01 else 1)"; then
    echo "OK   $tag (overlap ${vol} mm³)"
  else
    echo "FAIL $tag (overlap $vol mm³)"; fail=1
  fi
}

thin() {  # thin <part> <limit>: area (mm²) of a colour that is narrower than one line
  render_overlap "$1" 0 0 0 || { fail=1; return; }
  if python3 -c "import sys; sys.exit(0 if abs(float('${vol:-nan}')) < $2 else 1)"; then
    echo "OK   $1 (${vol} mm² narrower than a line, limit $2)"
  else
    echo "FAIL $1 (${vol} mm² narrower than a line, limit $2)"; fail=1
  fi
}

detent() {  # detent <latch_angle>: without pressing the lid the hook must be blocked (the latch locks)
  render_overlap check_latch_lid 0 "$1" 0 || { fail=1; return; }
  if python3 -c "import sys; sys.exit(0 if float('${vol:-0}') > 0.5 else 1)"; then
    echo "OK   latch locked at $1° without lid travel (blocked ${vol} mm³)"
  else
    echo "FAIL latch opens at $1° without lid travel (no detent)"; fail=1
  fi
}

echo "== collisions"
for a in 0 5 30 60 90 110 130 150 170 180; do overlap check_base_lid "$a" 0; done
for a in 0 20 45 90 120; do overlap check_latch_base 0 "$a"; done
for a in 0 20 30 90; do overlap check_latch_lid 0 "$a"; done
for a in 0 2 4 6 8 10 12 14 16; do overlap check_latch_lid 0 "$a" 0.6; done   # opening: lid gives 0.6 mm
detent 6
overlap check_env 0 0
overlap check_tpu_base 0 0
overlap check_tpu_lid 0 0
for a in 0 3 10 30 60 90 130 180; do overlap check_tpu_swing "$a" 0; done   # lid insert swings clear of base and tray
overlap check_handle_base 0 0                                              # stand handle seated on the lug
for a in 0 30 90 180; do overlap check_handle_lid "$a" 0; done             # the lid opens past it
overlap check_handle_parts 0 0                                             # saddle against the frame: only its hooks sit under the ledges
thin check_handle_thin 0.5

echo "== print parts"
stale=$(find src fonts -newer build/print/base_black.stl -type f 2>/dev/null | head -3)
[ -n "$stale" ] && { echo "FAIL build/print is older than: $stale (run tools/build.sh)"; fail=1; }
python3 tools/printcheck.py | cut -c1-170 || fail=1

echo "== patterns"
python3 tools/patterncheck.py || fail=1

echo "== TPU inserts: calculation"
python3 tools/tpucalc.py --selftest || fail=1
python3 tools/tpucalc.py || fail=1

if [ -f ref/uconsole.obj ]; then
  echo "== TPU inserts vs device mesh"
  python3 tools/tpucheck.py || fail=1
else
  echo "SKIP tpucheck (ref/uconsole.obj missing)"
fi

if [ -f ref/uconsole.obj ] && command -v blender >/dev/null; then
  echo "== stand handle vs device mesh"
  out=$(blender -b -P tools/standcheck.py 2>&1); rc=$?
  echo "$out" | grep -E "^(OK|FAIL)|Error|Traceback"
  { [ $rc -eq 0 ] && echo "$out" | grep -q "^OK   stand control"; } || fail=1
else
  echo "SKIP standcheck (ref/uconsole.obj or blender missing)"
fi

[ $fail -eq 0 ] && echo "== ALL CHECKS PASSED" || echo "== CHECKS FAILED"
exit $fail
