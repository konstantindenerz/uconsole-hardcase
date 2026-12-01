#!/usr/bin/env bash
# Product pictures for the site: docs/renders/<group>/<name>.jpg (Blender, tools/render.py).
#   tools/render.sh                       all pictures
#   SHOTS=case/top,vault/open tools/render.sh
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f build/meta.json ] || { echo "run tools/build.sh first"; exit 1; }
mkdir -p docs/renders/{case,open,tpu,vault,handle}
blender -b -P tools/render.py 2>&1 | grep -E "^SHOT|Error|Traceback|WARNING|GPU not used" || true
