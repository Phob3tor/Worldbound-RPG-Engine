import {AssetIcon,useAssetMap} from './AssetIcon';
import {rewardArt} from './SceneArt';
import React,{useEffect,useRef,useState} from 'react';
import {CalendarDays,CalendarRange,Check,ClipboardList,Gift,Package,RefreshCw,Target,Trophy} from 'lucide-react';
import {api} from './api';
import {tokenName} from './GameMode';
import {getModule} from './moduleConfig';
import {t as tr} from './i18n';
import {Ticket} from 'lucide-react';
import {FarmMarkBalance,FarmMarks} from './Farming';
import './Contracts.css';

type Reward={farm_marks?:number,training:number,promotion:number,tokens:Record<string,number>,materials:Record<string,number>,gear_specs?:{rank:number,level:number}[],gear?:{id:string,name:string,rarity:number,level:number,image?:string|null}[]};
type Task={id:string,name:string,label:string,metric:string,target:number,progress:number,claimed:boolean,claimable:boolean,category?:string,reward:Reward};
type Period={period:'daily'|'weekly',key:string,resets_at:string,clock_blocked:boolean,tasks:Task[]};
type Login={key:string,count:number,last_day:string|null,next_step:number,claimable:boolean,clock_blocked:boolean,resets_at:string,cycle:{step:number,reward:Reward}[]};
type ContractData={daily:Period,weekly:Period,achievements:Task[],login:Login,game_mode:string,marks:FarmMarks};
const categories=['Collection','Combat','Milestones','Development','Equipment'];
const fmt=(n:number)=>n.toLocaleString();
const utc=(v:string)=>v.slice(0,16).replace('T',' ')+' UTC';

function Rewards({r}:{r:Reward}){
 return <div className="contract-rewards">
  {!!r.farm_marks&&<span className="contract-reward"><AssetIcon assetKey="currency:farm_marks" fallback={<Ticket size={20}/>} size={24}/> {r.farm_marks} × {tr('Auto-farm marks')}</span>}
  {r.training>0&&<span className="contract-reward"><AssetIcon assetKey='currency:training' fallback='⚡' size={20}/> {fmt(r.training)} {tr("TP")}</span>}
  {r.promotion>0&&<span className="contract-reward"><AssetIcon assetKey='currency:promotion' fallback='◆' size={20}/> {fmt(r.promotion)} {tr("PP")}</span>}
  {Object.entries(r.tokens||{}).filter(([,n])=>n>0).map(([k,n])=><span className="contract-reward token" key={k}><AssetIcon assetKey={'token:'+k} size={22}/>{n} × {tokenName(k)}{getModule()?.id!=='neon_divide'?' '+tr('tokens'):''}</span>)}
  {Object.entries(r.materials||{}).filter(([,n])=>n>0).map(([k,n])=><span className="contract-reward" key={k}><AssetIcon assetKey={'material:'+k} size={22}/>{n} {tr(k)}</span>)}
  {r.gear_specs?.map((spec,i)=><span className="contract-reward gear" key={i}><Package size={13}/> {tr('Random gear')} · {tr('Drop rank')} {spec.rank} · Lv {spec.level}</span>)}
  {r.gear?.map(g=><span className="contract-reward gear" key={g.id}><AssetIcon assetKey={'gear:'+g.id} mediaId={g.image} fallback={<Package size={13}/>} size={22}/> {g.name} · {'★'.repeat(g.rarity)}</span>)}
 </div>;
}
function TaskCard({x,busy,claim}:{x:Task,busy:boolean,claim:()=>void}){
 const assets=useAssetMap(),group=x.id.startsWith('d_')?'daily':x.id.startsWith('w_')?'weekly':'achievements';
 return <article className={'contract-card '+(x.claimed?'is-claimed':x.claimable?'is-ready':'')} data-contract-id={x.id} style={rewardArt(assets['reward:'+group+':'+x.id]??assets['reward:'+group+':cover'])}>
   <div className="row spread"><h3>{tr(x.name)}</h3>{x.claimed?<span className="contract-tag claimed"><Check size={14}/> {tr('Claimed')}</span>:x.claimable?<span className="contract-tag ready"><Gift size={14}/> {tr('Ready to claim')}</span>:<Target size={18}/>}</div>
   <p>{tr(x.label)}</p>
   <div className="contract-progress-label"><span>{fmt(x.progress)} / {fmt(x.target)}</span><b>{Math.min(100,Math.floor(100*x.progress/x.target))}%</b></div>
   <div className="contract-progress" role="progressbar" aria-label={tr(x.name)} aria-valuemin={0} aria-valuemax={x.target} aria-valuenow={x.progress}><div style={{width:Math.min(100,100*x.progress/x.target)+'%'}}/></div>
   <small>{tr('Reward')}</small><Rewards r={x.reward}/>
   <button className={x.claimable?'':'secondary'} disabled={busy||!x.claimable} onClick={claim}>{tr(x.claimed?'Reward claimed':x.claimable?'Claim reward':'In progress')}</button>
 </article>
}
export function ContractsPage({refresh,initialAchievement}:{refresh:()=>void,initialAchievement?:string}){
 const assets=useAssetMap();
 const [data,D]=useState<ContractData|null>(null),[err,E]=useState(''),[busy,B]=useState(false),[notice,N]=useState<{name:string,reward:Reward}|null>(null),[category,C]=useState(''),[filter,F]=useState('all'),[query,Q]=useState('');
 const seq=useRef(0),working=useRef(false);
 async function load(){const id=++seq.current;try{const d=await api('/contracts');if(id===seq.current)D(d)}catch(e:any){if(id===seq.current)E(e.message)}}
 useEffect(()=>{load();const t=window.setInterval(()=>{if(!working.current)load()},30000);return()=>{window.clearInterval(t);seq.current++}},[]);
 async function claim(path:string,body:any,name:string){
   if(working.current)return;
   working.current=true;B(true);E('');N(null);
   try{const r=await api(path,'POST',body);N({name,reward:r.reward});await load();refresh()}catch(e:any){E(e.message);await load()}finally{working.current=false;B(false)}
 }
 const requested=useRef('');useEffect(()=>{if(!data||!initialAchievement||requested.current===initialAchievement)return;requested.current=initialAchievement;const ach=data.achievements.find(x=>x.id===initialAchievement);if(ach){F('all');C('');Q(tr(ach.name))}setTimeout(()=>Array.from(document.querySelectorAll<HTMLElement>('[data-contract-id]')).find(el=>el.dataset.contractId===initialAchievement)?.scrollIntoView({block:'center',behavior:'smooth'}),90)},[data,initialAchievement]);
 if(!data)return <div className="panel"><h2><ClipboardList size={23}/> {tr('Contracts & achievements')}</h2>{err?<p className="error">{err}</p>:<p>{tr('Loading…')}</p>}<button className="secondary" onClick={load}>{tr('Refresh')}</button></div>;
 const login=data.login;
 const ready=data.achievements.filter(x=>x.claimable).length;
 const claimed=data.achievements.filter(x=>x.claimed).length;
 const allReady=data.daily.tasks.filter(x=>x.claimable).length+data.weekly.tasks.filter(x=>x.claimable).length+ready+(login.claimable?1:0);
 const achievements=data.achievements.filter(x=>(!category||x.category===category)&&(filter==='all'||filter==='ready'&&x.claimable||filter==='claimed'&&x.claimed||filter==='pending'&&!x.claimable&&!x.claimed)&&(!query||[tr(x.name),tr(x.label),x.name].join(' ').toLowerCase().includes(query.toLowerCase())));
 return <div className="grid contract-page">
   <div className="panel contract-hero"><div className="row spread"><div><h2><ClipboardList size={24}/> {tr('Contracts & achievements')}</h2><p>{tr('Complete real rewarded battles to progress contracts. Practice, simulations and unfinished runs do not count.')}</p></div><div className="row"><span className="badge contract-ready-total"><Gift size={15}/> {allReady} {tr('Rewards available')}</span><button data-testid="claim-all-contracts" disabled={busy||!allReady} onClick={()=>claim('/contracts/claim-all',{daily_key:data.daily.key,weekly_key:data.weekly.key},tr('All available rewards'))}>{tr('Claim all rewards')} ({allReady})</button><button className="secondary" disabled={busy} onClick={()=>{E('');load()}}><RefreshCw size={15}/> {tr('Refresh')}</button></div></div>
     {data.game_mode==='sandbox'&&<small>{tr('Sandbox: recruitment-token rewards convert to training points because draws are unlimited.')}</small>}
     {err&&<p role="alert" className="error">{err}</p>}
     {notice&&<div className="contract-claim-notice" role="status"><Check size={20}/><div><b>{tr('Reward claimed')}: {notice.name}</b><Rewards r={notice.reward}/>{!!notice.reward.gear?.length&&<small>{tr('New gear is in your inventory. Artwork and lore queue separately.')}</small>}</div></div>}
   </div>
   {data.marks&&!data.marks.unlimited&&<FarmMarkBalance marks={data.marks} busy={busy} claim={async()=>{if(working.current)return;working.current=true;B(true);try{await api('/farming/marks/claim','POST');await load();refresh()}catch(e:any){E(e.message)}finally{working.current=false;B(false)}}}/>}
   <div className="panel contract-login" style={rewardArt(assets['reward:login:cover'])}>
     <div className="row spread"><h2><Gift size={23}/> {tr('Daily login rewards')}</h2><span className={'contract-tag '+(login.claimable?'ready':'claimed')}>{tr(login.claimable?'Ready to claim':'Reward claimed today')}</span></div>
     <p>{tr('One claim per UTC day. The seven-day cycle advances on each claim; missed days do not reset it.')}</p>
     <div className="contract-login-cycle">{login.cycle.map(d=>{
       const next=d.step===login.next_step;
       const done=d.step<login.next_step;
       return <div key={d.step} className={'contract-login-day '+(next?'next ':'')+(done?'done':'')} data-login-step={d.step} style={rewardArt(assets['reward:login:'+d.step]??assets['reward:login:cover'])}><div className="row spread"><b>{tr('Day')} {d.step}</b>{done?<Check size={17}/>:next?<Gift size={17}/>:<CalendarDays size={16}/>}</div><Rewards r={d.reward}/><small>{tr(next?(login.claimable?'Available today':'Next reward'):done?'Collected':'Upcoming')}</small></div>
     })}</div>
     {login.clock_blocked&&<p className="error">{tr('Clock moved backwards. Wait for the next eligible UTC day.')}</p>}
     <div className="row spread"><div><small>{tr('Total login claims')}: {login.count}</small><br/><small>{tr('Next UTC reset')}: {utc(login.resets_at)}</small></div><button data-testid="daily-login-claim" disabled={busy||!login.claimable} onClick={()=>claim('/contracts/login/claim',{day:login.key},tr('Day')+' '+login.next_step)}>{tr(login.claimable?'Claim daily login reward':'Reward claimed today')}</button></div>
   </div>
   {([data.daily,data.weekly]).map(period=><section className="panel contract-period" key={period.period} style={rewardArt(assets['reward:'+period.period+':cover'])}>
     <div className="row spread"><h2>{period.period==='daily'?<CalendarDays size={23}/>:<CalendarRange size={23}/>} {tr(period.period==='daily'?'Daily contracts':'Weekly contracts')}</h2><span className="badge">{period.tasks.filter(x=>x.claimed).length}/{period.tasks.length} {tr('Claimed')}</span></div>
     <small>{tr('Next UTC reset')}: {utc(period.resets_at)}</small>
     {period.clock_blocked&&<p className="error">{tr('Clock moved backwards. Contracts resume at the next eligible period.')}</p>}
     <div className="contract-grid">{period.tasks.map(x=><TaskCard key={x.id} x={x} busy={busy} claim={()=>claim('/contracts/claim',{period:period.period,period_key:period.key,id:x.id},tr(x.name))}/>)}</div>
   </section>)}
   <section className="panel contract-achievements" style={rewardArt(assets['reward:achievements:cover'])}>
     <div className="row spread"><h2><Trophy size={23}/> {tr('Achievements')}</h2><span className="badge">{claimed}/{data.achievements.length} {tr('Claimed')} · {ready} {tr('Ready to claim')}</span></div>
     <p>{tr('One-time rewards for your roster, combat history, equipment, training and major milestones.')}</p>
     <div className="contract-filter"><label>{tr('Category')}<select aria-label={tr('Achievement category')} value={category} onChange={e=>C(e.target.value)}><option value="">{tr('All')}</option>{categories.map(c=><option key={c} value={c}>{tr(c)}</option>)}</select></label>
       <label>{tr('Status')}<select aria-label={tr('Achievement status')} value={filter} onChange={e=>F(e.target.value)}><option value="all">{tr('All')}</option><option value="ready">{tr('Ready to claim')}</option><option value="pending">{tr('In progress')}</option><option value="claimed">{tr('Claimed')}</option></select></label>
       <label>{tr('Search')}<input aria-label={tr('Search achievements')} value={query} onChange={e=>Q(e.target.value)}/></label>
     </div>
     <div className="contract-grid">{achievements.map(x=><TaskCard key={x.id} x={x} busy={busy} claim={()=>claim('/contracts/achievements/'+x.id+'/claim',{},tr(x.name))}/>)}</div>
     {!achievements.length&&<p>{tr('No matching achievements.')}</p>}
   </section>
 </div>;
}
