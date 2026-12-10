export interface Wire {v:1;session:string;id:number;ok:boolean;data?:any;error?:string;worker_ms?:number;wasm_heap_bytes?:number}
export class EngineClient {
 private worker:Worker|null=null;private session='';private id=0;private generation=0;
 private pending:{id:number;resolve:(r:Wire)=>void;reject:(e:Error)=>void;timer:ReturnType<typeof setTimeout>}|null=null;
 metrics:{op:string;ms:number;heap:number|null}[]=[];
 onFailure:(()=>void)|null=null;
 get busy(){return this.pending!==null;}
 cancel(reason='cancelled'){
  ++this.generation;this.metrics=[];
  const worker=this.worker,pending=this.pending;this.worker=null;this.pending=null;
  worker?.terminate();if(pending){clearTimeout(pending.timer);pending.reject(Error(reason));}
 }
 async start(){
  this.cancel();this.session=crypto.randomUUID();this.id=0;
  const worker=new Worker(new URL('./worker.js',location.href));this.worker=worker;
  const generation=this.generation;
  const owns=()=>this.generation===generation&&this.worker===worker;
  worker.onmessage=e=>{if(!owns())return;const r=e.data as Wire;const p=this.pending;
   if(!p||r.session!==this.session||r.id!==p.id)return;
   clearTimeout(p.timer);this.pending=null;p.resolve(r);
  };
  worker.onerror=()=>{if(!owns())return;this.cancel('runtime-failed');this.onFailure?.();};
  return this.send('boot',{},120000,0);
 }
 send(op:string,payload:Record<string,unknown>={},timeout=15000,bootId?:number):Promise<Wire>{
  if(this.pending)return Promise.reject(Error('busy'));if(!this.worker)return Promise.reject(Error('runtime-unavailable'));
  const id=bootId??++this.id,session=this.session,start=performance.now();
  const worker=this.worker,generation=this.generation;
  const owns=()=>this.generation===generation&&this.worker===worker;
  return new Promise<Wire>((resolve,reject)=>{
   const timer=setTimeout(()=>{if(!owns()||this.pending?.id!==id)return;this.cancel('timeout');},timeout);
   this.pending={id,resolve:r=>{if(!owns())return;this.metrics.push({op,ms:performance.now()-start,heap:r.wasm_heap_bytes??null});if(this.metrics.length>512)this.metrics.shift();resolve(r);},reject,timer};
   try{worker.postMessage({v:1,session,id,op,payload});}catch{if(owns()){clearTimeout(timer);this.pending=null;}reject(Error('invalid-input'));}
  });
 }
}
