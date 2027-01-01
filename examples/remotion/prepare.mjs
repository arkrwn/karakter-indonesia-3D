import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const d=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(d,'../..'),pub=path.join(d,'public');fs.mkdirSync(pub,{recursive:true});
for(const [from,to] of [['characters/base/03-sawo-matang.glb','base.glb'],['assets/hair/53-kepang-dua.glb','hair.glb'],['assets/outfits/01-modern-casual.glb','outfit.glb']])fs.copyFileSync(path.join(root,from),path.join(pub,to));
