# Validation evidence

Development snapshot, 2 January 2027 WIB. These checks are structural and smoke tests, not production certification.

- [GLB validator](../qa/glb-validation.json): 54 assets, finite vertex coordinates, valid joints, normalized skin weights; five base files contain 11 animations and facial morph targets.
- [Three.js import](../qa/threejs-validation.json): 54/54 files, assembled hair + outfit + base, wave and laugh, two secondary chains; [screenshot](../previews/threejs-assembly.png).
- [FBX reimport in Blender](../qa/fbx-validation.json): five bases, armature, skinned meshes, morphs and actions. This does **not** constitute Unity Editor validation.
- [Rig control smoke tests](../qa/rig-controls.json): 20 IK endpoint samples, tolerance 0.03 m.
- [Motion endpoints](../qa/motion-validation.json) and [pose samples](../qa/pose-samples.json): 11 sample poses; finite geometry. Lie_Down is still above the floor in the tested pose.
- [Cloth setup](../qa/cloth-setup.json): 13 outfits. [Numerical cloth smoke test](../qa/cloth-validation.json): three outfit samples for 12 frames; no claim of complete collision or runtime physics.
- Remotion: rendered frames 0, 11, 23 and 40 (neutral, A, O, neutral). HyperFrames: lint 0 errors/warnings and four exact-time [snapshots](../previews/hyperframes-mouth/contact-sheet.jpg) at 0, 0.35, 0.75 and 1.4 s. The fixture uses explicit runtime morph weights and a Wave_Right movement clip; it is not speech recognition or audio-derived lip-sync. Six Three.js mouth isolation samples including out-of-order seeks pass (four mouth meshes, zero unexpected active weights).
- [Outfit contact sheet](../qa/outfits-contact.jpg), [hair](../qa/hair-contact.jpg), [footwear](../qa/footwear-contact.jpg), [accessories](../qa/accessories-contact.jpg), [expressions](../qa/expressions-contact.jpg), [motions](../qa/motions-contact.jpg) provide visual review material. Stylized approximations require outfit-specific detailing and cultural review.

## Reproduce

Use Blender 5.3.1 and Python 3: `bash tools/build_all.sh`. The script rebuilds files in place. Set `THREE_DIR` to the package folder containing Three.js build and examples modules and `CHROME_BIN` to a Chromium-compatible executable for the browser smoke test.

For Remotion, install the root package dependencies, then run `npm run test:remotion` (set CHROME_BIN if necessary).
For HyperFrames, enter `examples/hyperframes`, run `npm ci`, `npm run prepare-assets`, then `npm run lint`. The example contains a timeline and local GLB loader.
For Unity, import a base FBX, set Animation Type to Humanoid, configure the avatar using [mapping](../rigs/unity-humanoid-map.json), and verify avatar validity and each animation inside Unity before use. GLB modules need a glTF importer or conversion and matching skeleton; Blender physics does not travel with either format.

For Unreal Engine, the base FBX files are candidate skeletal mesh imports. Verify skeleton mapping, morph targets, animation import, materials and cloth in the target Unreal Editor version; Unreal compatibility is not yet certified.
