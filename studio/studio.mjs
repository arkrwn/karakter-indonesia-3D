import {fitSkinMeshes} from './skin-fit.mjs';
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {attachModule,expressions,setExpression,setViseme,SpringChains} from './character.mjs';
const $=id=>document.getElementById(id),slots=['hair','outfits','upper','lower','cape','headwear','necklace','belt','bracelet','sash','footwear','earrings','heritage-prop'];
const regionLabels={'lampung':'Lampung','minangkabau':'Minangkabau','bali':'Bali','jawa':'Jawa','bugis-makassar':'Bugis / Makassar','dayak':'Dayak','papua':'Papua','maluku':'Maluku','ntt':'NTT','aceh':'Aceh','banjar':'Banjar','palembang':'Palembang','betawi':'Betawi / Jakarta'};
const title=s=>s.replace(/^\d+-/,'').replace(/-/g,' ').replace(/\b\w/g,x=>x.toUpperCase());
const palettes=[['Pucat','#e2b99c'],['Kuning langsat','#cda17b'],['Sawo matang','#ae6a47'],['Cokelat gelap','#835136'],['Sangat gelap','#503329']];
const loader=new GLTFLoader(), catalog=await fetch('./catalog.json').then(r=>{if(!r.ok)throw Error('catalog.json');return r.json()});
const ids=new Map(catalog.modules.map(m=>[m.category+'/'+m.id,m])), pick=(slot,id)=>ids.get(slot+'/'+id);
const fitWarnings=await fetch('./fit-warnings.json').then(r=>r.ok?r.json():{possible_intersections:[]}).catch(()=>({possible_intersections:[]}));
const moduleLabel=m=>m.region?regionLabels[m.region]+(m.id.includes('pilot')?' · Pilot':m.role?' · '+title(m.role):'')+(m.style&&['headwear','footwear'].includes(m.category)?' · '+title(m.style):''):title(m.id);
function option(select,value,label){select.append(new Option(label,value))}
function choices(sel,items,none=true){let prev=sel.value;sel.replaceChildren();if(none)option(sel,'',['upper','lower','cape'].includes(sel.id)?'Ikuti outfit dasar':'Tidak dipakai');const groups=new Map();for(const m of items){const label=m.region?(regionLabels[m.region]||m.region):'Modern / umum';if(!groups.has(label)){const g=document.createElement('optgroup');g.label=label;groups.set(label,g);sel.append(g)}option(groups.get(label),m.id,moduleLabel(m))}if([...sel.options].some(o=>o.value===prev))sel.value=prev}
function filterModules(){const q=$('moduleFilter').value.toLowerCase().trim();for(const slot of slots){const sel=$(slot),cur=sel.value;choices(sel,catalog.modules.filter(m=>m.category===slot&&(!q||m.id===cur||[moduleLabel(m),m.id,m.region,m.style].join(' ').toLowerCase().includes(q))))}}
for(const slot of slots)choices($(slot),catalog.modules.filter(m=>m.category===slot));
$('moduleFilter').oninput=filterModules;
function showTab(name){for(const el of document.querySelectorAll('[data-tab]')){const active=el.dataset.tab===name;el.classList.toggle('active',active);el.setAttribute('aria-selected',String(active));$('tab-'+el.dataset.tab).hidden=!active;}}
for(const el of document.querySelectorAll('[data-tab]'))el.onclick=()=>showTab(el.dataset.tab);
option($('region'),'modern','Modern / kasual');option($('region'),'formal','Modern / formal');option($('region'),'hero','Pahlawan');option($('region'),'lampung-pilot','Lampung · Pilot teruji');
for(const [v,n] of Object.entries(regionLabels))option($('region'),v,n);
for(const name of Object.keys(expressions))option($('expression'),name,title(name));
for(const name of ['','A','I','U','E','O','MBP','FV','LDT','SZCH'])option($('viseme'),name,name||'Ikuti ekspresi');
option($('motion'),'','Rest pose');
const extraModules=catalog.modules.filter(m=>m.category==='accessories');
for(const m of extraModules){const lab=document.createElement('label'),input=document.createElement('input');input.type='checkbox';input.value=m.id;lab.append(input,title(m.id));$('extras').append(lab);input.addEventListener('change',()=>refresh())}
let skinIndex=2, appliedRegion='lampung-pilot',appliedRole='pria';
for(let i=0;i<palettes.length;i++){const b=document.createElement('button');b.style.background=palettes[i][1];b.title=palettes[i][0];b.setAttribute('aria-label',palettes[i][0]);b.addEventListener('click',()=>setSkin(i));$('skins').append(b)}
let scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(36,1,.01,30),renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.7));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1;renderer.setClearColor(0x000000,0);$('stage').append(renderer.domElement);
const orbit=new OrbitControls(camera,renderer.domElement);camera.position.set(.35,1.10,4.05);orbit.target.set(0,1.00,0);orbit.enableDamping=true;orbit.minDistance=.65;orbit.maxDistance=7;orbit.maxPolarAngle=Math.PI*.92;orbit.update();
scene.add(new THREE.HemisphereLight(0xffffff,0x7f7062,2.4));
const key=new THREE.DirectionalLight(0xffeed8,2.8);key.position.set(-3,5,5);scene.add(key);
const fill=new THREE.DirectionalLight(0xffffff,1.6);fill.position.set(3,3,-4);scene.add(fill);
const pad=new THREE.Mesh(new THREE.CircleGeometry(.96,96),new THREE.MeshStandardMaterial({color:0xc6b6a3,roughness:1,transparent:true,opacity:.66}));pad.rotation.x=-Math.PI/2;pad.position.y=-.009;scene.add(pad);
new ResizeObserver(()=>{const {clientWidth:w,clientHeight:h}=$('stage');renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}).observe($('stage'));
let model,mixer,clips=[],activeAction=null,playing=true,seekTime=0,parts=[],hairParts=[],chain=null,serial=0,pending=null; const installed=new Map();let loading=false;
const base=await loader.loadAsync('./models/base.glb');model=base.scene;scene.add(model);clips=base.animations;mixer=new THREE.AnimationMixer(model);
for(const c of clips)option($('motion'),c.name,title(c.name.replaceAll('_','-')));
$('motion').value='Idle';
const skinMeshes=[];model.traverse(o=>{if(o.isMesh&&o.material?.name?.startsWith('skin_region_')){const col=o.geometry.attributes.color;if(col){o.geometry=o.geometry.clone();skinMeshes.push({o,colors:Float32Array.from(col.array),stride:col.itemSize,positions:Float32Array.from(o.geometry.attributes.position.array)})}}});
function setSkin(i){skinIndex=i;$('skinName').textContent=palettes[i][0];[...$('skins').children].forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));const c=new THREE.Color(palettes[i][1]);const original=new THREE.Color(palettes[2][1]);
 for(const {o,colors,stride} of skinMeshes){const a=o.geometry.attributes.color;for(let k=0;k<a.count;k++){const j=k*stride,r=colors[j],g=colors[j+1],b=colors[j+2];const isSkin=r>g*1.5&&g>b*1.4; if(isSkin){a.setXYZ(k,r*c.r/original.r,g*c.g/original.g,b*c.b/original.b)}else a.setXYZ(k,r,g,b)}a.needsUpdate=true;}if($('activeSubtitle')&&window.lastBuild)$('activeSubtitle').textContent=palettes[i][0]+' · '+window.lastBuild.modules+' modul terpasang';}
function applyHairColor(){let c=new THREE.Color($('hairColor').value);for(const o of hairParts){if(o.material){o.material.color.copy(c);o.material.needsUpdate=true}}}
function disposeMeshes(meshes){const textures=new Set();for(const o of meshes){o.removeFromParent();o.geometry?.dispose();for(const m of Array.isArray(o.material)?o.material:[o.material])if(m){for(const k of Object.keys(m))if(m[k]?.isTexture)textures.add(m[k]);m.dispose()}}for(const t of textures)t.dispose()}
function clearHairBones(){const dead=[];model.traverse(o=>{if(o.isBone&&o.name.startsWith('hair'))dead.push(o)});for(const b of dead)b.removeFromParent();chain=null;hairParts=[];}
const canonicalRest=[];model.traverse(o=>{if(o.isBone)canonicalRest.push({o,p:o.position.clone(),q:o.quaternion.clone(),s:o.scale.clone()})});
function restoreRest(){for(const {o,p,q,s} of canonicalRest){o.position.copy(p);o.quaternion.copy(q);o.scale.copy(s)}model.updateMatrixWorld(true);}
function stopMotion(){mixer.stopAllAction();activeAction=null;restoreRest();chain?.reset()}
function setMotion(name,t=0){stopMotion();if(name){const c=clips.find(x=>x.name===name);if(!c)throw Error('Unknown motion '+name);activeAction=mixer.clipAction(c);activeAction.reset().setLoop(THREE.LoopRepeat,Infinity).play();seekTime=Math.min(Math.max(0,t),c.duration-.00001);mixer.setTime(seekTime);$('time').max=c.duration;$('time').value=seekTime;}else{seekTime=0;$('time').max=1;$('time').value=0;}$('timeText').textContent=seekTime.toFixed(2)+' s';}
const state=()=>({role:appliedRole,region:appliedRegion,skin:skinIndex,slots:Object.fromEntries(slots.map(s=>[s,$(s).value])),extras:[...$('extras').querySelectorAll('input:checked')].map(v=>v.value),expression:$('expression').value,viseme:$('viseme').value,motion:$('motion').value,hairColor:$('hairColor').value});
function applyFace(){setExpression(model,$('expression').value);if($('viseme').value)setViseme(model,$('viseme').value)}
function setStatus(t,error=false){$('status').className='status '+(error?'error':loading?'':'ok');$('status').textContent=t}
function selectedModules(){const st=state(),split=st.slots.upper||st.slots.lower||st.slots.cape,mods=slots.filter(s=>!['outfits','upper','lower','cape'].includes(s)).map(s=>pick(s,st.slots[s]));if(split){for(const s of ['upper','lower','cape'])mods.push(pick(s,st.slots[s]||st.slots.outfits));}else mods.push(pick('outfits',st.slots.outfits));return [...mods,...st.extras.map(i=>pick('accessories',i))].filter(Boolean)}
async function refresh(){const ticket=++serial,mods=selectedModules(),key=m=>m.category+'/'+m.id,wanted=new Set(mods.map(key)),missing=mods.filter(m=>!installed.has(key(m)));loading=true;setStatus('Memuat '+missing.length+' modul baru…');
 try{
  const gltfs=await Promise.all(missing.map(m=>loader.loadAsync(m.url)));if(ticket!==serial)return false;
  const desired=state(),resume=activeAction?.getClip().name===desired.motion?seekTime:0;
  stopMotion();
  let hairChanged=false;
  for(const [id,entry] of installed){if(!wanted.has(id)){disposeMeshes(entry.meshes);installed.delete(id);if(entry.m.category==='hair')hairChanged=true}}
  if(hairChanged)clearHairBones();
  for(let i=0;i<missing.length;i++){const m=missing[i],meshes=attachModule(model,gltfs[i].scene);for(const o of meshes){if(Array.isArray(o.material))o.material=o.material.map(v=>v.clone());else if(o.material)o.material=o.material.clone();o.frustumCulled=false;}installed.set(key(m),{m,meshes});if(m.category==='hair'){hairParts=meshes;chain=new SpringChains(model,m)}}
  parts=[...installed.values()].flatMap(e=>e.meshes);
  const hide=new Set(mods.flatMap(m=>m.coverage||[]));fitSkinMeshes(skinMeshes,hide);setSkin(skinIndex);applyHairColor();setMotion(desired.motion,resume);applyFace();
  $('activeName').textContent=(desired.slots.outfits?moduleLabel(pick('outfits',desired.slots.outfits)):'Base V2')+(desired.slots.outfits&&pick('outfits',desired.slots.outfits)?.role===desired.role?'':' · '+title(desired.role));
  $('activeSubtitle').textContent=palettes[skinIndex][0]+' · '+mods.length+' modul terpasang';
  const chosenKeys=new Set(mods.map(key));const activeWarnings=fitWarnings.possible_intersections.filter(([a,b,n])=>chosenKeys.has(a)&&chosenKeys.has(b)&&n>=100);
  const priority=activeWarnings.filter(([a,b])=>[a,b].some(x=>x.startsWith('headwear/')||x.startsWith('hair/')||x.startsWith('footwear/')));
  $('fitWarning').textContent=priority.length?'Cek fit: '+priority.slice(0,3).map(([a,b])=>moduleLabel(ids.get(a))+' + '+moduleLabel(ids.get(b))).join('; ')+'. Kontak mesh yang terdeteksi di rest pose dapat berupa lapisan normal, cek samping/belakang.':desired.slots.hair&&desired.slots.headwear?'Rambut + penutup kepala: cek dari belakang dan samping.':'';
  $('details').replaceChildren();for(const m of mods){const div=document.createElement('div');div.style.marginBottom='7px';div.textContent=title(m.category)+': '+moduleLabel(m)+' · Sheet '+(m.references||[]).join(', ');$('details').append(div)}
  loading=false;setStatus('Karakter siap · '+parts.length+' mesh modul');
  window.lastBuild={state:desired,meshes:parts.length,modules:mods.length,installed:[...installed.keys()],covered:[...hide],hidden:[],skinVisible:skinMeshes.every(({o})=>o.visible),clips:clips.map(c=>c.name),baseRegions:skinMeshes.length,faceMorphs:[]};model.traverse(o=>{if(o.morphTargetDictionary)window.lastBuild.faceMorphs.push(Object.keys(o.morphTargetDictionary))});return true;
 }catch(e){if(ticket===serial){loading=false;setStatus('Gagal memuat: '+e.message,true)}console.error(e);return false}}
function assign(slot,id){const sel=$(slot),m=pick(slot,id);if(m&&![...sel.options].some(o=>o.value===id))option(sel,id,moduleLabel(m));sel.value=m?id:''}
function preset(region=$('region').value,role=$('role').value){appliedRegion=region;appliedRole=role;$('moduleFilter').value='';filterModules();for(const s of slots)assign(s,'');for(const x of $('extras').querySelectorAll('input'))x.checked=false;
 if(region==='lampung-pilot'){for(const s of slots)assign(s,'lampung-pilot-'+s)}
 else if(regionLabels[region]){const prefix=region+'-'+role;for(const s of slots)assign(s,s==='outfits'?prefix:prefix+'-'+s);if(role==='wanita')assign('hair',pick('headwear',prefix+'-headwear')?.style==='konde'?'45-buzz-fade':'56-sanggul-adat-low');}
 else{assign('outfits',region==='formal'?'02-modern-formal':region==='hero'?'17-jubah-pahlawan':'01-modern-casual');assign('hair',role==='wanita'?'49-bob-berponi':'46-side-part');assign('footwear',region==='hero'?'23-leather-boots':region==='formal'?'23-leather-boots':'20-modern-casual')}
 $('presetHint').textContent='Preset diterapkan. Semua komponen tetap dapat diganti satu per satu.';pending=refresh();return pending;
}
$('apply').onclick=()=>{preset();showTab('mix')};for(const id of ['region','role'])$(id).onchange=()=>{$('presetHint').textContent='Preset belum diterapkan. Klik Pakai preset untuk mengganti seluruh set.'};
$('random').onclick=()=>{const regions=[...$('region').options];$('region').value=regions[Math.floor(Math.random()*regions.length)].value;$('role').value=Math.random()<.5?'pria':'wanita';setSkin(Math.floor(Math.random()*5));preset()};
for(const s of slots)$(s).addEventListener('change',()=>{pending=refresh()});
$('hairColor').oninput=applyHairColor;$('expression').onchange=()=>{$('viseme').value='';applyFace()};$('viseme').onchange=applyFace;
$('motion').onchange=()=>setMotion($('motion').value);$('reset').onclick=()=>{$('motion').value='';$('expression').value='neutral';$('viseme').value='';setMotion('');applyFace()};
$('play').onclick=()=>{playing=!playing;$('play').textContent=playing?'Jeda':'Play'};
$('time').oninput=()=>{playing=false;$('play').textContent='Play';seekTime=Number($('time').value);mixer.setTime(seekTime);chain?.reset();model.updateMatrixWorld(true);$('timeText').textContent=seekTime.toFixed(2)+' s'};
$('speed').oninput=()=>{$('speedText').textContent=$('speed').value+'×'};
function view(a,head=false,elevation=0,distance=null){const rad=a*Math.PI/180,d=distance??(head?1.35:4.05),y=head?1.3:1.00;camera.position.set(d*Math.sin(rad),y+elevation,d*Math.cos(rad));orbit.target.set(0,y,0);orbit.update()}
for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>view(Number(b.dataset.view));
$('fitView').onclick=()=>{playing=false;$('play').textContent='Play';$('motion').value='';setMotion('');view(18,false,-.62,2.55)};$('zoomHead').onclick=()=>view(0,true);$('zoomFull').onclick=()=>view(0);$('rotate').onclick=()=>{orbit.autoRotate=!orbit.autoRotate;$('rotate').textContent=orbit.autoRotate?'Stop putar':'Putar 360°'};
$('capture').onclick=()=>{renderer.render(scene,camera);const a=document.createElement('a');a.href=renderer.domElement.toDataURL('image/png');a.download='indochar-'+Date.now()+'.png';a.click()};
$('copy').onclick=async()=>{const data=JSON.stringify(state(),null,2);try{await navigator.clipboard.writeText(data);setStatus('Setelan disalin.')}catch{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type:'application/json'}));a.download='indochar-config.json';a.click();URL.revokeObjectURL(a.href)}};
const count=t=>catalog.modules.filter(x=>x.category===t).length;for(const [n,c] of [['Daerah',Object.keys(regionLabels).length],['Modul',catalog.modules.length],['Pakaian',count('outfits')],['Gerakan',clips.length],['Rambut',count('hair')],['Ekspresi',Object.keys(expressions).length]]){const d=document.createElement('div'),b=document.createElement('b'),s=document.createElement('small');b.textContent=c;s.textContent=n;d.append(b,s);$('stats').append(d)}
const clock=new THREE.Clock();let springAcc=0;
function tick(){requestAnimationFrame(tick);const dt=Math.min(.05,clock.getDelta());if(playing&&activeAction&&!pendingLoading()){
 mixer.update(dt*Number($('speed').value));seekTime=activeAction.time;$('time').value=seekTime;$('timeText').textContent=seekTime.toFixed(2)+' s';if(chain){springAcc+=dt;while(springAcc>=1/60){chain.step(1/60);springAcc-=1/60}}}
 orbit.update();renderer.render(scene,camera)}
function pendingLoading(){return loading}
window.studio={preset,refresh,state,view,seek:(name,t)=>{playing=false;$('motion').value=name;setMotion(name,t);},setSkin,select:(s,id)=>{assign(s,id);return refresh()},test:()=>({model:!!model,loading,installed:[...installed.keys()],motion:activeAction?.getClip().name||'',time:seekTime,face:Object.fromEntries((()=>{const a=[];model.traverse(o=>{if(o.morphTargetDictionary)a.push([o.name,Object.fromEntries(Object.entries(o.morphTargetDictionary).map(([n,i])=>[n,o.morphTargetInfluences[i]]))])});return a})()),regions:skinMeshes.length,modules:catalog.modules.length,clips:clips.length,last:window.lastBuild,drawCalls:renderer.info.render.calls,vertices:renderer.info.render.triangles}),allModules:catalog.modules};
$('region').value='lampung-pilot';$('role').value='pria';setSkin(2);tick();window.ready=preset();await window.ready;
