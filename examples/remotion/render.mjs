import {bundle} from '@remotion/bundler';import {selectComposition,renderStill} from '@remotion/renderer';import path from 'node:path';import {fileURLToPath} from 'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url));const url=await bundle({entryPoint:path.join(dir,'index.jsx'),publicDir:path.join(dir,'public')});
const options={serveUrl:url,id:'IndoCharDemo',browserExecutable:process.env.CHROME_BIN,chromiumOptions:{gl:'swangle',flags:{'enable-unsafe-swiftshader':true}}};
const composition=await selectComposition(options);
for(const frame of [0,11,23,40])await renderStill({composition,serveUrl:url,frame,output:path.resolve(dir,'../../previews/remotion-frame-'+frame+'.png'),browserExecutable:options.browserExecutable,chromiumOptions:options.chromiumOptions,overwrite:true});
console.log('REMOTION PASS: frames 0, 11, 23, 40');
