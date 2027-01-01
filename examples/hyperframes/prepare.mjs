import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const d=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(d,'../..'),vendor=path.join(d,'vendor');fs.mkdirSync(vendor,{recursive:true});
const cp=(a,b)=>fs.cpSync(a,b,{recursive:true});
cp(path.join(d,'node_modules/three/build'),path.join(vendor,'three/build'));
cp(path.join(d,'node_modules/three/examples/jsm'),path.join(vendor,'three/examples/jsm'));
cp(path.join(d,'node_modules/gsap/dist/gsap.min.js'),path.join(vendor,'gsap.min.js'));
cp(path.join(root,'runtime/threejs/character.mjs'),path.join(vendor,'character.mjs'));
for(const [from,to] of [['characters/base/03-sawo-matang.glb','base.glb'],['assets/hair/53-kepang-dua.glb','hair.glb'],['assets/outfits/01-modern-casual.glb','outfit.glb']])cp(path.join(root,from),path.join(vendor,to));
