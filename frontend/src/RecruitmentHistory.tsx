import {isGenderless} from "./CharacterGroups";
import React,{useEffect,useState} from 'react';
import {History,ChevronLeft,ChevronRight,RefreshCw,RotateCcw} from 'lucide-react';
import {api} from './api';
import {colors,Portrait} from './Roster';
import {rankTokens} from './GameMode';
import {getModuleContent} from './moduleConfig';
import {t as tr} from './i18n';
import './RecruitmentHistory.css';

type Draw={id:string,name:string,alias:string,rank:number|null,archetype:string,gender:string,token:string,paid:boolean,pity_guaranteed:boolean,mode:string,status:string,created:number,updated:number,portrait:string|null,character_id:string|null,current_rank:number|null,character_state:string|null,queue_hidden:boolean,error:string|null,custom_rules_revision?:number};
type Totals={draws:number,completed:number,pity_guaranteed:number,paid:number,statuses:Record<string,number>,rarities:Record<string,number>,completed_rarities:Record<string,number>,unknown_rank:number};
type Results={records:Draw[],total:number,page:number,limit:number,overall:Totals,filtered:Totals,facets:{classes:string[],genders:string[],tokens:string[],modes:string[]}};
const rankRows=():{rank:number,name:string}[]=>{const rows=getModuleContent()?.ranks;if(Array.isArray(rows)&&rows.length)return rows.map((r:any)=>({rank:Number(r.rank),name:String(r.name??r.rank)})).sort((a,b)=>a.rank-b.rank);return ['Common','Uncommon','Rare','Epic','Legendary','Mythic'].map((name,i)=>({name,rank:i+1}))};
const STATES=['queued','running','complete','failed','cancelled'];
const START={q:'',rank:'',archetype:'',gender:'',token:'',status:'',mode:'',pity_only:false,sort:'recent'};
const SIZE=48;
const tokenLabel=(id:string)=>tr(rankTokens.find(([k])=>k===id)?.[1]??({unknown:'Unknown (legacy draw)',male:'Male',female:'Female',class:'Class selection',custom:'Custom'}[id]??id));
const fraction=(n:number,total:number)=>total?Math.round(n/total*1000)/10:0;
const date=(v:number)=>new Date(v*1000).toLocaleString();
function RarityStats({totals,title}:{totals:Totals,title:string}){
 return <div className="recruit-history-stats">
  <h3>{tr(title)}</h3>
  <div className="recruit-history-metrics">
   <div><small>{tr('Recruitment draws')}</small><strong>{totals.draws}</strong></div>
   <div><small>{tr('Generation completed')}</small><strong>{totals.completed}</strong></div>
   <div><small>{tr('Paid draws')}</small><strong>{totals.paid}</strong></div>
   <div><small>{tr('Pity guaranteed')}</small><strong>{totals.pity_guaranteed}</strong></div>
  </div>
  <div className="row recruit-status-totals">{STATES.map(s=><span className="badge" key={s}>{tr(s)}: {totals.statuses[s]??0}</span>)}</div>
  <div className="recruit-rarity-bars">
   {rankRows().map(({name,rank:rankId})=>{const rank=String(rankId),n=totals.rarities[rank]??0,done=totals.completed_rarities[rank]??0,p=fraction(n,totals.draws);return <div className="recruit-rarity-row" key={rank} style={{'--rarity':colors[rankId]} as React.CSSProperties}>
    <span>{rank}★ {tr(name)}</span><div className="recruit-rarity-track"><i style={{width:p+'%'}}/></div><b>{n} · {p}%</b><small>{done} {tr('completed')}</small>
   </div>})}
   {!!totals.unknown_rank&&<small>{tr('Unknown rank')}: {totals.unknown_rank}</small>}
  </div>
 </div>
}
export function RecruitmentHistory(){
 const [filters,F]=useState(START),[page,P]=useState(1),[retry,R]=useState(0),[data,D]=useState<{key:string,value:Results}|null>(null),[err,E]=useState<{key:string,message:string}|null>(null);
 const params=new URLSearchParams({...Object.fromEntries(Object.entries(filters).map(([k,v])=>[k,String(v)])),page:String(page),limit:String(SIZE)});
 if(!filters.rank)params.delete('rank');
 const key=params.toString();
 useEffect(()=>{
  let live=true,timer:number|undefined;
  async function load(){
   try{
    const v:Results=await api('/recruitment-history?'+key);
    if(!live)return;
    const max=Math.max(1,Math.ceil(v.total/SIZE));
    if(page>max){P(max);return}
    D({key,value:v});E(null);
   }catch(e:any){if(live)E({key,message:e.message})}
   if(live)timer=window.setTimeout(load,4500);
  }
  timer=window.setTimeout(load,120);
  return()=>{live=false;if(timer!==undefined)window.clearTimeout(timer)};
 },[key,page,retry]);
 const update=<K extends keyof typeof START>(k:K,v:typeof START[K])=>{F(x=>({...x,[k]:v}));P(1)};
 const current=data?.key===key?data.value:null,previous=data?.value;
 const error=err?.key===key?err.message:null;
 const loading=!current&&!error;
 const facets=previous?.facets??{classes:[],genders:[],tokens:[],modes:[]};
 const changed=Object.entries(START).some(([k,v])=>k!=='sort'&&filters[k as keyof typeof START]!==v);
 const pages=Math.max(1,Math.ceil((current?.total??0)/SIZE));
 return <section className="panel recruitment-history">
  <div className="row spread"><h2><History size={22}/> {tr('Recruitment history')}</h2><button className="secondary" type="button" onClick={()=>R(x=>x+1)}><RefreshCw size={15}/> {tr('Refresh history')}</button></div>
  <p>{tr('Every genuine recruitment draw is recorded, including cleared queue entries and unsuccessful generation. Rarity is the original rolled rank, not a recruit’s later promoted rank.')}</p>
  {previous&&<RarityStats totals={previous.overall} title="All recruitment draws"/>}
  <div className="recruit-history-filters">
   <label>{tr('Search')}<input type="search" aria-label={tr('Search recruitment history')} value={filters.q} maxLength={100} onChange={e=>update('q',e.target.value)}/></label>
   <label>{tr('Rank')}<select aria-label={tr('Original rank')} value={filters.rank} onChange={e=>update('rank',e.target.value)}><option value="">{tr('All ranks')}</option>{rankRows().map(({rank,name})=><option key={rank} value={rank}>{rank}★ {tr(name)}</option>)}</select></label>
   <label>{tr('Class')}<select aria-label={tr('Recruitment class')} value={filters.archetype} onChange={e=>update('archetype',e.target.value)}><option value="">{tr('All classes')}</option>{facets.classes.map(v=><option key={v} value={v}>{tr(v)}</option>)}</select></label>
   {!isGenderless()&&<label>{tr('Gender')}<select aria-label={tr('Recruitment gender')} value={filters.gender} onChange={e=>update('gender',e.target.value)}><option value="">{tr('All')}</option>{facets.genders.map(v=><option key={v} value={v}>{tr(v)}</option>)}</select></label>}
   <label>{tr('Token')}<select aria-label={tr('Recruitment token')} value={filters.token} onChange={e=>update('token',e.target.value)}><option value="">{tr('All')}</option>{facets.tokens.map(v=><option key={v} value={v}>{tokenLabel(v)}</option>)}</select></label>
   <label>{tr('Status')}<select aria-label={tr('Recruitment status')} value={filters.status} onChange={e=>update('status',e.target.value)}><option value="">{tr('All')}</option>{STATES.map(v=><option key={v} value={v}>{tr(v)}</option>)}</select></label>
   <label>{tr('Mode')}<select aria-label={tr('Recruitment mode')} value={filters.mode} onChange={e=>update('mode',e.target.value)}><option value="">{tr('All')}</option>{facets.modes.map(v=><option key={v} value={v}>{v.toUpperCase()}</option>)}</select></label>
   <label>{tr('Sort')}<select aria-label={tr('Sort recruitment history')} value={filters.sort} onChange={e=>update('sort',e.target.value)}>{[['recent','Newest'],['oldest','Oldest'],['rank','Rank (highest first)'],['rank_asc','Rank (lowest first)'],['name','Name (A–Z)']].map(([v,n])=><option key={v} value={v}>{tr(n)}</option>)}</select></label>
   <label className="recruit-history-pity"><input type="checkbox" checked={filters.pity_only} onChange={e=>update('pity_only',e.target.checked)}/>{tr('Pity guarantees only')}</label>
   <button type="button" className="secondary" onClick={()=>{F(START);P(1)}}><RotateCcw size={15}/> {tr('Clear filters')}</button>
  </div>
  {current&&changed&&<RarityStats totals={current.filtered} title="Filtered recruitment draws"/>}
  <div className="row spread" aria-live="polite">
   <span>{loading?tr('Loading…'):error?tr('Unable to load recruitment history'):(current?.total??0)+' '+tr('matching draws')}</span>
   <div className="row">
    <button className="secondary" type="button" aria-label={tr('Previous history page')} disabled={loading||page<=1} onClick={()=>P(v=>v-1)}><ChevronLeft size={16}/></button><span>{tr('Page')} {page}/{current?pages:'…'}</span><button className="secondary" type="button" aria-label={tr('Next history page')} disabled={loading||page>=pages} onClick={()=>P(v=>v+1)}><ChevronRight size={16}/></button>
   </div>
  </div>
  {error&&<p className="error" role="alert">{tr(error)}</p>}
  {current&&current.records.length>0&&<div className="table-scroll recruit-history-table"><table><thead><tr>{['Recruit','Original rank','Class','Token','Status','Date'].map(v=><th key={v}>{tr(v)}</th>)}</tr></thead><tbody>
  {current.records.map(r=><tr data-recruit-job-id={r.id} key={r.id}>
   <td><div className="recruit-history-name"><Portrait c={r}/><span><b>{r.name}</b>{r.alias&&<small>“{r.alias}”</small>}{r.character_state&&r.character_state!=='active'&&<small>{tr(r.character_state)}</small>}</span></div></td>
   <td style={{color:r.rank?colors[r.rank]:undefined}}>{r.rank?'★'.repeat(r.rank):'—'}{r.current_rank&&r.rank&&r.current_rank!==r.rank&&<small className="recruit-current-rank" title={tr('Current rank')}> → {r.current_rank}★</small>}</td>
   <td>{tr(r.archetype)}{!isGenderless()&&<small className="recruit-history-gender">{tr(r.gender)}</small>}</td>
   <td>{tokenLabel(r.token)}{r.paid&&<small className="recruit-history-paid">{tr('Token spent')}</small>}{r.pity_guaranteed&&<span className="badge gold">{tr('Pity guaranteed')}</span>}{r.custom_rules_revision!==undefined&&<small className="recruit-history-mode">{tr('Custom rules revision')}: {r.custom_rules_revision}</small>}</td>
   <td><span className="badge">{tr(r.status)}</span><small className="recruit-history-mode">{r.mode.toUpperCase()}{r.queue_hidden?' · '+tr('Cleared from queue'):''}</small>{r.error&&<small className="error" title={r.error}>{r.error}</small>}</td>
   <td>{date(r.created)}</td>
  </tr>)}
  </tbody></table></div>}
  {current&&current.records.length===0&&<p className="muted">{tr('No matching recruitment draws.')}</p>}
 </section>
}
