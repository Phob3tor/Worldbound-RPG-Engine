import {CompatibleClasses} from "./Compatibility";
import {GearRequirements,type GearRequirementItem} from "./GearRequirements";
import React,{useEffect,useState} from 'react';
import {Shield,Flag,ShoppingBag,ScrollText,Coins,ChevronDown,ChevronUp} from 'lucide-react';
import {AssetIcon,useAssetMap} from './AssetIcon';
import {sceneArt} from './SceneArt';
import {api} from './api';
import {t as tr} from './i18n';
import './Factions.css';

type Tier={index:number;name:string;threshold:number;next_threshold?:number|null};
type Contract={period:string;key:string;target:number;progress:number;reputation:number;credits:number;claimed:boolean;claimable:boolean;clock_blocked:boolean};
type Offer=GearRequirementItem&{id:string;kind:string;name:string;tier:number;cost:number;slot?:string;level?:number;rank?:number;materials?:Record<string,number>;unlocked:boolean;affordable:boolean};
type Faction={id:string;icon_key?:string;name:string;description:string;color:string;bonus_stat:string;bonus_two?:number;bonus_three?:number;bonus_four?:number;bonus_five?:number;set_name:string;members:number;reputation:number;credits:number;credits_earned:number;wins:number;contracts_claimed:number;tier:Tier;contracts:Contract[];offers:Offer[]};
type Catalog={dimension?:string;factions:Faction[];tiers:Tier[]};
export type Allegiance={id:string;name:string;color:string;stat:string;power:number;members:string[];names:string[]};
const STAT:Record<string,string>={attack:'Attack',defense:'Defense',initiative:'Initiative',status_accuracy:'Status accuracy'};
const pct=(v:number)=>Math.round(v*1000)/10;
const statBonus=(stat:string,v:number)=>'+'+pct(v)+(stat==='status_accuracy'?' pp ':'% ')+tr(STAT[stat]??stat);
const color=(value?:string)=>/^#[0-9a-f]{6}$/i.test(value??'')?value:'#d5b274';

export function FactionBadge({id,name,color:col,size=17,iconKey}:{id?:string;name?:string;color?:string;size?:number;iconKey?:string}){
 if(!id)return null;
 return <span className="faction-badge" title={tr(name??id)} style={{'--faction-color':color(col)} as React.CSSProperties}><AssetIcon assetKey={iconKey??'faction:'+id} size={size} fallback={<Shield size={size}/>}/><span>{tr(name??id)}</span></span>
}

function Credits({n}:{n:number}){return <span className="faction-credits"><AssetIcon assetKey="currency:faction_credits" size={20} fallback={<Coins size={16}/>}/><b>{n}</b> {tr('faction credits')}</span>}
function RepBar({f}:{f:Faction}){
 const top=f.tier.next_threshold??f.tier.threshold;
 const progress=f.tier.next_threshold?Math.max(0,Math.min(100,(f.reputation-f.tier.threshold)/(top-f.tier.threshold)*100)):100;
 return <div className="faction-rep"><div className="row spread"><strong>{tr(f.tier.name)}</strong><small>{f.reputation}{f.tier.next_threshold?' / '+f.tier.next_threshold:''} {tr('reputation')}</small></div><div className="meter"><i style={{width:progress+'%',background:f.color}}/></div></div>
}

export function FactionsPage({refresh,initialFaction}:{refresh?:()=>void,initialFaction?:string}={}){
 const assets=useAssetMap();
 const [data,D]=useState<Catalog|null>(null),[selected,S]=useState(initialFaction??''),[busy,B]=useState(''),[error,E]=useState(''),[msg,M]=useState(''),[tierFilter,F]=useState('available');
 async function load(){try{const d=await api('/factions');D(d);S(v=>v||d.factions[0]?.id||'')}catch(e:any){E(String(e.message))}}
 useEffect(()=>{load()},[]);
 useEffect(()=>{if(initialFaction&&data?.factions.some(f=>f.id===initialFaction))S(initialFaction)},[initialFaction,data]);
 const f=data?.factions.find(x=>x.id===selected);
 async function claim(c:Contract){
  if(!f||busy)return;B(c.period);E('');M('');
  try{const r=await api('/factions/'+f.id+'/contracts/claim','POST',{period:c.period,key:c.key});M('+'+r.reputation+' '+tr('reputation')+' · +'+r.credits+' '+tr('faction credits'));await load();refresh?.()}catch(e:any){E(tr(String(e.message)));await load()}finally{B('')}
 }
 async function buy(o:Offer){
  if(!f||busy)return;B(o.id);E('');M('');
  try{
   const r=await api('/factions/'+f.id+'/buy','POST',{offer:o.id,expected_credits:f.credits});
   M(r.item?r.item.name+' · '+tr('Added to inventory; artwork queued.'):tr('Faction supplies delivered to the workshop.'));
   await load();refresh?.()
  }catch(e:any){E(tr(String(e.message)));await load()}finally{B('')}
 }
 return <div className="grid faction-page">
  <section className="panel"><div className="row spread"><h2><Flag size={22}/> {tr('City factions')}</h2><button className="secondary" onClick={load}>{tr('Refresh')}</button></div><p>{tr('Every recruit has a permanent affiliation. Fight with their members to earn reputation and faction credits. Team bonuses depend on the number of matching teammates.')}</p>
  {!data?<p className="muted">{error||tr('Loading factions…')}</p>:<div className="faction-grid">{data.factions.map(x=><button type="button" className={'faction-card '+(selected===x.id?'chosen':'')} key={x.id} onClick={()=>{S(x.id);M('');E('');F('available')}} style={{'--faction-color':color(x.color)} as React.CSSProperties}><div className="row"><AssetIcon assetKey={x.icon_key??'faction:'+x.id} size={68} fallback={<Shield size={50}/>}/><div><h3>{tr(x.name)}</h3><small>{x.members} {tr('recruits')}</small></div></div><RepBar f={x}/><Credits n={x.credits}/></button>)}</div>}</section>
  {f&&<section className="panel faction-detail" style={{'--faction-color':color(f.color)} as React.CSSProperties}>
   <div className="row faction-heading"><AssetIcon assetKey={f.icon_key??'faction:'+f.id} size={100} fallback={<Shield size={80}/>}/><div><h2>{tr(f.name)}</h2><p>{tr(f.description)}</p><span className="badge">{tr('Faction bonus')} · {data?.dimension&&data.dimension!=='faction'?'2+ × '+statBonus(f.bonus_stat,f.bonus_two??.022):[f.bonus_two??.03,f.bonus_three??.05,...(f.bonus_four!=null?[f.bonus_four]:[]),...(f.bonus_five!=null?[f.bonus_five]:[])].map((v,i)=>(i+2)+'× '+statBonus(f.bonus_stat,v)).join(' · ')}</span></div></div>
   {(!data?.dimension||data?.dimension==='faction')&&<CompatibleClasses faction={f.id}/>}<RepBar f={f}/><div className="row faction-stats"><Credits n={f.credits}/><span className="badge">{f.wins} {tr('faction victories')}</span><span className="badge">{f.contracts_claimed} {tr('faction contracts claimed')}</span></div>
   {error&&<p className="error">{error}</p>}{msg&&<p className="gold" role="status">{msg}</p>}
   <h3><ScrollText size={18}/> {tr('Faction contracts')}</h3><p className="muted">{tr('Win completed rewarded battles with at least one member of this faction. Contracts reset at UTC day or week boundaries; rewards must be claimed.')}</p>
   <div className="faction-contract-grid">{f.contracts.map(c=><article key={c.period} className="faction-contract"><h4>{tr(c.period==='daily'?'Daily faction contract':'Weekly faction contract')}</h4><small>{c.key} · UTC</small><p>{Math.min(c.progress,c.target)}/{c.target} {tr('faction victories')}</p><div className="meter"><i style={{width:100*Math.min(1,c.progress/c.target)+'%',background:f.color}}/></div><div className="row"><span className="badge">+{c.reputation} {tr('reputation')}</span><span className="badge"><Credits n={c.credits}/></span></div><button disabled={!!busy||!c.claimable} onClick={()=>claim(c)}>{tr(c.claimed?'Claimed':'Claim reward')}</button></article>)}</div>
   <h3 className="faction-shop-heading" style={sceneArt(assets["shop:faction"])}><ShoppingBag size={18}/> {tr('Faction shop')}</h3><p className="muted">{tr('Spend only earned faction credits. Reputation is not spent. Gear belongs to this faction’s exclusive set and receives generated item artwork and lore.')}</p>
   <div className="row"><label>{tr('Shop tier')}<select aria-label={tr('Shop tier')} value={tierFilter} onChange={e=>F(e.target.value)}><option value="available">{tr('Unlocked tiers')}</option><option value="all">{tr('All tiers')}</option>{data?.tiers.filter(t=>t.index>0).map(t=><option key={t.index} value={t.index}>{tr(t.name)}</option>)}</select></label></div>
   {f.offers.filter(o=>tierFilter==='all'||tierFilter==='available'&&o.unlocked||String(o.tier)===tierFilter).length===0&&<p className="muted">{tr('Reach Contact reputation to unlock the first offers.')}</p>}
   <div className="faction-offers">{f.offers.filter(o=>tierFilter==='all'||tierFilter==='available'&&o.unlocked||String(o.tier)===tierFilter).map(o=><article key={o.id} className={'faction-offer '+(!o.unlocked?'locked':'')}><div className="row spread"><span className="badge">{tr(data?.tiers[o.tier]?.name??'')}</span><Credits n={o.cost}/></div><h4>{tr(o.name)} {o.slot?'· '+tr(o.slot):''}</h4>{o.kind==='gear'?<><p>{tr('Exclusive set piece')} · {tr('Item level')} {o.level}</p><GearRequirements item={o}/><small>{tr('Rarity and affixes are rolled on purchase.')}</small><small className='muted'>{tr('Generated gear can have additional requirements revealed after purchase.')}</small></>:<div className="row">{Object.entries(o.materials??{}).filter(([,n])=>n>0).map(([id,n])=><span className="badge" key={id}><AssetIcon assetKey={'material:'+id} size={16}/> {n} {tr(id)}</span>)}</div>}<button disabled={!!busy||!o.affordable} onClick={()=>buy(o)}>{tr(!o.unlocked?'Reputation tier required':!o.affordable?'Insufficient faction credits':'Buy')}</button></article>)}</div>
  </section>}
 </div>
}
export function AllegiancePreview({data}:{data?:Allegiance[]}){
 if(!data?.length)return null;
 return <div className="allegiance-preview"><h4>{tr('Faction allegiances')}</h4><div className="row">{data.map(f=><div className="allegiance-card" key={f.id}><FactionBadge id={f.id} name={f.name} color={f.color}/><b>{statBonus(f.stat,f.power)}</b><small>{f.names.join(', ')}</small></div>)}</div></div>
}
export function AllegianceBadges({data}:{data?:Allegiance[]}){
 return <>{data?.map(f=><span className="badge faction-combat-badge" key={f.id} title={f.names.join(', ')}><FactionBadge id={f.id} name={f.name} color={f.color}/>{statBonus(f.stat,f.power)}</span>)}</>
}
type Change={id:string;icon_key?:string;name:string;reputation:number;credits:number;total_reputation:number;total_credits:number;tier:Tier;tier_up:boolean};
export function FactionChanges({changes}:{changes?:Change[]}){
 if(!changes?.length)return null;
 return <section className="panel"><h3>{tr('Faction reputation earned')}</h3>{changes.map(c=><div className="row faction-result" key={c.id}><FactionBadge id={c.id} name={c.name} iconKey={c.icon_key}/><span className="badge">+{c.reputation} {tr('reputation')}</span><Credits n={c.credits}/>{c.tier_up&&<strong className="gold">{tr('New reputation tier')}: {tr(c.tier.name)}</strong>}</div>)}</section>
}
