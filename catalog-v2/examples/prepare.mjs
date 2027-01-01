import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(dir,'../..'),model=path.resolve(process.argv[2]||path.join(root,'catalog-v2/qa/lampung-wanita-assembled.glb'));
if(!fs.existsSync(model))throw Error('Assemble a character first, then pass its GLB path.');
const rem=path.join(dir,'remotion/public'),hyp=path.join(dir,'hyperframes'),vendor=path.join(hyp,'vendor');fs.mkdirSync(rem,{recursive:true});fs.mkdirSync(vendor,{recursive:true});
fs.copyFileSync(model,path.join(rem,'character.glb'));fs.copyFileSync(model,path.join(hyp,'character.glb'));fs.cpSync(path.join(root,'catalog-v2/site/vendor'),path.join(vendor,'three'),{recursive:true});fs.copyFileSync(path.join(root,'examples/hyperframes/node_modules/gsap/dist/gsap.min.js'),path.join(vendor,'gsap.min.js'));
console.log('Prepared Remotion and HyperFrames from',model);
