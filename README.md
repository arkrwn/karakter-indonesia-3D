# 3D Indo Char

A free-to-use Indonesian stylized 3D character library, authored from Indonesian character design sheets. Shared Blender sources, reusable rigs, interchangeable outfits, expressions, animations, and game/web-oriented GLB exports.

**V2 interactive development preview:** [Open 3D Indo Char Studio](https://indochar-studio.vastbeaver32.chatgpt.site) (public Cloudflare-hosted demo; this source repository remains private).

Built on the accepted multi-view V2 body-fit, the preview includes 106 design sheets, 13 regional traditions in male/female presentations, 37 full outfit designs, 15 hair designs, 331 interchangeable modules (332 GLBs including the base), 5 skin tones, 16 expressions, 9 visemes and 11 FK animation clips. Tops, bottoms, capes and accessories are individually selectable. [V2 documentation and verified limitations](catalog-v2/README.md). The earlier v0.1.0-dev data remains below for compatibility. The V2 generated meshes are procedural interpretations of the sheets, not photogrammetrically exact reconstructions or production-certified collision-free assets.

## Directory structure

- `source/sheets/`: original unmodified reference JPGs (106 files).
- `catalog-v2/`: accepted V2 rig, modular GLB catalogue, native Blender and FBX assets, interactive HTML studio, examples and QA.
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
