import {ResourceCost} from "./CombatResources";
import {getGroupings,getGroupMember} from "./moduleConfig";
import React,{useEffect,useMemo,useState} from 'react';
import {AssetIcon} from './AssetIcon';
import {t as tr,abilityName} from './i18n';
import './AbilityCatalog.css';

const requirements=[
 ['classes','Class','archetype'],
 ['factions','Faction','faction_id'],
 ['species','Species','species'],
 ['subtypes','Subtype','subtype'],
 ['origins','Origin','origin'],
 ['anatomies','Anatomy type','anatomy_id'],
 ['sizes','Size class','size_id'],
 ['movements','Movement type','movement_ids'],
 ['habitats','Natural habitat','habitat_ids'],
 ['taxa','Species','taxon_id'],
] as const;
function list(a:any,key:string):string[]{
 const x=a[key]??a.requirements?.[key];return Array.isArray(x)?x.filter((v):v is string=>typeof v==='string'):[];
}
function label(content:any,key:string,id:string):string{
 if(key==='classes'||key==='factions')return tr(content?.[key]?.find((x:any)=>x.id===id)?.name??id);
 if(key==='taxa'){for(const spec of Object.values(content?.species??{}) as any[]){const match=spec.subtypes?.find((x:any)=>x.taxon_id===id);if(match)return tr(match.taxon_name??match.name)}}
 const anatomyTable=({anatomies:'types',sizes:'sizes',movements:'movements',habitats:'habitats'} as Record<string,string>)[key];if(anatomyTable)return tr(content?.anatomy?.[anatomyTable]?.[id]?.name??id.replaceAll('_',' '));
 if(key==='subtypes'){for(const spec of Object.values(content?.species??{}) as any[]){const match=spec.subtypes?.find((x:any)=>x.id===id);if(match)return tr(match.name)}}
 return tr(id.replaceAll('_',' '));
}
export function abilityEligible(a:any,c:any):boolean{
 if(Array.isArray(c.eligible_abilities))return c.eligible_abilities.includes(a.id);
 if(a.rank>c.rank||a.level>c.level)return false;
 return Object.entries(a.groups??{}).every(([dim,values])=>!Array.isArray(values)||values.includes((c.groups??c.state?.groups??{})[dim]))&&requirements.every(([field,,stateKey])=>{
  const allowed=list(a,field);
  const own=c[stateKey]??c.state?.[stateKey];
  return !allowed.length||(Array.isArray(own)?own.some(v=>allowed.includes(v)):allowed.includes(own));
 });
}
export function abilityUsable(a:any,c:any):boolean{
 if(Array.isArray(c.usable_abilities))return c.usable_abilities.includes(a.id);
 // Old servers keep the loadout of learned abilities. A server providing the
 // new field always has the final authority, including migrated characters.
 return abilityEligible(a,c)||!!c.state?.abilities?.[a.id];
}
export function AbilityRequirements({a,content,includeRank=true}:{a:any,content:any,includeRank?:boolean}){
 const defined=requirements.filter(([field])=>list(a,field).length>0),groups=Object.entries(a.groups??{}).filter(([,v])=>Array.isArray(v)&&v.length);
 return <div className="ability-requirements">
 {includeRank&&<span className="badge" title={tr("Minimum rank and level")}>{a.rank}★ · LV {a.level}</span>}
 {defined.length?defined.map(([field,name])=><span className="ability-requirement" key={field} data-requirement={field}><b>{tr(name)}:</b> {list(a,field).map(id=>label(content,field,id)).join(' / ')}</span>):groups.length?null:<span className="muted">{tr("No class, faction, species or origin restrictions")}</span>}
 {groups.map(([dim,values])=><span className="ability-requirement" key={dim} data-requirement={'group:'+dim}><b>{tr(getGroupings(content).find((g:any)=>g.id===dim)?.name??dim)}:</b> {(values as string[]).map(id=>tr(getGroupMember(dim,id,content)?.name??id)).join(' / ')}</span>)}
 </div>;
}
export function AbilityLibrary({c,content,onChoose}:{c:any,content:any,onChoose:(id:string)=>void}){
 const [query,Q]=useState(''),[filter,F]=useState('all'),[kind,K]=useState('all'),[page,P]=useState(1);
 useEffect(()=>P(1),[query,filter,kind]);
 const learned=c.state?.abilities??{};
 const result=useMemo(()=>content.abilities.filter((a:any)=>{
  if(kind==='restricted'&&!(requirements.some(([k])=>list(a,k).length)||Object.keys(a.groups??{}).length>0))return false;
  if(kind==='unrestricted'&&(requirements.some(([k])=>list(a,k).length)||Object.keys(a.groups??{}).length>0))return false;
  if(filter==='eligible'&&!abilityEligible(a,c))return false;
  if(filter==='locked'&&abilityEligible(a,c))return false;
  if(filter==='learned'&&!learned[a.id])return false;
  const hay=[a.id,a.name,abilityName(a.name),a.description,tr(a.description),...requirements.flatMap(([k])=>list(a,k).map(id=>label(content,k,id)))].join(' ').toLocaleLowerCase();
  return hay.includes(query.toLocaleLowerCase());
 }),[content,c,query,filter,kind]);
 const size=20,last=Math.max(1,Math.ceil(result.length/size)),current=Math.min(last,page);
 return <section className="panel ability-library" data-testid="ability-library">
 <h2>{tr("Ability catalogue")}</h2><p>{tr("Every defined ability belongs to the world. Learn only those whose requirements this character satisfies. A migrated learned ability may remain usable without being eligible for further upgrades.")}</p>
 <div className="form-grid">
 <label>{tr("Search abilities")}<input aria-label={tr("Search abilities")} value={query} onChange={e=>Q(e.target.value)}/></label>
 <label>{tr("Availability")}<select aria-label={tr("Availability")} value={filter} onChange={e=>F(e.target.value)}>{[['all','All'],['eligible','Eligible'],['locked','Requirements not met'],['learned','Learned']].map(([id,name])=><option key={id} value={id}>{tr(name)}</option>)}</select></label>
 <label>{tr("Restrictions")}<select aria-label={tr("Restrictions")} value={kind} onChange={e=>K(e.target.value)}>{[['all','All'],['restricted','Restricted abilities'],['unrestricted','Unrestricted abilities']].map(([id,name])=><option key={id} value={id}>{tr(name)}</option>)}</select></label>
 </div>
 <div className="row spread"><span className="muted">{result.length} {tr("abilities")}</span><div className="row"><button className="secondary" disabled={current<=1} onClick={()=>P(current-1)} aria-label={tr("Previous page")}>‹</button><small>{tr("Page")} {current}/{last}</small><button className="secondary" disabled={current>=last} onClick={()=>P(current+1)} aria-label={tr("Next page")}>›</button></div></div>
 <div className="ability-grid">{result.slice((current-1)*size,current*size).map((a:any)=>{
  const eligible=abilityEligible(a,c),known=!!learned[a.id],usable=abilityUsable(a,c);
  return <article className={'ability ability-catalog-card '+(!eligible?'ineligible':'')} key={a.id} data-ability-id={a.id}>
   <b><AssetIcon assetKey={'ability:'+a.id} size={34}/>{abilityName(a.name)}</b><small>{tr(a.category)} · {tr(a.target)} · <ResourceCost ability={a}/></small>
   <AbilityRequirements a={a} content={content}/><p>{tr(a.description)}</p>
   <span className={'badge '+(eligible?'ability-eligible':'ability-locked')}>{tr(known?(eligible?'Learned':usable?'Legacy learned ability':'Unavailable'):eligible?'Eligible':'Requirements not met')}</span>
   {eligible&&!known&&<button className="secondary" onClick={()=>onChoose(a.id)}>{tr("Choose to learn")}</button>}
  </article>
 })}</div>
 {!result.length&&<p className="muted">{tr("No matching abilities.")}</p>}
 </section>;
}
