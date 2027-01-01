import React from 'react';
import {Lock} from 'lucide-react';
import {AssetIcon} from './AssetIcon';
import {getModuleContent,getEquipmentCategories} from './moduleConfig';
import {t as tr} from './i18n';
import './EquipmentPlacement.css';

export type PlacementItem={slot?:string;allowed_slots?:string[];occupied_slots?:string[];equipped_slot?:string|null;category?:string;name?:string;id?:string;occupancy_by_slot?:Record<string,string[]>;requirements_by_slot?:Record<string,Record<string,string[]>>};
export function allowedAnchors(item:PlacementItem):string[]{
 const options=Array.isArray(item.allowed_slots)?item.allowed_slots.filter(x=>typeof x==='string'):[];return Array.isArray(item.allowed_slots)?options:item.slot?[item.slot]:[];
}
export function occupiedSlots(item:PlacementItem,anchor?:string):string[]{
 const at=anchor??item.equipped_slot??item.slot;
 const byAnchor=at?item.occupancy_by_slot?.[at]:undefined;const slots=Array.isArray(byAnchor)?byAnchor:Array.isArray(item.occupied_slots)?item.occupied_slots:[];
 if(Array.isArray(byAnchor))return slots;
 if(slots.length<=1)return at?[at]:slots;
 return Array.from(new Set([...(at?[at]:[]),...slots]));
}
export function itemAtSlot(equipment:Record<string,any>|undefined,slot:string):{item:any,anchor:string,blocked:boolean}|null{
 if(!equipment)return null;
 if(equipment[slot])return {item:equipment[slot],anchor:slot,blocked:false};
 for(const [anchor,item] of Object.entries(equipment))if(item&&occupiedSlots(item,anchor).includes(slot))return {item,anchor,blocked:true};
 return null;
}
export function placementConflicts(equipment:Record<string,any>,item:PlacementItem,anchor:string):string[]{
 const slots=occupiedSlots(item,anchor),names=new Set<string>();
 for(const slot of slots){const occupied=itemAtSlot(equipment,slot);if(occupied?.item?.id!==item.id&&occupied?.item?.name)names.add(occupied.item.name)}
 return [...names];
}
export function preferredAnchor(item:PlacementItem):string{
 const options=allowedAnchors(item);return item.equipped_slot&&options.includes(item.equipped_slot)?item.equipped_slot:item.slot&&options.includes(item.slot)?item.slot:options[0]??'';
}
export function slotRequirementReason(slot:string,c:any,slots?:any[]):string|null{
 if(!c||!slot)return null;
 if(Array.isArray(c.natural_slots)&&!c.natural_slots.includes(slot))return 'Anatomically incompatible adaptation slot';
 const def=(slots??getModuleContent()?.equipment_slots??[]).find((x:any)=>x?.id===slot);
 if(!def||typeof def!=='object')return null;
 const requirements=def.requirements??{};
 for(const [key,field] of [['classes','archetype'],['factions','faction_id'],['species','species'],['subtypes','subtype'],['origins','origin'],['anatomies','anatomy_id'],['sizes','size_id'],['movements','movement_ids'],['habitats','habitat_ids'],['taxa','taxon_id']]){
  const values=requirements[key]??def[key];const own=c[field]??c.state?.[field];if(Array.isArray(values)&&!(Array.isArray(own)?own.some(v=>values.includes(v)):values.includes(own)))return 'Slot requirement not met';
 }
 for(const [key,allowed] of Object.entries(requirements)){if(key.startsWith('group:')&&Array.isArray(allowed)&&!allowed.includes(c.groups?.[key.slice(6)]??c.state?.groups?.[key.slice(6)]))return 'Slot requirement not met';}
 return null;
}
export function PlacementInfo({item,anchor}:{item:PlacementItem,anchor?:string}){
 const options=allowedAnchors(item),occupied=occupiedSlots(item,anchor),cat=getEquipmentCategories().find((x:any)=>x.id===item.category);
 if(!item.category&&options.length<=1&&occupied.length<=1)return null;
 return <div className="gear-placement">
 {item.category&&<span><AssetIcon assetKey={'category:'+item.category} size={22}/> {tr(cat?.name??item.category)}</span>}
 {options.length>1&&<small>{tr("Compatible slots")}: {options.map(tr).join(' / ')}</small>}
 {occupied.length>1&&<small className="gold">{tr("Occupies")}: {occupied.map(tr).join(' + ')}</small>}
 </div>;
}
export function OccupiedSlot({item,anchor}:{item:PlacementItem;anchor:string}){
 return <div className="occupied-slot" data-occupied-slot="true"><Lock size={19}/><b>{tr("Occupied by")}: {tr(item.name??'Equipment')}</b><small>{tr(anchor)}</small></div>;
}
