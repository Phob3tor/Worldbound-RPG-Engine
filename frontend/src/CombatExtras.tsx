import {PlacementInfo,type PlacementItem} from "./EquipmentPlacement";
import {GearRequirements,type GearRequirementItem} from "./GearRequirements";
import React,{useEffect,useState} from 'react';
import {Package,Shield,Skull,BookOpen,AlertTriangle} from 'lucide-react';
import {api} from './api';
import {colors} from './Roster';
import {t as tr} from './i18n';
import './BattleExpansion.css';

/** Live metadata for loot that is already owned. The battle receipt remains immutable. */
export function LootResult({loot}:{loot:any[]}){
 const[items,Items]=useState(loot);
 const key=loot.map(i=>i.id).join(',');
 useEffect(()=>{
  let active=true;let timer:number|undefined;
  Items(loot);
  async function check(){
    const next=await Promise.all(loot.map(i=>api('/gear/'+encodeURIComponent(i.id)).then(x=>x.item??x).catch(()=>({...i,generation:{...i.generation,status:'unavailable'}}))));
    if(!active)return;
    Items(next);
    if(next.some(i=>['queued','running','retrying'].includes(i.generation?.status)))timer=window.setTimeout(check,2200);
  }
  if(loot.length)void check();
  return()=>{active=false;clearTimeout(timer)};
 },[key]);
 if(!items.length)return null;
 return <section className="loot-result"><h3>{tr("Loot rewards")}</h3>
  <div className="loot-result-grid">{items.map(item=><div className="loot-result-card" key={item.id} style={{'--rarity':colors[item.rarity??item.rank]??'#d5b274'} as React.CSSProperties}>{item.image?<img src={'/api/media/'+item.image+'?thumb=true'} alt={item.name}/>:<Package size={28}/>}<div><strong>{tr(item.name)}</strong><small>{'★'.repeat(Math.max(1,Math.min(30,item.rarity??1)))} · {tr(item.slot??'')}</small><PlacementInfo item={item}/><GearRequirements item={item}/>{item.set_id&&<small>{tr(item.set_name??item.set_id.replaceAll("_"," "))}</small>}{item.generation?.status&&<small className="loot-generation-state">{tr(item.generation.status)}</small>}</div></div>)}</div>
  <p>{tr("Loot is in Inventory. Item artwork and descriptions generate in the background.")}</p>
 </section>;
}
export function BossCombatBanner({boss,debate=false}:{boss:any,debate?:boolean}){
 if(!boss)return null;
 const phase=Number(boss.phase??1),phases=Array.isArray(boss.phases)?boss.phases.length:Number(boss.phases??boss.phase_count??1);
 return <section className="boss-combat-banner">
   <div className="row spread"><h3>{debate?<BookOpen size={19}/>:<Skull size={19}/>} {tr(boss.name??(debate?'Philosophical challenge':'Dungeon boss'))}</h3><span className="badge">{tr('Phase')} {phase}/{phases} · {tr(String(boss.tier??''))}</span></div>
   <div className="boss-phase-meter" aria-label={tr('Phase')+' '+phase+'/'+phases}>{Array.from({length:Math.min(8,Math.max(1,phases))},(_,i)=><span className={i+1===phase?'active':i+1<phase?'past':''} key={i}/>)}</div>
   <strong>{boss.defeated?tr(debate?"Position conceded":"Defeated"):tr(boss.phase_name??"")}</strong>
   {boss.telegraph&&<p><AlertTriangle size={15}/> {tr(typeof boss.telegraph==='string'?boss.telegraph:String(boss.telegraph.name??boss.telegraph.description??''))}{typeof boss.countdown==='number'&&<small> · {tr(debate?'Discussion turns until next condition':'Boss turns until mechanic')}: {boss.countdown}</small>}</p>}
 </section>
}
