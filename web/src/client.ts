export interface Wire {v:1;session:string;id:number;ok:boolean;data?:any;error?:string;worker_ms?:number;wasm_heap_bytes?:number}
export class EngineClient {
 private worker:Worker|null=null;private session='';private id=0;
 private pending:{id:number;resolve:(r:Wire)=>void;reject:(e:Error)=>void;timer:ReturnType<typeof setTimeout>}|null=null;
 metrics:{op:string;ms:number;heap:number|null}[]=[];
 get busy(){return this.pending!==null;}
 cancel(){this.worker?.terminate();this.worker=null;if(this.pending){clearTimeout(this.pending.timer);this.pending.reject(Error('cancelled'));this.pending=null;}}
 async start(){this.cancel();this.session=crypto.randomUUID();this.id=0;this.worker=new Worker(new URL('./worker.js',location.href));
  this.worker.onmessage=e=>{const r=e.data as Wire;const p=this.pending;if(!p||r.session!==this.session||r.id!==p.id)return;clearTimeout(p.timer);this.pending=null;p.resolve(r);};
  this.worker.onerror=()=>{const p=this.pending;this.cancel();p?.reject(Error('runtime-failed'));};
  return this.send('boot',{},120000,0);
 }
 send(op:string,payload:Record<string,unknown>={},timeout=15000,bootId?:number):Promise<Wire>{
  if(this.pending)return Promise.reject(Error('busy'));if(!this.worker)return Promise.reject(Error('runtime-unavailable'));
  const id=bootId??++this.id;const session=this.session;const start=performance.now();
  return new Promise<Wire>((resolve,reject)=>{const timer=setTimeout(()=>{this.cancel();reject(Error('timeout'));},timeout);
   this.pending={id,resolve:r=>{this.metrics.push({op,ms:performance.now()-start,heap:r.wasm_heap_bytes??null});if(this.metrics.length>512)this.metrics.shift();resolve(r);},reject,timer};
   this.worker!.postMessage({v:1,session,id,op,payload});
  });
 }
}
