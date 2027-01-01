# 3D Indo Char V2 · Character Studio

**Live interactive preview:** https://indochar-studio.vastbeaver32.chatgpt.site

The web demo is public; the GitHub repository and original reference sheets remain private. The demo ships only the generated runtime GLBs, static web code and license.

## Coverage

- 106 original design sheets; 26 new regional male/female accessory references (sheet 56–81).
- 13 regional traditions: Lampung, Minangkabau, Bali, Jawa, Bugis/Makassar, Dayak, Papua, Maluku, NTT, Aceh, Banjar, Palembang, Betawi/Jakarta.
- 37 full outfit presets (26 regional, one calibrated Lampung pilot, 10 modern/heritage/hero), 37 upper, 37 lower, 2 cape, 27 headwear, 27 necklaces, 27 belts, 27 bracelets, 26 sashes, 33 footwear, 13 earrings, 13 decorative heritage props, 10 modern accessory modules and 15 hairstyles. Total 331 selectable GLBs + one base GLB.
- One approved stylized chibi base, differentiated by skin, hair and gender presentation/traditional designs. Five colors. This is not a separate anatomically male/female sculpt. The initial measured body silhouette score was 92.59% IoU across 8 views; this is not an accuracy score for outfits.
- 22 canonical Blender bones (21 GLB deform joints), 11 named motion actions, 16 expression presets and 9 named visemes; projected stylized open eye and mouth geometry was added while preserving the accepted neutral face. Spring chain metadata for selected long hair; low traditional bun clears the rear crown ring in the tested Lampung preset.

## Local interactive studio

```bash
cd catalog-v2/site
python3 -m http.server 8787
```

Open `http://localhost:8787`. Choose a preset, set skin tone, hair, accessories, clothing, expression and motion. Use independent top/bottom/cape overrides to mix garments. Export PNG snapshots or copy a configuration JSON. A browser supports only one chosen module in each main accessory slot; modern extras can be combined. The model buffers are lazy-loaded as selected; the static site is not a single embedded base64 file.

## Blender and portable assets

- `source/base-v2.blend`: accepted rigged base; all 11 actions and facial shape keys.
- `source/modules/<category>/*.blend`: 249 individually editable native modules; original Blender sources retain separate geometry.
- `site/models/`: 332 validated GLBs with one canonical bind pose. The 76 split garment GLBs and calibrated pilot components are derived exports of native source scenes.
- `source/base-v2.fbx` and `source/fbx/`: 250 FBX outputs including the base. Native source modules are exported individually. Split top/bottom and complete configurations can be exported with the assembly script.
- `source/new-references.json`: source sheet-to-region/gender map.

Assemble any preset or a copied Studio config in Blender (the source rig is shared; covered skin faces are removed on this assembled copy only):

```bash
blender -b --python catalog-v2/source/assemble_blender.py -- \
  --region lampung --role wanita --output /tmp/lampung.blend \
  --glb /tmp/lampung.glb --fbx /tmp/lampung.fbx

blender -b --python catalog-v2/source/assemble_blender.py -- \
  --config /path/to/studio-config.json --output /tmp/mixed.blend --glb /tmp/mixed.glb
```

Open the resulting Blender scene, select `IndoChar_Rig`, choose an action in the Action Editor and scrub/play. Source sections preserve their canonical skeleton; the assembly helper supports the basic facial presets named in code, while full 16-expression control lives in the web runtime. Native GLB/FBX export is optional.

## Engine integration

- **Three.js:** GLTFLoader + `site/character.mjs` (same-name bone remapping with identical inverse bind matrices), AnimationMixer, morph targets; use `setExpression`, `setViseme`, `SpringChains`. For deterministic shots reset mixer and secondary solver before sampling from frame zero.
- **Remotion / HyperFrames:** assemble an output GLB, then use `node catalog-v2/examples/prepare.mjs /path/to/assembled.glb`. Remotion renderer: `CHROME_BIN=/path/to/chromium node catalog-v2/examples/remotion/render.mjs`. HyperFrames: serve `catalog-v2/examples/hyperframes` using its existing local CLI; timeline samples the animation at deterministic time. See the original V1 integration examples for dependency installation.
- **Unity:** use the base/assembled FBX through the standard model importer (Generic rig is a safer first test than Humanoid for stylized proportions); alternatively import GLB with a compatible glTF importer. Keep the same rest transforms and bind matrices when attaching optional meshes; use named blend shapes for face controls. Do not infer cloth parity from exported rig weights.
- **Unreal:** import base/assembled FBX as Skeletal Mesh with animations and morph targets; import separate skinned modules against the same compatible Skeleton and attach them using the engine's modular character workflow. GLB is another option through a compatible glTF/interchange workflow. Check axis, scale, material and animation settings in the actual target engine. Both Unity and Unreal Editor execution **not verified** on this machine.

## Verification and limitations

See QA JSON and browser evidence in `qa/`. Automated GLB tests verify finite geometry, normalized skin weights and common inverse bind transforms, not all visual fit combinations. Browser test exercises all 26 regional male/female presets, modern/formal/hero, 11 named clips, cross-region selections, separate garments, expression/viseme changes, rear Siger and phone width. The site is publicly accessible, and live model SHA-256 matches the local validated asset.

The calibrated Lampung pilot was previously verified over 62 frames for finite poses and zero skirt-vs-trouser triangle intersections. Other garments are stylized procedural interpretations; some incompatible layer/pose combinations will clip, and all poses have not undergone per-triangle collision checks. No full fabric, feather, rigid-body or hair-parity simulation across engines. Cultural review and finer sculpt, motif, body deformation and fitting remain iterative. No claim of perfect reference or anthropological reconstruction.

## Rebuild

Run Blender 5.3.1 headless from repo root:
```bash
blender -b --python catalog-v2/source/build_base.py
blender -b --python catalog-v2/source/build_modules.py -- all
blender -b --python catalog-v2/source/build_modules.py -- refine
blender -b --python catalog-v2/source/optimize.py
blender -b --python catalog-v2/source/refine_face.py
blender -b --python catalog-v2/source/fit_hair.py
blender -b --python catalog-v2/source/split_clothes.py
blender -b --python catalog-v2/source/export_fbx.py
```
Regenerate `site/catalog.json` from each module JSON, then run `source/validate_catalog.py` with NumPy and `source/test_studio.mjs` with Chromium. Do not rebuild over an open edited Blender scene.

## License

[3D Indo Char Asset License v1.0](../LICENSE). Credit 3D Indo Char (by arkrwn); see the license for restrictions on commercial modifications, paid training, paid resale or asset bundling. Bundled Three.js retains its MIT notice. No original reference images are served by the public demo.
