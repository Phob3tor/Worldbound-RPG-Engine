import React,{useMemo,useState} from 'react';
import {api} from './api';
import {t as tr} from './i18n';
import './EquipmentAdvisor.css';

const strategies=[
 ['power','Highest combat power'],['damage','Maximum damage'],['defense','Maximum defense'],
 ['hp','Maximum health'],['initiative','Maximum initiative'],['crit','Critical hits'],
 ['healing','Healing performance'],['status_accuracy','Effect accuracy'],['status_resistance','Effect resistance'],
 ['balanced','Balanced attributes'],['class','Class recommendation'],['custom','Custom attribute weights']
];
const label=(s:string)=>tr(s.replaceAll('primary:','').replaceAll('_',' '));
const number=(n:number)=>new Intl.NumberFormat(undefined,{maximumFractionDigits:4}).format(n);
const statDelta=(n:number)=>n>0?'gear-positive':n<0?'gear-negative':'';
type SetRow={id:string;name:string;pieces:number;bonuses:Record<string,number>};
export type SetDetails={bonuses:SetRow[];passives:{op:string;stat?:string;type?:string;power:number}[]};
type Item={id:string;name:string;rarity:number;level:number;set_id?:string};
type Change={slot:string;current:string|null;desired:string|null;current_item:Item|null;desired_item:Item|null};
type Preview={before_power:number;after_power:number;before_score:number;after_score:number;stat_catalog:string[];effective_weights:Record<string,number>;before_stats:Record<string,number>;after_stats:Record<string,number>;delta:Record<string,number>;changes:Change[];protected:Record<string,string>;sets_before:SetDetails;sets_after:SetDetails;occupancy:Record<string,string>;preview_token:string;can_apply:boolean;character_data?:any};
export function SetComparison({before,after}:{before?:SetDetails;after?:SetDetails}){
 const key=(x:SetRow)=>x.id+':'+x.pieces;
 const old=before?.bonuses??[],next=after?.bonuses??[];
 const lost=old.filter(x=>!next.some(y=>key(y)===key(x))),gained=next.filter(x=>!old.some(y=>key(y)===key(x)));
 const unchanged=next.filter(x=>old.some(y=>key(y)===key(x)));
 const render=(x:SetRow,change:string)=><li className={change} key={key(x)}>{tr(x.name)} ({x.pieces} {tr('pieces')}) · {Object.entries(x.bonuses).map(([k,v])=>label(k)+' '+number(v)).join(' · ')}</li>;
 const passiveKeys=new Map<string,{name:string;before:number;after:number}>();
 for(const [side,data] of [['before',before],['after',after]] as const)for(const e of data?.passives??[]){
  const id=[e.op,e.stat??'',e.type??''].join(':');const row=passiveKeys.get(id)??{name:[e.op,e.stat,e.type].filter(Boolean).map(x=>label(String(x))).join(' · '),before:0,after:0};row[side]=e.power;passiveKeys.set(id,row)
 }
 return <div className="equipment-set-comparison"><strong>{tr('Set bonuses')}</strong>
  {!(lost.length||gained.length||unchanged.length)&&<p className="muted">{tr('No active set bonuses')}</p>}
  {!!gained.length&&<ul>{gained.map(x=>render(x,'gear-positive'))}</ul>}
  {!!lost.length&&<ul>{lost.map(x=>render(x,'gear-negative'))}</ul>}
  {!!unchanged.length&&<details><summary>{tr('Unchanged set bonuses')} ({unchanged.length})</summary><ul>{unchanged.map(x=>render(x,''))}</ul></details>}
  {[...passiveKeys.values()].some(e=>e.before!==e.after)&&<><b>{tr('Equipment passive effects')}</b><ul>{[...passiveKeys.entries()].filter(([,e])=>e.before!==e.after).map(([id,e])=><li key={id} className={statDelta(e.after-e.before)}>{e.name}: {number(e.before)} → {number(e.after)}</li>)}</ul></>}
 </div>;
}
export function EquippedComparison({items}:{items?:any[]}){
 return items?.length?<div className="equipped-comparison">{items.map((item,i)=><div key={item.id??i}><strong>{item.name}</strong> · {item.rarity?item.rarity+'★':''} {item.level!=null?'Lv '+item.level:''}
 <small>{Object.entries(item.effective_bonuses??{}).map(([k,v])=>label(k)+' '+number(Number(v))).join(' · ')}</small></div>)}</div>:null;
}
export function EquipmentAdvisor({character,detail,busy,changed}:{character:string;detail:any;busy:boolean;changed:(c:any)=>Promise<void>}){
 const [strategy,S]=useState('power'),[protect,Protect]=useState(true),[weights,W]=useState<Record<string,number>>({}),[keep,Keep]=useState<string[]>([]),[preview,P]=useState<Preview|null>(null),[pending,Pending]=useState(false),[error,E]=useState(''),[dirty,Dirty]=useState(false);
 const available=useMemo(()=>[...new Set([...Object.entries(detail?.stats??{}).filter(([,v])=>typeof v==='number').map(([k])=>k),...Object.keys(detail?.stats?.primary??{}).map(k=>'primary:'+k),...(preview?.stat_catalog??[])])].sort(),[detail,preview]);
 function invalidate(){Dirty(true);E('')}
 function choose(v:string){S(v);if(v==='custom'&&!Object.values(weights).some(x=>x>0))W({[available.includes('attack')?'attack':available[0]??'power']:1});invalidate()}
 async function act(apply=false){
  if(pending||busy||apply&&(!preview||dirty||!preview.can_apply))return;
  Pending(true);E('');
  try{
   const result:Preview=await api('/gear/auto-equip','POST',{character,strategy,protect_favorites:protect,weights:strategy==='custom'?weights:{},keep_slots:keep,confirm:apply,...(apply?{preview_token:preview!.preview_token}:{})});
   if(apply){P(null);Keep([]);await changed(result.character_data)}else P(result);
   Dirty(false)
  }catch(e:any){E(String(e.message));if(apply)Dirty(true)}finally{Pending(false)}
 }
 const valid=strategy!=='custom'||Object.values(weights).some(x=>Number.isFinite(x)&&x>0)&&Object.values(weights).every(x=>Number.isFinite(x)&&x>=0&&x<=100);
 return <section className="panel auto-equip-panel" data-testid="equipment-advisor">
  <h3>{tr('Automatic equipment')}</h3>
  <p>{tr('Preview a compatible loadout using currently owned gear. Nothing changes until you confirm.')}</p>
  <div className="equipment-advisor-controls">
   <label>{tr('Equipment strategy')}<select value={strategy} disabled={pending||busy} onChange={e=>choose(e.target.value)}>{strategies.map(([v,n])=><option key={v} value={v}>{tr(n)}</option>)}</select></label>
   <label className="equipment-checkbox"><input type="checkbox" checked={protect} disabled={pending||busy} onChange={e=>{Protect(e.target.checked);invalidate()}}/>{tr('Protect favorites')}</label>
   <button className="secondary" disabled={pending||busy||!valid} onClick={()=>act(false)}>{tr('Preview automatic equipment')}</button>
  </div>
  <p className="muted">{tr('Locked gear and other recruits’ equipment are always protected.')}</p>
  {strategy==='custom'&&<div className="equipment-weight-grid">{available.map(k=><label key={k}>{label(k)}<input type="number" min={0} max={100} step={0.1} value={weights[k]??0} disabled={pending||busy} onChange={e=>{W({...weights,[k]:Number(e.target.value)});invalidate()}}/></label>)}</div>}
  {keep.length>0&&<div className="row"><small>{tr('Retained slots')}: {keep.map(label).join(', ')}</small><button className="secondary" disabled={pending||busy} onClick={()=>{Keep([]);invalidate()}}>{tr('Clear retained slots')}</button></div>}
  {error&&<p role="alert" className="error">{error}</p>}
  {preview&&<>
    {dirty&&<p className="gold">{tr('Selection changed. Recompute the preview before applying.')}</p>}
    <div className="row spread"><strong>{tr('Power')}: {preview.before_power} → <span className={statDelta(preview.after_power-preview.before_power)}>{preview.after_power}</span></strong><small>{tr('Strategy score')}: {number(preview.before_score)} → {number(preview.after_score)}</small></div>
    {!!Object.keys(preview.protected).length&&<details><summary>{tr('Protected slots')} ({Object.keys(preview.protected).length})</summary><ul>{Object.entries(preview.protected).map(([slot,reason])=><li key={slot}>{label(slot)}: {tr(reason)}</li>)}</ul></details>}
    {!preview.changes.length&&<p>{tr('No better compatible equipment found under these rules.')}</p>}
    <div className="equipment-advisor-changes">{preview.changes.map(x=><label className="equipment-change" key={x.slot}><input type="checkbox" checked={!keep.includes(x.slot)} disabled={pending||busy} onChange={e=>{Keep(v=>e.target.checked?v.filter(k=>k!==x.slot):[...v,x.slot]);invalidate()}}/><strong>{label(x.slot)}</strong><span>{x.current??tr('Empty')}{x.current_item?.rarity?' · '+x.current_item.rarity+'★':''} → {x.desired??tr('Empty')}{x.desired_item?.rarity?' · '+x.desired_item.rarity+'★':''}</span></label>)}</div>
    <div className="equipment-stat-deltas">{Object.entries(preview.delta).filter(([,v])=>v!==0).map(([k,v])=><div key={k}><small>{label(k)}</small><b className={statDelta(v)}>{number(preview.before_stats[k]??0)} → {number(preview.after_stats[k]??0)} ({v>0?'+':''}{number(v)})</b></div>)}</div>
    <SetComparison before={preview.sets_before} after={preview.sets_after}/>
    <div className="row"><button disabled={pending||busy||dirty||!preview.can_apply} onClick={()=>confirm(tr('Apply the previewed equipment changes?'))&&act(true)}>{tr('Apply automatic equipment')}</button><button className="secondary" disabled={pending} onClick={()=>{P(null);Keep([]);Dirty(false)}}>{tr('Close')}</button></div>
   </>}
 </section>
}
