#!/usr/bin/env bash
# Copy the built plates and parts into release/ under the build name.
#   BUILD=v1.0.0 tools/release.sh      after tools/build.sh, tools/check.sh and tools/make_3mf.py
#   release/<name>_<build>_NN_<plate>.3mf   plates for Bambu Studio / OrcaSlicer (filament per part)
#   release/stl/                           every printed part in print orientation, for any slicer
set -euo pipefail
cd "$(dirname "$0")/.."
: "${BUILD:?set BUILD, e.g. BUILD=v1.0.0}"
rm -rf release/stl release/*.3mf   # keeps release/PRINT.md
mkdir -p release/stl
for f in build/3mf/*.3mf; do cp "$f" "release/uconsole-hardcase_${BUILD}_$(basename "$f")"; done
cp build/print/*.stl release/stl/
echo "== release/: $(ls release/*.3mf | wc -l | tr -d ' ') plates, $(ls release/stl/*.stl | wc -l | tr -d ' ') STLs, $(du -sh release | cut -f1)"
