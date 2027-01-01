import fs from 'node:fs';import path from 'node:path';import http from 'node:http';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),site=path.join(root,'studio');const chrome=process.env.CHROME_BIN;
const mime={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.glb':'model/gltf-binary','.png':'image/png'};
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://localhost').pathname;const p=path.resolve(site,'.'+(u==='/'?'/index.html':u));if(!p.startsWith(site+path.sep)||!fs.existsSync(p)||!fs.statSync(p).isFile()){res.writeHead(404);return res.end()};res.setHeader('Content-Type',mime[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res)});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const port=server.address().port,profile=fs.mkdtempSync('/tmp/indochar-qa-');
const proc=spawn(chrome,[...(process.env.CHROME_NO_SANDBOX==='1'?['--no-sandbox']:[]),'--headless=new','--disable-background-networking','--disable-dev-shm-usage','--no-first-run','--no-default-browser-check','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+profile,'http://127.0.0.1:'+port+'/'],{stdio:['ignore','ignore','ignore']});
try{
 const delay=ms=>new Promise(r=>setTimeout(r,ms));let file=path.join(profile,'DevToolsActivePort');for(let i=0;i<100&&!fs.existsSync(file);i++)await delay(200);
 const dbg=Number(fs.readFileSync(file,'utf8').split('\n')[0]);let pages;for(let i=0;i<60;i++){pages=await fetch('http://127.0.0.1:'+dbg+'/json/list').then(x=>x.json());if(pages.some(p=>p.type==='page'&&p.url.includes('127.0.0.1')))break;await delay(200)}
 const page=pages.find(p=>p.type==='page'&&p.url.includes('127.0.0.1'));const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});let next=1;const pending=new Map,errors=[];ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id&&pending.has(d.id)){pending.get(d.id)(d);pending.delete(d.id)}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.text+': '+d.params.exceptionDetails.exception?.description)};
 const c=(method,params={})=>new Promise(resolve=>{let id=next++;pending.set(id,resolve);ws.send(JSON.stringify({id,method,params}))});
 const evalJS=async(expression)=>{const x=await c('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(x.result?.exceptionDetails)throw Error(x.result.exceptionDetails.exception?.description||x.result.exceptionDetails.text);return x.result?.result?.value};
 await c('Runtime.enable');await c('Page.enable');await c('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
 for(let i=0;i<120;i++){if(await evalJS('Boolean(window.studio && window.ready)'))break;await delay(250)}
 if(!await evalJS('Boolean(window.studio && window.ready)'))throw Error('No studio: '+errors.join('\n')+' '+await evalJS('document.body.innerText.slice(0,1000)'));
 const ready=await evalJS('window.ready');if(!ready)throw Error('initial build failed');
 const capture=async name=>{await delay(250);const shot=await c('Page.captureScreenshot',{format:'png'});if(shot.result?.data)fs.writeFileSync(path.join(root,'tests','results',name+'.png'),Buffer.from(shot.result.data,'base64'))};
 const report={tests:[],face:[],visemes:[],footwear:[],errors};
 const run=async(expr)=>await evalJS(expr);
 const act=(id,val)=>`(async()=>{const e=document.getElementById(${JSON.stringify(id)});e.value=${JSON.stringify(val)};e.dispatchEvent(new Event('change',{bubbles:true}));for(let i=0;i<200&&window.studio.test().loading;i++)await new Promise(r=>setTimeout(r,30));return {state:window.studio.state(),test:window.studio.test()}})()`;
 const require=(what,ok)=>{report.tests.push({what,ok:!!ok});if(!ok)throw Error(what)};
 await run(`(async()=>{document.querySelector('[data-tab=preset]').click();document.getElementById('region').value='lampung';document.getElementById('role').value='wanita';document.getElementById('apply').click();for(let i=0;i<200&&window.studio.test().loading;i++)await new Promise(r=>setTimeout(r,30));return true})()`);
 const r=await run(act('region','ntt'));require('browse region does not switch entire character',r.state.slots.outfits==='lampung-wanita');
 await run(`(()=>{const e=document.getElementById('moduleFilter');e.value='NTT';e.dispatchEvent(new Event('input'));return true})()`);
 const result=await run(act('footwear','ntt-wanita-footwear'));require('Lampung + NTT actual installed',result.test.installed.includes('outfits/lampung-wanita')&&result.test.installed.includes('footwear/ntt-wanita-footwear')&&!result.test.installed.includes('footwear/lampung-wanita-footwear'));
 await run(`(()=>{const e=document.getElementById('moduleFilter');e.value='';e.dispatchEvent(new Event('input'));window.studio.seek('',0);window.studio.view(0,false);return true})()`);
 await capture('release-lampung-ntt-mix');
 const shoes=await run('window.studio.allModules.filter(m=>m.category==="footwear").map(m=>m.id)');
 for(const id of shoes){const x=await run(act('footwear',id));require('footwear '+id,x.test.installed.includes('outfits/lampung-wanita')&&x.test.installed.includes('footwear/'+id)&&x.test.installed.filter(i=>i.startsWith('footwear/')).length===1);report.footwear.push(id)}
 await run(act('footwear','ntt-wanita-footwear'));
 const exprs=await run('[...document.getElementById("expression").options].map(o=>o.value)');
 await run('window.studio.view(0,true)');
 for(const name of exprs){await run(act('viseme','O'));const x=await run(act('expression',name));const face=x.test.face;let signature=JSON.stringify(face),val=Object.values(face).flatMap(x=>Object.values(x));require('expression '+name,x.state.viseme===''&&val.every(v=>Number.isFinite(v)&&v>=0&&v<=1)&&(name==='neutral'?val.every(v=>v===0):val.some(v=>v>0)));report.face.push({name,signature});await capture('release-face-'+name)}
 require('all 16 distinct morph signatures',new Set(report.face.map(e=>e.signature)).size===exprs.length);
 for(const code of ['A','I','U','E','O','MBP','FV','LDT','SZCH']){const v=await run(act('viseme',code));const mouth=Object.entries(v.test.face).filter(([n])=>n.startsWith('Mouth')).flatMap(([n,m])=>Object.entries(m));require('viseme '+code,mouth.some(([n,x])=>n==='viseme_'+code&&x===1)&&mouth.every(([n,x])=>n==='viseme_'+code||x===0));report.visemes.push(code)}
 await run(act('expression','surprise'));await capture('release-expression-surprise');
 await run('window.studio.view(0,false)');
 const rapid=await run(`(async()=>{const set=(id,val)=>{const e=document.getElementById(id);e.value=val;e.dispatchEvent(new Event('change'))};window.studio.seek('Run_In_Place',.4);set('footwear','ntt-pria-footwear');set('headwear','bali-wanita-headwear');set('footwear','ntt-wanita-footwear');set('expression','happy');for(let i=0;i<200&&window.studio.test().loading;i++)await new Promise(r=>setTimeout(r,30));return {state:window.studio.state(),test:window.studio.test()}})()`);
 require('rapid independently changed selection',rapid.test.installed.includes('footwear/ntt-wanita-footwear')&&rapid.test.installed.includes('headwear/bali-wanita-headwear')&&rapid.test.installed.includes('outfits/lampung-wanita')&&rapid.test.motion==='Run_In_Place'&&Math.abs(rapid.test.time-.4)<.005);
 require('no runtime exception',errors.length===0);report.pass=true;fs.writeFileSync(path.join(root,'tests','results','release-regression.json'),JSON.stringify(report,null,2));console.log('RELEASE REGRESSION PASS',report.tests.length,'checks',report.footwear.length,'footwear',exprs.length,'expressions');
}finally{proc.kill();server.close();setTimeout(()=>{try{fs.rmSync(profile,{recursive:true,force:true})}catch{}},500)}
