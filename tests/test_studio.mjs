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
 await evalJS("window.studio.seek('',0)");await capture('release-studio-pilot');
 let report={initial:await evalJS('window.studio.test()'),presets:[],errors};
 for(const region of ['lampung','minangkabau','bali','jawa','bugis-makassar','dayak','papua','maluku','ntt','aceh','banjar','palembang','betawi']){
  for(const role of ['pria','wanita']){
   const result=await evalJS(`(async()=>{document.getElementById('region').value=${JSON.stringify(region)};document.getElementById('role').value=${JSON.stringify(role)};const ok=await window.studio.preset();window.studio.seek('Run_In_Place',.32);return {ok,...window.studio.test()}})()`);
   report.presets.push({region,role,...result});console.log('PRESET',region,role,result.ok,result.last.modules,result.drawCalls);
   if(!result.ok)throw Error(region+' '+role+' failed');
   await evalJS("window.studio.seek('',0)");await capture('release-'+region+'-'+role)
  }
 }
 for(const reg of ['modern','formal','hero']){const result=await evalJS(`(async()=>{document.getElementById('region').value='${reg}';document.getElementById('role').value='wanita';const ok=await window.studio.preset();return {ok,...window.studio.test()}})()`);report.presets.push({region:reg,role:'wanita',...result});if(!result.ok)throw Error(reg);await capture('release-'+reg)}
 // Cross-region mixing, all 11 actions, neutral/smile/wink/viseme, skin change.
 report.mix=await evalJS(`(async()=>{document.getElementById('region').value='lampung';document.getElementById('role').value='wanita';await window.studio.preset();await window.studio.select('headwear','minangkabau-wanita-headwear');await window.studio.select('necklace','bali-pria-necklace');await window.studio.select('footwear','24-high-top');window.studio.setSkin(4);document.getElementById('expression').value='happy';document.getElementById('expression').dispatchEvent(new Event('change'));document.getElementById('viseme').value='O';document.getElementById('viseme').dispatchEvent(new Event('change'));for(const clip of window.studio.test().last.clips)window.studio.seek(clip,.15);return window.studio.test()})()`);
 await evalJS("window.studio.seek('Jump_Normal',.75)");await capture('release-cross-region-jump');
 report.clothingMix=await evalJS(`(async()=>{await window.studio.select('upper','02-modern-formal');await window.studio.select('lower','jawa-wanita');await window.studio.select('cape','17-jubah-pahlawan');window.studio.seek('',0);return window.studio.test()})()`);if(!report.clothingMix.last.state.slots.upper||!report.clothingMix.last.state.slots.lower||!report.clothingMix.last.state.slots.cape)throw Error('Clothing override not selected');await capture('release-clothing-mix');
 await evalJS(`(async()=>{document.getElementById('role').value='wanita';document.getElementById('region').value='lampung';await window.studio.preset();window.studio.seek('',0);window.studio.view(180,true);return true})()`);await capture('release-siger-rear');
 await evalJS(`(()=>{window.studio.view(0,true);window.studio.setSkin(2);document.getElementById('expression').value='surprise';document.getElementById('expression').dispatchEvent(new Event('change'));document.getElementById('viseme').value='O';document.getElementById('viseme').dispatchEvent(new Event('change'));return true})()`);await capture('release-surprise');
 await evalJS('window.studio.view(0,false)');
 await c('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await evalJS("window.studio.seek('',0)");await capture('release-studio-mobile');
 report.mobile=await evalJS('({width:innerWidth,scroll:document.documentElement.scrollWidth,stage:document.getElementById("stage").getBoundingClientRect().width})');
 report.pass=report.presets.every(p=>p.ok)&&report.initial.clips===11&&report.initial.regions===9&&errors.length===0;fs.writeFileSync(path.join(root,'tests','results','browser.json'),JSON.stringify(report,null,2));console.log('BROWSER QA',report.pass,report.presets.length,errors);ws.close();if(!report.pass)process.exitCode=1;
}finally{proc.kill();server.close();setTimeout(()=>{try{fs.rmSync(profile,{recursive:true,force:true})}catch{}},500)}
