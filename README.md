# Karakter Indonesia 3D

**Pustaka karakter 3D Indonesia yang modular untuk animator, kreator konten, developer game, dan pengembang web.** Buat karakter bergaya chibi, pilih pakaian adat atau modern, ganti aksesori lintas daerah, ekspresikan wajah, dan animasikan dengan satu rig yang kompatibel.

[![Studio](https://img.shields.io/badge/Studio-Coba%20langsung-196a54)](https://3dstudio.projects.rie.my.id)
[![Release](https://img.shields.io/github/v/release/arkrwn/karakter-indonesia-3D?include_prereleases&label=Release)](https://github.com/arkrwn/karakter-indonesia-3D/releases)
[![License](https://img.shields.io/badge/License-Custom%20Asset%20License-informational)](LICENSE)

**[Buka Studio interaktif](https://3dstudio.projects.rie.my.id)** · **[Panduan dalam Studio](https://3dstudio.projects.rie.my.id/guide.html)** · **[Unduh release](https://github.com/arkrwn/karakter-indonesia-3D/releases)** · **[Pemetaan referensi](docs/SOURCE_MAP.md)** · **[English below](#english)**

> Status: development preview. Seluruh model berbagi rig deform yang telah divalidasi secara teknis. Bentuk, motif, fitting, simulasi kain, dan ketepatan budaya masih dalam pengembangan. Lisensi asset gratis untuk penggunaan yang dijelaskan di [LICENSE](LICENSE); ini adalah proyek **source-available**, bukan lisensi open-source yang disetujui OSI.

![Studio: pakaian Lampung dan sandal tenun ikat NTT dalam satu karakter](docs/images/studio-mix.png)

## Bahasa Indonesia

### Daftar isi

- [Fitur dan inventaris](#fitur-dan-inventaris)
- [Galeri hasil render](#galeri-hasil-render)
- [Cara mencoba Studio](#cara-mencoba-studio)
- [Unduh dan gunakan asset](#unduh-dan-gunakan-asset)
- [Struktur repository](#struktur-repository)
- [Integrasi Blender, Three.js, Remotion, HyperFrames, Unity, Unreal](#integrasi)
- [Validasi, batasan, dan rencana pengembangan](#validasi-batasan-dan-rencana-pengembangan)
- [Kontribusi, versioning dan lisensi](#kontribusi-versioning-dan-lisensi)

### Fitur dan inventaris

| Kategori | Jumlah / keterangan |
|---|---|
| Referensi | 106 sheet, 105 unik berdasarkan SHA-256 |
| Daerah | 13, masing-masing presentasi pria dan wanita |
| Outfit lengkap | 37, adat, modern, kasual, formal dan pahlawan |
| Atasan / bawahan / jubah | 37 / 37 / 2, dapat digabung independen |
| Rambut dan warna kulit | 15 model rambut / 5 warna kulit |
| Alas kaki | 33, termasuk sandal terbuka dan selop regional |
| Aksesori | 27 kepala, 27 kalung, 27 sabuk, 27 gelang, 26 selendang, 13 anting, 13 properti budaya dekoratif, 10 tambahan modern |
| Ekspresi dan viseme | 16 preset wajah, 9 bentuk mulut |
| Gerakan | 11 clip FK, termasuk berjalan, lari, lompat, duduk dan melambaikan tangan |
| Rig | 22 tulang sumber; 21 joint deform GLB |
| Format | 332 GLB (1 base + 331 modul), 250 FBX, 249 sumber Blender modular + base |
| Studio | WebGL/Three.js, penggantian modul independen, orbit, zoom, scrub timeline, PNG dan konfigurasi JSON |

Daerah: Lampung, Minangkabau, Bali, Jawa, Bugis/Makassar, Dayak, Papua, Maluku, NTT, Aceh, Banjar, Palembang, dan Betawi/Jakarta. Presentasi pria/wanita menggunakan satu base chibi yang disetujui, dengan siluet pakaian dan aksesori yang berbeda; bukan dua anatomi badan yang terpisah. Pakaian adalah interpretasi 3D stylized dari referensi, bukan dokumentasi etnografi lengkap.

### Galeri hasil render

**Pria — 13 preset regional**

![Galeri pria dari 13 daerah](docs/images/gallery-pria.jpg)

**Wanita — 13 preset regional**

![Galeri wanita dari 13 daerah](docs/images/gallery-wanita.jpg)

**Kasual, formal dan pahlawan**

![Tiga gaya pakaian modern dan pahlawan](docs/images/modern-hero.jpg)

**16 ekspresi wajah**

![Perbandingan 16 ekspresi yang dirender di studio](docs/images/expressions.jpg)

**Kombinasi dan fitting**

| Mix outfit lintas daerah | Siger dari belakang |
|---|---|
| ![Atasan formal dengan bawahan adat dan jubah](docs/images/clothing-mix.png) | ![Gelang kepala Siger ditampilkan dari belakang](docs/images/siger-rear.png) |

**Audit fitting lengan dan ketiak (kulit kontinu, tanpa pemotongan face):**

![Fitting lengan Lampung dari sudut bawah, badan dan tangan terhubung](docs/images/fit-underarm.png)

[37 outfit dari sudut bawah / rest pose](docs/images/fitting-rest.jpg) · [37 outfit saat lari, sudut samping](docs/images/fitting-motion.jpg). Keduanya adalah stress test dengan satu set aksesori yang sengaja dipertahankan saat outfit diganti, bukan pakaian adat lengkap per daerah.

Semua contoh di atas diambil dari render aktual, bukan mockup grafis.

### Cara mencoba Studio

1. Buka [studio](https://3dstudio.projects.rie.my.id) pada browser yang mendukung WebGL.
2. Pilih tab **Preset lengkap**, pilih daerah dan presentasi, kemudian klik **Pakai preset**. Mengganti pilihan dropdown saja tidak mereset karakter.
3. Pindah ke tab **Mix & match**. Gunakan pencarian komponen, misalnya ketik `NTT`, lalu pilih alas kaki NTT. Pakaian Lampung yang sedang dipakai tetap terpasang.
4. Pilih outfit dasar atau override atasan, bawahan dan jubah. Pakaian lainnya tidak diubah. Rambut dan aksesori dipilih per kategori.
5. Pada panel **Performance**, pilih ekspresi wajah, kemudian viseme jika perlu mengganti bentuk mulut. Memilih ekspresi baru menghapus override viseme sebelumnya, bukan mengunci wajah.
6. Atur gerakan, kecepatan, play/pause, dan timeline. Gunakan **Rest pose** untuk memeriksa fit; lihat depan, belakang, samping dan 360°.
7. Klik **Simpan PNG** untuk snapshot atau **Salin JSON** untuk menyimpan pilihan karakter dan membuat asset gabungan di Blender.

Studio memakai GLB yang diambil berdasarkan pilihan; tidak memuat seluruh asset ke GPU sekaligus. Pada perangkat mobile gunakan drag/pinch dan scroll panel. Jika browser memuat versi lama, refresh halaman atau lakukan hard refresh.

![Tampilan mobile](docs/images/studio-mobile.png)

### Unduh dan gunakan asset

**Cara termudah:** buka [GitHub Releases](https://github.com/arkrwn/karakter-indonesia-3D/releases), pilih release yang diperlukan, lalu unduh paket Studio untuk HTML + model GLB, atau paket asset native untuk Blender dan FBX. Source ZIP dari GitHub memuat kode dan dokumentasi pada tag yang sama.

Untuk pengembangan atau akses semua referensi:

```bash
git clone https://github.com/arkrwn/karakter-indonesia-3D.git
cd karakter-indonesia-3D
python3 -m http.server 8787 --directory studio
```

Buka `http://localhost:8787`. Tidak membutuhkan npm untuk menjalankan Studio statis. Gunakan HTTP server, bukan membuka `index.html` langsung dengan file:// karena loader module dan GLB membutuhkan origin HTTP.

**File utama:**

- `studio/models/base.glb` — base dengan skeleton, morph target, dan action.
- `studio/models/outfits/` — outfit lengkap; `upper/`, `lower/`, dan `cape/` untuk bagian terpisah.
- `studio/models/hair/`, `headwear/`, `footwear/` dan folder aksesori lain — modul yang dipasang pada skeleton bersama.
- `assets/blender/base.blend` — file native rig utama. `assets/blender/modules/` adalah modul native editable.
- `assets/fbx/base.fbx` dan `assets/fbx/<kategori>/` — format exchange untuk pipeline engine.
- `studio/catalog.json` — daftar ID, kategori, referensi, path, bagian badan yang tertutup dan metadata lainnya; jangan menebak nama file.

### Struktur repository

```text
karakter-indonesia-3D/
├── assets/
│   ├── authoring/            # base referensi yang diterima + sumber pilot Lampung
│   ├── blender/
│   │   ├── base.blend        # base, rig, facial shape key, gerakan
│   │   └── modules/         # file editable per kategori
│   └── fbx/                 # base dan modul format exchange
├── studio/
│   ├── index.html           # aplikasi web interaktif
│   ├── studio.mjs           # kontrol UI, load/swap modul, scene
│   ├── character.mjs        # runtime perakitan, wajah, spring
│   ├── catalog.json         # manifest semua modul yang bisa dipilih
│   ├── models/             # GLB kanonik, tanpa duplikasi antarversi
│   └── vendor/             # Three.js dan notice lisensi
├── references/
│   ├── sheets/             # 106 sheet desain asli
│   └── regional-accessories.json
├── runtime/threejs/         # entry point runtime yang sama dengan Studio
├── tools/                  # build, refine, export, assemble
│   └── lib/                # helper geometri dan motion authoring
├── tests/                  # browser + validasi GLB
│   └── results/            # hasil validasi yang dapat dibaca
├── examples/
│   ├── sample/             # contoh karakter gabungan nyata
│   ├── remotion/           # render timeline deterministic
│   └── hyperframes/        # contoh GSAP timeline
├── docs/
│   ├── SOURCE_MAP.md       # pemetaan sheet
│   └── images/            # screenshot terbaru untuk dokumentasi
├── manifest.json
├── LICENSE
└── README.md
```

Tidak ada folder versi lama atau eksperimen pada branch aktif. Snapshot sebelumnya tetap bisa ditemukan melalui Git history/release. Paket release dibangun dari struktur aktif, bukan folder `v1/`, `v2/`, dan seterusnya.

### Integrasi

#### Blender

Buka `assets/blender/base.blend` di Blender 5.3.1 atau versi yang dapat membaca file tersebut. Pilih armature `IndoChar_Rig` dan gunakan Action Editor untuk memilih clip. Untuk mendapatkan satu file yang sudah terakit, pakai helper berikut:

```bash
blender -b --python tools/assemble_blender.py -- \
  --region lampung --role wanita --output /tmp/lampung.blend \
  --glb /tmp/lampung.glb --fbx /tmp/lampung.fbx
```

Untuk kombinasi pilihan dari Studio, simpan hasil Salin JSON ke sebuah file, misalnya `config.json`.

```bash
blender -b --python tools/assemble_blender.py -- \
  --config config.json --output /tmp/karakter.blend \
  --glb /tmp/karakter.glb --fbx /tmp/karakter.fbx
```

Helper memindahkan mesh ke armature bersama dan melakukan fitting kulit kontinu di bawah pakaian pada salinan terakit tanpa menghapus face tubuh. Sumber base tidak ditimpa. Rig native memakai 22 tulang dan clip tersimpan sebagai Blender Action. Jika mengubah rest pose atau nama tulang, regenerasi bind matrix dan weight modul terkait; jangan menggabungkan skeleton yang tidak kompatibel.

#### Three.js

Gunakan `GLTFLoader` dari Three.js, satu skeleton base dan modul yang memiliki inverse bind matrix konsisten. Contoh menggunakan modul runtime yang disediakan:

```js
import * as THREE from 'three';
import {loadGLB, attachModule, setExpression, setViseme} from './runtime/threejs/character.mjs';

const base = await loadGLB('/models/base.glb');
const outfit = await loadGLB('/models/outfits/lampung-wanita.glb');
const footwear = await loadGLB('/models/footwear/ntt-wanita-footwear.glb');

attachModule(base.scene, outfit.scene);
attachModule(base.scene, footwear.scene);
scene.add(base.scene);

// Gunakan coverage pada katalog untuk visibility mesh skin_region_*;
// Studio melakukan langkah tersebut saat memasang modul.
setExpression(base.scene, 'happy');
setViseme(base.scene, 'A');

const mixer = new THREE.AnimationMixer(base.scene);
mixer.clipAction(THREE.AnimationClip.findByName(base.animations, 'Run_In_Place')).play();
// Update mixer dengan delta time pada loop render.
```

Gunakan `studio/catalog.json` sebagai sumber metadata, bukan URL hardcoded pada aplikasi produksi. Runtime `attachModule` memerlukan base dalam rest pose. Untuk penggantian saat animasi berlangsung, simpan waktu clip, kembalikan ke rest pose, pasang mesh, lalu seek ke waktu semula. Lihat implementasi aktual `studio/studio.mjs`.

#### Remotion

Instal dependensi proyek menggunakan npm. Paket Studio sendiri tidak memerlukan npm; Remotion membutuhkan dependensi tambahan yang dideklarasikan di `package.json`.

```bash
npm install
npm --prefix examples/hyperframes install
node examples/prepare.mjs examples/sample/lampung-wanita.glb
CHROME_BIN=/path/to/chromium node examples/remotion/render.mjs
```

Contoh memakai `useCurrentFrame()`, `AnimationMixer.setTime(frame / fps)`, dan timeframe deterministic. Anda dapat mengganti GLB sample dengan hasil kombinasi Blender. Motion dapat dipilih berdasarkan nama clip dan render per frame tanpa timer realtime.

#### HyperFrames

```bash
npm --prefix examples/hyperframes install
node examples/prepare.mjs examples/sample/lampung-wanita.glb
cd examples/hyperframes
npx hyperframes lint
npx hyperframes check --snapshots
```

Contoh memakai timeline GSAP yang mengatur waktu animasi GLB. Gunakan `index.html` untuk memahami canvas, composition ID, dan durasi. Render sample tidak memuat audio.

#### Unity

Impor FBX gabungan sebagai Model/Skeletal rig. Untuk chibi, mulai dengan opsi **Generic**, kemudian atur ulang avatar Humanoid hanya jika diperlukan. FBX base memuat tindakan/animasi ter-bake, dan modul FBX memakai nama tulang yang konsisten. Jika ingin memasang beberapa modul, perhatikan **SkinnedMeshRenderer**, mapping tulang, root bone, rest pose dan skin weight; untuk alternatif GLB gunakan importer glTF yang kompatibel. Uji blend shape, scale dan texturing di proyek Anda.

#### Unreal Engine

Impor FBX gabungan sebagai **Skeletal Mesh**; aktifkan import animation/morph target yang sesuai. Untuk modular Character, hubungkan pakaian ke Skeleton yang sama menggunakan workflow modul skeletal mesh pada versi Unreal Anda. Pastikan skala, axis, normal, material dan tidak ada duplikasi skeleton. Gunakan GLB melalui importer glTF/Interchange yang sesuai bila diperlukan.

**Catatan:** format FBX telah diuji roundtrip di Blender. Editor Unity dan Unreal tidak tersedia pada lingkungan pengujian, sehingga integrasi aktual kedua engine masih perlu diverifikasi. GLB tidak menyimpan solver kain Blender atau physics engine-native.

### Validasi, batasan, dan rencana pengembangan

| Pengujian | Status |
|---|---|
| GLB | 332 file: geometry finite, skin weight normal, inverse bind sesuai skeleton kanonik |
| Browser | 29 preset desktop/mobile; 37 outfit pada rest/run/jump; seluruh 331 modul berhasil dipasang |
| Audit pasangan | 47.286 pasangan slot kompatibel diperiksa secara geometris pada rest pose; 14.440 pasangan memiliki kontak permukaan yang mungkin disengaja; cek visual tetap diperlukan. |
| Regresi UX | 63 pemeriksaan, termasuk 33 alas kaki lintas set, 16 ekspresi, 9 viseme, pilihan cepat dan waktu motion tetap |
| Blender | Assembly nyata dan roundtrip FBX representatif |
| Remotion | 5 frame render sample |
| HyperFrames | Check + 5 snapshot sample, tanpa audio |
| Unity/Unreal | Belum dijalankan di editor |

Hasil teknis: [audit fitting browser](tests/results/fitting-browser.json), [kontinuitas kulit](tests/results/skin-continuity.json), [audit pasangan](tests/results/pairwise-fit.json), [perbaikan skin mask](tests/results/skin-fit.json), [geometry](tests/results/catalog-geometry.json), [browser](tests/results/browser.json), [regression](tests/results/release-regression.json), [FBX](tests/results/fbx-roundtrip.json).

**Batasan saat ini:** pakaian dan motif masih interpretasi prosedural; kompatibilitas jenis slot bukan jaminan bebas interseksi pada semua pose. Rambut besar dan mahkota tertentu, jubah dengan tas, serta variasi kain dapat saling bersinggungan. Tidak ada simulasi kain penuh lintas-engine. Project memakai satu base chibi dan presentasi pakaian pria/wanita. Siger pilot mempunyai gelang belakang tertutup; sanggul rendah memberi ruang pada ring. Base-fit 92,59% IoU multi-view pada benchmark awal hanya mengukur siluet, bukan presisi semua pakaian.

Rencana pengembangan: detail per daerah berbasis masukan visual, deformasi joint yang lebih halus, automatic fit/collision dan material kultur lebih akurat; menambah validasi Unity/Unreal. Lapor masalah di [Issues](https://github.com/arkrwn/karakter-indonesia-3D/issues) dengan model/ID modul, ekspresi/viseme, pose dan screenshot agar mudah direproduksi.

### Kontribusi, versioning dan lisensi

Gunakan branch baru untuk perubahan. Periksa `references/` dan manifest sebelum menambahkan modul, pertahankan naming canonical skeleton, tambahkan test untuk regresi, jalankan validasi, dan sertakan screenshot hasil aktual. Jangan commit file cache, profile Chromium, atau source duplikat versi lama.

```bash
python3 tests/validate_catalog.py            # membutuhkan NumPy
CHROME_BIN=/path/to/chromium npm run test:regression
CHROME_BIN=/path/to/chromium npm run test:studio
```

Versioning menggunakan tag dan [GitHub Releases](https://github.com/arkrwn/karakter-indonesia-3D/releases). Paket release menyertakan asset/runtime yang terkait dengan tag; kode utama tetap satu struktur. Preview belum dimaksudkan untuk menjamin seluruh kombinasi siap produksi.

**Lisensi:** [Karakter Indonesia 3D Asset License v1.0](LICENSE). Proyek source-available dengan lisensi asset khusus, tidak mengklaim OSI-approved open source. Penggunaan personal dan karya komersial jadi yang menggunakan asset asli sesuai ketentuan diperbolehkan dengan atribusi. Modifikasi komersial, kelas/workshop berbayar, penjualan atau bundling asset reusable berbayar memerlukan persetujuan tertulis. Tidak ada biaya izin wajib. Lihat teks lisensi lengkap; komponen pihak ketiga seperti Three.js mengikuti lisensinya sendiri.

**Atribusi:** Karakter Indonesia 3D (by arkrwn) — https://github.com/arkrwn/karakter-indonesia-3D  
**Izin & kontak:** hubungi.aja@gmail.com

---


## English

**Karakter Indonesia 3D** is a modular, source-available Indonesian stylized character asset library. Create a chibi character, choose traditional or contemporary clothing, combine regional accessories and independent clothing layers, select expressions, and animate using a common rig.

- [Live Studio](https://3dstudio.projects.rie.my.id)
- [Download releases](https://github.com/arkrwn/karakter-indonesia-3D/releases)
- [Reference sheet map](docs/SOURCE_MAP.md)
- [Asset license](LICENSE)

### Features

The library currently has 106 design sheets, 13 regional traditions with male/female presentations, 37 full outfits, 37 tops and bottoms, two cape designs, 15 hairstyles, five skin tones, 33 footwear choices, and individual headwear, necklaces, belts, armlets, sashes, earrings, decorative cultural props and contemporary accessories. There are 331 selectable GLB modules plus the base, 250 FBX exports, 16 expression presets, nine visemes and 11 animation clips. The same approved stylized chibi base is used for both presentations. The source skeleton has 22 bones, of which 21 are deform joints in the GLB.

### Use the live or local Studio

Choose **Preset lengkap** to select a full regional/modern outfit; click **Pakai preset** only when you intend to replace the whole selection. Choose **Mix & match** to browse and swap individual garments, hair, footwear and accessories. Searching for another region filters choices without changing the character. In the Performance panel, choose an expression, then optionally a viseme; a new expression clears any previous mouth override. Play the clip, seek to an animation frame, inspect the back/sides, save a PNG or copy the configuration JSON.

To use the static Studio locally:

```bash
git clone https://github.com/arkrwn/karakter-indonesia-3D.git
cd karakter-indonesia-3D
python3 -m http.server 8787 --directory studio
```

Open `http://localhost:8787`. No Node dependency is needed for this static browser experience. An HTTP origin is necessary for ES module and GLB loading. Release packages contain a portable Studio archive and native asset package; extract them and open the HTML by serving the directory locally.

### Repository and asset formats

- `studio/models/`: authoritative runtime GLB catalog. `studio/models/base.glb` is the animated base; categories contain interchangeable skinned assets. Use `studio/catalog.json` to resolve identifiers and masks.
- `assets/blender/`: editable Blender source base and modules; `assets/fbx/`: engine-exchange skeleton and modules; `assets/authoring/`: accepted reference-fit source and calibrated pilot inputs.
- `references/`: original design sheets and metadata; `tools/`: reproducible build/refine/export/assembly; `tests/`: import and browser checks; `examples/`: reproducible timeline examples; `docs/`: inventory and actual screenshots.
- Version history lives in Git commits and release tags instead of duplicate version folders.

### Blender and game engine usage

Open `assets/blender/base.blend` and select `IndoChar_Rig`. Use the Action Editor to pick one of the named clips. Assemble a preset or use an exported Studio configuration:

```bash
blender -b --python tools/assemble_blender.py -- \
  --config config.json --output /tmp/character.blend \
  --glb /tmp/character.glb --fbx /tmp/character.fbx
```

The assembler retains the canonical skeleton and smoothly fits the intact skin underneath covered clothing on the assembled copy, without deleting body faces. For Three.js, import the base and selected modules with GLTFLoader and use `runtime/threejs/character.mjs` for shared-skeleton attachment, named expression/viseme weights and the optional secondary motion solver. See the JavaScript example above and the active Studio application for swapping modules at rest while preserving animation time.

For Remotion and HyperFrames, run `node examples/prepare.mjs examples/sample/lampung-wanita.glb` after installing the root and HyperFrames dependencies. Remotion samples the animation at deterministic frame time; HyperFrames has a GSAP timeline sample. Replace the sample GLB with your assembled character.

Unity users can import an assembled FBX with a Generic rig, or use a compatible glTF importer. Unreal users can import an assembled FBX as a Skeletal Mesh with appropriate animation/morph options. For separate modules, map bones to the same skeleton and check bind pose, materials, scale and engine-specific settings. Actual engine editor interoperability is not yet tested; only Blender FBX roundtrip and web runtimes have been verified.

### Quality, release and contribution

The current preview has verified all 332 GLBs for finite geometry, compatible bind matrices and normalized weights. Browser regression tests cover 29 preset combinations, all 33 footwear choices, all 16 expressions, nine visemes and rapid independently changed selections. Real Blender, Remotion and HyperFrames samples are included. This is a stylized procedural interpretation of reference art, not a culturally exhaustive reconstruction. The cloud browser also mounted all 331 modules and rendered 37 outfits in rest, run and jump views. Rest-pose BVH analysis checked 47,286 compatible slot pairs; intersections may be intentional but should be inspected. The body is kept connected using continuous under-clothing fitting. Some combinations can still clip, and full cross-engine physics simulation is not guaranteed.

Report an issue with the affected module IDs, motion/expression, viewport angle and a screenshot. Use a feature branch, retain canonical rig naming, document reference sheets, add a regression test and submit an actual render preview. Use release tags and attached downloadable packages, not duplicated version directories.

### License and attribution

See [Karakter Indonesia 3D Asset License v1.0](LICENSE). Personal use and finished commercial works using original assets in the ordinary permitted way are free with attribution. Commercial modifications, paid courses, or paid resale/bundling of reusable assets require prior written permission. This is a custom source-available asset license, not an OSI-approved open-source license. Third-party code has its own license.

**Credit:** Karakter Indonesia 3D (by arkrwn) — https://github.com/arkrwn/karakter-indonesia-3D  
**Contact and permissions:** hubungi.aja@gmail.com

## Support

<a href="https://trakteer.id/arkrwn/tip"><img src=".github/assets/trakteer-support.png" alt="Support on Trakteer" width="148" height="40"></a>
<a href="https://sociabuzz.com/arkrwn/give"><img src=".github/assets/sociabuzz-support.png" alt="Support on SociaBuzz" width="148" height="40"></a>
