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
 const result=await evalJS(`(async()=>{
 const wait=()=>new Promise(r=>setTimeout(r,600));
 const choose=(id,val)=>{const el=document.getElementById(id);el.value=val;el.dispatchEvent(new Event('change'))};
 choose('region','lampung');choose('role','wanita');await window.studio.preset();
 choose('region','ntt');await wait();
 const afterBrowse=window.studio.state().slots.outfits;
 choose('footwear','ntt-wanita-footwear');await wait();
 const afterFootwear=window.studio.state();
 choose('viseme','O');choose('expression','angry');const afterExpression=window.studio.state();
 return {afterBrowse,afterFootwear,afterExpression,detail:document.getElementById('details').innerText};
 })()`);
 console.log(JSON.stringify(result,null,2));if(result.afterBrowse!=='lampung-wanita'||result.afterFootwear.slots.outfits!=='lampung-wanita'||result.afterFootwear.slots.footwear!=='ntt-wanita-footwear'||result.afterExpression.viseme!=='')throw Error('Regression: browsing preset or selecting expression resets/locks unrelated selection');
}finally{proc.kill();server.close();setTimeout(()=>{try{fs.rmSync(profile,{recursive:true,force:true})}catch{}},500)}
