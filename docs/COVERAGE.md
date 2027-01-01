# Reference coverage and release gates

Development snapshot v0.1.0-dev, 2 January 2027 WIB. The source map indexes all 80 sheets (79 unique). These are procedural interpretations, not exact replicas.

| Category | Included | Remaining release gate |
|---|---|---|
| Base | 5 skin variants, native Blender / GLB / FBX | Visual detail, deformation and topology polish |
| Hair | 14 modular styles, native Blender / GLB | Fit, every secondary-motion chain and hair/headwear combination |
| Wardrobe | 19 outfit sets, native Blender / GLB | Individual garment separation, cultural detail and moving-pose clipping |
| Footwear | 6 modular sets (5 reference styles + sandal) | Shoe swaps and foot-roll rehearsals |
| Accessories | 10 modular sets | Every depicted item, prop interaction and secondary-motion fit |
| Face | 16 composite expression presets, 9 visemes, 80 morph targets per base | Articulation and expressive-mouth/eye polish |
| Motion | 10 reference motions plus Idle, exported actions | Continuous contact, hold/landing poses, squash/stretch and shot polish |
| Rig | 32 Blender bones including tested IK controls; deform skeleton exported | Full FK/IK switching, joint limits, floor contact, all poses and accessory combinations |
| Physics | Pinned Blender cloth on 13 outfits; Three.js fixed-step hair chain example | Long-duration, full wardrobe collision and parity across engines |
| Runtime | Three.js import/assembly, Remotion stills, HyperFrames snapshots, FBX roundtrip | Unity and Unreal Editor skeleton/animation/physics verification; broader engine testing |

No production-complete or public release claim until the remaining gates are closed. See [validation](VALIDATION.md) and [source mapping](SOURCE_MAP.md).
