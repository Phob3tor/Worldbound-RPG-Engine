import React,{useEffect,useState} from 'react';
import {Bookmark,Save,Trash2,ArrowRight} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
type Preset={id:string,name:string,character_id:string,slot_names:Record<string,string|null>};
type Preview={id:string,name:string,slots:Record<string,{current:string|null,desired:string|null,status:string,transfer_from:string|null,occupied_by?:string}>,blockers:{slot:string,reason:string}[],transfers:{name:string,character_name:string}[],before_power:number,after_power:number|null,preview_token:string,can_apply:boolean};
export function EquipmentPresets({character,changed}:{character:string,changed:(c?:any)=>Promise<void>}){
 const [rows,R]=useState<Preset[]>([]),[name,N]=useState(''),[p,P]=useState<Preview|null>(null),[busy,B]=useState(false),[err,E]=useState(''),[limit,L]=useState(12),[notice,Notice]=useState('');
 async function load(){try{const x=await api('/equipment-presets?character='+encodeURIComponent(character));R(x.presets);L(x.max_per_character)}catch(e:any){E(e.message)}}
 useEffect(()=>{load()},[character]);
 async function act(path:string,method:string,body?:any){B(true);E('');Notice('');try{const result=await api(path,method,body);if(path.endsWith('/apply'))Notice(tr('Equipment preset applied'));P(null);N('');await load();await changed(result?.character)}catch(e:any){E(e.message);if(path.endsWith('/apply'))P(null)}finally{B(false)}}
 async function preview(id:string){B(true);E('');Notice('');try{P(await api('/equipment-presets/'+id+'/preview'))}catch(e:any){E(e.message)}finally{B(false)}}
 return <div className="gear-presets">
   <div className="row spread"><h3><Bookmark size={18}/> {tr('Equipment presets')}</h3><small>{rows.length}/{limit}</small></div>
   <p>{tr('Save this recruit’s current equipment, including empty slots. Applying uses owned items, never duplicates them.')}</p>
   <div className="row"><input aria-label={tr('Preset name')} placeholder={tr('Preset name')} value={name} onChange={e=>N(e.target.value)} maxLength={80}/><button disabled={busy||!name.trim()||rows.length>=limit} onClick={()=>act('/equipment-presets','POST',{character,name})}><Save size={15}/> {tr('Save current loadout')}</button></div>
   {err&&<p role="alert" className="error">{err}</p>}{notice&&<p role="status" className="gold">{notice}</p>}
   {rows.map(x=><div className="gear-preset-row" key={x.id} data-preset-id={x.id}>
      <div><strong>{x.name}</strong><small>{Object.keys(x.slot_names).map(k=>tr(k)+': '+(x.slot_names[k]||tr('Empty'))).join(' · ')}</small></div>
      <div className="row"><button className="secondary" disabled={busy} onClick={()=>preview(x.id)}>{tr('Review preset')}</button><button className="secondary" disabled={busy} onClick={()=>confirm(tr('Replace this preset with current equipment?'))&&act('/equipment-presets/'+x.id+'/overwrite','POST',{confirm:true})}>{tr('Overwrite')}</button><button className="secondary" disabled={busy} aria-label={tr('Delete preset')+': '+x.name} onClick={()=>confirm(tr('Delete this preset? Items are not deleted.'))&&act('/equipment-presets/'+x.id,'DELETE')}><Trash2 size={15}/> {tr('Delete preset')}</button></div>
   </div>)}
   {p&&<section className="gear-preset-preview" aria-label={tr('Preset preview')}>
     <div className="row spread"><h3>{tr('Preset preview')} · {p.name}</h3><button className="secondary" onClick={()=>P(null)} disabled={busy}>{tr('Close')}</button></div>
     {Object.entries(p.slots).map(([slot,d])=><div className="gear-preset-slot" key={slot}><b>{tr(slot)}</b><span>{d.current||tr('Empty')}</span><ArrowRight size={16}/><span>{d.occupied_by?tr("Occupied by")+" "+tr(d.occupied_by):(d.desired||tr('Empty'))}</span>{d.transfer_from&&<small>{tr('Transfer from')}: {d.transfer_from}</small>}</div>)}
     {p.blockers.length>0&&<div className="error">{p.blockers.map(x=><div key={x.slot}>{tr(x.slot)}: {tr(x.reason)}</div>)}{tr('No changes will be made.')}</div>}
     {p.after_power!==null&&<p>{tr('Power')}: {p.before_power} → <b>{p.after_power}</b> ({p.after_power>=p.before_power?'+':''}{p.after_power-p.before_power})</p>}
     {p.transfers.length>0&&<p className="muted">{tr('Applying transfers these unique items')}: {p.transfers.map(x=>x.name+' ← '+x.character_name).join(' · ')}</p>}
     <button disabled={busy||!p.can_apply} onClick={()=>{if(!confirm(tr(p.transfers.length?'Apply preset and transfer the listed equipment from other recruits?':'Apply this equipment preset, replacing the shown slots?')))return;act('/equipment-presets/'+p.id+'/apply','POST',{confirm:true,preview_token:p.preview_token,allow_transfer:!!p.transfers.length})}}>{tr('Apply preset')}</button>
   </section>}
 </div>
}
