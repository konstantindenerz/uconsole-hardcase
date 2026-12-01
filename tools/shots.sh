#!/usr/bin/env bash
# Pictures of the built parts from every side: build/shots/*.png (Blender, tools/shots.py).
#   tools/shots.sh [dir]     dir = STLs of an earlier build (base_black.stl, base_yellow.stl) for before/after
# Run after tools/build.sh. Look at the pictures before a release: the checks measure, they do not see.
set -euo pipefail
cd "$(dirname "$0")/.."
SCAD=src/uconsole_case.scad
OLD=${1:+$(cd "$1" && pwd)}
rm -rf build/shots
mkdir -p build/shots/cut
# the base cut off at the middle of the vent slits: shows the yellow strip inside the wall
for p in base:base_black base_yellow:base_yellow; do
  openscad --backend=manifold --export-format binstl -D "part=\"${p%%:*}\"" -D 'orient="print"' -D clip_z=14 \
    -o "build/shots/cut/${p##*:}.stl" "$SCAD" 2>&1 | grep -E "WARNING|ERROR" && exit 1
done
blender -b -P tools/shots.py -- ${OLD:+"$OLD"} 2>&1 | grep -E "^SHOT|Error|Traceback|GPU not used" || true
n=$(ls build/shots/*.png 2>/dev/null | wc -l | tr -d ' ')
echo "== $n pictures in build/shots"
[ -n "${SHOTS:-}" ] || [ "$n" -ge 24 ]
