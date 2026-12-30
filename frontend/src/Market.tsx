import {PlacementInfo,type PlacementItem} from "./EquipmentPlacement";
import {GearRequirements,type GearRequirementItem} from "./GearRequirements";
import React,{useEffect,useState} from 'react';
import {Coins,Package,RefreshCw,ShoppingBag,Trophy,Wrench,Clock3,CheckCircle2} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import {tokenName,useProgression} from './GameMode';
import {AssetIcon,useAssetMap} from './AssetIcon';
import {sceneArt} from './SceneArt';
import {GearBonuses} from './Gear';
import {colors} from './Roster';
import './DailyMarket.css';

type Gear=GearRequirementItem&PlacementItem&{name:string;slot:string;level:number;rank:number;rarity:number;required_level:number;set_name?:string;bonuses:Record<string,number>};
type Offer={id:string;slot:string;stock:number;remaining:number;affordable:boolean;kind:'gear'|'token'|'materials';name:string;description:string;cost:{promotion:number;training:number};item?:Gear;token?:string;amount?:number;materials?:Record<string,number>};
type Market={day:string;expires:number;server_time:number;balances:{promotion:number;training:number;tokens:Record<string,number>;materials:Record<string,number>};offers:Offer[]};

export function DailyReset({day,serverTime,expires,onReset}:{day:string;serverTime:number;expires:number;onReset:()=>void}){
 const[remaining,R]=useState(Math.max(0,expires-serverTime));
 useEffect(()=>{
  const base=Date.now();const initial=Math.max(0,expires-serverTime);let fired=false;
  R(initial);
  const tick=()=>{const left=Math.max(0,initial-(Date.now()-base)/1000);R(left);if(left<=0&&!fired){fired=true;onReset()}};
  const timer=window.setInterval(tick,1000);return()=>window.clearInterval(timer);
 },[day,serverTime,expires]);
 const h=Math.floor(remaining/3600),m=Math.floor(remaining%3600/60),s=Math.floor(remaining%60);
 return <span className="daily-reset"><Clock3 size={15}/><span>{day} UTC · {tr("Resets in")} <b>{[h,m,s].map(x=>String(x).padStart(2,'0')).join(':')}</b></span></span>
}
function Currency({id,value}:{id:'promotion'|'training'|'xp';value:number}){
 return <span className="daily-resource"><AssetIcon assetKey={'currency:'+id} size={22} fallback={<Coins size={16}/>}/><b>{value}</b> {tr(id==='promotion'?'PP':id==='training'?'TP':'XP')}</span>
}
export function DailyReward({reward,setName}:{reward:{promotion:number;training:number;xp?:number;gear_count?:number;tokens?:Record<string,number>};setName?:string}){
 return <div className="daily-reward"><div className="row"><Currency id="promotion" value={reward.promotion}/><Currency id="training" value={reward.training}/>{reward.xp!==undefined&&<Currency id="xp" value={reward.xp}/>}</div>{!!reward.gear_count&&<span className="daily-special"><Package size={16}/> {reward.gear_count} {tr("gear rewards")}{setName?' · '+tr(setName):''}</span>}{Object.entries(reward.tokens??{}).map(([id,n])=><span className="daily-special" key={id}><AssetIcon assetKey={'token:'+id} size={22} fallback={<Trophy size={16}/>}/>{n}× {tokenName(id)}</span>)}</div>
}

export function MarketPage({refresh}:{refresh:()=>void}){
 const assets=useAssetMap();
 const progression=useProgression();
 const[data,D]=useState<Market|null>(null),[busy,B]=useState(''),[loading,L]=useState(true),[error,E]=useState(''),[notice,N]=useState('');
 async function load(clear=true){try{D(await api('/market'));if(clear)E('')}catch(e:any){E(String(e.message??e))}finally{L(false)}}
 useEffect(()=>{load()},[]);
 async function buy(o:Offer){
  if(busy||!o.affordable||!o.remaining)return;
  B(o.id);E('');N('');
  try{
   const r=await api('/market/buy','POST',{offer_id:o.id});
   D(r.market);N(tr("Purchase successful")+': '+(o.kind==='token'?tokenName(o.token??''):o.name));
   refresh();
  }catch(e:any){E(String(e.message??e));await load(false)}finally{B('')}
 }
 return <div className="grid daily-screen">
  <section className="panel daily-header" style={sceneArt(assets["shop:market"])}><div className="row spread"><div className="daily-heading"><ShoppingBag size={30}/><div><h2>{tr("Black Market")}</h2><p>{tr("A daily rotating selection of limited-stock offers. Pay only with earned in-game resources.")}</p></div></div><button className="secondary" disabled={!!busy} onClick={()=>load()}><RefreshCw size={17}/> {tr("Refresh")}</button></div>
   {data&&<><DailyReset day={data.day} expires={data.expires} serverTime={data.server_time} onReset={()=>load()}/><div className="row daily-wallet"><Currency id="promotion" value={data.balances.promotion}/><Currency id="training" value={data.balances.training}/>{Object.entries(data.balances.materials).map(([k,v])=><span className="daily-resource" key={k}><AssetIcon assetKey={'material:'+k} size={22} fallback={<Wrench size={15}/>}/><b>{v}</b> {tr(k)}</span>)}</div></>}
   {!progression&&<p className="muted">{tr("Sandbox uses unlimited recruitment. Token offers are hidden here.")}</p>}
   {progression&&<p className="muted">{tr("Token offers are limited per day and use earned promotion and training points.")}</p>}
  </section>
  {loading&&<p>{tr("Loading…")}</p>}
  {error&&<p className="error" role="alert">{error}</p>}
  {notice&&<p className="daily-notice" role="status"><CheckCircle2 size={17}/> {notice}</p>}
  {data&&<div className="daily-offers">
   {data.offers.map(o=><section className={'panel daily-offer '+(o.remaining===0?'sold-out':'')} key={o.id} style={{'--daily-accent':o.item?colors[o.item.rarity]:'#d2b077'} as React.CSSProperties}>
    <div className="daily-offer-top"><div className="daily-offer-icon">{o.kind==='token'?<AssetIcon assetKey={'token:'+o.token} size={54} fallback={<Trophy size={31}/>}/>:o.kind==='materials'?<AssetIcon assetKey="material:components" size={54} fallback={<Wrench size={31}/>}/>:<Package size={33}/>}</div>
     <div><small className="eyebrow">{tr(o.kind==='gear'?'Equipment':o.kind==='materials'?'Workshop materials':'Recruitment token')}</small><h3>{o.kind==='token'?(o.amount??1)+'× '+tokenName(o.token??''):tr(o.name)}</h3><span className={'badge '+(o.remaining===0?'daily-stock-empty':'')}>{o.remaining===0?tr("Sold out"):o.remaining+'/'+o.stock+' '+tr("in stock")}</span></div></div>
    {o.item&&<><div className="row daily-item-meta"><span className="badge" style={{color:colors[o.item.rarity]}}>{'★'.repeat(o.item.rarity)}</span><span>{tr(o.item.slot)} · LV {o.item.level}</span><small>{tr("Requires")} {o.item.rank}★ / LV {o.item.required_level}</small></div>{o.item.set_name&&<small className="daily-special">{tr(o.item.set_name)}</small>}<GearRequirements item={o.item}/><PlacementInfo item={o.item}/><GearBonuses bonuses={o.item.bonuses}/><p className="muted">{tr("Artwork and description generate after purchase.")}</p></>}
    {o.materials&&<div className="daily-materials">{Object.entries(o.materials).map(([k,v])=><span className="daily-resource" key={k}><AssetIcon assetKey={'material:'+k} size={20} fallback={<Wrench size={15}/>}/>{v} {tr(k)}</span>)}</div>}
    {!o.item&&<p className="muted">{tr(o.description)}</p>}
    <div className="daily-offer-bottom"><div><small>{tr("Cost")}</small><div className="row"><Currency id="promotion" value={o.cost.promotion}/><Currency id="training" value={o.cost.training}/></div></div><button disabled={!!busy||!o.affordable||o.remaining===0} onClick={()=>buy(o)}>{busy===o.id?tr("Buying…"):<><ShoppingBag size={17}/> {tr("Buy offer")}</>}</button></div>
    {!o.affordable&&o.remaining>0&&<small className="muted">{tr("Insufficient resources or capacity")}</small>}
   </section>)}
  </div>}
 </div>
}
