import {test,expect} from '@playwright/test';
import {readFileSync} from 'node:fs';
const reference=JSON.parse(readFileSync(new URL('./native-reference.json',import.meta.url),'utf8'));
const ready=async(page:any)=>{await page.goto('./');await page.waitForFunction(()=>!!(window as any).pp?.view,{}, {timeout:120000});};
test('actual worker reproduces all native selected responses, actions and replay boundaries',async({page})=>{
 await page.route('**/main.js',route=>route.fulfill({body:''}));await page.goto('./');
 const results=await page.evaluate(async(ref:any)=>{
  const worker=new Worker('./worker.js');const ask=(m:any)=>new Promise<any>(resolve=>{worker.onmessage=e=>resolve(e.data);worker.postMessage(m);});
  const invalid=await ask({v:2,session:ref.session,id:0,op:'boot',payload:{}});if(invalid.error!=='invalid-input')throw Error('boot validation');
  const boot=await ask({v:1,session:ref.session,id:0,op:'boot',payload:{}});if(!boot.ok)throw Error(boot.error);
  const sorted=(x:any):any=>Array.isArray(x)?x.map(sorted):x!==null&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])])):x;
  const mismatches=[];let count=0;
  for(const row of ref.operations){const r=await ask(row.request);delete r.worker_ms;delete r.wasm_heap_bytes;
   const bytes=new TextEncoder().encode(JSON.stringify(sorted(r)));const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(b=>b.toString(16).padStart(2,'0')).join('');
   if(digest!==row.expected_sha256)mismatches.push({index:count,op:row.request.op,error:r.error??null});count++;
  }
  worker.terminate();return {boot,count,mismatches};
 },reference);
 expect(results.boot.data.durable_replay).toBe(true);expect(results.count).toBe(reference.operations.length);expect(results.mismatches).toEqual([]);
});
test('Play controls use exact advertised amounts; partial replay is read-only',async({page})=>{
 await ready(page);await expect(page.getByRole('button',{name:'Call 1',exact:true})).toBeEnabled();
 await page.getByRole('button',{name:'Max 200',exact:true}).click();expect(await page.locator('#wager').inputValue()).toBe('200');
 await page.locator('#wager').fill('6');await page.getByRole('button',{name:'Raise',exact:true}).dblclick();
 await page.waitForFunction(()=>(window as any).pp.view.actions.length>=2);
 expect(await page.evaluate(()=>(window as any).pp.view.actions[0].action)).toEqual({kind:'raise',amount:6});
 expect(await page.evaluate(()=>(window as any).pp.view.actions.filter((a:any)=>a.action.kind==='raise').length)).toBe(1);
 await page.getByRole('button',{name:'Replay partial prefix'}).click();await expect(page.locator('#turn-status')).toContainText('read-only');
 await expect(page.getByRole('button',{name:'Raise',exact:true})).toHaveCount(0);await page.getByRole('button',{name:'Last replay state'}).click();await page.getByRole('button',{name:'Return live'}).click();
});
test('Spectate is bounded, public and pausable; Inspect is explicitly privileged',async({page})=>{
 await ready(page);await page.getByRole('button',{name:'Spectate',exact:true}).click();await page.waitForFunction(()=>(window as any).pp.view.mode==='spectate');
 expect(await page.evaluate(()=>(window as any).pp.view.players.map((p:any)=>p.cards))).toEqual([[],[]]);
 await page.locator('#speed').selectOption('250');await page.getByRole('button',{name:'Single step',exact:true}).click();
 await page.waitForFunction(()=>(window as any).pp.view.commands===1);await page.getByRole('button',{name:'Start',exact:true}).click();
 await page.getByRole('button',{name:'Pause',exact:true}).click();const stopped=await page.evaluate(()=>(window as any).pp.view.commands);await page.waitForTimeout(500);expect(await page.evaluate(()=>(window as any).pp.view.commands)).toBe(stopped);
 await page.getByRole('button',{name:'Inspect',exact:true}).click();await expect(page.locator('#research-data')).toBeEmpty();await page.getByRole('button',{name:'Reveal research fields'}).click();await expect(page.locator('#research-data')).toContainText('Privileged synthetic research');
 await page.getByRole('button',{name:'Play',exact:true}).click();await expect(page.locator('#research-data')).toBeEmpty();await expect(page.locator('#research')).toBeHidden();
});
test('complete showdown, mathematical limits, replay playback and final balances',async({page})=>{
 await ready(page);await page.evaluate(async()=>{const pp=(window as any).pp;await pp.send('new',{mode:'play',demo:'check-call'});for(let i=0;i<16&&!pp.view.final;i++){if(pp.view.actor==='p0'){const d=pp.view.legal.find((d:any)=>['check','call'].includes(d.kind));await pp.send('action',{binding:pp.view.binding,kind:d.kind,amount:d.minimum});}else await pp.send('step');}});
 await expect(page.locator('#result')).toContainText('final');expect(await page.evaluate(()=>(window as any).pp.view.zero_sum_profit)).toBe(true);
 await page.locator('#method').selectOption('sampled');await page.getByRole('button',{name:'Calculate scenario'}).click();await expect(page.locator('#analysis-result')).toContainText('monte_carlo');await expect(page.locator('#analysis-result')).toContainText('actual hidden cards never used');
 await page.locator('#method').selectOption('exact');await page.getByRole('button',{name:'Calculate scenario'}).click();await expect(page.locator('#notice')).toContainText('budget');
 await page.getByRole('button',{name:'Replay hand',exact:true}).click();await page.getByRole('button',{name:'Next decision'}).click();await expect(page.locator('#replay-status')).toContainText('2 /');
 await page.getByRole('button',{name:'Last replay state'}).click();await expect(page.locator('#result')).toBeVisible();await page.getByRole('button',{name:'First replay state'}).click();await page.getByRole('button',{name:'Play replay'}).click();await expect(page.getByRole('button',{name:'Pause replay'})).toBeVisible();await page.getByRole('button',{name:'Pause replay'}).click();
});
test('runtime failure, reload cancellation and stale messages never replace the new hand',async({page})=>{
 await page.route('**/manifest.json',route=>route.abort());await page.goto('./');await expect(page.locator('#notice')).toContainText('could not initialize',{timeout:120000});await page.unroute('**/manifest.json');
 await page.getByRole('button',{name:'Reset runtime / cancel'}).click();await page.waitForFunction(()=>!!(window as any).pp?.view,{}, {timeout:120000});
 const old=await page.evaluate(()=>(window as any).pp.view.binding.hand.namespace);
 await page.getByRole('button',{name:'Reset runtime / cancel'}).dblclick();await page.waitForFunction((s)=>(window as any).pp.view?.binding.hand.namespace!==s&&!!(window as any).pp.view,old,{timeout:120000});
 expect(await page.evaluate(()=>(window as any).pp.view.commands)).toBe(0);await expect(page.locator('#notice')).toBeHidden();
});
test('responsive layout, keyboard controls and reduced motion',async({page})=>{
 await page.emulateMedia({reducedMotion:'reduce'});await ready(page);
 for(const width of [1440,768,390]){await page.setViewportSize({width,height:1000});expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);}
 await page.getByRole('button',{name:'Call 1',exact:true}).focus();await page.keyboard.press('Enter');await page.waitForFunction(()=>(window as any).pp.view.commands>=1);
 await expect(page.locator('#history')).toContainText('Call');
});
