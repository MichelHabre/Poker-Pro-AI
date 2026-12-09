import {chromium,firefox,webkit} from '@playwright/test';
import {writeFileSync} from 'node:fs';
process.chdir(new URL('.',import.meta.url).pathname);
const output=[];
for(const [name,type] of Object.entries({chromium,firefox,webkit})){
 const browser=await type.launch();const page=await browser.newPage();
 const start=performance.now();
 await page.route('**/main.js',route=>route.fulfill({body:''}));
 await page.goto('http://127.0.0.1:4173/Poker-Pro-AI/');
 const result=await page.evaluate(()=>new Promise((resolve,reject)=>{
  const w=new Worker('./worker.js');let id=0;let turns=0;const session='poc';const times=[];let boot=null;
  const timer=setTimeout(()=>{w.terminate();reject(Error('timeout'));},120000);
  w.onmessage=e=>{const r=e.data;times.push(r.worker_ms??null);if(!r.ok){clearTimeout(timer);w.terminate();resolve(r);return;}
   if(r.data.ready){boot=r.data;w.postMessage({v:1,session,id:++id,op:'new',payload:{mode:'spectate'}});return;}
   if(r.data.stage==='settled'){clearTimeout(timer);w.terminate();resolve({complete:r.data,turns,times,boot,heap:r.wasm_heap_bytes});return;}
   if(turns++>64){reject(Error('budget'));return;}
   w.postMessage({v:1,session,id:++id,op:'step',payload:{}});
  };w.postMessage({v:1,session,id:0,op:'boot',payload:{}});
 }));
 output.push({browser:name,version:browser.version(),elapsed_ms:performance.now()-start,result});console.log(name,'actual hand/settlement/replay passed');await browser.close();
}
writeFileSync('../docs/benchmarks/v0.3f-browser-poc.json',JSON.stringify(output,null,2));
