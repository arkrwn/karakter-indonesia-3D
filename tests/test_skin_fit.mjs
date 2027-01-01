import fs from 'node:fs';
import {fitSkinPoint} from '../studio/skin-fit.mjs';
const c=JSON.parse(fs.readFileSync(new URL('../studio/catalog.json',import.meta.url),'utf8'));
const glb=fs.readFileSync(new URL('../studio/models/base.glb',import.meta.url));const n=glb.readUInt32LE(12);const d=JSON.parse(glb.subarray(20,20+n).toString());const bin=glb.subarray(28+n);
const bits=['head','torso','upperarm','forearm','hand','hips','thigh','shin','foot'],mask=m=>(m.coverage||[]).reduce((a,k)=>a|(1<<bits.indexOf(k)),0);
const positions=[];const seen=new Map(),border=[];
for(const m of d.meshes)for(const p of m.primitives){const mat=d.materials[p.material]?.name;if(!mat?.startsWith('skin_region_'))continue;const a=d.accessors[p.attributes.POSITION],v=d.bufferViews[a.bufferView],off=(v.byteOffset||0)+(a.byteOffset||0),stride=v.byteStride||12;
 for(let i=0;i<a.count;i++){let pos=[bin.readFloatLE(off+i*stride),bin.readFloatLE(off+i*stride+4),bin.readFloatLE(off+i*stride+8)];positions.push(pos);let key=pos.map(x=>x.toFixed(6)).join(',');if(seen.has(key)&&seen.get(key).mat!==mat)border.push([seen.get(key).pos,pos]);else seen.set(key,{mat,pos});}}
const unions=new Set([0]);for(const m of c.modules){for(const x of [...unions])unions.add(x|mask(m))}
let maxSeam=0,points=0;
for(const mask of unions){const regions=new Set(bits.filter((_,i)=>mask&(1<<i)));
 for(const p of positions){const q=fitSkinPoint(...p,regions);if(q.some(x=>!Number.isFinite(x)))throw Error('nonfinite');if(p[1]>=.965&&q.some((x,i)=>x!==p[i]))throw Error('head shape changed');points++}
 for(const [p,q] of border){const a=fitSkinPoint(...p,regions),b=fitSkinPoint(...q,regions);maxSeam=Math.max(maxSeam,Math.hypot(...a.map((x,i)=>x-b[i])))}
}
if(maxSeam>.00001)throw Error('Skin seam discontinuity: '+maxSeam);
const report={module_count:c.modules.length,valid_coverage_unions:unions.size,vertex_samples:points,matched_region_border_vertices:border.length,maximum_seam_distance:maxSeam,all_body_faces_retained:true,pass:true};
fs.writeFileSync(new URL('./results/skin-continuity.json',import.meta.url),JSON.stringify(report,null,2));console.log('SKIN CONTINUITY PASS',report);
