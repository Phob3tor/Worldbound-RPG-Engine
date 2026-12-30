import {AugmentationPanel,AugmentationSummary} from "./Augmentation";
import {PlacementInfo,OccupiedSlot,allowedAnchors,occupiedSlots,itemAtSlot,preferredAnchor,placementConflicts,slotRequirementReason,type PlacementItem} from "./EquipmentPlacement";
import {GearRequirements,gearRequirementReason,type GearRequirementItem} from "./GearRequirements";
import {getSlots,getEquipmentCategories,getModule} from "./moduleConfig";
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {Package,RefreshCw,Shield,Timer,Trash2,Wrench,Hammer, X, ArrowUpCircle,Star,Lock,Unlock} from 'lucide-react';
import {api} from './api';
import {Portrait,colors} from './Roster';
import {t as tr} from './i18n';
import {AssetIcon} from './AssetIcon';
import {EquipmentPresets} from './EquipmentPresets';
import {EquipmentThumb} from './EquipmentThumb';
import './Gear.css';

type GearSet=GearRequirementItem&{id:string,name:string,boss_only?:boolean,raid_only?:boolean,bonuses:Record<string,Record<string,number>>};
type Materials=Record<string,number>;
type Cost={training:number,materials:Materials};
type GearItem=GearRequirementItem&PlacementItem&{favorite:boolean,locked:boolean,preset_count:number,dismantle_reason:string|null,upgrade_level:number,reroll_count:number,workshop_revision:number,salvage:Cost,id:string,name:string,slot:string,rank:number,rarity:number,level:number,required_level:number,description:string,image:string|null,bonuses:Record<string,number>,effective_bonuses?:Record<string,number>,socket_slots?:any[],enchantments?:any[],augment_revision?:number,set_id:string|null,equipped_to:string|null,equipped_name:string|null,item_power:number,generation:{status:string,error?:string,step?:string,mode?:string},allowed_factions?:string[]|null,source?:{mode?:string,boss_id?:string,boss_tier?:string,raid_id?:string}};
type GearData={items:GearItem[],total:number,page:number,limit:number,pending:number,sets:GearSet[],rarities:string[],slots?:any[],categories?:any[],balance:Cost,workshop:{max_upgrade:number,max_rerolls:number}};
const initialData:GearData={items:[],total:0,page:1,limit:48,pending:0,sets:[],balance:{training:0,materials:{components:0,alloy:0,cores:0}},workshop:{max_upgrade:5,max_rerolls:5},rarities:['Common','Uncommon','Rare','Epic','Legendary','Mythic']};

const ratios=new Set(['accuracy','evasion','crit','status_accuracy','status_resistance','resistance']);


function formatBonus(k:string,v:number){return ratios.has(k)?(v*100).toFixed(2).replace(/\.?0+$/,'')+'%':Number(v.toFixed(2)).toString()}
function costText(cost:Cost){return [cost.training+' '+tr('TP'),...Object.keys(cost.materials).filter(k=>cost.materials[k]>0).map(k=>cost.materials[k]+' '+tr(k))].join(' · ')}
function MaterialBalance({balance}:{balance:Cost}){return <div className="gear-materials"><span><AssetIcon assetKey="currency:training" fallback="⚡" size={22}/> <b>{balance.training}</b> {tr('Training points')}</span>{Object.keys(balance.materials).map(k=><span key={k}><AssetIcon assetKey={'material:'+k} fallback="◆" size={22}/><b>{balance.materials[k]}</b> {tr(k)}</span>)}</div>}
function CostLine({cost}:{cost:Cost}){return <span className="gear-cost-icons"><span><AssetIcon assetKey="currency:training" fallback="⚡" size={17}/> {cost.training} {tr("TP")}</span>{Object.keys(cost.materials).filter(k=>cost.materials[k]>0).map(k=><span key={k}><AssetIcon assetKey={'material:'+k} fallback="◆" size={17}/> {cost.materials[k]} {tr(k)}</span>)}</span>}
export function GearBonuses({bonuses}:{bonuses:Record<string,number>}){
 return <div className="gear-bonuses">{Object.entries(bonuses).map(([k,v])=><span key={k}>{tr(k.replaceAll('_',' '))} <b>+{formatBonus(k,v)}</b></span>)}</div>;
}

type WorkshopPreview={revision:number,balance:Cost,
 upgrade:{level:number,max:number,cost:Cost|null,affordable:boolean,next_bonuses:Record<string,number>|null},
 reroll:{count:number,max:number,cost:Cost|null,affordable:boolean,blocked?:string|null,options:{affix:string,current:number,possible:{stat:string,min:number,max:number}[]}[]},
 dismantle:Cost&{allowed:boolean,blocked?:string|null}
};
type WorkshopResponse={item:GearItem,preview:WorkshopPreview,affix_result?:{previous:string,stat:string,value:number}};
function GearWorkshop({id,close,changed}:{id:string,close:()=>void,changed:()=>Promise<void>}){
 const [result,R]=useState<WorkshopResponse|null>(null),[busy,B]=useState(false),[err,E]=useState(''),[affix,A]=useState(''),[notice,N]=useState('');
 const closeRef=useRef<HTMLButtonElement>(null);
 async function load(){try{const x:WorkshopResponse=await api('/gear/'+id+'/workshop');R(x);A(a=>x.preview.reroll.options.some(o=>o.affix===a)?a:x.preview.reroll.options[0]?.affix||'')}catch(e:any){E(e.message)}}
 useEffect(()=>{load();closeRef.current?.focus()},[id]);
 useEffect(()=>{const key=(e:KeyboardEvent)=>{if(e.key==='Escape'&&!busy)close()};window.addEventListener('keydown',key);return()=>window.removeEventListener('keydown',key)},[busy,close]);
 async function mutate(action:'upgrade'|'reroll'){
  if(!result||busy)return;
  if(action==='reroll'&&!confirm(tr('Reroll this affix? Its type may change and its value may be lower.')))return;
  B(true);E('');N('');
  try{
   const body=action==='upgrade'?{revision:result.preview.revision}:{revision:result.preview.revision,affix,confirm:true};
   const x:WorkshopResponse=await api('/gear/'+id+'/'+action,'POST',body);
   R(x);
   if(x.affix_result){A(x.affix_result.stat);N(tr('New affix')+': '+tr(x.affix_result.stat.replaceAll('_',' '))+' +'+formatBonus(x.affix_result.stat,x.affix_result.value))}
   else N(tr('Enhancement successful')+' · +'+x.preview.upgrade.level);
   await changed();
  }catch(e:any){E(e.message);await load()}finally{B(false)}
 }
 const p=result?.preview,item=result?.item,choice=p?.reroll.options.find(o=>o.affix===affix);
 return <div className="gear-workshop-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget&&!busy)close()}}>
  <section className="gear-workshop-panel panel" role="dialog" aria-modal="true" aria-labelledby="gear-workshop-title">
   <div className="row spread"><h2 id="gear-workshop-title"><Hammer size={21}/> {tr('Equipment workshop')}</h2><button ref={closeRef} type="button" className="secondary" aria-label={tr('Close workshop')} disabled={busy} onClick={close}><X size={17}/></button></div>
   {err&&<p role="alert" className="error">{err}</p>}
   {!p||!item?<p>{tr('Loading…')}</p>:<>
    <div className="gear-workshop-header">
      {item.image&&<img src={'/api/media/'+item.image+'?thumb=true'} alt={tr(item.name)}/>}
      <div><h3>{tr(item.name)} {item.upgrade_level>0?'+'+item.upgrade_level:''}</h3><span className="badge">{'★'.repeat(item.rarity)} · Lv {item.level}</span><GearRequirements item={item} showRank/><PlacementInfo item={item}/><AugmentationSummary item={item}/><p>{tr('Enhancements change combat bonuses, not item identity, artwork or set bonuses.')}</p></div>
    </div>
    <MaterialBalance balance={p.balance}/>
    {notice&&<p className="gear-workshop-notice" role="status">{notice}</p>}
    <div className="gear-workshop-sections">
      <div className="gear-workshop-section">
        <h3><ArrowUpCircle size={19}/> {tr('Enhancement')} <small>+{p.upgrade.level}/{p.upgrade.max}</small></h3>
        <p>{tr('Each enhancement adds 10% of each base affix. Set bonuses stay unchanged.')}</p>
        <div className="gear-workshop-compare"><div><small>{tr('Current bonuses')}</small><GearBonuses bonuses={item.bonuses}/></div>
        {p.upgrade.next_bonuses&&<div><small>{tr('After enhancement')}</small><GearBonuses bonuses={p.upgrade.next_bonuses}/></div>}</div>
        {p.upgrade.cost?<><div className="gear-cost"><b>{tr('Cost')}:</b> <CostLine cost={p.upgrade.cost}/></div><button disabled={busy||!p.upgrade.affordable} onClick={()=>mutate('upgrade')}>{tr('Enhance +1')}</button>{!p.upgrade.affordable&&<small className="muted">{tr('Insufficient materials or training points')}</small>}</>:<p className="gold">{tr('Maximum enhancement reached')}</p>}
      </div>
      <div className="gear-workshop-section">
        <h3><RefreshCw size={18}/> {tr('Affix reroll')} <small>{p.reroll.count}/{p.reroll.max}</small></h3>
        <p>{tr('Choose one affix to reroll. The others stay unchanged; the new type or value may be worse.')}</p>
        {p.reroll.cost?<><label>{tr('Affix to reroll')}<select aria-label={tr('Affix to reroll')} disabled={busy} value={affix} onChange={e=>{A(e.target.value);N('')}}>{p.reroll.options.map(o=><option key={o.affix} value={o.affix}>{tr(o.affix.replaceAll('_',' '))} +{formatBonus(o.affix,o.current)}</option>)}</select></label>
          {choice&&<div className="gear-reroll-range"><small>{tr('Possible new affixes and ranges')}</small>{choice.possible.map(v=><span key={v.stat}>{tr(v.stat.replaceAll('_',' '))} <b>+{formatBonus(v.stat,v.min)} – +{formatBonus(v.stat,v.max)}</b></span>)}</div>}
          <div className="gear-cost"><b>{tr('Cost')}:</b> <CostLine cost={p.reroll.cost}/></div><button disabled={busy||!p.reroll.affordable||!choice} onClick={()=>mutate('reroll')}>{tr('Reroll affix')}</button>{!p.reroll.affordable&&<small className="muted">{tr(p.reroll.blocked||'Insufficient materials or training points')}</small>}</>:<p className="gold">{tr('Maximum rerolls reached')}</p>}
      </div>
    </div>
    {(getModule()?.mechanics as any)?.includes?.("sockets")||(getModule()?.mechanics as any)?.includes?.("enchanting")||item.socket_slots?.length||item.enchantments?.length?<AugmentationPanel id={id} item={item} changed={async()=>{await load();await changed()}}/>:null}<div className="gear-workshop-salvage"><Trash2 size={16}/> <span>{tr('Dismantle yield')}: <b>{costText(p.dismantle)}</b>. {tr('Previously spent workshop materials are not refunded.')}</span></div>
   </>}
  </section>
 </div>;
}

type AutoPreview={character:string;before_power:number;after_power:number;changes:{slot:string;current:string|null;desired:string|null}[];occupancy?:Record<string,string>;preview_token:string;can_apply:boolean;character_data?:any};
type BatchPreview={eligible:string[],blocked:{id:string,name:string,reason:string}[],reward:Cost,preview_token:string};
type Comparison={character:{id:string,name:string,stats:Record<string,number>}|null,items:{item:GearItem,can_equip:boolean|null,reason:string|null,replaces:string|null,after:Record<string,number>|null,delta:Record<string,number>|null}[]};
function GearComparison({data,close}:{data:Comparison,close:()=>void}){
 const attributes=[...new Set(data.items.flatMap(x=>Object.keys(x.item.effective_bonuses??x.item.bonuses)))];
 const statRows=[...new Set(['power','hp','attack','defense','initiative','accuracy','evasion','crit','status_accuracy','status_resistance','resistance',...Object.entries(data.character?.stats??{}).filter(([,v])=>typeof v==='number').map(([k])=>k),...data.items.flatMap(x=>Object.entries(x.delta??{}).filter(([,v])=>typeof v==='number').map(([k])=>k))])];
 return <section className="panel gear-compare"><div className="row spread"><h3>{tr('Equipment comparison')} {data.character?'· '+data.character.name:''}</h3><button className="secondary" onClick={close}>{tr('Close comparison')}</button></div><div className="table-scroll"><table><thead><tr><th>{tr('Attribute')}</th>{data.items.map(({item})=><th key={item.id}>{item.image&&<img src={'/api/media/'+item.image+'?thumb=true'} alt={tr(item.name)}/>}<div>{tr(item.name)} {item.upgrade_level>0?'+'+item.upgrade_level:''}</div><span className="gold">{'★'.repeat(item.rarity)}</span></th>)}</tr></thead><tbody>
 <tr><td>{tr('Slot')}</td>{data.items.map(({item})=><td key={item.id}>{tr(item.slot)}</td>)}</tr><tr><td>{tr('Power')}</td>{data.items.map(({item})=><td key={item.id}>{item.item_power}</td>)}</tr><tr><td>{tr('Level')}</td>{data.items.map(({item})=><td key={item.id}>{item.level}</td>)}</tr><tr><td>{tr('Equipment requirements')}</td>{data.items.map(({item})=><td key={item.id}><GearRequirements item={item} showRank/><PlacementInfo item={item}/></td>)}</tr><tr><td>{tr('Equipment set')}</td>{data.items.map(({item})=><td key={item.id}>{(item as any).set_name||'—'}</td>)}</tr>
 {attributes.map(k=><tr key={k}><td>{tr(k.replaceAll('_',' '))}</td>{data.items.map(({item})=><td key={item.id}>{(item.effective_bonuses??item.bonuses)[k]!==undefined?'+'+formatBonus(k,(item.effective_bonuses??item.bonuses)[k]):'—'}</td>)}</tr>)}
 {data.character&&<><tr><th>{tr('Effect on selected recruit')}</th>{data.items.map(x=><td key={x.item.id}>{x.can_equip?x.replaces?tr('Replaces')+': '+x.replaces:tr('Empty slot'):tr(x.reason||'Rank or level requirement')}</td>)}</tr>{statRows.filter(k=>data.character?.stats[k]!==undefined).map(k=><tr key={k}><td>{tr(k.replaceAll('_',' '))}</td>{data.items.map(x=>{const d=x.delta?.[k];return <td key={x.item.id} className={d===undefined?'':d>0?'gear-positive':d<0?'gear-negative':''}>{d===undefined?'—':formatBonus(k,x.after![k])+' ('+(d>0?'+':'')+formatBonus(k,d)+')'}</td>})}</tr>)}</>}
 </tbody></table></div></section>
}
export function GearPage({refresh,initialCharacter}:{refresh:()=>void,initialCharacter?:string}){
 const [data,D]=useState(initialData),[err,E]=useState(''),[busy,B]=useState(false),[query,Q]=useState(''),[slot,S]=useState(''),[category,Category]=useState(''),[rarity,R]=useState(''),[equipped,U]=useState(''),[sort,O]=useState('recent'),[page,P]=useState(1);
 const [workshopId,WorkshopId]=useState(''),[anchors,Anchors]=useState<Record<string,string>>({});
 const [favorite,Fav]=useState(''),[locked,Locked]=useState(''),[setId,SetId]=useState(''),[generation,Gen]=useState(''),[minimum,Minimum]=useState('');
 const [selected,Sel]=useState<string[]>([]),[batchPlan,BatchPlan]=useState<BatchPreview|null>(null),[comparison,Comparison]=useState<Comparison|null>(null),[autoPlan,AutoPlan]=useState<AutoPreview|null>(null);
 const [search,Search]=useState(''),[chars,C]=useState<any[]>([]),[character,Ch]=useState(initialCharacter||''),[detail,Det]=useState<any>(null);
 const sequence=useRef(0),selectedCharacter=useRef(character);selectedCharacter.current=character;
 const loadGear=useCallback(async()=>{const token=++sequence.current;try{
   const p=new URLSearchParams({query,slot,category,rarity,equipped,sort,favorite,locked,set_id:setId,generation,page:String(page),limit:'48'});if(minimum)p.set('min_upgrade',minimum);
   if(!rarity)p.delete('rarity');
   const d=await api('/gear?'+p);if(sequence.current===token){D(d);if(page>Math.max(1,Math.ceil(d.total/d.limit)))P(Math.max(1,Math.ceil(d.total/d.limit)));}
 }catch(e:any){if(sequence.current===token)E(e.message)}},[query,slot,category,rarity,equipped,sort,favorite,locked,setId,generation,minimum,page]);
 useEffect(()=>{loadGear();return ()=>{sequence.current++}},[loadGear]);
 useEffect(()=>{if(initialCharacter)Ch(initialCharacter)},[initialCharacter]);
 useEffect(()=>{BatchPlan(null);Comparison(null);AutoPlan(null)},[selected,character]);
 useEffect(()=>{if(!data.pending)return;const t=window.setInterval(loadGear,3200);return()=>window.clearInterval(t)},[data.pending,loadGear]);
 useEffect(()=>{let active=true;const t=window.setTimeout(()=>api('/characters?limit=100&q='+encodeURIComponent(search)).then(x=>{if(active)C(x.characters)}).catch(e=>{if(active)E(e.message)}),120);return()=>{active=false;window.clearTimeout(t)}},[search]);
 useEffect(()=>{let active=true;Det(null);if(character)api('/characters/'+character).then(x=>{if(active)Det(x)}).catch(e=>{if(active)E(e.message)});return()=>{active=false}},[character]);
 async function act(path:string,body:any,updateCharacter=true){
   B(true);E('');
   try{const x=await api(path,'POST',body);if(updateCharacter&&x?.id===character)Det(x);else if(updateCharacter&&character)Det(await api('/characters/'+character));await loadGear();refresh()}catch(e:any){E(e.message)}finally{B(false)}
 }
 async function runBatch(action:string){
   if(!selected.length||busy)return;
   B(true);E('');
   try{
    if(action==='dismantle-preview'){BatchPlan(await api('/gear/batch-preview','POST',{ids:selected,action:'dismantle'}));return}
    if(action==='compare'){Comparison(await api('/gear/compare','POST',{ids:selected,character:character||null}));return}
    if(action==='dismantle'&&(!batchPlan||batchPlan.blocked.length))return;
    if(action==='dismantle'&&!confirm(tr('Permanently dismantle the selected equipment?')+'\n'+costText(batchPlan!.reward)))return;
    await api('/gear/batch','POST',{ids:selected,action,...(action==='dismantle'?{confirm:true,preview_token:batchPlan!.preview_token}:{})});
    Sel([]);BatchPlan(null);Comparison(null);await loadGear();refresh();
   }catch(e:any){E(e.message);if(action==='dismantle')BatchPlan(null)}finally{B(false)}
 }
 async function autoEquip(confirmApply=false){
  if(!character||busy)return;B(true);E('');
  try{const x:AutoPreview=await api('/gear/auto-equip','POST',{character,confirm:confirmApply,...(confirmApply&&autoPlan?{preview_token:autoPlan.preview_token}:{})});
   if(confirmApply){AutoPlan(null);if(x.character_data)Det(x.character_data);else Det(await api('/characters/'+character));await loadGear();refresh()}
   else AutoPlan(x);
  }catch(e:any){E(String(e.message))}finally{B(false)}
 }
 const reset=()=>{Q('');S('');Category('');R('');U('');O('recent');Fav('');Locked('');SetId('');Gen('');Minimum('');P(1)};
 const gearCounts:Record<string,number>={};if(detail)for(const item of Object.values(detail.state.equipment) as any[])if(item?.set_id&&!gearRequirementReason(item,detail))gearCounts[item.set_id]=(gearCounts[item.set_id]||0)+1;
 const visibleChars=detail&&!chars.some(x=>x.id===detail.id)?[detail,...chars]:chars;
 const totalPages=Math.max(1,Math.ceil(data.total/data.limit));
 return <div className="grid gear-page">
   <div className="panel gear-hero">
      <div className="row spread"><h2><Package size={23}/> {tr('Recovered equipment')}</h2><span className="badge">{data.total} {tr('matching items')}</span></div>
      <p>{tr('Win campaign, arena, survival and boss battles to find unique equipment. Gear rolls are real game stats; pictures and lore are generated separately in your local ComfyUI queue.')}</p>
      <MaterialBalance balance={data.balance}/>
      <p className="gear-material-note">{tr('Dismantle unwanted gear to recover workshop materials and training points. Enhance gear or reroll a single affix in its workshop.')}</p>
      {data.pending>0&&<div className="gear-pending"><Timer size={15}/> {data.pending} {tr('items awaiting artwork or description')}</div>}
      <div className="gear-recruit-controls">
        <label>{tr('Find recruit')}<input aria-label={tr('Find recruit')} disabled={busy} placeholder={tr('Search roster…')} value={search} onChange={e=>Search(e.target.value)}/></label>
        <label>{tr('Equip character')}<select aria-label={tr('Equip character')} disabled={busy} value={character} onChange={e=>Ch(e.target.value)}>
          <option value="">{tr('Select a recruit')}</option>{visibleChars.map(c=><option key={c.id} value={c.id}>{c.name} • {tr(c.archetype)} · {c.rank}★ / Lv {c.level}</option>)}
        </select></label>
      </div>
      {detail&&<div className="gear-equipped">
        <div className="gear-selected-recruit"><Portrait c={detail}/><div><strong>{detail.name}</strong><small>{tr(detail.archetype)} · {detail.faction_name?tr(detail.faction_name)+' · ':''}{detail.rank}★ · Lv {detail.level}</small><b className="gold">{tr('Power')}: {detail.stats.power}</b></div></div>
        <div className="gear-slots">{getSlots(data.slots).map(k=>{
          const entry=itemAtSlot(detail.state.equipment,k),item=entry?.item;
          if(entry?.blocked)return <div className="gear-slot" key={k} data-slot={k}><small>{tr(k)}</small><OccupiedSlot item={item} anchor={entry.anchor}/></div>;
          return <div className="gear-slot" key={k} data-slot={k}><small>{tr(k)}</small><EquipmentThumb item={item} slot={k}/><b>{item?.name?tr(item.name):tr('Empty')} {item?.upgrade_level>0?'+'+item.upgrade_level:''}</b>{item&&<><GearRequirements item={item} character={detail} showRank anchor={k}/><PlacementInfo item={item} anchor={k}/><GearBonuses bonuses={item.effective_bonuses??item.bonuses}/><AugmentationSummary item={item}/><button className="secondary" disabled={busy} onClick={()=>act(item.generated?'/gear/unequip':'/inventory/equip',item.generated?{character,item:item.id}:{character,slot:k})}>{tr('Unequip')}</button></>}</div>
        })}</div>
        <EquipmentPresets key={character} character={character} changed={async c=>{if(c&&c.id===selectedCharacter.current)Det(c);await loadGear();refresh()}}/><section className="panel auto-equip-panel"><div className="row spread"><h3>{tr('Automatic equipment')}</h3><button className="secondary" disabled={busy} onClick={()=>autoEquip(false)}>{tr('Preview automatic equipment')}</button></div><p>{tr('Preview a compatible loadout using currently owned gear. Nothing changes until you confirm.')}</p>{autoPlan&&<><p>{tr('Power')}: {autoPlan.before_power} → <b>{autoPlan.after_power}</b></p>{autoPlan.changes.map(x=><div key={x.slot} className="row spread"><b>{tr(x.slot)}</b><span>{x.current?tr(x.current):tr('Empty')} → {x.desired?tr(x.desired):tr('Empty')}</span></div>)}{Object.entries(autoPlan.occupancy??{}).filter(([slot,anchor])=>slot!==anchor).map(([slot,anchor])=><p key={slot} className="muted">{tr(slot)} · {tr('Occupied by')} {tr(anchor)}</p>)}<div className="row"><button disabled={busy||!autoPlan.can_apply} onClick={()=>confirm(tr('Apply the previewed equipment changes?'))&&autoEquip(true)}>{tr('Apply automatic equipment')}</button><button className="secondary" onClick={()=>AutoPlan(null)}>{tr('Close')}</button></div></>}</section>
        {Object.keys(gearCounts).length>0&&<div className="gear-active-sets"><b>{tr('Set pieces equipped')}</b>{Object.entries(gearCounts).map(([sid,count])=>{
          const set=data.sets.find(x=>x.id===sid);if(!set)return null;
          return <div key={sid}><span>{tr(set.name)} • {count}/{Math.max(1,...Object.keys(set.bonuses).map(Number))}</span>{Object.entries(set.bonuses).map(([n,b])=><div key={n} className={count>=Number(n)?'gear-set-active':'gear-set-inactive'}><small>{n} {tr('pieces')} {count>=Number(n)?'✓':'○'}</small><GearBonuses bonuses={b}/></div>)}</div>
        })}</div>}
      </div>}
      {err&&<p role="alert" className="error">{err}</p>}
   </div>
   <div className="panel gear-filter-panel">
     <div className="row spread"><h3>{tr('Filter equipment')}</h3><button className="secondary" disabled={busy} onClick={reset}><RefreshCw size={14}/> {tr('Clear filters')}</button></div>
     <div className="gear-filters">
       <label>{tr('Search')}<input aria-label={tr('Search equipment')} disabled={busy} placeholder={tr('Name or set')} value={query} onChange={e=>{Q(e.target.value);P(1)}}/></label>
       <label>{tr('Slot')}<select aria-label={tr('Slot')} disabled={busy} value={slot} onChange={e=>{S(e.target.value);P(1)}}><option value="">{tr('All')}</option>{getSlots(data.slots).map(k=><option key={k} value={k}>{tr(k)}</option>)}</select></label>{!!getEquipmentCategories(data.categories).length&&<label>{tr('Equipment category')}<select aria-label={tr('Equipment category')} value={category} disabled={busy} onChange={e=>{Category(e.target.value);P(1)}}><option value="">{tr('All')}</option>{getEquipmentCategories(data.categories).map((x:any)=><option key={x.id} value={x.id}>{tr(x.name??x.id)}</option>)}</select></label>}
       <label>{tr('Rarity')}<select aria-label={tr('Rarity')} disabled={busy} value={rarity} onChange={e=>{R(e.target.value);P(1)}}><option value="">{tr('All')}</option>{data.rarities.map((r,i)=><option key={r} value={i+1}>{i+1}★ {tr(r)}</option>)}</select></label>
       <label>{tr('Equipped')}<select aria-label={tr('Equipped')} disabled={busy} value={equipped} onChange={e=>{U(e.target.value);P(1)}}><option value="">{tr('All')}</option><option value="yes">{tr('Equipped')}</option><option value="no">{tr('In inventory')}</option></select></label>
       <label>{tr('Favorites')}<select aria-label={tr('Filter favorites')} disabled={busy} value={favorite} onChange={e=>{Fav(e.target.value);P(1)}}><option value="">{tr('All')}</option><option value="yes">{tr('Favorites')}</option><option value="no">{tr('Not favorites')}</option></select></label>
       <label>{tr('Locked')}<select aria-label={tr('Filter locked gear')} disabled={busy} value={locked} onChange={e=>{Locked(e.target.value);P(1)}}><option value="">{tr('All')}</option><option value="yes">{tr('Locked')}</option><option value="no">{tr('Unlocked')}</option></select></label>
       <label>{tr('Equipment set')}<select aria-label={tr('Filter equipment set')} disabled={busy} value={setId} onChange={e=>{SetId(e.target.value);P(1)}}><option value="">{tr('All')}</option><option value="none">{tr('No set')}</option>{data.sets.map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
       <label>{tr('Generation status')}<select aria-label={tr('Filter generation status')} disabled={busy} value={generation} onChange={e=>{Gen(e.target.value);P(1)}}><option value="">{tr('All')}</option>{['complete','queued','running','failed'].map(x=><option key={x} value={x}>{tr(x)}</option>)}</select></label>
       <label>{tr('Minimum enhancement')}<select aria-label={tr('Minimum enhancement')} disabled={busy} value={minimum} onChange={e=>{Minimum(e.target.value);P(1)}}><option value="">{tr('All')}</option>{[1,2,3,4,5].map(x=><option key={x} value={x}>+{x}</option>)}</select></label>
       <label>{tr('Sort')}<select aria-label={tr('Sort equipment')} disabled={busy} value={sort} onChange={e=>{O(e.target.value);P(1)}}>{[['recent','Newest'],['rarity','Rarity'],['level','Level'],['power','Power'],['power_asc','Power (lowest first)'],['enhancement','Enhancement'],['name','Name (A–Z)']].map(([v,n])=><option key={v} value={v}>{tr(n)}</option>)}</select></label>
     </div>
     <div className="row spread"><span className="muted">{data.total} {tr('matching items')}</span><div className="row"><button className="secondary" aria-label={tr('Previous page')} disabled={busy||page<=1} onClick={()=>P(v=>v-1)}>‹</button><small>{tr('Page')} {page}/{totalPages}</small><button className="secondary" aria-label={tr('Next page')} disabled={busy||page>=totalPages} onClick={()=>P(v=>v+1)}>›</button></div></div>
     <div className="gear-batch-toolbar"><span className="badge">{selected.length} {tr('Selected')}</span><button className="secondary" disabled={busy||!data.items.length||new Set([...selected,...data.items.map(i=>i.id)]).size>150} onClick={()=>Sel([...new Set([...selected,...data.items.map(i=>i.id)])])}>{tr('Select page')}</button><button className="secondary" disabled={busy||!selected.length} onClick={()=>Sel([])}>{tr('Clear selection')}</button>
       {[['favorite','Favorite selected'],['unfavorite','Unfavorite selected'],['lock','Lock selected'],['unlock','Unlock selected'],['dismantle-preview','Review dismantling']].map(([key,label])=><button key={key} className="secondary" disabled={busy||!selected.length} onClick={()=>runBatch(key)}>{tr(label)}</button>)}
       <button className="secondary" disabled={busy||selected.length<2||selected.length>5} onClick={()=>runBatch('compare')}>{tr('Compare equipment')}</button></div>
   </div>
   {batchPlan&&<section className="panel gear-batch-preview"><div className="row spread"><h3>{tr('Batch dismantle preview')}</h3><button className="secondary" onClick={()=>BatchPlan(null)}>{tr('Close')}</button></div>
     <p>{batchPlan.eligible.length} {tr('eligible items')} · {tr('Dismantle yield')}: <CostLine cost={batchPlan.reward}/></p>
     {batchPlan.blocked.length>0&&<div className="error">{batchPlan.blocked.map(x=><p key={x.id}>{x.name}: {tr(x.reason)}</p>)}<p>{tr('Protected items must be removed from selection before dismantling.')}</p><button className="secondary" disabled={busy} onClick={()=>Sel(batchPlan.eligible)}>{tr('Remove blocked items')}</button></div>}
     <button className="danger" disabled={busy||!batchPlan.eligible.length||!!batchPlan.blocked.length} onClick={()=>runBatch('dismantle')}>{tr('Confirm batch dismantle')}</button>
   </section>}
   {comparison&&<GearComparison data={comparison} close={()=>Comparison(null)}/>}
   <div className="gear-grid">
     {data.items.map(item=>{
       const set=data.sets.find(x=>x.id===item.set_id);
       const anchors_=allowedAnchors(item),anchor=anchors_.includes(anchors[item.id])?anchors[item.id]:preferredAnchor(item);
       const reason=detail?.id===character?(gearRequirementReason(item,detail,anchor)??slotRequirementReason(anchor,detail,data.slots)):null;
       const canEquip=detail?.id===character&&!busy&&!reason&&!!anchor&&(detail.id!==item.equipped_to||anchor!==(item.equipped_slot??item.slot));
       const conflicts=detail?.id===character?placementConflicts(detail.state.equipment,item,anchor):[];
       return <article className={'gear-card'+(selected.includes(item.id)?' gear-selected':'')} data-gear-id={item.id} key={item.id} style={{'--gear-rarity':colors[item.rarity]||'#999'} as React.CSSProperties}>
          <div className="gear-art">{item.image?<img src={'/api/media/'+item.image+'?thumb=true'} loading="lazy" alt={tr(item.name)}/>:<div className="gear-placeholder">{item.slot==='armor'?<Shield size={46}/>:item.slot==='tool'?<Wrench size={46}/>:<Package size={46}/>}<small>{tr('Artwork pending')}</small></div>}
            <span className="gear-rarity">{'★'.repeat(item.rarity)} {tr(data.rarities[item.rarity-1])}</span>
            {item.generation?.mode==='mock'&&<small className="gear-mock">MOCK</small>}
          </div>
          <div className="gear-card-body"><div className="gear-card-mark"><label><input type="checkbox" aria-label={tr('Select gear')+': '+item.name} disabled={busy||selected.length>=150&&!selected.includes(item.id)} checked={selected.includes(item.id)} onChange={e=>Sel(x=>e.target.checked?[...x,item.id]:x.filter(i=>i!==item.id))}/> {tr('Select')}</label><div className="row"><button className={'secondary '+(item.favorite?'gear-marked':'')} disabled={busy} aria-pressed={item.favorite} title={tr(item.favorite?'Unfavorite item':'Favorite item')} aria-label={tr(item.favorite?'Unfavorite item':'Favorite item')} onClick={()=>act('/gear/'+item.id+'/flags',{favorite:!item.favorite},false)}><Star size={16} fill={item.favorite?'#d5b274':'none'}/></button><button className={'secondary '+(item.locked?'gear-marked':'')} disabled={busy} aria-pressed={item.locked} title={tr(item.locked?'Unlock item':'Lock item')} aria-label={tr(item.locked?'Unlock item':'Lock item')} onClick={()=>act('/gear/'+item.id+'/flags',{locked:!item.locked},false)}>{item.locked?<Lock size={16}/>:<Unlock size={16}/>}</button></div></div><h3 title={[tr(item.description??''),...Object.entries(item.effective_bonuses??item.bonuses).map(([k,v])=>tr(k)+' '+formatBonus(k,v))].join(' · ')}>{tr(item.name)} {item.upgrade_level>0?'+'+item.upgrade_level:''}</h3>
             <div className="gear-card-tags"><span className="badge">{tr(item.slot)} · Lv {item.level}</span><span className="badge">{item.rank}★ · Lv {item.required_level} {tr('required')}</span><span className="badge">{tr('Power')}: {item.item_power}</span></div>
             <GearRequirements item={item} character={detail?.id===character?detail:undefined} anchor={anchor}/><PlacementInfo item={item} anchor={anchor}/><AugmentationSummary item={item}/>{anchors_.length>1&&<label className="gear-slot-choice">{tr("Equip slot")}<select aria-label={tr("Equip slot")} value={anchor} onChange={e=>Anchors(old=>({...old,[item.id]:e.target.value}))}>{anchors_.map(k=><option key={k} value={k}>{tr(k)}</option>)}</select></label>}{reason==='Slot requirement not met'&&<small className="gear-placement-warning">{tr(reason)}</small>}{conflicts.length>0&&<small className="gear-placement-warning">{tr("Replaces")}: {conflicts.map(tr).join(" / ")}</small>}{set&&<div className="gear-set-tag">{tr(set.name)}{set.raid_only?' · '+tr('Raid exclusive'):set.boss_only?' · '+tr('Boss exclusive'):''}</div>}
             <GearBonuses bonuses={item.effective_bonuses??item.bonuses}/>
             <p className="gear-description">{tr(item.description)}</p>
             {item.equipped_name?<p className="gear-owner">{tr('Equipped by')}: {item.equipped_name}</p>:<small>{tr('In inventory')}</small>}{item.preset_count>0&&<small className="gold">{tr('Referenced by equipment presets')}: {item.preset_count}</small>}{item.dismantle_reason&&!item.equipped_to&&<small className="muted">{tr(item.dismantle_reason)}</small>}
             {item.generation?.status!=='complete'&&<div className="gear-generation">
               <small>{item.generation?.status==='failed'?tr('Generation failed'):item.generation?.status==='running'?tr('Generating gear…'):tr('Generation queued')}</small>
               {item.generation?.status==='failed'&&<><p title={item.generation.error}>{item.generation.error}</p><button disabled={busy} className="secondary" onClick={()=>act('/gear/'+item.id+'/retry',{},false)}>{tr('Retry')}</button><button disabled={busy} className="secondary" onClick={()=>act('/gear/'+item.id+'/retry',{restart_unfinished:true},false)}>{tr('Retry with current settings')}</button></>}
             </div>}
             {item.image&&<button className="secondary" disabled={busy||['queued','running'].includes(item.generation?.status)} onClick={()=>confirm(tr('Regenerate only this illustration? The old image stays until the new one is ready.'))&&act('/gear/regenerate-images',{ids:[item.id]},false)}><RefreshCw size={14}/> {tr('Regenerate illustration')}</button>}
             <div className="gear-workshop-card"><span>+{item.upgrade_level}/{data.workshop.max_upgrade} · {tr('Rerolls')} {item.reroll_count}/{data.workshop.max_rerolls}</span><button className="secondary" disabled={busy} onClick={()=>WorkshopId(item.id)}><Hammer size={15}/> {tr('Equipment workshop')}</button></div>
             <div className="gear-card-actions">
               <button disabled={!canEquip} title={reason?tr(reason):undefined} onClick={()=>{if(item.equipped_to&&item.equipped_to!==character&&!confirm(tr('Transfer equipped gear to selected recruit?')))return;if(conflicts.length&&!confirm(tr('Replace conflicting equipment?')+'\n'+conflicts.map(tr).join(', ')))return;act('/gear/equip',{character,item:item.id,slot:anchor})}}>{item.equipped_to&&item.equipped_to!==character?tr('Transfer'):tr('Equip')}</button>
               {item.equipped_to?<button className="secondary" disabled={busy} onClick={()=>act('/gear/unequip',{character:item.equipped_to,item:item.id})}>{tr('Unequip')}</button>:
                 <button className="secondary gear-dismantle" disabled={busy||!!item.dismantle_reason} title={item.dismantle_reason?tr(item.dismantle_reason):tr('Dismantle yield')+': '+costText(item.salvage)} onClick={()=>confirm(tr('Permanently dismantle this item?')+'\n'+costText(item.salvage)+((item.socket_slots?.some(s=>s.component)||item.enchantments?.length)?'\n'+tr('Installed modifications will be removed. The displayed recovery includes any returned materials.'):''))&&act('/gear/'+item.id+'/dismantle',{confirm:true,revision:item.workshop_revision,augment_revision:item.augment_revision},false)}><Trash2 size={15}/> {tr('Dismantle')}</button>}
             </div>
          </div>
       </article>
     })}
     {!data.items.length&&<div className="panel gear-empty"><Package size={40}/><h3>{tr('No matching equipment.')}</h3><p>{tr('Win a battle to find your first loot.')}</p></div>}
   </div>
   {workshopId&&<GearWorkshop key={workshopId} id={workshopId} close={()=>WorkshopId('')} changed={async()=>{if(character)Det(await api('/characters/'+character));await loadGear();refresh()}}/>}
   <details className="panel gear-set-catalog"><summary>{tr('Equipment set bonuses')} ({data.sets.length})</summary><div className="grid three">{data.sets.map(set=><div className="gear-set-item" key={set.id}><h3>{tr(set.name)}</h3><GearRequirements item={set}/>{set.boss_only&&<small>{tr(set.raid_only?'Raid exclusive':'Boss exclusive')}</small>}{Object.entries(set.bonuses).map(([n,b])=><div key={n}><small>{n} {tr('pieces')}</small><GearBonuses bonuses={b}/></div>)}</div>)}</div></details>
 </div>;
}
