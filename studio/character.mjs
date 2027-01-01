import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
export const loader=new GLTFLoader();
export const loadGLB=(url)=>loader.loadAsync(url);
const bonesOf=object=>{const m=new Map();object.traverse(o=>{if(o.isBone)m.set(o.name,o)});return m};
/** Attach skinned modular asset, reusing the canonical skeleton by name. Must be called at rest before animation.
 * Secondary bones retained; base/parts must have the same authored inverse bind transforms. */
export function attachModule(base,addon,{hideBaseShorts=false,hideShoes=false}={}){
 const canonical=bonesOf(base),incoming=bonesOf(addon);
 base.updateMatrixWorld(true);addon.updateMatrixWorld(true);
 for(const [name,b] of incoming){if(!canonical.has(name)) {
   const parent=b.parent;const commonParent=canonical.get(parent?.name);
   if(commonParent)commonParent.attach(b);canonical.set(name,b);
 }}
 const meshes=[];addon.traverse(o=>{if(o.isSkinnedMesh)meshes.push(o)});
 for(const m of meshes){
  const shared=m.skeleton.bones.map(b=>canonical.get(b.name)||b);
  m.bind(new THREE.Skeleton(shared,m.skeleton.boneInverses.map(x=>x.clone())),m.bindMatrix.clone());
  base.attach(m);m.frustumCulled=false;
 }
 if(hideBaseShorts)base.traverse(o=>{if(o.isMesh&&['Base_Shorts','Waistband'].includes(o.name))o.visible=false});
 return meshes;
}
export const expressions={
 neutral:{},smile:{Mouth:{smile:1}},laugh:{Mouth:{laugh:1},Eye:{squint:1}},happy:{Mouth:{smile:1},Brow:{brow_raise:1}},
 angry:{Mouth:{flat:1},Eye:{angry:1},Brow:{brow_frown:1}},sad:{Mouth:{sad:1},Eye:{sad:1},Brow:{brow_sad:1}},
 cry:{Mouth:{viseme_A:1},Eye:{cry:1},Brow:{brow_sad:1}},fear:{Mouth:{viseme_A:1},Eye:{wide:1},Brow:{brow_raise:.8}},
 surprise:{Mouth:{viseme_O:1},Eye:{wide:1},Brow:{brow_raise:1}},confused:{Mouth:{smirk:.6},Eye:{squint:.6},Brow:{brow_sad:.5}},
 thinking:{Mouth:{viseme_MBP:1},Eye:{squint:.65},Brow:{brow_raise:.2}},sleepy:{Mouth:{viseme_O:1},Eye:{blink:1}},
 suspicious:{Mouth:{smirk:1},Eye:{squint:1},Brow:{brow_frown:.5}},proud:{Mouth:{smirk:.8},Eye:{squint:.5},Brow:{brow_raise:.4}},
 shy:{Mouth:{smile:.5},Eye:{sad:1},Brow:{brow_sad:.4}},wink:{Mouth:{smile:1},Eye:{wink_L:1}}
};
const facialGroup=o=>['Mouth','Eye','Brow','Cheek'].find(g=>o.name.startsWith(g));
function applyWeights(o,weights={}){const dictionary=o.morphTargetDictionary;if(!dictionary)return;
 const sum=Object.entries(dictionary).reduce((a,[name])=>a+Math.max(0,Math.min(1,weights[name]||0)),0);
 for(const [name,i] of Object.entries(dictionary))o.morphTargetInfluences[i]=Math.max(0,Math.min(1,weights[name]||0))/Math.max(1,sum);
}
function setLayerVisibility(root){
 let eyeOpen=false,mouthOpen=false;
 root.traverse(o=>{if(!o.morphTargetDictionary)return;const active=o.morphTargetInfluences.some(v=>v>.001);
 if(o.name.startsWith('Eye_White'))eyeOpen ||= active;
 if(o.name.startsWith('Mouth_Interior'))mouthOpen ||= active;
 });
 root.traverse(o=>{if(!o.morphTargetDictionary)return;const active=o.morphTargetInfluences.some(v=>v>.001);
 if(/^Eye_(White|Iris|Highlight)/.test(o.name)||/^Mouth_(Interior|Teeth)/.test(o.name))o.visible=active;
 else if(/^Eye_[LR]$/.test(o.name))o.visible=!eyeOpen;
 else if(o.name==='Mouth_Neutral')o.visible=!mouthOpen;
 });
}
export function setExpression(root,name){
 const p=expressions[name];if(!p)throw Error('Unknown expression '+name);
 root.traverse(o=>{const group=facialGroup(o);if(group&&o.morphTargetDictionary)applyWeights(o,p[group])});
 setLayerVisibility(root);return root;
}
export function setViseme(root,code,value=1){
 if(!['A','I','U','E','O','MBP','FV','LDT','SZCH'].includes(code))throw Error('Unknown viseme '+code);
 root.traverse(o=>{if(o.name.startsWith('Mouth')&&o.morphTargetDictionary)applyWeights(o,{['viseme_'+code]:value})});
 setLayerVisibility(root);
}
/** Deterministic fixed-step secondary motion demo for hair chains. Colliders supplied as spheres in world space.
 * Seedless, bounded solver; reset before seeking frames, then step from shot start. Not Blender cloth parity. */
export class SpringChains{
 constructor(root,metadata){this.root=root;this.chains=[];const b=bonesOf(root);
  for(const spec of metadata.secondary_chains||[]){let items=spec.bones.map(n=>b.get(n)||b.get(THREE.PropertyBinding.sanitizeNodeName(n))).filter(Boolean);
   this.chains.push({spec,items:items.map((bone,i)=>({bone,rest:bone.quaternion.clone(),axis:items[i+1]?.position.clone().normalize()||new THREE.Vector3(0,1,0),len:items[i+1]?.position.length()||.08,tail:null,prev:null}))})}}
 reset(){for(const c of this.chains)for(const s of c.items){s.bone.quaternion.copy(s.rest);s.tail=s.prev=null;}this.root.updateMatrixWorld(true);}
 step(dt=1/60,colliders=[]){
  if(Math.abs(dt-1/60)>1e-5)throw Error('Use fixed 1/60 step for deterministic seeks');
  for(const {spec,items} of this.chains)for(const s of items){
   const o=s.bone;o.quaternion.copy(s.rest);o.updateWorldMatrix(true,false);const anchor=o.getWorldPosition(new THREE.Vector3()),q=o.getWorldQuaternion(new THREE.Quaternion()),restDir=s.axis.clone().applyQuaternion(q),restTip=anchor.clone().addScaledVector(restDir,s.len);
   if(!s.tail){s.tail=restTip.clone();s.prev=restTip.clone();}
   const next=s.tail.clone().addScaledVector(s.tail.clone().sub(s.prev),1-(spec.damping??.4)).addScaledVector(restTip.clone().sub(s.tail),Math.min(.8,(spec.stiffness??.4)*.2)).add(new THREE.Vector3(0,-9.81*dt*dt,0));
   for(const {center,radius} of colliders){const d=next.clone().sub(center);if(d.length()<radius&&d.length()>1e-6)next.copy(center).addScaledVector(d.normalize(),radius);}
   let dir=next.sub(anchor).normalize();if(!dir.lengthSq())dir=restDir.clone();const limit=THREE.MathUtils.degToRad(spec.limit_degrees??35),angle=restDir.angleTo(dir);
   if(angle>limit){const z=new THREE.Quaternion().setFromUnitVectors(restDir,dir);dir=restDir.clone().applyQuaternion(new THREE.Quaternion().slerp(z,limit/angle))}
   const desired=anchor.clone().addScaledVector(dir,s.len);s.prev.copy(s.tail);s.tail.copy(desired);
   const worldDelta=new THREE.Quaternion().setFromUnitVectors(restDir,dir),parentQ=o.parent.getWorldQuaternion(new THREE.Quaternion());
   o.quaternion.copy(parentQ.clone().invert().multiply(worldDelta).multiply(q));o.updateWorldMatrix(true,false);
  }
 }
}


/** Deterministic mouth-isolation demo, not audio-derived lip sync. */
export function applyMouthCue(root,time){
 const code=time<.25?null:time<.6?'A':time<1?'O':null;
 setExpression(root,'neutral');
 if(code)setViseme(root,code);
 let count=0,active=0;
 root.traverse(o=>{if(!o.name.startsWith('Mouth')||!o.morphTargetDictionary)return;
  for(const [name,i] of Object.entries(o.morphTargetDictionary)){
   count++;const expected=code&&name==='viseme_'+code?1:0;
   const val=o.morphTargetInfluences[i];
   if(Math.abs(val-expected)>.001)throw Error('Unexpected mouth morph '+name+' at '+time);
   if(val>.001)active++;
  }
 });
 if(!count||(code&&!active))throw Error('Mouth cue lacks matching target');
 return code||'neutral';
}
