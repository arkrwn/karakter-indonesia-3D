# Karakter Indonesia 3D

**A modular Indonesian 3D character library for animators, content creators, game developers, and web developers.** Create stylized chibi characters, choose traditional or modern clothes, combine accessories from different regions, customize expressions, and animate with a common compatible rig.

[![Studio](https://img.shields.io/badge/Studio-Try%20it%20live-196a54)](https://3dstudio.projects.rie.my.id)
[![Release](https://img.shields.io/github/v/release/arkrwn/karakter-indonesia-3D?include_prereleases&label=Release)](https://github.com/arkrwn/karakter-indonesia-3D/releases)
[![License](https://img.shields.io/badge/License-Custom%20Asset%20License-informational)](LICENSE)

**[Live Studio](https://3dstudio.projects.rie.my.id)** · **[Studio guide](https://3dstudio.projects.rie.my.id/guide.html)** · **[Download releases](https://github.com/arkrwn/karakter-indonesia-3D/releases)** · **[Reference sheet map](docs/SOURCE_MAP.md)** · **[Support](#support)** · **[Bahasa Indonesia](README.md)**

> Status: development preview. All models share a technically validated deformation rig. Shapes, patterns, garment fitting, cloth simulation, and cultural accuracy remain in development. The assets are free for the uses specified in the [LICENSE](LICENSE). This is a **source-available** project, not an OSI-approved open-source license.

![Studio: Lampung outfit mixed with NTT woven sandals](docs/images/studio-mix.png)

## Table of contents

- [Features and inventory](#features-and-inventory)
- [Render gallery](#render-gallery)
- [Try the Studio](#try-the-studio)
- [Download and use assets](#download-and-use-assets)
- [Repository structure](#repository-structure)
- [Integrations](#integrations)
- [Validation, limitations, and roadmap](#validation-limitations-and-roadmap)
- [Contribution, versioning and license](#contribution-versioning-and-license)
- [Support](#support)
- [Indonesian version](README.md)

## Features and inventory

| Category | Count / description |
|---|---|
| References | 106 design sheets; 105 unique by SHA-256 |
| Regions | 13, each with male and female presentations |
| Full outfits | 37, including traditional, modern, casual, formal and national hero styles |
| Tops / bottoms / capes | 37 / 37 / 2, independently interchangeable |
| Hair and skin tones | 15 hairstyles / 5 skin tones |
| Footwear | 33, including open sandals and regional slippers |
| Accessories | 27 headwear, 27 necklaces, 27 belts, 27 armlets, 26 sashes, 13 earrings, 13 decorative cultural props, 10 additional modern accessories |
| Expressions and visemes | 16 facial presets, 9 mouth shapes |
| Motion | 11 FK clips, including walking, running, jumping, sitting and waving |
| Rig | 22 source bones; 21 GLB deform joints |
| Formats | 332 GLBs (1 base + 331 modules), 250 FBXs, 249 modular Blender sources + base |
| Studio | WebGL/Three.js, independent module swapping, orbit, zoom, timeline scrubbing, PNG and JSON export |

Regions: Lampung, Minangkabau, Bali, Java, Bugis/Makassar, Dayak, Papua, Maluku, NTT, Aceh, Banjar, Palembang, and Betawi/Jakarta. Both male and female presentations use the same approved chibi base, differentiated by garment silhouettes and accessories rather than distinct body anatomy. Clothing is a stylized 3D interpretation of the reference art, not comprehensive ethnographic documentation.

## Render gallery

**Male — 13 regional presets**

![Male gallery from 13 regions](docs/images/gallery-pria.jpg)

**Female — 13 regional presets**

![Female gallery from 13 regions](docs/images/gallery-wanita.jpg)

**Casual, formal, and national hero clothing**

![Three contemporary and hero outfits](docs/images/modern-hero.jpg)

**16 facial expressions**

![16 facial expressions rendered in Studio](docs/images/expressions.jpg)

**Mix-and-match and fitting**

| Cross-region garment mix | Rear view of Siger |
|---|---|
| ![Formal top with traditional bottom and cape](docs/images/clothing-mix.png) | ![Rear view of Siger headband](docs/images/siger-rear.png) |

**Underarm fitting audit (continuous skin, no body-face removal):**

![Lampung underarm fitting from below](docs/images/fit-underarm.png)

[37 outfits from below in rest pose](docs/images/fitting-rest.jpg) · [37 running outfits from the side](docs/images/fitting-motion.jpg). Both are stress tests retaining a fixed accessory set while changing outfits, rather than complete regional costume presets. All examples are actual renders, not graphical mockups.

## Try the Studio

1. Open [Studio](https://3dstudio.projects.rie.my.id) in a WebGL-capable browser.
2. Choose **Preset lengkap** (full preset), select a region and presentation, then click **Pakai preset** (apply preset). Changing the dropdown alone does not reset the character.
3. Switch to **Mix & match**. Search for a component, e.g. `NTT`, and select NTT footwear without replacing the current Lampung outfit.
4. Choose a full outfit or override tops, bottoms and capes independently. Select hair and accessories by category.
5. In **Performance**, choose an expression, then optionally a viseme for mouth shape. Choosing a new expression clears the previous viseme override.
6. Choose motion, speed, playback and timeline position. Use **Rest pose** to inspect fit, including front, back, side and 360° views.
7. Click **Simpan PNG** to save a snapshot or **Salin JSON** to copy the configuration for Blender assembly.

Studio loads selected GLBs on demand rather than loading every asset into GPU memory at once. On mobile, drag/pinch and scroll the controls. Refresh the page if a cached version is displayed.

![Mobile Studio](docs/images/studio-mobile.png)

## Download and use assets

Open [GitHub Releases](https://github.com/arkrwn/karakter-indonesia-3D/releases) and choose the Studio package for HTML and GLBs or the native asset package for Blender and FBX. GitHub's source ZIP contains code and documentation for the selected tag.

To access all references and develop locally:

```bash
git clone https://github.com/arkrwn/karakter-indonesia-3D.git
cd karakter-indonesia-3D
python3 -m http.server 8787 --directory studio
```

Open `http://localhost:8787`. The static Studio does not require npm. Serve the directory through an HTTP server instead of opening `index.html` with file://, because module and GLB loading require an HTTP origin.

**Key files:**

- `studio/models/base.glb` — base with skeleton, morph targets and actions.
- `studio/models/outfits/` — full outfits; `upper/`, `lower/` and `cape/` for separate layers.
- `studio/models/hair/`, `headwear/`, `footwear/` and other accessory categories — modules attached to the shared skeleton.
- `assets/blender/base.blend` — editable native base rig. `assets/blender/modules/` contains editable native modules.
- `assets/fbx/base.fbx` and `assets/fbx/<category>/` — exchange assets for engine pipelines.
- `studio/catalog.json` — identifiers, categories, references, paths, body coverage and other metadata. Do not guess filenames.

## Repository structure

```text
karakter-indonesia-3D/
├── assets/
│   ├── authoring/            # accepted reference-fit base + Lampung pilot sources
│   ├── blender/
│   │   ├── base.blend        # base, rig, facial shape keys, motion
│   │   └── modules/         # editable files per category
│   └── fbx/                 # base and modules in exchange format
├── studio/
│   ├── index.html           # interactive web application
│   ├── studio.mjs           # UI controls, module loading/swapping, scene
│   ├── character.mjs        # assembly runtime, expressions, spring
│   ├── catalog.json         # manifest of selectable modules
│   ├── models/             # canonical GLBs, no version duplication
│   └── vendor/             # Three.js and license notices
├── references/
│   ├── sheets/             # 106 original design sheets
│   └── regional-accessories.json
├── runtime/threejs/         # shared Studio runtime entry point
├── tools/                  # build, refine, export, assemble
│   └── lib/                # geometry and motion authoring helpers
├── tests/                  # browser + validasi GLB
│   └── results/            # readable validation results
├── examples/
│   ├── sample/             # assembled character example
│   ├── remotion/           # deterministic timeline rendering
│   └── hyperframes/        # GSAP timeline example
├── docs/
│   ├── SOURCE_MAP.md       # reference sheet mapping
│   └── images/            # documentation screenshots
├── manifest.json
├── LICENSE
├── README.md
└── README-EN.md
```

There are no historical version folders or experiment directories on the active branch. Earlier snapshots remain available in Git history and releases. Release packages are built from the active structure instead of duplicated version directories.

## Integrations

### Blender

Open `assets/blender/base.blend` in Blender 5.3.1 or a compatible version. Select the `IndoChar_Rig` armature and use the Action Editor to choose a clip. To create a single assembled file, use the provided helper:

```bash
blender -b --python tools/assemble_blender.py -- \
  --region lampung --role wanita --output /tmp/lampung.blend \
  --glb /tmp/lampung.glb --fbx /tmp/lampung.fbx
```

For a custom Studio combination, save the copied JSON to a file such as `config.json`:

```bash
blender -b --python tools/assemble_blender.py -- \
  --config config.json --output /tmp/character.blend \
  --glb /tmp/character.glb --fbx /tmp/character.fbx
```

The helper transfers meshes to the shared armature and fits continuous skin beneath the clothing on the assembled copy without removing body faces or overwriting the source base. The native rig has 22 bones and the clips are Blender Actions. If you modify the rest pose or bone names, regenerate the corresponding bind matrices and module weights. Do not combine incompatible skeletons.

### Three.js

Use GLTFLoader, a single base skeleton and modules with compatible inverse bind matrices. The supplied runtime supports shared-skeleton attachment, facial morphs and animation:

```js
import * as THREE from 'three';
import {loadGLB, attachModule, setExpression, setViseme} from './runtime/threejs/character.mjs';

const base = await loadGLB('/models/base.glb');
const outfit = await loadGLB('/models/outfits/lampung-wanita.glb');
const footwear = await loadGLB('/models/footwear/ntt-wanita-footwear.glb');

attachModule(base.scene, outfit.scene);
attachModule(base.scene, footwear.scene);
scene.add(base.scene);

// Use catalog coverage to set skin_region_* mesh visibility;
// Studio handles this when attaching modules.
setExpression(base.scene, 'happy');
setViseme(base.scene, 'A');

const mixer = new THREE.AnimationMixer(base.scene);
mixer.clipAction(THREE.AnimationClip.findByName(base.animations, 'Run_In_Place')).play();
// Update the mixer with delta time in the render loop.
```

Use `studio/catalog.json` as the source of metadata rather than hardcoded asset URLs in production. `attachModule` requires the base to be in rest pose. When swapping during animation, save the clip time, return to rest pose, attach the meshes, then seek back to the saved time. See the implementation in `studio/studio.mjs`.

### Remotion

Install the dependencies declared in the project. The static Studio itself does not need npm; Remotion requires additional dependencies in `package.json`.

```bash
npm install
npm --prefix examples/hyperframes install
node examples/prepare.mjs examples/sample/lampung-wanita.glb
CHROME_BIN=/path/to/chromium node examples/remotion/render.mjs
```

The example uses `useCurrentFrame()` and `AnimationMixer.setTime(frame / fps)` for deterministic timeline sampling. Replace the sample GLB with your assembled Blender character. Choose motion by clip name and render each frame without a real-time timer.

### HyperFrames

```bash
npm --prefix examples/hyperframes install
node examples/prepare.mjs examples/sample/lampung-wanita.glb
cd examples/hyperframes
npx hyperframes lint
npx hyperframes check --snapshots
```

This example uses a GSAP timeline to control the GLB animation time. See `index.html` for canvas, composition ID and duration. The sample render does not contain audio.

### Unity

Import an assembled FBX as a model with a skeletal rig. Start with **Generic** for chibi characters, then configure a Humanoid avatar only if needed. Base FBX files include baked actions; FBX modules share canonical bone names. When attaching separate modules, check the **SkinnedMeshRenderer**, bone mapping, root bone, rest pose and skin weights. Use a compatible glTF importer if preferred, and test blend shapes, scale and texturing.

### Unreal Engine

Import an assembled FBX as a **Skeletal Mesh**, enabling the appropriate animation and morph target import options. For modular characters, connect clothing to the same skeleton using the skeletal mesh workflow for your Unreal version. Check scale, axes, normals, materials and skeleton duplication. Use a compatible glTF/Interchange importer if necessary.

**Note:** FBX roundtrips were tested in Blender. Unity and Unreal editors were not available in the test environment; actual engine interoperability remains unverified. GLB does not carry Blender cloth solvers or engine-native physics.

## Validation, limitations, and roadmap

| Test | Result |
|---|---|
| GLB | 332 files: finite geometry, normalized skin weights, inverse binds match canonical skeleton |
| Browser | 29 desktop/mobile presets; 37 outfits in rest/run/jump; all 331 modules mounted |
| Pairwise audit | 47,286 compatible slot combinations checked geometrically in rest pose; 14,440 pairs exhibited potentially intentional surface contact; visual inspection still required |
| UX regression | 63 checks, including 33 cross-set footwear choices, 16 expressions, 9 visemes, rapid selections and motion-time preservation |
| Blender | Real assembly and representative FBX roundtrip |
| Remotion | 5 sample rendered frames |
| HyperFrames | Check + 5 sample snapshots, without audio |
| Unity/Unreal | Not tested in editors |

Technical results: [browser fitting](tests/results/fitting-browser.json), [skin continuity](tests/results/skin-continuity.json), [pairwise audit](tests/results/pairwise-fit.json), [skin fitting](tests/results/skin-fit.json), [geometry](tests/results/catalog-geometry.json), [browser](tests/results/browser.json), [regression](tests/results/release-regression.json), [FBX](tests/results/fbx-roundtrip.json).

**Current limitations:** Garments and patterns remain stylized procedural interpretations. Slot compatibility is not a guarantee against intersections in every pose. Large hairstyles, certain crowns, capes with bags and cloth variations may intersect. Full cross-engine cloth physics is unavailable. This project uses one chibi base with male and female clothing presentations. The pilot Siger has a closed rear band, and the low bun provides clearance. The initial multi-view base-fit benchmark of 92.59% IoU measures silhouette overlap, not the precision of every garment.

Roadmap: refine regional details based on visual feedback, improve joint deformation and automatic fitting/collision, improve cultural materials, and add Unity/Unreal validation. File an [issue](https://github.com/arkrwn/karakter-indonesia-3D/issues) with affected module IDs, expression/viseme, pose and screenshot.

## Contribution, versioning and license

Use a new branch. Check `references/` and the manifest before adding modules, preserve canonical skeleton naming, add regression tests, run validation and include actual-render screenshots. Do not commit caches, Chromium profiles or duplicated historical versions.

```bash
python3 tests/validate_catalog.py            # requires NumPy
CHROME_BIN=/path/to/chromium npm run test:regression
CHROME_BIN=/path/to/chromium npm run test:studio
```

Versioning uses tags and [GitHub Releases](https://github.com/arkrwn/karakter-indonesia-3D/releases). Release packages contain the tag-specific assets and runtime; the main branch retains one structure. Preview releases do not guarantee every combination is production-ready.

**License:** [Karakter Indonesia 3D Asset License v1.0](LICENSE). This is a source-available project with a custom asset license, not an OSI-approved open-source license. Personal use and finished commercial works using unmodified assets in accordance with the license are permitted with attribution. Commercial modifications, paid courses/workshops, resale or paid bundling of reusable assets require written permission. No mandatory license fee applies. Consult the complete license text; third-party components such as Three.js retain their own licenses.

**Credit:** Karakter Indonesia 3D (by arkrwn) — https://github.com/arkrwn/karakter-indonesia-3D  
**Contact and permissions:** hubungi.aja@gmail.com

## Support

If you find this project helpful and/or would like to support it, you can do so through:

<a href="https://trakteer.id/arkrwn/tip"><img src=".github/assets/trakteer-support.png" alt="Support on Trakteer" width="148" height="40"></a>
<a href="https://sociabuzz.com/arkrwn/give"><img src=".github/assets/sociabuzz-support.png" alt="Support on SociaBuzz" width="148" height="40"></a>
