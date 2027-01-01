// Continuous under-clothing body fitting in canonical glTF bind space (Y up).
// No faces are hidden or removed. The body remains connected at shoulders, wrists,
// collar, waist and ankles; only covered volumes are tapered inward.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
const lerp=(a,b,t)=>a+(b-a)*t;
export function fitSkinPoint(x,y,z,coverage){
 const c=coverage instanceof Set?coverage:new Set(coverage||[]);
 if(c.size===0||y>=.965)return [x,y,z];
 const ax=Math.abs(x),s=x<0?-1:1;
 // Lateral arm membership is independent of global height (the old hips mask bug).
 const arm=smooth(.215,.315,ax)*smooth(.30,.46,y)*(1-smooth(.925,.965,y));
 const t=(ax-.19)*.782+.873*.622-y*.622;
 const sleeveEnd=c.has('forearm')?.325:c.has('upperarm')?.148:-1;
 const armAmount=sleeveEnd<0?0:arm*(1-smooth(sleeveEnd-.035,sleeveEnd+.032,t));
 // Keep the full skin shell, shrink radial distance to the native centerline.
 const a=clamp(t,0,.47);
 const cx=s*(.19+.782*a),cy=.873-.622*a,cz=.018*clamp(a/.33);
 const ar=.58*armAmount;
 const ax2=lerp(x,cx,ar),ay2=lerp(y,cy,ar),az2=lerp(z,cz,ar);
 let tx=x,ty=y,tz=z;
 // Preserve exposed neck above the tapered shirt, and waist transition.
 if(c.has('torso')){
  const f=.47*(1-arm)*smooth(.40,.57,y)*(1-smooth(.885,.948,y));
  tx*=1-f;tz*=1-f;
 }
 if(c.has('hips')){
  const f=.42*(1-arm)*smooth(.30,.46,y)*(1-smooth(.51,.58,y));
  tx*=1-f;tz*=1-f;
 }
 // Use each leg's center, taper smoothly at mid-thigh and trouser hem.
 const leg=(1-arm)*(1-smooth(.43,.50,y));
 const legEnd=c.has('shin')?.12:c.has('thigh')?.33:-1;
 if(legEnd>=0){
  const f=.45*leg*smooth(legEnd-.03,legEnd+.045,y);
  tx=lerp(tx,s*.145,f);tz*=1-f;
 }
 if(c.has('foot')){
  const f=.55*(1-arm)*(1-smooth(.07,.135,y));
  tx=lerp(tx,s*.145,f);tz=lerp(tz,.02,f);
  ty=lerp(ty,.055,f);
 }
 return [tx+(ax2-x),ty+(ay2-y),tz+(az2-z)];
}
export function fitSkinMeshes(skinMeshes,coverage){
 const c=new Set(coverage||[]);
 for(const {o,positions} of skinMeshes){
  const att=o.geometry.attributes.position;
  for(let i=0;i<att.count;i++){const j=i*3;att.setXYZ(i,...fitSkinPoint(positions[j],positions[j+1],positions[j+2],c))}
  att.needsUpdate=true;o.geometry.computeBoundingBox();o.geometry.computeBoundingSphere();o.visible=true;o.frustumCulled=false;
 }
}
