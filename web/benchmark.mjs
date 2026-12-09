/** Small bounded actual-worker workloads; fresh browser context then HTTP-cache warm worker. */
import {chromium,firefox,webkit} from '@playwright/test';
import {readFileSync,writeFileSync,readdirSync,statSync} from 'node:fs';
import os from 'node:os';
import {execFileSync} from 'node:child_process';
process.chdir(new URL('.',import.meta.url).pathname);
const report={schema:1,measured_at:new Date().toISOString(),source:execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim(),note:'Uncommitted candidate tree; exact asset SHA256 manifest retained. Local loopback, no throttling. WASM committed linear heap is not RSS. No decision/strategy latency measurement.',environment:{platform:os.platform(),release:os.release(),arch:os.arch(),cpu:os.cpus()[0].model,ram_bytes:os.totalmem(),node:process.version},manifest:JSON.parse(readFileSync('dist/manifest.json')),assets:[],browsers:[]};
function walk(path){for(const n of readdirSync(path)){const p=path+'/'+n;if(statSync(p).isDirectory())walk(p);else report.assets.push({path:p.slice(5),bytes:statSync(p).size});}}walk('dist');
for(const [name,type] of Object.entries({chromium,firefox,webkit})){
 const browser=await type.launch();const context=await browser.newContext();const page=await context.newPage();await page.goto('http://127.0.0.1:4173/Poker-Pro-AI/NOTICES.txt');
 const runs=[];
 for(const cache of ['fresh-context','warm-worker'])runs.push(await page.evaluate(async(cache)=>{
  const before=performance.now();const worker=new Worker('./worker.js');let id=0;const session='benchmark';let ticks=0,maxGap=0,last=performance.now();const timer=setInterval(()=>{const now=performance.now();maxGap=Math.max(maxGap,now-last);last=now;ticks++;},16);
  const ask=(op,payload={},boot=false)=>new Promise((resolve,reject)=>{const t=performance.now();const timeout=setTimeout(()=>{worker.terminate();reject(Error('bounded timeout'));},120000);worker.onmessage=e=>{clearTimeout(timeout);const r=e.data;if(!r.ok)reject(Error(r.error));else resolve({wall_ms:performance.now()-t,worker_ms:r.worker_ms??null,heap:r.wasm_heap_bytes??r.data.wasm_heap_bytes,data:r.data});};worker.postMessage({v:1,session,id:boot?0:++id,op,payload});});
  const boot=await ask('boot',{},true);const boot_wall_ms=performance.now()-before;const init=await ask('new',{mode:'spectate',demo:'check-call'});const observations=[];for(let i=0;i<20;i++){const r=await ask('view');observations.push({wall_ms:r.wall_ms,worker_ms:r.worker_ms});}
  const handStart=performance.now(),actions=[];let current=init;for(let n=0;n<64&&!current.data.final;n++){current=await ask('step');actions.push({wall_ms:current.wall_ms,worker_ms:current.worker_ms});}if(!current.data.final)throw Error('not complete');const complete_hand_ms=performance.now()-handStart;
  const replay=await ask('replay');await ask('live');await ask('new',{mode:'play',demo:'check-call'});let v=(await ask('view')).data;for(let n=0;n<64&&!v.final;n++){if(v.actor==='p0'){const d=v.legal.find(d=>d.kind==='call'||d.kind==='check');v=(await ask('action',{binding:v.binding,kind:d.kind,amount:d.minimum})).data;}else v=(await ask('step')).data;}
  const math=await ask('analysis',{method:'sampled',samples:100});const mem=performance.memory?{used_js_heap_bytes:performance.memory.usedJSHeapSize,scope:'Chromium nonstandard main-page JS heap only'}:null;
  clearInterval(timer);worker.terminate();return {cache,boot_wall_ms,worker_load_ms:boot.data.load_ms,resources:boot.data.resources,startup_and_ipc_residual_ms:boot_wall_ms-boot.data.load_ms,durable_fixture_replay_ms:boot.data.replay_ms,python:boot.data.python,wasm_heap_bytes:math.heap,init_ms:init.wall_ms,observations,actions,complete_hand_ms,replay_ms:replay.wall_ms,math_100_samples_ms:math.wall_ms,math_method:math.data.method,math_outcomes:math.data.outcomes,main_thread:{ticks,max_interval_ms:maxGap,nominal_interval_ms:16},memory:mem};
 },cache));
 report.browsers.push({name,version:browser.version(),runs});console.log(name,'measured');await browser.close();
}
writeFileSync('../docs/benchmarks/v0.3f-browser-resources-final.json',JSON.stringify(report,null,2)+'\n');
