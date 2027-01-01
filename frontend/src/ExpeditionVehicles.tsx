import {useEffect,useState} from 'react';
import {Anchor,Aperture,ChevronUp,Compass,Image,Plus,Users} from 'lucide-react';
import {api} from './api';
import {MemberPicker} from './MemberPicker';
import {t as tr} from './i18n';
import {AssetIcon} from './AssetIcon';
import {GenerationTelemetry} from './GenerationTelemetry';
import './ExpeditionVehicles.css';

const arr=(v:any):any[]=>Array.isArray(v)?v:[];
function Cost({cost,multiplier=1,free=false}:{cost:any,multiplier?:number,free?:boolean}){
 if(free||(!cost?.promotion&&!Object.values(cost?.materials??{}).some(v=>Number(v)>0)))return <span className="badge">{tr('Free')}</span>;
 return <span className="vehicle-cost">{Number(cost?.promotion)>0&&<span className="badge">{Number(cost.promotion)*multiplier} {tr('PP')}</span>}{Object.entries(cost?.materials??{}).filter(([,n])=>Number(n)>0).map(([k,n])=><span className="badge" key={k}><AssetIcon assetKey={'material:'+k} size={16}/>{Number(n)*multiplier} {tr(k)}</span>)}</span>;
}
const benefits:Record<string,string>={duration:'Shorter expeditions',reward:'Improved rewards',materials:'More materials',success:'Success chance',event:'Event protection'};
export function VehiclePanel({data,reload,refresh}:{data:any,reload:()=>Promise<any>,refresh:()=>void}){
 const cfg=data?.config,vehicles=arr(data?.vehicles);
 const [selected,S]=useState(''),[name,N]=useState(''),[rename,Rename]=useState(''),[type,Type]=useState(''),[role,Role]=useState(''),[pick,Pick]=useState<string[]>([]),[parts,Parts]=useState<Record<string,string>>({}),[prompt,Prompt]=useState(''),[seed,Seed]=useState(''),[error,E]=useState(''),[working,W]=useState(false);
 const ship=vehicles.find(v=>v.id===selected),starter=arr(cfg?.types).find(t=>t.id===cfg?.starter_type);
 useEffect(()=>{if(!vehicles.some(v=>v.id===selected))S(vehicles[0]?.id??'')},[vehicles.map(v=>v.id).join(',')]);
 useEffect(()=>{if(ship){Rename(ship.name);Type(ship.type);Parts({...ship.equipment});Role('');Pick([]);Prompt('');Seed('')}},[ship?.id]);
 async function act(path:string,method:string,body?:any){
  W(true);E('');try{const v=await api('/expedition-vehicles'+path,method,body);if(v?.id)S(v.id);await reload();refresh();return v}catch(e:any){E(String(e.message))}finally{W(false)}
 }
 async function upload(file:File){
  if(!ship)return;W(true);E('');try{const fd=new FormData();fd.append('file',file);const m=await api('/media','POST',fd);await api('/expedition-vehicles/'+ship.id+'/portrait','PUT',{media_id:m.id});await reload()}catch(e:any){E(e.message)}finally{W(false)}
 }
 if(!cfg)return null;
 const t=arr(cfg.types).find(x=>x.id===type),crewLimit=ship?.stats?.crew??0;
 const installed=Object.keys(ship?.crew??{}).length;
 const exclude=[...new Set([...arr(data.busy_members),...vehicles.filter(v=>v.id!==ship?.id).flatMap(v=>Object.values(v.crew??{}))])].filter((v):v is string=>typeof v==='string');
 const imagePending=['queued','running'].includes(ship?.image_job?.status??'');
 return <section className="panel expedition-fleet" data-testid="expedition-vehicles">
  <div className="row spread"><h2><Anchor size={21}/> {tr(cfg.name)}</h2><span className="badge">{vehicles.length}/{cfg.max_owned??8} {tr('owned')}</span></div>
  <p>{tr('Assign recruits to specialist roles, refit your vehicle and improve timed expeditions. Vehicles do not enter tactical combat.')}</p>
  <div className="vehicle-create">
   <label>{tr('New vehicle name')}<input maxLength={100} value={name} onChange={e=>N(e.target.value)} placeholder={tr('Enter a name')}/></label>
   <div><small>{tr(starter?.name??cfg.singular)}</small><Cost cost={starter?.cost} free={!vehicles.length}/></div>
   <button disabled={working||!name.trim()||vehicles.length>=(cfg.max_owned??8)} onClick={async()=>{if(await act('','POST',{name:name.trim()}))N('')}}><Plus size={16}/>{tr('Create vehicle')}</button>
  </div>
  <div className="vehicle-wallet"><span>{tr('Available resources')}: {data.balance?.promotion??0} {tr('PP')}</span>{Object.entries(data.balance?.materials??{}).map(([k,n])=><span key={k} className="badge"><AssetIcon assetKey={'material:'+k} size={16}/>{String(n)} {tr(k)}</span>)}</div>
  {!vehicles.length&&<p className="muted">{tr('Create your first vehicle for free to begin vehicle expeditions.')}</p>}
  <div className="vehicle-fleet-grid">{vehicles.map(v=><button type="button" className={'vehicle-card '+(selected===v.id?'vehicle-selected':'secondary')} key={v.id} onClick={()=>S(v.id)} aria-pressed={selected===v.id}>
    {(v.image??v.type_image)?<img src={'/api/media/'+encodeURIComponent(v.image??v.type_image)+'?thumb=true'} alt={v.name}/>:<div className="vehicle-placeholder"><Anchor size={32}/></div>}
    <b>{v.name}</b><small>{tr(v.type_name)} · {'★'.repeat(v.quality??1)} · {tr('LV')} {v.level}</small>{v.active&&<span className="badge gold">{tr('On expedition')}</span>}
   </button>)}</div>
  {ship&&<div className="vehicle-details">
   <div className="vehicle-hero"><div className="vehicle-image">
    {(ship.image??ship.type_image)?<img src={'/api/media/'+encodeURIComponent(ship.image??ship.type_image)} alt={ship.name}/>:<div className="vehicle-placeholder"><Anchor size={64}/><span>{tr('No vehicle portrait yet')}</span></div>}
   </div><div className="vehicle-summary"><h3>{ship.name}</h3><span className="gold">{tr(ship.type_name)} · {'★'.repeat(ship.quality??1)}</span>
    <div>{tr('LV')} {ship.level}/{ship.max_level} · {ship.xp}/{ship.xp_needed} XP</div>
    <div className="meter"><i style={{width:Math.min(100,(ship.xp/Math.max(1,ship.xp_needed))*100)+'%'}}/></div>
    <div className="vehicle-stat-grid">{Object.entries(ship.stats??{}).map(([k,v])=><div key={k}><small>{tr(cfg.stats_labels?.[k]??k)}</small><b>{k==='crew'?installed+'/'+String(v):String(v)}</b></div>)}</div>
    {ship.active&&<span className="badge gold">{tr('On expedition')} · {tr('Claim or cancel before changing crew or equipment')}</span>}
   </div></div>
   <details open><summary>{tr('Vehicle appearance')}</summary><div className="vehicle-controls">
    <label>{tr('Vehicle name')}<input maxLength={100} value={rename} onChange={e=>Rename(e.target.value)} disabled={ship.active}/></label>
    <button className="secondary" disabled={working||ship.active||!rename.trim()||rename.trim()===ship.name} onClick={()=>act('/'+ship.id,'PATCH',{name:rename.trim()})}>{tr('Rename')}</button>
   </div>
   {ship.image_needs_refresh&&<p className="muted">{tr('The vehicle type changed. Generate or upload a new portrait when ready.')}</p>}
   <div className="vehicle-controls">
    <label>{tr('Additional image prompt')}<input maxLength={1500} value={prompt} onChange={e=>Prompt(e.target.value)} placeholder={tr('Optional description')}/></label>
    <label>{tr('Optional seed')}<input type="number" min={0} max={2147483647} value={seed} onChange={e=>Seed(e.target.value)}/></label>
    <button disabled={working||imagePending||(seed!==''&&(!Number.isInteger(Number(seed))||Number(seed)<0||Number(seed)>2147483647))} onClick={()=>act('/'+ship.id+'/portrait','POST',{prompt,...(seed!==''?{seed:Number(seed)}:{})})}><Image size={16}/>{tr(ship.image?'Regenerate portrait':'Generate portrait')}</button>
    <label className="vehicle-upload">{tr('Upload image')}<input type="file" accept="image/png,image/jpeg,image/webp" disabled={working} onChange={e=>{const f=e.target.files?.[0];if(f)upload(f);e.target.value=''}}/></label>
   </div>
   {ship.image_job&&<div className="row"><span className="badge">{tr(ship.image_job.status)} · {tr(ship.image_job.step??'')}</span>{ship.image_job.error&&<span className="error">{ship.image_job.error}</span>}{ship.image_job.status==='queued'&&<button className="danger" disabled={working} onClick={()=>act('/'+ship.id+'/portrait/cancel','POST')}>{tr('Cancel')}</button>}</div>}
   <GenerationTelemetry namespace="private" title="Private image generation progress" compact/>
   </details>
   <details><summary>{tr('Vehicle refit')}</summary>
    <div className="vehicle-controls"><label>{tr('Vehicle type')}<select value={type} onChange={e=>Type(e.target.value)} disabled={ship.active}>{arr(cfg.types).map(x=><option key={x.id} value={x.id}>{tr(x.name)} · {'★'.repeat(x.quality)} · {tr('LV')} {x.min_level??1}+</option>)}</select></label>
     <div><small>{tr(t?.description??'')}</small><Cost cost={t?.cost}/></div>
     <button disabled={working||ship.active||type===ship.type||ship.level<(t?.min_level??1)||installed>(t?.stats?.crew??0)} onClick={()=>act('/'+ship.id+'/refit','POST',{type})}><Compass size={16}/>{tr('Refit vehicle')}</button>
    </div>
   </details>
   <details open><summary><Users size={16}/> {tr('Crew assignments')} ({installed}/{crewLimit})</summary>
    <div className="vehicle-crew-grid">{arr(cfg.roles).map(r=>{const c=ship.crew_members?.[r.id],id=ship.crew?.[r.id];return <div key={r.id} className="vehicle-role">
     <b>{tr(r.name)}</b><small>{tr(benefits[r.benefit]??r.benefit)} · {arr(r.attributes).map(tr).join(', ')}</small>
     {id?<div className="vehicle-person">{c?.portrait&&<img src={'/api/media/'+c.portrait+'?thumb=true'} alt={c.name}/>}<div><b>{c?.name??tr('Unavailable recruit')}</b>{c&&<small>{c.rank}★ · {tr('LV')} {c.level} · {Math.round((ship.role_strength?.[r.id]??0)*100)}%</small>}</div></div>:<span className="muted">{tr('Unassigned')}</span>}
     <div className="row"><button className="secondary" disabled={working||ship.active} onClick={()=>{Role(r.id);Pick(id?[id]:[])}}>{tr(id?'Change':'Assign')}</button>{id&&<button className="secondary" disabled={working||ship.active} onClick={()=>act('/'+ship.id+'/crew','PATCH',{role:r.id,character:null})}>{tr('Remove')}</button>}</div>
    </div>})}</div>
    {role&&!ship.active&&<div className="vehicle-role-picker"><h4>{tr('Select specialist')}: {tr(arr(cfg.roles).find(x=>x.id===role)?.name??role)}</h4><MemberPicker title="Select one recruit" selected={pick} onChange={m=>Pick(m.length?[m[m.length-1]]:[])} exclude={exclude}/>
     <div className="row"><button disabled={working||pick.length!==1} onClick={async()=>{if(await act('/'+ship.id+'/crew','PATCH',{role,character:pick[0]})){Role('');Pick([])}}}>{tr('Assign recruit')}</button><button className="secondary" onClick={()=>{Role('');Pick([])}}>{tr('Cancel')}</button></div>
    </div>}
    <div className="row">{Object.entries(ship.role_bonuses??{}).map(([k,v])=><span className="badge" key={k}>{tr(benefits[k]??k)} +{Math.round(Number(v)*100)}%</span>)}</div>
   </details>
   <details><summary>{tr('Vehicle equipment')}</summary><p>{tr('Vehicle parts use shared earned resources but remain separate from recruit equipment. Purchased parts can be swapped freely.')}</p>
    <div className="vehicle-parts-grid">{arr(cfg.slots).map(slot=>{
     const items=arr(cfg.equipment).filter(p=>p.slot===slot.id),current=ship.equipment?.[slot.id]??'',choice=parts[slot.id]??current,part=items.find(p=>p.id===choice),grade=ship.parts?.[choice];
     return <div key={slot.id} className="vehicle-part"><b>{tr(slot.name)}</b>
      <span>{current?tr(items.find(p=>p.id===current)?.name??current)+' · '+tr('Grade')+' '+ship.parts?.[current]:tr('Empty slot')}</span>
      <label>{tr('Select part')}<select value={choice} onChange={e=>Parts(p=>({...p,[slot.id]:e.target.value}))} disabled={ship.active}><option value="">{tr('Empty slot')}</option>{items.map(p=><option key={p.id} value={p.id}>{tr(p.name)}{ship.parts?.[p.id]?' · '+tr('owned'):''}</option>)}</select></label>
      {part&&<><small>{tr(part.description)}</small><div className="row">{Object.entries(part.bonuses??{}).map(([k,v])=><span className="badge" key={k}>+{String(v)} {tr(cfg.stats_labels?.[k]??k)}</span>)}</div><Cost cost={part.cost} free={!!grade}/></>}
      <button className="secondary" disabled={working||ship.active||choice===current||ship.level<(part?.min_level??1)} onClick={()=>act('/'+ship.id+'/equipment','POST',{slot:slot.id,part:choice||null})}>{tr(choice?grade?'Install part':'Purchase and install':'Remove part')}</button>
      {grade&&grade<5&&<><Cost cost={part.cost} multiplier={grade+1}/><button disabled={working||ship.active} onClick={()=>act('/'+ship.id+'/equipment/'+choice+'/upgrade','POST')}><ChevronUp size={16}/>{tr('Upgrade part')} · {grade+1}/5</button></>}
     </div>
    })}</div>
   </details>
  </div>}
  {error&&<p className="error" role="alert">{tr(error)}</p>}
 </section>;
}
export function vehicleEligible(v:any,route:any,busy:string[]):boolean{
 if(!v||v.active||v.level<(route.vehicle?.min_vehicle_level??1)||v.quality<(route.vehicle?.min_quality??1))return false;
 const roster=Object.values(v.crew_members??{}) as any[];
 return roster.length>=route.size&&roster.length===Object.keys(v.crew??{}).length&&roster.every(c=>c.rank>=route.rank&&c.level>=route.level&&!busy.includes(c.id))&&arr(route.vehicle?.required_roles).every(role=>!!v.crew_members?.[role]);
}
export function VehicleOutcome({e}:{e:any}){
 const v=e.vehicle_outcome,s=e.vehicle_snapshot;if(!s)return null;
 return <div className="vehicle-outcome">
  <div className="row"><Anchor size={16}/><b>{s.name}</b><span className="badge">{tr(s.risk)} · {tr('Success chance')} {Math.round((s.success_chance??0)*100)}%</span></div>
  {v&&<><b className={v.success?'gold':'error'}>{tr(v.success?'Expedition successful':'Expedition setback')}</b>{v.event&&<p><b>{tr(v.event.name)}:</b> {tr(v.event.description)}</p>}<div className="row"><span className="badge">+{v.vehicle_xp} {tr('Vehicle XP')}</span><span className="badge">+{v.member_xp} {tr('Base crew XP per recruit')}</span>{v.vehicle_level_after>v.vehicle_level_before&&<span className="badge gold">{tr('Vehicle level increased')} {v.vehicle_level_before} → {v.vehicle_level_after}</span>}</div>{v.crew_xp&&Object.keys(v.crew_xp).length>0&&<div className='row'>{Object.entries(v.crew_xp).map(([id,xp])=><span className='badge' key={id}>{e.member_names?.[e.members?.indexOf(id)]??tr('Recruit')} +{Number(xp)} XP</span>)}</div>}</>}
 </div>;
}
