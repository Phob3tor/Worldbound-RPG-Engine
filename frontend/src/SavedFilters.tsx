import {useEffect,useState} from 'react';
import {api} from './api';
import {t as tr} from './i18n';
import './FluidQol.css';
type Scope='roster'|'picker'|'inventory';type FilterRecord={id:string,name:string,scope:Scope,values:Record<string,any>};
export function SavedFilters({scope,value,onApply}:{scope:Scope,value:Record<string,any>,onApply:(v:Record<string,any>)=>void}){
 const[rows,R]=useState<FilterRecord[]>([]),[chosen,C]=useState(''),[name,N]=useState(''),[busy,B]=useState(false),[error,E]=useState('');
 const reload=()=>api('/qol/filters?scope='+scope).then(R).catch(e=>E(e.message));
 useEffect(()=>{let active=true;api('/qol/filters?scope='+scope).then(r=>{if(active)R(r)}).catch(e=>{if(active)E(e.message)});return()=>{active=false}},[scope]);
 const selected=rows.find(x=>x.id===chosen);
 async function save(update=false){if(!name.trim()||busy)return;B(true);E('');try{const r=await api('/qol/filters'+(update?'/'+chosen:''),update?'PUT':'POST',{name:name.trim(),scope,values:value});C(r.id);N(r.name);await reload()}catch(e:any){E(e.message)}finally{B(false)}}
 async function remove(){if(!selected||!confirm(tr('Delete saved filter?')))return;B(true);try{await api('/qol/filters/'+chosen,'DELETE');C('');N('');await reload()}catch(e:any){E(e.message)}finally{B(false)}}
 return <div className="fluid-saved-filters" data-testid={'saved-filters-'+scope}><div className="row"><label>{tr('Saved filters')}<select value={chosen} onChange={e=>{const id=e.target.value;C(id);N(rows.find(x=>x.id===id)?.name??'')}}><option value="">{tr('Choose saved filter')}</option>{rows.map(r=><option key={r.id} value={r.id}>{r.name}</option>)}</select></label><button className="secondary" type="button" disabled={!selected||busy} onClick={()=>selected&&onApply(selected.values)}>{tr('Apply filter')}</button><label>{tr('Filter name')}<input maxLength={100} value={name} onChange={e=>N(e.target.value)}/></label><button type="button" className="secondary" disabled={busy||!name.trim()} onClick={()=>save()}>{tr('Save filter')}</button>{selected&&<><button type="button" className="secondary" disabled={busy||!name.trim()} onClick={()=>save(true)}>{tr('Update filter')}</button><button type="button" className="danger" disabled={busy} onClick={remove}>{tr('Delete filter')}</button></>}</div>{error&&<small role="alert" className="error">{error}</small>}</div>
}
