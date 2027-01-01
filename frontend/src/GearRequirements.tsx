import React from 'react';
import {getModuleContent,getGroupings,getGroupMember} from './moduleConfig';
import {t as tr} from './i18n';
import './GearRequirements.css';

// Requirements are module-authored data. All specified dimensions must match;
// any one value within a dimension is sufficient. Old faction-only gear still
// has a compatible representation.
const dimensions=[
 ['classes','Compatible classes','archetype','Class requirement not met'],
 ['factions','Compatible factions','faction_id','Faction requirement not met'],
 ['species','Compatible species','species','Species requirement not met'],
 ['subtypes','Compatible subtypes','subtype','Subtype requirement not met'],
 ['origins','Compatible origins','origin','Origin requirement not met'],
 ['anatomies','Compatible anatomy types','anatomy_id','Anatomy requirement not met'],
 ['sizes','Compatible size classes','size_id','Size requirement not met'],
 ['movements','Compatible movements','movement_ids','Movement requirement not met'],
 ['habitats','Compatible habitats','habitat_ids','Habitat requirement not met'],
 ['taxa','Compatible species','taxon_id','Species requirement not met'],
] as const;
type Dimension=typeof dimensions[number][0];
export type EquipmentRequirementMap=Record<string,string[]|undefined>;
export type GearRequirementItem={requirements?:EquipmentRequirementMap;allowed_factions?:string[]|null;allowed_classes?:string[]|null;factions?:string[]|null;rank?:number;required_level?:number;requirements_by_slot?:Record<string,EquipmentRequirementMap>;slot?:string;equipped_slot?:string|null;allowed_slots?:string[];occupied_slots?:string[];occupancy_by_slot?:Record<string,string[]>};

function cleanList(x:unknown):string[]{
 return Array.isArray(x)?x.filter((v):v is string=>typeof v==='string'&&!!v):[];
}
export function equipmentRequirements(item:GearRequirementItem|undefined|null,anchor?:string):EquipmentRequirementMap{
 if(!item)return {};
 const result:EquipmentRequirementMap={};
 for(const [key] of dimensions){
  const legacy=key==='factions'?item.allowed_factions??item.factions:key==='classes'?item.allowed_classes:(item as any)[key];
  const vals=cleanList(item.requirements?.[key]??legacy);
  if(vals.length||Array.isArray(item.requirements?.[key]))result[key]=vals;
 }
 for(const [key,values] of Object.entries(item.requirements??{}))if(key.startsWith('group:')&&Array.isArray(values))result[key]=cleanList(values);
 if(anchor)for(const [key,raw] of Object.entries(item.requirements_by_slot?.[anchor]??{})){const values=cleanList(raw);if(Array.isArray(raw))result[key]=result[key]?result[key]!.filter(v=>values.includes(v)):values}
 return result;
}
function displayRequirement(key:string,id:string):string{
 if(key.startsWith("group:"))return tr(getGroupMember(key.slice(6),id)?.name??id);
 const content=getModuleContent();
 if(key==='classes'||key==='factions')return tr(content?.[key]?.find((x:any)=>x.id===id)?.name??id);
 if(key==='taxa'){for(const spec of Object.values(content?.species??{}) as any[]){const match=spec.subtypes?.find((x:any)=>x.taxon_id===id);if(match)return tr(match.taxon_name??match.name)}}
 const anatomyTable=({anatomies:'types',sizes:'sizes',movements:'movements',habitats:'habitats'} as Record<string,string>)[key];if(anatomyTable)return tr(content?.anatomy?.[anatomyTable]?.[id]?.name??id.replaceAll('_',' '));
 if(key==='subtypes'){for(const spec of Object.values(content?.species??{}) as any[]){const match=spec.subtypes?.find((x:any)=>x.id===id);if(match)return tr(match.name)}}
 return tr(id.replaceAll('_',' '));
}
export function gearRequirementReason(item:GearRequirementItem,c:any,anchor?:string):string|null{
 if(!c)return null;
 if(Array.isArray(c.natural_slots)){const slots=c.natural_slots,at=anchor??item.equipped_slot??item.slot,allowed=item.allowed_slots??(at?[at]:[]);if(at&&!slots.includes(at)||!at&&allowed.length&&!allowed.some(k=>slots.includes(k)))return 'Anatomically incompatible adaptation slot';const occupied=at?item.occupancy_by_slot?.[at]??item.occupied_slots??[]:[];if(occupied.some(k=>!slots.includes(k)))return 'Anatomically incompatible adaptation slot'}
 if(item.rank!==undefined&&c.rank<item.rank)return 'Rank requirement not met';
 if(item.required_level!==undefined&&c.level<item.required_level)return 'Level requirement not met';
 const requirements=equipmentRequirements(item,anchor);
 for(const [key,,field,error] of dimensions){
  const values=requirements[key],own=c[field]??c.state?.[field];
  if(values&&!(Array.isArray(own)?own.some(v=>values.includes(v)):values.includes(own)))return error;
 }
 for(const [key,values] of Object.entries(requirements))if(key.startsWith("group:")&&values&&!values.includes((c.groups??c.state?.groups??{})[key.slice(6)]))return "Grouping requirement not met";
 return null;
}
export function GearRequirements({item,character,showRank=false,anchor}:{item:GearRequirementItem;character?:any;showRank?:boolean;anchor?:string}){
 const requirements=equipmentRequirements(item,anchor),reason=gearRequirementReason(item,character,anchor);
 if(!Object.keys(requirements).length&&!reason&&!showRank)return null;
 return <div className="gear-requirements" aria-label={tr('Equipment requirements')}>
 {showRank&&item.rank!==undefined&&<span className="badge">{item.rank}★{item.required_level?' · LV '+item.required_level:''} {tr('required')}</span>}
 {dimensions.map(([key,label])=>requirements[key]!==undefined?<span className="gear-requirement" key={key} data-gear-requirement={key}><b>{tr(label)}:</b> {requirements[key]!.length?requirements[key]!.map(id=>displayRequirement(key,id)).join(' / '):tr("No compatible values")}</span>:null)}
 {Object.entries(requirements).filter(([key])=>key.startsWith('group:')).map(([key,values])=><span className="gear-requirement" key={key} data-gear-requirement={key}><b>{tr(getGroupings().find((g:any)=>g.id===key.slice(6))?.name??key.slice(6))}:</b> {values?.length?values.map(id=>displayRequirement(key,id)).join(' / '):tr('No compatible values')}</span>)}
 {reason&&<span className="gear-requirement-blocked" data-gear-incompatible="true" role="status">{tr(reason)}</span>}
 </div>;
}
