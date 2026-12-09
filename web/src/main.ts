import {EngineClient} from './client';
type Legal={kind:string;minimum:number|null;maximum:number|null;amount_kind:string};
type Player={id:string;name:string;stack:number;starting:number;street_contribution:number;committed:number;folded:boolean;all_in:boolean;cards:string[]};
type View={engine_version:string;rules:string;execution:string;binding:any;mode:string;stage:string;street:string;actor:string|null;button:number;blinds:number[];players:Player[];board:string[];escrow:number;legal:Legal[];events:any[];actions:any[];refunds:any[];settlement:any;final:any;information:any;chip_conservation:boolean;zero_sum_profit:boolean|null;replay:{active:boolean;index:number;length:number};commands:number;terminal_reason:string|null};
const $=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as T;
const input=(id:string)=>$(id) as HTMLInputElement;const value=(id:string)=>input(id).value;
const esc=(s:unknown)=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));
const pretty=(v:unknown)=>JSON.stringify(v,null,2);
const cap=(s:string)=>s[0]?.toUpperCase()+s.slice(1);
const engine=new EngineClient();let current:View|null=null;let ready=false;let busy=false;let mode='play';let running=false;let playback=false;let timer:ReturnType<typeof setTimeout>|null=null;let handCount=1;let bootData:any=null;let lastWorkerMs:number|null=null;
let generation=0,contextRevision=0,assumptionsRevision=0,timerTicket=0,newHandTicket=0;
const owns=(owner:number)=>owner===generation;
function clearAnalysis(){++assumptionsRevision;$('analysis-result').textContent='No current calculation. Explicit terminal common-pot assumptions only.';}
function clearDerived(){++contextRevision;clearAnalysis();$('research-data').textContent='';}
function discard(){++generation;++newHandTicket;stop();engine.cancel();ready=false;busy=false;current=null;bootData=null;lastWorkerMs=null;clearDerived();message('');render();}
function stop(){++timerTicket;running=false;playback=false;if(timer)clearTimeout(timer);timer=null;}
function message(s:string){$('notice').hidden=!s;$('notice').textContent=s;}
function error(code:string){const names:Record<string,string>={'budget':'This calculation or demonstration exceeds the validated browser budget. Choose a smaller scenario or start a new hand.','invalid-input':'Check the supplied fields. The engine rejected this request without changing the hand.','stale':'This request belongs to an older state. Use the current controls.','timeout':'The worker exceeded its time budget and was stopped. Reset the runtime to continue.','cancelled':'Operation cancelled; private worker session discarded.','engine-failed':'The engine could not complete that operation. Reset the runtime to continue.','runtime-failed':'Browser Python could not initialize. Check local assets, then reset to retry.'};return names[code]??'The engine rejected this operation ('+code+').';}
function cards(items:string[],count:number,backs=false){return Array.from({length:count},(_,i)=>{const c=items[i];if(!c)return `<span class="card ${backs?'back':'empty'}" aria-label="${backs?'Unrevealed card':'Empty board slot'}">${backs?'♠':'·'}</span>`;const suits:Record<string,string>={s:'♠',h:'♥',d:'♦',c:'♣'};const suit=suits[c[1]];return `<span class="card ${'hd'.includes(c[1])?'red':''}" aria-label="${esc(c)}"><span class="rank">${c[0]==='T'?'10':esc(c[0])}</span><span class="suit">${suit}</span><span class="center-suit" aria-hidden="true">${suit}</span></span>`;}).join('');}
function seat(p:Player,i:number){const final=current?.final?.entries.find((e:any)=>e.player===p.id);return `<div class="hole-cards">${cards(p.cards,2,true)}</div><div class="seat-info"><span class="name">${esc(p.name)}${p.id==='p1'||current?.mode==='spectate'?' · scripted':''}</span><span class="balance">${final?final.final_stack:p.stack}<small>${final?'final balance':'chips'}</small></span><span class="position" title="${current?.button===i?'Dealer / small blind':'Big blind'}">${current?.button===i?'D':'BB'}</span><span class="condition">${p.folded?'FOLDED':p.all_in?'ALL-IN':current?.actor===p.id?'TO ACT':''}</span></div>`;}
function render(){
 document.querySelectorAll<HTMLButtonElement>('[data-mode]').forEach(b=>{b.setAttribute('aria-pressed',String(b.dataset.mode===mode));b.disabled=busy||!ready;});
 ($('setup').querySelector('button[type=submit]') as HTMLButtonElement).disabled=busy||!ready;
 $('mode-title').textContent=mode==='play'?'Your seat at the table.':mode==='spectate'?'Watch the engine unfold.':'Look inside every decision.';
 $('mode-description').textContent=mode==='play'?'A real poker engine. A transparent playground. All chips simulated.':mode==='spectate'?'Two scripted players. Public information. Every transition from Python.':'Selected state, mathematical assumptions and verifiable accounting.';
 $('spectate-controls').hidden=mode!=='spectate';$('research').hidden=mode!=='inspect';$('analysis-panel').hidden=current?.mode==='spectate';
 $('loading').hidden=ready;$('load-progress').hidden=!busy;
 $('load-title').textContent=busy?'Bringing Python to the table':'Runtime unavailable';
 $('load-detail').textContent=busy?'The first load downloads a local browser runtime.':'Reset the runtime to start a new simulation.';$('runtime-light').classList.toggle('ready',ready);
 $('runtime-status').textContent=!ready?(busy?'Preparing browser Python…':'Runtime unavailable'):busy?'Engine executing…':'Python runtime ready';
 for(const id of ['new-hand','step','replay-open','replay-prefix','begin','previous','next','end','replay-play','live','calculate','reveal'])($(id) as HTMLButtonElement).disabled=busy||!ready;
 if(!current){
  $('board').innerHTML=cards([],5);
  for(const id of ['seat-hero','seat-other']){$(id).innerHTML='<div class="seat-info"><span class="name">Player unavailable</span><span class="balance">—</span></div>';$(id).classList.remove('active','folded');}
  for(const id of ['actions','street-chips','result','research-data'])$(id).textContent='';
  $('actions').hidden=true;$('result').hidden=true;
  for(const id of ['pot','street-label','turn-status','facts','history','events','selected','ledger','replay-status'])$(id).textContent='Unavailable — no active hand';
  $('analysis-result').textContent='No current calculation. Runtime unavailable.';
  $('latency').textContent='No current engine timing';$('run-count').textContent='No active demonstration';
  $('run').textContent='Start';($('run') as HTMLButtonElement).disabled=true;
  $('replay-play').textContent='Play replay';return;
 }

 const s=current;for(let i=0;i<2;i++){const id=i===0?'seat-hero':'seat-other';$(id).innerHTML=seat(s.players[i],i);$(id).classList.toggle('active',s.actor===s.players[i].id);$(id).classList.toggle('folded',s.players[i].folded);}
 $('board').innerHTML=cards(s.board,5);$('street-label').textContent=cap(s.street)+(s.final?' · settled':'');
 $('pot').innerHTML=s.final?`<span>Contested settlement ${s.final.pots.length===1?'pot':'pots'}</span><b>${s.final.pots.map((p:any)=>p.amount).join(' + ')} <small>chips</small></b>`:`<span>Committed escrow · pre-settlement</span><b><i class="chip"></i>${s.escrow}</b>`;
 $('street-chips').innerHTML=s.players.map((p,i)=>p.street_contribution?`<span class="wager ${i?'top':'bottom'}">${p.street_contribution}</span>`:'').join('');
 $('result').hidden=!s.final;if(s.final){$('result').innerHTML=`<b>${s.final.winners.map((id:string)=>s.players.find(p=>p.id===id)?.name).join(' & ')} ${s.final.winners.length>1?'split the pot':'wins'} · ${s.final.reason==='showdown'?'Showdown':'Fold settlement'}</b><small>${s.final.entries.map((e:any)=>`${s.players.find(p=>p.id===e.player)?.name}: ${e.final_stack} final · ${e.profit>=0?'+':''}${e.profit} net · ${e.old_returns} returned`).join(' &nbsp; / &nbsp; ')}</small>`;}
 const human=s.mode==='play'&&s.actor==='p0'&&!s.replay.active&&mode==='play';
 $('turn-status').textContent=s.replay.active?`Replay · boundary ${s.replay.index+1} of ${s.replay.length} · read-only`:s.final?'Hand complete. Final balances are absolute; this is an independent simulated hand.':human?'Your action. All available amounts come from the engine.':mode==='spectate'?`Script ${s.actor==='p0'?1:2} to act · ${value('demo')}`:mode==='inspect'?'Inspect the selected state; return to Play or Spectate to act.':'Scripted opponent is acting…';
 $('actions').hidden=!human;
 if(human){const simple=s.legal.filter(d=>!['bet','raise'].includes(d.kind));const wager=s.legal.find(d=>['bet','raise'].includes(d.kind));$('actions').innerHTML=simple.map(d=>`<button data-action="${d.kind}" ${busy?'disabled':''} class="${d.kind==='call'||d.kind==='check'?'primary':''}">${cap(d.kind)}${d.minimum!==null?' '+d.minimum:''}</button>`).join('')+(wager?`<div class="wager-control"><label>${wager.kind==='raise'?'Raise to · street total':'Bet · additional chips'}<input id="wager" type="number" min="${wager.minimum}" max="${wager.maximum}" step="1" value="${wager.minimum}" ${busy?'disabled':''}></label><button id="maximum" ${busy?'disabled':''}>Max ${wager.maximum}</button><button data-action="${wager.kind}" ${busy?'disabled':''}>${cap(wager.kind)}</button></div>`:'');}
 $('run').textContent=running?'Pause':'Start';($('run') as HTMLButtonElement).disabled=!ready||busy||s.replay.active;
 $('run-count').textContent=`Hand ${handCount} / ${value('hand-limit')} · scripted, not trained`;
 $('latency').textContent=lastWorkerMs===null?'Local execution · no external backend':`Last engine request ${lastWorkerMs.toFixed(1)} ms · worker`;
 $('replay-status').textContent=s.replay.active?`${s.replay.index+1} / ${s.replay.length} · ${cap(s.street)}`:'Accepted decision boundaries';
 for(const id of ['begin','previous','next','end','replay-play','live'])($(id) as HTMLButtonElement).disabled=busy||!s.replay.active;
 for(const id of ['begin','previous'])($(id) as HTMLButtonElement).disabled=busy||!s.replay.active||s.replay.index===0;
 for(const id of ['end','next'])($(id) as HTMLButtonElement).disabled=busy||!s.replay.active||s.replay.index===s.replay.length-1;
 ($('step') as HTMLButtonElement).disabled=busy||!!s.final||s.replay.active;
 ($('replay-open') as HTMLButtonElement).disabled=busy||!s.final;($('replay-prefix') as HTMLButtonElement).disabled=busy||!!s.final||s.commands===0;
 $('replay-play').textContent=playback?'Pause replay':'Play replay';
 const facts=[['Engine / rules',`${s.engine_version} / ${s.rules}`],['Lifecycle',s.stage],['Actor',s.actor??'none'],['Public event revision',s.binding.revision],['Initial chips',s.players.map(p=>p.starting).join(' / ')],['Committed chips',s.players.map(p=>p.committed).join(' / ')],['Street contributions',s.players.map(p=>p.street_contribution).join(' / ')],['Recorded refunds',s.refunds.length],['Chip conservation',s.chip_conservation?'verified':'FAILED'],['Final profit sum',s.zero_sum_profit===null?'awaiting settlement':s.zero_sum_profit?'zero · verified':'FAILED']];
 $('facts').innerHTML=facts.map(([k,v])=>`<div class="fact"><span>${k}</span><b class="${String(v).includes('verified')?'pass':''}">${esc(v)}</b></div>`).join('');
 let street='';$('history').innerHTML=s.actions.length?s.actions.map(a=>{let h='';if(a.round!==street){street=a.round;h=`<li class="round">${esc(a.round)}</li>`;}return h+`<li><span>${s.players.find(p=>p.id===a.player.value)?.name} <small>${a.all_in?'ALL-IN':''}</small></span><span>${cap(a.action.kind)} ${a.action.amount??''}</span></li>`;}).join(''):'<li class="empty">The first action is yours to explore.</li>';
 $('events').textContent=pretty(s.events);$('selected').textContent=pretty({execution:s.execution,legal:s.legal,information:s.information,players:s.players,board:s.board});$('ledger').textContent=pretty(s.final?{absolute:s.final,ledger:s.settlement}:'Awaiting terminal settlement');
}
async function perform(op:string,payload:Record<string,unknown>={}):Promise<boolean>{
 if(busy||!ready)return false;
 const owner=generation;
 if(op!=='analysis'&&op!=='inspect')clearDerived();
 else if(op==='analysis')clearAnalysis();
 else $('research-data').textContent='';
 const context=contextRevision,assumptions=assumptionsRevision;
 const provenance={binding:current?.binding,replay:current?.replay,mode};
 busy=true;message('');render();
 try{
  const r=await engine.send(op,payload);if(!owns(owner))return false;
  lastWorkerMs=r.worker_ms??null;
  if(!r.ok){
   if(r.error==='runtime-failed'||r.error==='runtime-unavailable'){discard();message(error('runtime-failed'));}
   else{message(error(r.error??'engine-failed'));stop();}
   return false;
  }
  if(r.data.rejected){message(error(r.data.rejected));stop();if(r.data.view){clearDerived();current=r.data.view;}return false;}
  if(op==='analysis'){
   if(context!==contextRevision||assumptions!==assumptionsRevision)return false;
   $('analysis-result').innerHTML='<pre></pre>';
   $('analysis-result').querySelector('pre')!.textContent=pretty({context:provenance,supplied_assumptions:payload,calculation:r.data});
  }else if(op==='inspect'){
   if(context!==contextRevision||mode!=='inspect')return false;
   $('research-data').textContent=pretty({context:provenance,research:r.data});
  }else current=r.data as View;
  return true;
 }catch(e){
  if(!owns(owner))return false;
  discard();message(error((e as Error).message));return false;
 }finally{
  if(owns(owner)){busy=false;render();if(op!=='analysis'&&op!=='inspect')schedule();}
 }
}
function schedule(){
 ++timerTicket;if(timer)clearTimeout(timer);timer=null;if(!current||busy||!ready)return;
 const owner=generation,source=current,ticket=timerTicket;
 const later=(task:()=>void)=>{timer=setTimeout(()=>{if(owns(owner)&&ticket===timerTicket&&current===source)task();},Number(value('speed')));};
 if(playback){if(current.replay.index<current.replay.length-1){const index=current.replay.index+1;later(()=>void perform('seek',{index}));}else{playback=false;render();}return;}
 if(current.replay.active||mode==='inspect')return;
 if(current.final){if(mode==='spectate'&&running&&handCount<Number(value('hand-limit'))){later(()=>{handCount++;void newHand(false);});}else{running=false;render();}return;}
 if((mode==='play'&&current.actor==='p1')||(mode==='spectate'&&running))later(()=>void perform('step'));
}
async function newHand(resetCount=true){
 if(busy||!ready)return;if(resetCount){stop();handCount=1;}if(!($('setup') as HTMLFormElement).reportValidity())return;
 const owner=generation,ticket=++newHandTicket,seed=Number(value('seed'));
 const accepted=await perform('new',{mode:mode==='spectate'?'spectate':'play',stacks:[Number(value('hero-stack')),Number(value('other-stack'))],blinds:[Number(value('sb')),Number(value('bb'))],button:Number(value('button')),seed,demo:value('demo')});
 if(!owns(owner)||ticket!==newHandTicket||!accepted)return;
 input('seed').value=String((seed+1)%2147483648);
}
async function initialize(){
 discard();const owner=generation;busy=true;render();
 try{
  const r=await engine.start();if(!owns(owner))return;
  if(!r.ok)throw Error(r.error);
  bootData=r.data;ready=true;busy=false;await newHand();
 }catch(e){if(!owns(owner))return;discard();message(error((e as Error).message));}
 if(owns(owner))render();
}
document.addEventListener('click',e=>{const b=(e.target as HTMLElement).closest<HTMLButtonElement>('button');if(!b||b.disabled)return;
 if(b.dataset.mode){const next=b.dataset.mode;if(next===mode)return;stop();mode=next;clearDerived();if(next!=='inspect'&&current?.mode!==next)void newHand();else{render();schedule();}return;}
 if(b.dataset.action&&current){const d=current.legal.find(d=>d.kind===b.dataset.action)!;const amount=['bet','raise'].includes(d.kind)?Number(value('wager')):d.minimum;if(['bet','raise'].includes(d.kind)&&!input('wager').reportValidity())return;void perform('action',{binding:current.binding,kind:d.kind,amount});return;}
 switch(b.id){case 'reset':void initialize();break;case 'new-hand':void newHand();break;case 'setup-toggle':$('setup').hidden=!$('setup').hidden;b.setAttribute('aria-expanded',String(!$('setup').hidden));break;
 case 'maximum':{const d=current?.legal.find(d=>['bet','raise'].includes(d.kind));if(d)input('wager').value=String(d.maximum);break;}
 case 'run':running=!running;if(running&&current?.final){handCount=1;void newHand(false);}else{render();schedule();}break;case 'step':stop();void perform('step');break;
 case 'reveal':void perform('inspect',{confirmed:true});break;case 'replay-open':stop();void perform('replay');break;case 'replay-prefix':stop();void perform('replay',{partial:true});break;
 case 'begin':void perform('seek',{index:0});break;case 'previous':void perform('seek',{index:current!.replay.index-1});break;case 'next':void perform('seek',{index:current!.replay.index+1});break;case 'end':void perform('seek',{index:current!.replay.length-1});break;
 case 'live':stop();void perform('live');break;case 'replay-play':playback=!playback;render();schedule();break;}
});
$('setup').addEventListener('submit',e=>{e.preventDefault();void newHand();});
for(const event of ['input','change'])$('analysis-form').addEventListener(event,clearAnalysis);
$('analysis-form').addEventListener('submit',e=>{e.preventDefault();stop();void perform('analysis',{method:value('method'),samples:100,opponent:value('opponent'),outs:value('outs'),draws:Number(value('draws')),pot:Number(value('model-pot')),cost:Number(value('model-cost'))});});
for(const id of ['speed','hand-limit'])$(id).addEventListener('change',()=>{render();schedule();});
// Public test/diagnostic facade still traverses the same validated worker boundary.
Object.assign(window,{pp:{send:perform,get view(){return current;},get metrics(){return engine.metrics;},get boot(){return bootData;},cancel:discard,initialize,get status(){return {generation,ready,busy,running,playback,contextRevision};}}});
engine.onFailure=()=>{discard();message(error('runtime-failed'));};
render();void initialize();
