import React from 'react';
import {AssetIcon} from './AssetIcon';
import {getGroupings,getGroupMember,getModuleContent} from './moduleConfig';
import {t as tr} from './i18n';
export function SecondaryGroupBadges({c}:{c:any}){
 const groups=c.groups??c.state?.groups??{};
 const dimensions=getGroupings().filter((d:any)=>!d.primary&&d.id!=='faction');
 return <>{dimensions.map((d:any)=>{const id=groups[d.id];if(!id)return null;const m=getGroupMember(d.id,id);return <span key={d.id} className="badge" title={tr(d.name)}><AssetIcon assetKey={'group:'+d.id+':'+id} size={16}/>{tr(c.group_labels?.[d.id]??m?.name??id)}</span>})}</>;
}
export function FameBadge({fame,detail=false}:{fame:any;detail?:boolean}){
 if(!fame||typeof fame.points!=='number')return null;
 const tier=typeof fame.tier==='object'?fame.tier:{id:fame.tier,name:fame.tier},threshold=tier?.threshold??0,next=fame.next_threshold;
 const progress=next&&next>threshold?Math.max(0,Math.min(100,(fame.points-threshold)/(next-threshold)*100)):100;
 return detail?<section className="panel fame-panel" data-testid="fame-panel"><div className="row spread"><h2><AssetIcon assetKey={'fame:'+tier?.id} size={38} fallback="✦"/> {tr('Fame')}</h2><span className="badge">{fame.points} {tr('Fame')}</span></div><h3>{tr(tier?.name??'Unknown')}</h3>{tier?.description&&<p>{tr(tier.description)}</p>}{next!=null&&<><div className="meter"><i style={{width:progress+'%'}}/></div><small>{fame.points} / {next} {tr('Next fame title')}</small></>}</section>:<span className="badge fame-badge" title={tr('Fame')+': '+fame.points}><AssetIcon assetKey={'fame:'+tier?.id} size={17} fallback="✦"/>{tr(tier?.name??'Fame')} · {fame.points}</span>;
}
export function FameRewards({rewards,units=[]}:{rewards:Record<string,number>|undefined;units?:any[]}){
 if(!rewards||!Object.keys(rewards).length)return null;
 return <section className="panel fame-rewards"><h3>{tr('Fame gained')}</h3><div className="row">{Object.entries(rewards).map(([id,value])=><span className="badge" key={id}><AssetIcon assetKey="currency:fame" size={20} fallback="✦"/>{units.find(x=>x.character===id)?.name??tr('Gladiator')} +{value}</span>)}</div></section>;
}
export const isGenderless=(content:any=getModuleContent())=>{const weights=content?.character_rules?.gender_weights;return content?.sexless===true||content?.character_rules?.genderless===true||content?.anatomy?.genderless===true||(!Array.isArray(weights)&&weights&&Object.keys(weights).filter(id=>Number(weights[id])>0).every(id=>["none","sexless","asexual","genderless","unspecified"].includes(id)))};
export function getGenderOptions(content:any=getModuleContent()):[string,string][]{
 const raw=content?.character_rules?.gender_weights;
 const ids=raw&&typeof raw==='object'?(Array.isArray(raw)?raw.filter((x:any)=>Number(x.weight)>0).map((x:any)=>x.id??x.value):Object.entries(raw).filter(([,v])=>Number(v)>0).map(([id])=>id)):['female','male','nonbinary'];
 if(Object.values(content?.species??{}).some((p:any)=>p.gender_weights?.unspecified)&&!ids.includes('unspecified'))ids.push('unspecified');
 return ids.map((id:string)=>[id,id.charAt(0).toUpperCase()+id.slice(1)]);
}
