# 3D Indo Char

A free-to-use Indonesian stylized 3D character library, authored from Indonesian character design sheets. Shared Blender sources, reusable rigs, interchangeable outfits, expressions, animations, and game/web-oriented GLB exports.

**Status: v0.1.0-dev / private pre-release.** The included JPG sheets are specifications, not existing 3D models. Assets are reconstructed procedurally in Blender: 54 GLB and 54 corresponding Blender files (5 bases, 14 hair, 19 outfits, 6 footwear and 10 accessory sets), plus 5 base FBX exports. Sixteen expressions, nine visemes, 11 motions and experimental secondary physics are included. Do not interpret the full reference catalogue as already implemented or production-certified. See [coverage](docs/COVERAGE.md) and [validation](docs/VALIDATION.md).

## Directory structure

- `source/sheets/`: original unmodified reference JPGs (80 files, 79 unique by SHA-256).
- `characters/base/`: common character skeleton and five skin-tone variants (.blend and .glb).
- `assets/`: modular hair, outfits, shoes, accessories and secondary-motion descriptions as developed.
- `rigs/`: naming, retargeting maps, and authoring controls.
- `animations/`: reserved for standalone clips; motions currently embedded in base files.
- `manifest.json`: machine-readable inventory and reference-to-asset links.
- `runtime/threejs/`: modular GLB assembly, expression/viseme and spring-chain code.
- `examples/`: working Remotion and HyperFrames examples.
- `previews/`: real Blender renders used for review.
- `tools/`: deterministic Blender builders and validators.
- `qa/`: source inventory, logs and verification artifacts.

## Use

Blender: open a `.blend` source and select IndoChar_Rig. GLB files contain skinned meshes, an armature, named actions and facial morph targets. Import with glTF 2.0-compatible loaders, e.g. Three.js GLTFLoader within Remotion or HyperFrames; Unity requires a glTF importer or appropriate FBX retarget workflow. Runtime cloth and spring simulations are not part of standard GLB; authoring modifiers or baked animation and documented runtime parameters are needed.

Rebuild base assets with Blender 5.3.1:

```sh
bash tools/build_all.sh
```

## Preview

![Outfit catalogue](qa/outfits-contact.jpg)

See the [validation matrix](docs/VALIDATION.md) for importer tests and current limitations. Unity and Unreal Editor validation is pending; no cross-engine physics parity is claimed.

## License and credit

[3D Indo Char Asset License v1.0](LICENSE). Free for personal use and commercial finished works containing original assets through ordinary use, with credit. Free redistributed derivatives retain the same license and credit. Commercial modifications, paid classes, and sale or paid bundling of reusable assets require prior written permission. No mandatory fee. This is a custom free-to-use/source-available asset license, not an OSI-approved open-source software license.

Credit: **3D Indo Char (by arkrwn)** — https://github.com/arkrwn/3d-indo-char

Permissions: **hubungi.aja@gmail.com**
