/* Classic dedicated worker. Fixed bootstrap code only; no UI-submitted Python. */
const ctx = self as unknown as {postMessage:(data:unknown)=>void;onmessage:((e:MessageEvent)=>void)|null;importScripts:(url:string)=>void;loadPyodide:(config:unknown)=>Promise<any>};
let python:any=null;let session='';let working=false;
const reply=(id:number|null,error:string)=>ctx.postMessage({v:1,session,id,ok:false,error});
ctx.onmessage=async(e:MessageEvent)=>{
 const m=e.data;
 if(working){reply(m?.id??null,'busy');return;}
 working=true;
 try{
  if(m?.op==='boot'){
   if(m.v!==1||m.id!==0||typeof m.session!=='string'||!m.session||m.session.length>64||!/^[\x20-\x7e]+$/.test(m.session)||!m.payload||typeof m.payload!=='object'||Array.isArray(m.payload)||Object.keys(m.payload).length||Object.keys(m).sort().join(',')!=='id,op,payload,session,v'){reply(m?.id??null,'invalid-input');return;}
   if(python){reply(m.id,'already-initialized');return;}
   session=m.session;const start=performance.now();
   const manifest=await(await fetch('./manifest.json')).json();
   for(const [path,hash] of Object.entries(manifest.hashes)){
    const bytes=await(await fetch('./'+path)).arrayBuffer();
    const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(b=>b.toString(16).padStart(2,'0')).join('');
    if(digest!==hash)throw new Error('integrity');
   }
   ctx.importScripts(new URL('./runtime/pyodide.js',location.href).href);
   python=await ctx.loadPyodide({indexURL:new URL('./runtime/',location.href).href,stdout:()=>{},stderr:()=>{}});
   await python.loadPackage('micropip');
   python.globals.set('_pp_wheels',JSON.stringify([new URL(manifest.wheel,location.href).href,new URL(manifest.pokerkit,location.href).href]));
   await python.runPythonAsync(`import json,micropip\nawait micropip.install(json.loads(_pp_wheels),deps=False)\nfrom poker_pro_ai.api.playground import Playground\n`);
   python.globals.set('_pp_session',session);
   python.runPython('_pp=Playground(_pp_session)');
   const fixture=await(await fetch('./checkdown.json')).text();python.globals.set('_pp_fixture',fixture);
   const proof=JSON.parse(python.runPython(`import time,json\nfrom poker_pro_ai.core.hand_replay import load_private_replay\n_t=time.perf_counter()\n_r=load_private_replay(_pp.reference,_pp_fixture)\nassert _r.error is None\nassert _pp.engine.load_replay(_pp_fixture).state.snapshot==_r.states[-1]\njson.dumps({'durable_replay':True,'python':__import__('sys').version,'replay_ms':(time.perf_counter()-_t)*1000})`));
   ctx.postMessage({v:1,session,id:m.id,ok:true,data:{ready:true,load_ms:performance.now()-start,resources:performance.getEntriesByType('resource').map(x=>{const r=x as PerformanceResourceTiming;return {path:new URL(r.name).pathname,transfer_bytes:r.transferSize,encoded_body_bytes:r.encodedBodySize,duration_ms:r.duration};}),...proof,wasm_heap_bytes:python._module?.HEAP8?.buffer?.byteLength??null}});
  }else if(python&&m?.session===session){
   python.globals.set('_pp_request',JSON.stringify(m));
   const start=performance.now();const result=JSON.parse(python.runPython('_pp.json_request(_pp_request)'));
   result.worker_ms=performance.now()-start;result.wasm_heap_bytes=python._module?.HEAP8?.buffer?.byteLength??null;ctx.postMessage(result);
  }else reply(m?.id??null,'runtime-unavailable');
 }catch{reply(m?.id??null,'runtime-failed');}
 finally{working=false;}
};
