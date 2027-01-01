import {getRankInfo,getMaxRank} from "./moduleConfig";
import React from 'react';
import {AssetIcon} from './AssetIcon';
import {Package,Percent,Shield} from 'lucide-react';
import {TokenOdds,tokenName} from './GameMode';
import {colors} from './Roster';
import {t as tr} from './i18n';
import './LootOdds.css';

type Roll={index:number,set_id:string|null,set_name:string|null,slot:string|null,set_chance:number,rarity:Record<string,number>};
export type LootPreview={mode:string,progression:boolean,conditional_on_victory:boolean,first_clear:boolean,first_victory_only:boolean,farm_marks_chance?:number,farm_marks_amount?:number,
 tokens:{odds:any,guaranteed:Record<string,number>},
 loot:{count:number,custom_chance?:number|null,custom_rarity?:boolean,rank?:number,level?:number,difficulty?:string,rolls:Roll[],at_least:Record<string,number>}};

const percent=(v:number)=>new Intl.NumberFormat(undefined,{style:'percent',maximumFractionDigits:3}).format(Math.max(0,Math.min(1,v||0)));
export function LootOdds({preview}:{preview:LootPreview}){
 const {loot,tokens}=preview;
 const groups=new Map<string,{roll:Roll,count:number}>();
 for(const roll of loot.rolls){
  const key=JSON.stringify([roll.set_id,roll.slot,roll.rarity]);
  const group=groups.get(key);
  if(group)group.count++;else groups.set(key,{roll,count:1});
 }
 return <section className="panel loot-odds-preview">
  <div className="row spread"><h2><Percent size={22}/> {tr('Loot and drop chances')}</h2><span className="badge">{tr('On victory')}</span></div>
  <p>{tr('These read-only probabilities are conditional on winning the encounter, not your chance of winning. Multi-stage battles use the final encounter reward rules.')}</p>
  {preview.first_victory_only&&<p className="gold"><Shield size={16}/> {tr(preview.first_clear?'First-victory rewards only':'Already cleared: no repeat loot or tokens.')}</p>}
  {loot.count>0?<>
   <div className="row loot-odds-header"><Package size={20}/><b>{loot.count} {tr(loot.custom_chance!=null?'possible equipment drops':'guaranteed equipment drops')}</b>{loot.custom_chance!=null&&<span className="badge">{tr('Chance per roll')}: {percent(loot.custom_chance/10000)}</span>}<span className="badge">{tr('Item level')} {loot.level}</span><span className="badge">{tr('Enemy rank')} {loot.rank}★</span></div>
   {loot.custom_chance!=null&&<p className="muted">{tr("Rarity percentages are conditional on an item dropping.")}</p>}<div className="loot-odds-rolls">
    {[...groups.values()].map(({roll,count},i)=><article className="loot-odds-roll" key={i}>
     <h3>{roll.set_name?roll.set_name:tr('Regular item roll')}{count>1?' ×'+count:''}</h3>
     <small>{roll.set_name?tr(loot.custom_chance!=null?'Exclusive set piece if dropped':'Guaranteed exclusive set piece'):tr('Chance to belong to an equipment set')+': '+percent(roll.set_chance)}{roll.slot?' · '+tr('Slot')+': '+tr(roll.slot):''}</small>
     {Object.keys(roll.rarity).sort((a,b)=>Number(a)-Number(b)).map(rank=>{const i=Number(rank),name=getRankInfo(i)?.name??rank,prob=roll.rarity[rank]??0;return <div className="loot-odds-row" key={rank} style={{'--rarity':colors[i]} as React.CSSProperties}><span>{rank}★ {tr(name)}</span><div className="loot-odds-bar"><i style={{width:prob*100+'%'}}/></div><b>{percent(prob)}</b></div>})}
    </article>)}
   </div>
   <div className="row loot-odds-at-least"><strong>{tr('At least one drop')}:</strong>{Object.keys(loot.at_least??{}).map(Number).sort((a,b)=>a-b).map(rank=><span className="badge" key={rank} style={{color:colors[rank]}}>{rank}★{rank<getMaxRank()?'+':''} {percent(loot.at_least[String(rank)])}</span>)}</div>
  </>:<p className="muted">{tr('No equipment drops in this encounter.')}</p>}
  {!!preview.farm_marks_chance&&<p className="row gold"><AssetIcon assetKey="currency:farm_marks" size={24}/> {tr("Chance for an auto-farm mark")}: {percent(preview.farm_marks_chance/10000)} {preview.farm_marks_amount!=null&&(" · ×"+preview.farm_marks_amount)} · {tr("Normal battles only; not auto-farming.")}</p>}
  {tokens.odds&&<TokenOdds odds={tokens.odds}/>}
  {Object.keys(tokens.guaranteed).length>0&&<div className="loot-odds-guaranteed"><strong>{tr(preview.first_victory_only?'Guaranteed token reward':'Additional first-clear token')}</strong><div className="row">{Object.entries(tokens.guaranteed).map(([id,n])=><span key={id} className="badge gold">+{n} {tokenName(id)}</span>)}</div></div>}
  {preview.progression&&!tokens.odds&&!Object.keys(tokens.guaranteed).length&&<p className="muted">{tr('No recruitment token drops in this encounter.')}</p>}
  {!preview.progression&&<p className="muted">{tr('Recruitment tokens are not required in Sandbox profiles.')}</p>}
 </section>
}
