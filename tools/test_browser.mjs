import fs from 'node:fs';import path from 'node:path';import http from 'node:http';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const vendor=process.env.THREE_DIR;const chrome=process.env.CHROME_BIN;
if(!vendor||!chrome)throw Error('Set THREE_DIR and CHROME_BIN to local installations');
const mime={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.glb':'model/gltf-binary','.png':'image/png'};
const server=http.createServer((req,res)=>{const uri=new URL(req.url,'http://localhost').pathname,fromVendor=uri.startsWith('/vendor/'),base=fromVendor?vendor:root;const p=path.resolve(base,'.'+(fromVendor?uri.slice('/vendor'.length):uri));if(!p.startsWith(path.resolve(base)+path.sep)||!fs.existsSync(p)||!fs.statSync(p).isFile()){res.writeHead(404);return res.end()};res.setHeader('Content-Type',mime[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res)});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const port=server.address().port;
const profile=fs.mkdtempSync(path.join(root,'qa','chrome-profile-'));
const proc=spawn(chrome,['--headless=new','--disable-background-networking','--disable-dev-shm-usage','--no-first-run','--no-default-browser-check','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+profile,'http://127.0.0.1:'+port+'/qa/browser-test.html'],{stdio:['ignore','ignore','ignore']});
try{
 const delay=ms=>new Promise(r=>setTimeout(r,ms));let file=path.join(profile,'DevToolsActivePort');for(let i=0;i<100&&!fs.existsSync(file);i++)await delay(200);
 const dbg=Number(fs.readFileSync(file,'utf8').split('\n')[0]);let pages;for(let i=0;i<60;i++){pages=await fetch('http://127.0.0.1:'+dbg+'/json/list').then(x=>x.json());if(pages.some(p=>p.type==='page'&&p.url.includes('browser-test.html')))break;await delay(200)}
 const page=pages.find(p=>p.type==='page'&&p.url.includes('browser-test.html'));const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});let next=1;const pending=new Map;ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id&&pending.has(d.id)){pending.get(d.id)(d);pending.delete(d.id)}};
 const c=(method,params={})=>new Promise(resolve=>{let id=next++;pending.set(id,resolve);ws.send(JSON.stringify({id,method,params}))});
 await c('Page.enable');await c('Emulation.setDeviceMetricsOverride',{width:720,height:720,deviceScaleFactor:1,mobile:false});
 let q;for(let i=0;i<40;i++){q=await c('Runtime.evaluate',{expression:'typeof window.qa',returnByValue:true});if(q.result?.result?.value==='object')break;await delay(250)}
 const v=await c('Runtime.evaluate',{expression:'window.qa',awaitPromise:true,returnByValue:true});let result=v.result?.result?.value||v;fs.writeFileSync(path.join(root,'qa','threejs-validation.json'),JSON.stringify(result,null,2));const shot=await c('Page.captureScreenshot',{format:'png'});if(shot.result?.data)fs.writeFileSync(path.join(root,'previews','threejs-assembly.png'),Buffer.from(shot.result.data,'base64'));console.log(JSON.stringify({files:result.files,passed:result.passed,error:result.error,assembly:result.assembly}));ws.close();if(result.error||result.files!==result.passed)process.exitCode=1;
}finally{proc.kill();server.close()}
