import React from 'react';
import {Sparkles} from 'lucide-react';
import {AssetIcon} from './AssetIcon';
import {t as tr} from './i18n';
import {getModuleContent} from './moduleConfig';
import './CombatResources.css';
const validColor=(s:any)=>typeof s==='string'&&/^#[a-f0-9]{6}$/i.test(s)?s:'var(--wb-accent)';
export function ResourceBars({unit}:{unit:any}){
 const resources=Object.values(unit?.resources??{}) as any[];
 if(!resources.length)return <div className="ap">{Array.from({length:5},(_,i)=><i key={i} className={i<unit.ap?'filled':''}/>)}</div>;
 return <div className="combat-resources" data-testid="resource-bars">{!Number.isNaN(Number(unit.ap))&&<span className='combat-resource-ap' title='AP'>AP {unit.ap}/5</span>}{resources.map(r=>{
 const inverse=r.id==='heat_headroom'?'Heat':r.id==='neural_headroom'?'Neural Load':null;
 const reserveText=r.current+'/'+r.max+(r.regen?' · +'+r.regen:'');
 return <div key={r.id} className="combat-resource" title={tr(r.name??r.id)+' '+reserveText+' · '+tr(r.regen_timing==='round'?'Regeneration per round':'Regeneration per turn')+' '+r.regen+(inverse?' · '+tr(inverse)+' '+(r.max-r.current)+'/'+r.max+' · '+tr('Remaining capacity: zero means maximum load'):'')} style={{'--resource-color':validColor(r.color)} as React.CSSProperties}><span><AssetIcon assetKey={'resource:'+r.id} size={15}/><b>{tr(r.name??r.id)}</b><small>{reserveText}</small></span><i className="resource-track"><i style={{width:Math.max(0,Math.min(100,100*r.current/Math.max(1,r.max)))+'%'}}/></i>{inverse&&<small className={r.current<=2?'resource-warning':''} data-testid={'inverse-'+r.id}>{tr(inverse)} {r.max-r.current}/{r.max}{r.current<=2?' · '+tr(r.id==='heat_headroom'?'Overheated':'Neural Overload'):''}</small>}</div>
 })}</div>
}
export function ResourceCost({ability:a,unit}:{ability:any;unit?:any}){
 const costs=Object.entries(a.resource_costs??{}) as [string,number][],gains=Object.entries(a.resource_gains??{}) as [string,number][];
 if(!costs.length&&!gains.length&&!a.resource_costs&&!(a.effects??[]).some((e:any)=>e.resource_condition))return <>{a.ap} AP</>;
 const format=(id:string)=>tr(unit?.resources?.[id]?.name??getModuleContent()?.combat_resources?.definitions?.find((r:any)=>r.id===id)?.name??id);
 return <span className="ability-resource-costs">{a.implant_granted&&<small className='badge'>{tr('Installed component')}</small>}{a.implant_modified&&<small className='badge'>{tr('Implant-modified')}</small>}{a.organic_modified&&<small className='badge'>{tr('Organic development')}</small>}{(unit?.resource_ap_mode==='both'||!unit&&getModuleContent()?.combat_resources?.ap_mode==='both')&&<small>{a.ap} AP</small>}{!costs.length&&<small>{tr('No resource cost')}</small>}{costs.map(([id,n])=><span key={'cost:'+id}><AssetIcon assetKey={'resource:'+id} size={15}/>{n} {format(id)}</span>)}{gains.map(([id,n])=><span key={'gain:'+id} className="gold"><AssetIcon assetKey={'resource:'+id} size={15}/>+{n} {format(id)}</span>)}{(a.effects??[]).filter((e:any)=>e.resource_condition).map((e:any,i:number)=><small key={'condition:'+i}>{tr('Requires')}: {format(e.resource_condition.resource)} ≥ {e.resource_condition.min}{e.resource_condition.max!=null?' ≤ '+e.resource_condition.max:''}</small>)}</span>
}
export function SummonPortrait({unit:u}:{unit:any}){return <div className="summon-portrait"><AssetIcon assetKey={u.portrait_key??u.asset_key??'summon:'+u.summon_id} fallback={<Sparkles size={45}/>} size={140} alt={u.name}/></div>}
export function SummonStatus({unit:u,units}:{unit:any;units:any[]}){return <div className="summon-status"><span className="badge">{tr('Summon')} · {u.duration_remaining??'–'} {tr(u.lifetime==='rounds'?'rounds':'turns')}</span><small>{tr('Summoner')}: {units.find(x=>x.id===u.owner_unit)?.name??'—'}</small></div>}

export function ResourceProfile({character:c,content=getModuleContent()}:{character:any;content?:any}){
 const raw=content?.combat_resources;if(!raw?.definitions?.length)return null;
 const ids=new Set<string>(raw.classes?.[c.archetype]??raw.default??[]);
 if(raw.threshold_statuses)for(const id of raw.species?.[c.faction_id??c.state?.faction_id]??[])ids.add(id);
 for(const [dim,values] of Object.entries(raw.groups??{}) as [string,Record<string,string[]>][]){const id=c.groups?.[dim]??c.state?.groups?.[dim]??(dim==='faction'?c.faction_id:undefined);for(const resource of values[id]??[])ids.add(resource)}
 const defs=raw.definitions.filter((d:any)=>ids.has(d.id));
 if(!defs.length)return null;
 const stats=c.stats??{};
 const values=defs.map((d:any)=>{const max=Math.max(1,Math.min(20,d.max+(stats['resource_max:'+d.id]??0)));return {...d,max,current:Math.max(0,Math.min(max,d.start+(stats['resource_start:'+d.id]??0))),regen:Math.max(0,Math.min(5,d.regen+(stats['resource_regen:'+d.id]??0)))}});
 return <section className="panel" data-testid="resource-profile"><h2>{tr('Combat resources')}</h2><p>{tr('Initial resources')} · {tr('Regeneration per turn or round')}</p><ResourceBars unit={{resources:Object.fromEntries(values.map((d:any)=>[d.id,d]))}}/>{defs.map((d:any)=><p key={d.id}><AssetIcon assetKey={'resource:'+d.id} size={22}/> <b>{tr(d.name)}</b> · {tr(d.description??'')} · {tr('Action gain')} +{d.action_gain??0}</p>)}</section>
}
