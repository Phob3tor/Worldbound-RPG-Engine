import React from 'react';
import {AssetIcon} from './AssetIcon';
import {getModuleContent} from './moduleConfig';
import {t as tr} from './i18n';
export function legalClasses(content:any,faction?:string,subtype?:string){
 const all=content?.classes??[];if(!faction)return all;
 const rule=content?.compatibility_matrix?.[faction],ids=subtype&&Array.isArray(rule?.subtypes?.[subtype])?rule.subtypes[subtype]:rule?.classes??content?.species?.[faction]?.allowed_classes;
 return Array.isArray(ids)?all.filter((c:any)=>ids.includes(c.id)):all;
}
export function legacyClass(c:any){return !!(c?.legacy_class??c?.state?.legacy_class)}
export function LegacyClassBadge({character:c}:{character:any}){return legacyClass(c)?<span className="badge" title={tr('This existing class and race combination is retained from an older version. New characters use current compatibility rules.')}>{tr('Legacy class')}</span>:null}
export function CompatibleClasses({faction,subtype,content=getModuleContent(),compact=false}:{faction?:string;subtype?:string;content?:any;compact?:boolean}){
 if(!faction||!content?.compatibility_matrix?.[faction])return null;
 const matches=legalClasses(content,faction,subtype),weights=content.compatibility_matrix[faction]?.weights??{};
 return <details className="compatibility-list"><summary>{matches.length}/{content.classes.length} {tr('Compatible classes')}</summary><div className="row">{matches.map((c:any)=><span key={c.id} className="badge" title={weights[c.id]!==undefined?tr('Relative selection weight')+': '+weights[c.id]:undefined}><AssetIcon assetKey={'class:'+c.id} size={compact?16:22}/>{tr(c.name??c.id)} {!compact&&weights[c.id]!=null?'· '+weights[c.id]:''}</span>)}</div></details>
}
