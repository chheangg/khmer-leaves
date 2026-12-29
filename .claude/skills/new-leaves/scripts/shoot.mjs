import {spawn} from 'child_process'; import {writeFileSync,readFileSync,existsSync} from 'fs';
// Photographs the pages made by sheets.py (about 85 seconds a run; run again until none are left).
import {fileURLToPath} from 'url';
const S=fileURLToPath(new URL('../../../../data/work/',import.meta.url)),P=JSON.parse(readFileSync(S+'proof/pages.json')).filter(n=>!existsSync(S+'proof/'+n+'.png')),sleep=t=>new Promise(r=>setTimeout(r,t));
const c=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--remote-debugging-port=9334','--allow-file-access-from-files','--user-data-dir='+S+'prof_shoot','--hide-scrollbars','about:blank'],{stdio:'ignore'}),end=Date.now()+85000;
let T;for(let i=0;i<60&&!T;i++){await sleep(300);try{T=(await(await fetch('http://127.0.0.1:9334/json')).json()).find(t=>t.type==='page')}catch{}}
const ws=new WebSocket(T.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const Q=new Map();ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){Q.get(d.id)?.(d.result);Q.delete(d.id)}};
const s=(method,params={})=>new Promise(r=>{Q.set(++id,r);ws.send(JSON.stringify({id,method,params}))});await s('Page.enable');let n=0;
for(const p of P){if(Date.now()>end)break;await s('Emulation.setDeviceMetricsOverride',{width:1540,height:800,deviceScaleFactor:1,mobile:false});await s('Page.navigate',{url:'file://'+S+'proof/'+p+'.html'});await sleep(220);const h=(await s('Runtime.evaluate',{expression:'Promise.all([...document.images].map(i=>i.decode().catch(()=>0))).then(()=>document.documentElement.scrollHeight)',awaitPromise:true,returnByValue:true})).result?.value||1500;const d=(await s('Page.captureScreenshot',{captureBeyondViewport:true,clip:{x:0,y:0,width:1540,height:h,scale:1}})).data;writeFileSync(S+'proof/'+p+'.png',Buffer.from(d,'base64'));n++}
console.log(n,'of',P.length);c.kill();process.exit()
