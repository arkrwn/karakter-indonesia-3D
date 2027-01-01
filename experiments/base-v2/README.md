# Base V2: reference-fit benchmark (2 Jan 2027 WIB)

Selected candidate: `sawo-matang-bodyfit-reference.glb` and `sawo-matang-base-v2-preview.blend`. Open the latter in Blender. Original base/rig/packs remain unchanged. Sculpt candidate only, not a release.

Based directly on eight user-provided views. Front/back and side measured cross sections separate head, ears, torso, arms, legs and feet. Neutral facial features are separate traced geometry. Mean silhouette IoU: 92.6%, front 97.2%, back 97.0%, sides 94.7% and 96.0%. Body is one watertight, consistently wound component. Remaining: diagonal alignment, surface/material detail, retopology, facial expressions, rigging and garments.

Rebuild (from this folder): run `prepare_views.py`, `bodyfit_hull.py`, then `clean_bodyfit_reference.py` using Python with numpy, scipy, scikit-image, Pillow and trimesh. The raw hull is regenerated, not stored. Run `bodyfit-reference-evaluate.mjs` from repository root with THREE_DIR and CHROME_BIN set. See benchmark-summary.json for rejected models and scores.
