import {TalentGraph,type GraphTree} from "./TalentGraph";
import React,{useEffect,useState} from 'react';
import {GitBranch,Lock,CheckCircle2,Sparkles,RotateCcw} from 'lucide-react';
import {t as tr} from './i18n';
import {api} from './api';
import './Talents.css';

type Effect={stat:string;label:string;mode:'relative'|'fraction'|'add';amount:number};
type Node={id:string;name:string;tier:number;cap:number;level:number;rank:number;requires:{id:string;ranks:number;name:string}|null;effects:Effect[];current:number;can_allocate:boolean;reason:string;preview:Record<string,{before:number;after:number}>};
type Branch={id:string;name:string;nodes:Node[];spent:number};
type Tree={points:number;spent:number;remaining:number;next_point_level:number|null;branches?:Branch[];trees?:GraphTree[];format?:string;enabled?:boolean;refund_enabled?:boolean;refund_cost?:number;reset_cost?:number;point_sources?:any[];bonuses:Record<string,number>;allocations:Record<string,number>};
const names:Record<string,string>={hp:'Health',attack:'Attack',defense:'Defense',initiative:'Initiative',accuracy:'Accuracy',evasion:'Evasion',crit:'Critical chance',crit_damage:'Critical damage',status_accuracy:'Status accuracy',status_resistance:'Status resistance',resistance:'Resistance',healing_power:'Healing power',shield_power:'Shield power',power:'Power'};
const number=(n:number)=>String(Math.round(n*100)/100);
const relative=new Set(['hp','attack','defense','initiative','healing_power','shield_power']);
const format=(k:string,v:number)=>['hp','attack','defense','initiative','power'].includes(k)?number(v):number(v*100)+'%';
const delta=(e:Effect,ranks=1)=>'+'+number(e.amount*ranks*100)+(e.mode==='add'?' pp':'%');

export function TalentPanel({c,update}:{c:any;update:(x:any)=>void}){
 const [data,D]=useState<Tree|null>(c.talents??null),[busy,B]=useState(false),[error,E]=useState('');
 const key=c.id+'|'+c.rank+'|'+c.level+'|'+JSON.stringify(c.state.talents??{})+'|'+c.stats.power;
 useEffect(()=>{
  let live=true;
  api('/characters/'+c.id+'/talents').then(x=>{if(live)D(x)}).catch(e=>{if(live)E(String(e.message))});
  return()=>{live=false};
 },[key]);
 async function mutate(path:string,body:any){
  if(busy)return;
  B(true);E('');
  try{
   const next=await api('/characters/'+c.id+'/talents/'+path,'POST',body);
   D(next.talents);update(next);
  }catch(e:any){E(String(e.message))}finally{B(false)}
 }
 if(!data)return <div className="panel talent-panel"><h2>{tr('Talent tree')}</h2>{error?<p className="error">{tr(error)}</p>:<small>{tr('Loading talents…')}</small>}</div>;
 return <div className="panel talent-panel">
  <div className="row spread talent-heading"><h2><GitBranch size={21}/>{tr('Talent tree')}</h2><span className="badge talent-points">{data.remaining} / {data.points} {tr('available')}</span></div>
  <p>{tr(data.format==='graph'?'Spend points on universal and specialized talent paths. Prerequisites and available points determine which nodes you can unlock.':'Earn one point at level 1, every five levels through level 50, then every ten levels. Invest across your class branches or specialize. Talents are permanent passive bonuses until reset.')}</p>
  <div className="row talent-summary">
   <span className="badge">{data.spent} {tr('points spent')}</span>
   {data.next_point_level?<span className="badge">{tr('Next point at level')} {data.next_point_level}</span>:<span className="badge">{tr('All talent points earned')}</span>}
   {data.next_point_level&&data.next_point_level>c.max_level&&<small>{tr('Promotion required for further levels')}</small>}
   <button className="secondary talent-respec" disabled={!data.spent||busy||c.deleted||data.enabled===false} onClick={()=>confirm(tr('Reset all talents and refund all allocated points?'))&&mutate('reset',{confirm:true})}><RotateCcw size={15}/>{tr('Reset talents')}{data.reset_cost?' · '+data.reset_cost+' '+tr('TP'):''}</button>
  </div>
  {Array.isArray(data.point_sources)&&data.point_sources.length>0&&<details><summary>{tr('Talent point sources')}</summary>{data.point_sources.map((x:any,i:number)=><p key={i} className="muted">{tr(x.source)}{x.metric?' / '+tr(x.metric):''}: {x.start}–{x.end} · {tr('every')} {x.every} · +{x.amount} {tr('points')}</p>)}</details>}
  {error&&<p className="error" role="alert">{tr(error)}</p>}
  {Object.keys(data.bonuses??{}).length>0&&<div className="talent-bonuses"><h3>{tr('Active talent bonuses')}</h3><div className="row">{Object.entries(data.bonuses).map(([k,v])=><span className="badge" key={k}>{tr(names[k]??k)} +{k==='kill_ap'||/^(cooldown|ability_level|unlock_ability):/.test(k)?number(v):number(v*100)}{k==='kill_ap'||/^(cooldown|ability_level|unlock_ability):/.test(k)?'':relative.has(k)?'%':' pp'}</span>)}</div></div>}
  {data.enabled===false?<p className="muted">{tr('Talent system is disabled in this world.')}</p>:data.format==='graph'||data.trees?<TalentGraph trees={data.trees??[]} c={c} busy={busy} mutate={mutate} refundCost={data.refund_cost} refundEnabled={data.refund_enabled}/>:<>
  {(data.branches??[]).length===0&&<p className="muted">{tr('No talent tree is configured for this custom class.')}</p>}
  <div className="talent-branches">
  {(data.branches??[]).map(branch=><section className="talent-branch" key={branch.id}><header><h3>{tr(branch.name)}</h3><span>{branch.spent} / {branch.nodes.reduce((sum,node)=>sum+node.cap,0)} {tr('points spent')}</span></header>
   {branch.nodes.map(node=><article data-talent-id={node.id} className={'talent-node '+(node.current?' learned ':'')+(node.can_allocate?' unlockable ':'')+(node.tier===4?' mastery ':'')} key={node.id}>
    <div className="row spread"><strong>{node.current===node.cap?<CheckCircle2 size={16}/>:node.can_allocate||node.current?<Sparkles size={16}/>:<Lock size={16}/>} {tr(node.name)}</strong><span className="badge">{node.current}/{node.cap}</span></div>
    <div className="talent-pips" aria-label={node.current+' / '+node.cap}>{Array.from({length:node.cap},(_,i)=><i key={i} className={i<node.current?'filled':''}/>)}</div>
    <small>{tr('Required level')} {node.level} · {tr('Rank')} {node.rank}★{node.requires&&<> · {tr('Requires')} {tr(node.requires.name)} {node.requires.ranks}/{branch.nodes.find(x=>x.id===node.requires?.id)?.cap??node.requires.ranks}</>}</small>
    <div className="talent-effects">{node.effects.map(e=><span key={e.stat}><b>{delta(e)}</b> {tr(e.label)} {tr('per rank')}{node.current>0&&<small> ({delta(e,node.current)} {tr('allocated')})</small>}</span>)}</div>
    {node.can_allocate&&Object.keys(node.preview).length>0&&<div className="talent-preview"><small>{tr('Next rank preview')}</small>{Object.entries(node.preview).map(([k,v])=><span key={k}>{tr(names[k]??k)} <b>{format(k,v.before)} → {format(k,v.after)}</b></span>)}</div>}
    {!node.can_allocate&&node.reason&&<small className="talent-locked">{tr(node.reason)}</small>}
    <button className={node.can_allocate?'':'secondary'} disabled={!node.can_allocate||busy||c.deleted} type="button" onClick={()=>mutate('allocate',{id:node.id})}>{node.current===node.cap?tr('Mastered'):node.current?tr('Upgrade talent'):tr('Unlock talent')}</button>
   </article>)}
  </section>)}
  </div></>}
  <small className="talent-note">{tr('Bonuses apply to base attributes before equipment. Existing battles use their original stat snapshot.')}</small>
 </div>;
}
