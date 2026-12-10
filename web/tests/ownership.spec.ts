import {test,expect,Page} from '@playwright/test';
/** Hold actual worker replies at explicit barriers; no sleep-based race assumptions. */
async function controlled(page:Page,hold:string[]=[]){
 await page.addInitScript((initial)=>{
  const Native=window.Worker;
  const gate:any={hold:new Set(initial),queue:[],workers:[],sent:[],release(op:string){const i=this.queue.findIndex((q:any)=>q.op===op);if(i<0)throw Error('missing barrier '+op);const [q]=this.queue.splice(i,1);q.deliver();}};
  (window as any).gate=gate;
  (window as any).Worker=class {
   onmessage:any=null;onerror:any=null;native:Worker;ops=new Map<number,string>();
   constructor(url:string|URL){this.native=new Native(url);gate.workers.push(this);
    this.native.onmessage=e=>{const op=this.ops.get(e.data.id);const deliver=()=>this.onmessage?.(e);if(gate.hold.has(op))gate.queue.push({op,deliver});else deliver();};
    this.native.onerror=e=>this.onerror?.(e);
   }
   postMessage(m:any){gate.sent.push({worker:gate.workers.indexOf(this),op:m.op});this.ops.set(m.id,m.op);this.native.postMessage(m);}
   terminate(){this.native.terminate();}
  };
 },hold);
 await page.goto('./');
}
async function barrier(page:Page,op:string){await page.waitForFunction(op=>(window as any).gate.queue.some((q:any)=>q.op===op),op,{timeout:120000});}
async function release(page:Page,op:string){await page.evaluate(op=>{const g=(window as any).gate;g.hold.delete(op);g.release(op);},op);}
async function ready(page:Page){await page.waitForFunction(()=>!!(window as any).pp?.view&&!((window as any).pp.status?.busy),{},{timeout:120000});}
async function empty(page:Page){
 for(const id of ['seat-hero','seat-other','pot','street-label','turn-status','facts','history','events','selected','ledger','replay-status'])await expect(page.locator('#'+id)).toContainText(/unavailable/i);
 await expect(page.locator('#actions')).toBeEmpty();await expect(page.locator('#result')).toBeEmpty();await expect(page.locator('#research-data')).toBeEmpty();
 await expect(page.locator('#analysis-result')).toContainText('No current calculation');await expect(page.locator('#latency')).toContainText('No current engine timing');
 for(const id of ['step','run','replay-open','replay-prefix','begin','previous','next','end','replay-play','live','calculate','reveal'])await expect(page.locator('#'+id)).toBeDisabled();
 expect(await page.evaluate(()=>(window as any).pp.view)).toBeNull();
}
test('startup repeated resets ignore old initialize finalizers, replies and worker errors',async({page})=>{
 await controlled(page,['boot']);await barrier(page,'boot');
 await page.locator('#reset').click();await page.waitForFunction(()=>(window as any).gate.queue.length===2,{},{timeout:120000});
 await page.locator('#reset').click();await page.waitForFunction(()=>(window as any).gate.queue.length===3,{},{timeout:120000});
 await page.evaluate(()=>{const g=(window as any).gate;g.release('boot');g.release('boot');g.workers[0].onerror(new ErrorEvent('error'));});
 await empty(page);expect(await page.evaluate(()=>(window as any).pp.status.busy)).toBe(true);
 await release(page,'boot');await ready(page);await expect(page.locator('#notice')).toBeHidden();
 expect(await page.evaluate(()=>(window as any).pp.view.commands)).toBe(0);
});
for(const op of ['action','analysis','replay','new'])test(`reset during pending ${op} rejects old continuations and clears discarded visuals`,async({page})=>{
 await controlled(page);await ready(page);const initialSeed=await page.locator('#seed').inputValue();
 await page.evaluate(op=>{const w=window as any;w.gate.hold.add(op);
  if(op==='new'){document.getElementById('new-hand')!.click();return;}
  const v=w.pp.view;const payload=op==='action'?{binding:v.binding,kind:'call',amount:1}:op==='replay'?{partial:true}:{method:'none'};
  void w.pp.send(op,payload);
 },op);
 await barrier(page,op);await page.evaluate(()=>{(window as any).gate.hold.add('boot');});
 await page.locator('#reset').click();await barrier(page,'boot');await empty(page);
 if(op==='new')await expect(page.locator('#seed')).toHaveValue(initialSeed);
 await page.evaluate(()=>{(document.getElementById('seed') as HTMLInputElement).value='700';});
 await release(page,op);await page.evaluate(()=>{(window as any).gate.workers[0].onerror(new ErrorEvent('error'));});
 await empty(page);expect(await page.locator('#seed').inputValue()).toBe('700');
 expect(await page.evaluate(()=>(window as any).pp.status.busy)).toBe(true);
 await release(page,'boot');await ready(page);expect(await page.locator('#seed').inputValue()).toBe('701');
 await expect(page.locator('#notice')).toBeHidden();expect(await page.evaluate(()=>(window as any).pp.view.commands)).toBe(0);
});
test('cancel immediately followed by initialize owns all UI state and timers',async({page})=>{
 await controlled(page);await ready(page);
 await page.evaluate(()=>{const p=(window as any).pp;void p.send('action',{binding:p.view.binding,kind:'call',amount:1});p.cancel();void p.initialize();});
 await ready(page);await expect(page.locator('#notice')).toBeHidden();expect(await page.evaluate(()=>(window as any).pp.view.commands)).toBe(0);
 await page.evaluate(()=>{(window as any).pp.cancel();});await empty(page);
});
test('runtime failure clears terminal, analysis, inspection and financial values',async({page})=>{
 await controlled(page);await ready(page);
 await page.evaluate(async()=>{const w=window as any;await w.pp.send('action',{binding:w.pp.view.binding,kind:'fold',amount:null});});
 await expect(page.locator('#result')).toBeVisible();
 await page.evaluate(()=>{const w=window as any;w.gate.hold.add('analysis');void w.pp.send('analysis',{method:'none'});});await barrier(page,'analysis');
 await page.evaluate(()=>{(window as any).gate.workers[0].onerror(new ErrorEvent('error'));});await empty(page);
});
test('analysis belongs to hand, boundary and supplied assumptions; state changes clear it',async({page})=>{
 await controlled(page);await ready(page);await page.clock.install();await page.clock.pauseAt(new Date());
 const calculate=async()=>{await page.evaluate(async()=>{await (window as any).pp.send('analysis',{method:'none',pot:150,cost:50});});await expect(page.locator('#analysis-result')).toContainText('supplied_assumptions');};
 await calculate();await page.locator('#model-pot').fill('200');await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await page.evaluate(()=>{const w=window as any;w.gate.hold.add('analysis');void w.pp.send('analysis',{method:'none',pot:200,cost:50});});await barrier(page,'analysis');
 await page.locator('#model-cost').fill('70');await release(page,'analysis');await ready(page);await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await calculate();await page.evaluate(async()=>{const p=(window as any).pp;await p.send('action',{binding:p.view.binding,kind:'call',amount:1});});await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await calculate();await page.evaluate(async()=>{await (window as any).pp.send('step');});await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await calculate();await page.evaluate(async()=>{await (window as any).pp.send('replay',{partial:true});});await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await calculate();await page.evaluate(async()=>{await (window as any).pp.send('seek',{index:1});});await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await calculate();await page.evaluate(async()=>{await (window as any).pp.send('live');});await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await calculate();await page.evaluate(async()=>{await (window as any).pp.send('new',{mode:'play'});});await expect(page.locator('#analysis-result')).toContainText('No current calculation');
 await calculate();await page.getByRole('button',{name:'Inspect',exact:true}).click();await expect(page.locator('#analysis-result')).toContainText('No current calculation');
});
test('privileged inspection clears on replay seek, live return and ordinary modes',async({page})=>{
 await controlled(page);await ready(page);
 await page.evaluate(async()=>{const p=(window as any).pp;await p.send('action',{binding:p.view.binding,kind:'call',amount:1});await p.send('replay',{partial:true});});
 await page.getByRole('button',{name:'Inspect',exact:true}).click();
 const reveal=async()=>{await page.locator('#reveal').click();await expect(page.locator('#research-data')).toContainText('Privileged synthetic');await expect(page.locator('#research-data')).toContainText('context');};
 await reveal();await page.locator('#next').click();await expect(page.locator('#research-data')).toBeEmpty();
 await reveal();await page.locator('#live').click();await expect(page.locator('#research-data')).toBeEmpty();
 await reveal();await page.getByRole('button',{name:'Play',exact:true}).click();await expect(page.locator('#research-data')).toBeEmpty();
});


test('discarded scripted timer cannot execute in the newer generation',async({page})=>{
 await controlled(page);await ready(page);await page.clock.install();await page.clock.pauseAt(new Date());
 await page.evaluate(async()=>{const p=(window as any).pp;await p.send('action',{binding:p.view.binding,kind:'call',amount:1});});
 expect(await page.evaluate(()=>(window as any).pp.view.actor)).toBe('p1');
 await page.evaluate(()=>{const w=window as any;w.gate.hold.add('boot');w.pp.cancel();void w.pp.initialize();});await barrier(page,'boot');
 await page.clock.fastForward(2000);await empty(page);
 expect(await page.evaluate(()=>(window as any).gate.sent.filter((r:any)=>r.op==='step'))).toEqual([]);
 await release(page,'boot');await ready(page);expect(await page.evaluate(()=>(window as any).pp.view.commands)).toBe(0);
});
test('idle active worker failure immediately discards the visible hand',async({page})=>{
 await controlled(page);await ready(page);
 await page.evaluate(()=>{(window as any).gate.workers[0].onerror(new ErrorEvent('error'));});
 await empty(page);await expect(page.locator('#notice')).toContainText('could not initialize');
 await page.locator('#reset').click();await ready(page);
 // Real worker JSON serialization failure, not a fabricated engine response.
 await page.evaluate(async()=>{const payload:any={};payload.cycle=payload;await (window as any).pp.send('view',payload);});
 await empty(page);await expect(page.locator('#notice')).toContainText('could not initialize');
});
