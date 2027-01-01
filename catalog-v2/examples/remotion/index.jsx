import React,{useEffect,useLayoutEffect,useRef,useState} from 'react';
import {AbsoluteFill,Composition,continueRender,delayRender,registerRoot,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';
import * as THREE from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
function Shot(){
 const canvas=useRef(null),api=useRef(null);const [ready,setReady]=useState(false);const [handle]=useState(()=>delayRender('load assembled V2 character'));const frame=useCurrentFrame();const {fps,width,height}=useVideoConfig();
 useEffect(()=>{let alive=true;(async()=>{const g=await new GLTFLoader().loadAsync(staticFile('character.glb'));if(!alive)return;const scene=new THREE.Scene();scene.background=new THREE.Color('#e4e0db');scene.add(g.scene,new THREE.HemisphereLight(0xffffff,0x897261,2.4));const light=new THREE.DirectionalLight(0xfff1d9,3);light.position.set(-3,5,5);scene.add(light);
 const cam=new THREE.OrthographicCamera(-1.12,1.12,1.12,-1.12,.01,20),r=new THREE.WebGLRenderer({canvas:canvas.current,antialias:true,preserveDrawingBuffer:true});r.setSize(width,height,false);r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.15;api.current={g,scene,cam,r,mixer:new THREE.AnimationMixer(g.scene),name:null};setReady(true);})().catch(e=>{console.error(e);continueRender(handle);throw e;});return()=>{alive=false;api.current?.r.dispose();};},[]);
 useLayoutEffect(()=>{if(!ready)return;const a=api.current,name=frame<48?'Run_In_Place':'Jump_Normal',t=frame<48?(frame/fps)%1:Math.min((frame-48)/fps,1.5);if(a.name!==name){a.mixer.stopAllAction();a.name=name;a.mixer.clipAction(a.g.animations.find(x=>x.name===name)).setLoop(THREE.LoopOnce,1).play();}a.mixer.setTime(t);let angle=(frame<48?-58:-25)*Math.PI/180;a.cam.position.set(4*Math.sin(angle),1.02,4*Math.cos(angle));a.cam.lookAt(0,1.02,0);a.r.render(a.scene,a.cam);continueRender(handle);},[ready,frame,fps]);
 return <AbsoluteFill><canvas ref={canvas} style={{width:'100%',height:'100%'}}/></AbsoluteFill>;
}
registerRoot(()=> <Composition id="IndoCharV2" component={Shot} width={540} height={540} fps={24} durationInFrames={108}/>);
