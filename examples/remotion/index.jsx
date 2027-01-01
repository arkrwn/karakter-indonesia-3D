import React,{useEffect,useLayoutEffect,useRef,useState} from 'react';
import {AbsoluteFill,Composition,continueRender,delayRender,registerRoot,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {loadGLB,attachModule,setExpression} from '../../runtime/threejs/character.mjs';
export function CharacterShot(){
 const canvas=useRef(null),api=useRef(null);const [ready,setReady]=useState(false);const [handle]=useState(()=>delayRender('Load character GLBs'));const frame=useCurrentFrame();const {fps,width,height}=useVideoConfig();
 useEffect(()=>{let alive=true;(async()=>{
  const [b,h,o]=await Promise.all(['base','hair','outfit'].map(n=>loadGLB(staticFile(n+'.glb'))));
  if(!alive)return;attachModule(b.scene,h.scene);attachModule(b.scene,o.scene,{hideBaseShorts:true});
  const s=new THREE.Scene();s.background=new THREE.Color(0xd8d5d0);s.add(b.scene);const cam=new THREE.PerspectiveCamera(32,width/height,.01,50);cam.position.set(2,1.45,4);cam.lookAt(0,.8,0);
  const sun=new THREE.DirectionalLight(0xfff4e1,3);sun.position.set(-2,4,3);s.add(sun,new THREE.HemisphereLight(0xffffff,0x8b776b,1.8));
  const r=new THREE.WebGLRenderer({canvas:canvas.current,antialias:true,preserveDrawingBuffer:true});r.setSize(width,height,false);r.toneMapping=THREE.ACESFilmicToneMapping;
  const mixer=new THREE.AnimationMixer(b.scene);mixer.clipAction(b.animations.find(a=>a.name==='Wave_Right')).play();
  api.current={r,s,cam,mixer,character:b.scene};setReady(true);
 })().catch(e=>{console.error(e);continueRender(handle);throw e});return()=>{alive=false;api.current?.r.dispose()};},[]);
 useLayoutEffect(()=>{if(!ready)return;const a=api.current;a.mixer.setTime(frame/fps);setExpression(a.character,frame>14?'laugh':'smile');a.r.render(a.s,a.cam);continueRender(handle)},[ready,frame,fps]);
 return <AbsoluteFill style={{background:'#d8d5d0'}}><canvas ref={canvas} style={{width:'100%',height:'100%'}}/></AbsoluteFill>;
}
registerRoot(()=> <Composition id="IndoCharDemo" component={CharacterShot} width={540} height={540} fps={30} durationInFrames={60}/>);
