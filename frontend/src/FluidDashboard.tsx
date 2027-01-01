import React,{useEffect,useRef,useState} from 'react';
import {ArrowDown,ArrowUp,Settings2,Sparkles,Users,Swords,Gift,Package,RefreshCw,Star,Target} from 'lucide-react';
import {api} from './api';
import {AssetIcon,useAssetMap} from './AssetIcon';
import {sceneArt} from './SceneArt';
import {StatisticsPage} from './Extras';
import {t as tr} from './i18n';
import {tokenName} from './GameMode';
import {DEFAULT_WIDGETS,useFluidPreferences,type SearchHit} from './FluidShell';
import './Fluid.css';
const WIDGETS:[string,string][]=[['resources','Resources overview'],['favorites','Favorite characters'],['teams','Preferred teams'],['recent','Recent recruits'],['rewards','Available rewards'],['daily','Daily tasks'],['expeditions','Active expeditions'],['battles','Recent battles'],['generation','Generation progress'],['campaign','Campaign progress'],['statistics','Detailed overview']];
const title=(id:string)=>tr(WIDGETS.find(x=>x[0]===id)?.[1]??id);
type Go=(page:string,target?:SearchHit)=>void
const target=(category:string,id:string,name:string,page:string):SearchHit=>({category,id,title:name,detail:'',page,target:id});
function Empty(){return <p className="muted">{tr('No results recorded yet.')}</p>}
export function FluidDashboard({account,refresh,go,allowed}:{account:any;refresh:()=>void;go:Go;allowed?:readonly string[]}){
 const assets=useAssetMap(),{preferences:p,patch}=useFluidPreferences();
 const [values,V]=useState<any>({}),[error,E]=useState(''),[loading,L]=useState(true),[editing,Edit]=useState(false),[rewards,Rewards]=useState<number|null>(null);
 const seq=useRef(0);const order=p.widgets;
 const can=(page:string)=>!allowed||allowed.includes(page);
 const open=(page:string,hit?:SearchHit)=>{if(can(page))go(page,hit)};
 async function load(){const id=++seq.current;L(true);try{const d=await api('/ui/dashboard?'+new URLSearchParams({widgets:order.join(',')}));if(id===seq.current){V(d);E('')}}catch(e:any){if(id===seq.current)E(e.message)}finally{if(id===seq.current)L(false)}}
 useEffect(()=>{void load();if(order.includes('rewards'))api('/qol/rewards').then(r=>Rewards(r.count)).catch(()=>Rewards(null));return()=>{seq.current++}},[account.id,account.points,account.training,order.join(',')]);
 function switchWidget(id:string){patch({widgets:order.includes(id)?order.filter(x=>x!==id):[...order,id]})}
 function move(id:string,delta:number){const i=order.indexOf(id),j=i+delta;if(i<0||j<0||j>=order.length)return;const next=[...order];[next[i],next[j]]=[next[j],next[i]];patch({widgets:next})}
 const charRows=(rows:any[])=>rows?.length?<div className="fluid-dashboard-list">{rows.map(c=><button className="secondary fluid-dashboard-row" key={c.id} onClick={()=>open('Roster',target('characters',c.id,c.name,'Roster'))}><AssetIcon assetKey={'class:'+c.archetype} mediaId={c.portrait} size={44}/><span><b>{c.name}</b><small>{c.rank}★ · LV {c.level} · {tr(c.archetype)}</small></span></button>)}</div>:<Empty/>;
 const widget=(id:string)=>{
    const d=values[id];
    switch(id){
     case 'resources':return d?<><div className="fluid-wallet"><span><AssetIcon assetKey="currency:promotion" size={24}/><b>{d.points}</b> {tr('PP')}</span><span><AssetIcon assetKey="currency:training" size={24}/><b>{d.training}</b> {tr('TP')}</span>{Object.entries(d.tokens??{}).map(([id,n])=><span key={id}><AssetIcon assetKey={'token:'+id} size={24}/><b>{String(n)}</b> {tokenName(id)}</span>)}{d.farm_marks&&<span><AssetIcon assetKey="currency:farm_marks" size={24}/><b>{d.farm_marks.unlimited?'∞':d.farm_marks.balance}</b> {tr('Auto-farm marks')}</span>}</div><details><summary>{tr('Materials')}</summary><div className="fluid-wallet">{Object.entries(d.materials??{}).map(([k,n])=><span key={k}><AssetIcon assetKey={'material:'+k} size={22}/>{tr(k)} <b>{String(n)}</b></span>)}</div></details><button className="secondary" onClick={()=>open('Inventory')}>{tr('Inventory')}</button></>:<Empty/>;
     case 'favorites':case 'recent':return charRows(d);
     case 'teams':return d?.length?<div className="fluid-dashboard-list">{d.map((x:any)=><button className="secondary fluid-dashboard-row" onClick={()=>open('Teams',target('teams',x.id,x.name,'Teams'))} key={x.id}><Users size={20}/><span><b>{x.name}{x.favorite?' ★':''}</b><small>{x.members} {tr('members')}</small></span></button>)}</div>:<Empty/>;
     case 'rewards':return d?<><p><Gift size={20}/> <b>{rewards??(Number(d.login)+d.daily+d.weekly)}</b> {tr('Ready to claim')}{rewards===null&&' ('+tr('Daily / weekly / login')+')'}</p><p>{tr('Daily login reward')}: {tr(d.login?'Ready to claim':'Not available')}</p><button disabled={!can('Rewards Center')} onClick={()=>open('Rewards Center')}>{tr('Rewards Center')}</button></>:<Empty/>;
     case 'daily':return d?.length?<div className="fluid-dashboard-list">{d.map((x:any)=><button className="secondary fluid-dashboard-row" key={x.id} onClick={()=>open('Contracts',target('tasks',x.id,x.name,'Contracts'))}><span><b>{tr(x.name)}</b><small>{x.progress}/{x.target} · {tr(x.claimed?'Claimed':x.claimable?'Ready to claim':'In progress')}</small><progress max={Math.max(1,x.target)} value={Math.min(x.target,x.progress)} aria-label={tr(x.name)}/></span></button>)}</div>:<Empty/>;
     case 'expeditions':return d?.length?<div className="fluid-dashboard-list">{d.map((x:any)=><button className="secondary fluid-dashboard-row" key={x.id} onClick={()=>open('Expeditions')}><Target size={20}/><span><b>{x.name}</b><small>{x.ready?tr('Ready to claim'):Math.floor(x.remaining/60)+' '+tr('minutes remaining')}</small></span></button>)}</div>:<Empty/>;
     case 'battles':return d?.length?<div className="fluid-dashboard-list">{d.map((x:any)=><button className="secondary fluid-dashboard-row" key={x.id} onClick={()=>open('Battle',target('battles',x.id,x.mode,'Battle'))}><Swords size={18}/><span><b>{tr(x.mode)} · {tr(x.status)}</b><small>{tr('Round')} {x.round??'—'} · {x.winner??'—'}</small></span></button>)}</div>:<Empty/>;
     case 'generation':return <><div className="fluid-wallet">{['queued','running','complete','failed','cancelled','paused'].map(k=><span key={k}><b>{d?.[k]??0}</b> {tr(k)}</span>)}</div><button className="secondary" onClick={()=>open('Recruit')}>{tr('Recruitment')}</button></>;
     case 'campaign':return d?<><p><b>{d.completed} / {d.total}</b> {tr('missions completed')}</p><progress max={Math.max(1,d.total)} aria-label={tr('Campaign progress')} value={d.completed}/><button className="secondary" onClick={()=>open('Campaign')} disabled={!can('Campaign')}>{tr('Campaign')}</button></>:<Empty/>;
     case 'statistics':return <StatisticsPage account={account} refresh={refresh}/>;
     default:return null
    }
 }
 return <div className="grid fluid-dashboard">
 <section className="recruit-hero" style={sceneArt(assets['scene-mode:ludus'])}><div className="eyebrow">{tr('YOUR HEADQUARTERS /')} {account.settings?.comfy_mode?.toUpperCase()}</div><h2>{tr('Welcome,')} {account.display}.</h2><p>{tr('Your city. Your people. Your destiny.')}</p><div className="row">
 <button onClick={()=>open('Recruit')}><Sparkles size={18}/> {tr('Recruit')}</button><button className="secondary" onClick={()=>open('Roster')}><Users size={18}/> {tr('Roster')}</button>{can('Arena')&&<button className="secondary" onClick={()=>open('Arena')}><Swords size={18}/> {tr('Arena')}</button>}
 {account.game_mode==='sandbox'&&<button className="secondary" onClick={()=>api('/examples','POST').then(()=>{refresh();load()}).catch(e=>E(e.message))}>{tr('Import example roster')}</button>}
 </div></section>
 <div className="row spread"><h2>{tr('Dashboard')}</h2><div className="row"><button className="secondary" onClick={load} disabled={loading}><RefreshCw size={17}/> {tr('Refresh')}</button><button className="secondary" onClick={()=>Edit(!editing)} aria-expanded={editing}><Settings2 size={17}/> {tr('Customize dashboard')}</button></div></div>
 {error&&<p className="error" role="alert">{error}</p>}
 {editing&&<section className="panel"><div className="row spread"><h3>{tr('Dashboard widgets')}</h3><button className="secondary" onClick={()=>patch({widgets:DEFAULT_WIDGETS})}>{tr('Restore defaults')}</button></div><div className="fluid-widget-editor">{[...order,...WIDGETS.map(x=>x[0]).filter(id=>!order.includes(id))].map(id=><div key={id} className="fluid-widget-row"><label><input type="checkbox" checked={order.includes(id)} onChange={()=>switchWidget(id)}/>{title(id)}</label><div className="row">{order.includes(id)&&<><button className="secondary" disabled={order.indexOf(id)<=0} aria-label={tr('Move up')+' '+title(id)} onClick={()=>move(id,-1)}><ArrowUp size={17}/></button><button className="secondary" disabled={order.indexOf(id)>=order.length-1} aria-label={tr('Move down')+' '+title(id)} onClick={()=>move(id,1)}><ArrowDown size={17}/></button></>}</div></div>)}</div></section>}
 <div className="fluid-dashboard-grid">{order.map(id=><section className={'panel fluid-widget '+(id==='statistics'?'fluid-widget-wide':'')} key={id} data-widget={id}><h3>{title(id)}</h3>{loading&&values[id]===undefined&&id!=='statistics'?<p>{tr('Loading…')}</p>:widget(id)}</section>)}</div>
 {!order.length&&<p>{tr('No dashboard widgets selected')}</p>}
 </div>
}
