#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-blender}"
THREADS="${THREADS:-8}"
mkdir -p qa previews
run() { "$BLENDER" -b -t "$THREADS" --python "$1" > "qa/$(basename "$1" .py).log" 2>&1; }
run tools/build_base.py
run tools/add_controls.py
run tools/add_face.py
run tools/refine_motion.py
run tools/refine_face.py
run tools/build_hair.py
run tools/build_wardrobe.py
run tools/add_cloth.py
run tools/validate_fbx.py
run tools/validate_cloth.py
run tools/render_pose_qa.py
for category in hair outfits footwear accessories; do
 "$BLENDER" -b -t "$THREADS" --python tools/render_catalog.py -- "$category" > "qa/render-$category.log" 2>&1
done
python3 tools/validate_glb.py
python3 tools/make_manifest.py
if [[ -n "${THREE_DIR:-}" && -n "${CHROME_BIN:-}" ]]; then node tools/test_browser.mjs; fi
