import {SavedFilters} from './SavedFilters';
import {CoverSelectionCompact} from "./AgentDossier";
import {AnatomyFilters,anatomyEnabled,clearAnatomyVariant} from "./AnatomyUI";
import {legalClasses,LegacyClassBadge} from "./Compatibility";
import {SecondaryGroupBadges,FameBadge,getGenderOptions,isGenderless} from "./CharacterGroups";
import {getSecondaryGroups,getRanks} from "./moduleConfig";
import {FactionBadge} from './Factions';
import React,{useEffect,useId,useState} from 'react';
import {ChevronLeft,ChevronRight,RotateCcw,X,Check} from 'lucide-react';
import {api} from './api';
import {CharacterCard,Portrait,colors,SpeciesBadge} from './Roster';
import {t as tr} from './i18n';
import './MemberPicker.css';
import {TeamPresets,type PresetOptions} from './TeamPresets';

const PAGE_SIZE=48;
const initialFilters={q:'',rank:'',archetype:'',gender:'',faction:'',species:'',cover:'',careerStage:'',groups:{} as Record<string,string>,anatomy:{} as Record<string,string>,compatibleOnly:false,favorite:false,sort:'recent'};
const sortOptions=[
 ['recent','Newest'],['oldest','Oldest'],
 ['name','Name (A–Z)'],['name_desc','Name (Z–A)'],
 ['power','Power (highest first)'],['power_asc','Power (lowest first)'],
 ['rank','Rank (highest first)'],['rank_asc','Rank (lowest first)'],
 ['level','Level (highest first)'],['level_asc','Level (lowest first)'],
];
type CharacterSummary={id:string,name:string,rank:number,level:number,archetype:string,faction_id?:string,faction_name?:string,faction_color?:string,portrait?:string,stats?:{power:number}};
type RosterResult={key:string,characters:CharacterSummary[],total:number};
type Props={selected:string[],onChange:(ids:string[])=>void,enemy?:boolean,title?:string,exclude?:string[],presets?:PresetOptions,maxSelected?:number};

/** Shared picker for saved teams, campaign, arena, sandbox and roster battles. */
export function MemberPicker({selected,onChange,enemy=false,title='Select recruits',exclude=[],presets,maxSelected=5}:Props){
 const [filters,setFilters]=useState(initialFilters);
 const [page,setPage]=useState(1);
 const [data,setData]=useState<RosterResult|null>(null);
 const [error,setError]=useState<{key:string,message:string}|null>(null);
 const [retry,setRetry]=useState(0);
 const [content,setContent]=useState<any>(null);
 const [selectedDetails,setSelectedDetails]=useState<Record<string,CharacterSummary>>({});
 const uid=useId();
 const excludeKey=[...new Set(exclude)].sort().slice(0,100).join(',');
 const selectedKey=selected.join(',');
 const p=new URLSearchParams({
  limit:String(PAGE_SIZE),page:String(page),enemy:String(enemy),
  q:filters.q,archetype:filters.archetype,gender:filters.gender,faction:filters.faction,species:filters.species,
  favorite:String(filters.favorite),sort:filters.sort,
 });
 if(filters.careerStage!=='')p.set('career_stage',filters.careerStage);if(filters.cover)p.set('cover',filters.cover);if(filters.rank)p.set('rank',filters.rank);if(Object.keys(filters.groups).length)p.set('groups',JSON.stringify(filters.groups));
 if(excludeKey)p.set('exclude',excludeKey);if(anatomyEnabled(content))for(const [k,v] of Object.entries(filters.anatomy))if(v)p.set(k,v);
 const requestKey=p.toString();
 useEffect(()=>{
  let active=true;
  api('/content').then(c=>{if(active)setContent(c)}).catch(()=>{});
  return()=>{active=false};
 },[]);
 useEffect(()=>{
  let active=true;
  setError(null);
  // A short debounce avoids querying a large power-sorted roster for every keystroke.
  const timer=window.setTimeout(()=>{
   api('/characters?'+requestKey).then(r=>{
    if(!active)return;
    const maxPage=Math.max(1,Math.ceil(r.total/PAGE_SIZE));
    if(page>maxPage){setPage(maxPage);return;}
    setData({key:requestKey,characters:r.characters,total:r.total});
   }).catch((e:any)=>{if(active)setError({key:requestKey,message:e.message})});
  },100);
  return()=>{active=false;window.clearTimeout(timer)};
 },[requestKey,page,retry]);
 useEffect(()=>{setPage(1)},[enemy]);
 useEffect(()=>{
  // A saved team or a selection outside the current page needs a persistent
  // summary. Fetch by ID rather than relying on the current filter results.
  let active=true;
  const ids=selectedKey?selectedKey.split(','):[];
  Promise.all(ids.map(id=>api('/characters/'+encodeURIComponent(id)).catch(()=>null))).then(rows=>{
   if(active)setSelectedDetails(Object.fromEntries(rows.filter(Boolean).map(c=>[c.id,c])));
  });
  return()=>{active=false};
 },[selectedKey]);
 function change<K extends keyof typeof initialFilters>(key:K,value:typeof initialFilters[K]){
  setFilters(f=>{const next={...f,[key]:value};if(key==='faction'&&anatomyEnabled(content))next.anatomy=clearAnatomyVariant(next.anatomy,content,String(value));if(next.compatibleOnly&&next.archetype&&!legalClasses(content,next.faction).some((c:any)=>c.id===next.archetype))next.archetype='';return next});setPage(1);
 }
 const current=data?.key===requestKey?data:null;
 const currentError=error?.key===requestKey?error.message:null;
 const loading=!current&&!currentError;
 const pages=Math.max(1,Math.ceil((current?.total??0)/PAGE_SIZE));
 const toggle=(c:CharacterSummary)=>{
  if(selected.includes(c.id)){onChange(selected.filter(i=>i!==c.id));return;}
  if(selected.length>=maxSelected||exclude.includes(c.id))return;
  setSelectedDetails(d=>({...d,[c.id]:c}));onChange([...selected,c.id]);
 };
 return <section className="team-picker" aria-labelledby={uid}>
  <h3 id={uid}>{tr(title)} ({selected.length}/{maxSelected})</h3>
  {presets&&<TeamPresets selected={selected} names={Object.fromEntries(selected.map(id=>[id,current?.characters.find(c=>c.id===id)?.name??selectedDetails[id]?.name??'']))} exclude={exclude} options={presets}/>}
  {selected.length>0&&<div className="team-picker-selection">
   <small className="team-picker-selected-label">{tr('Selected members')}</small>
   <div className="team-picker-chips">
    {selected.map((id,i)=>{
     const c=current?.characters.find(x=>x.id===id)??selectedDetails[id];
     return <div key={id} className="team-picker-chip" style={{'--rarity':c?colors[c.rank]:'#716572'} as React.CSSProperties}>
      {c&&<Portrait c={c}/>}
      <span>{c?.name??tr('Selected member')+' '+(i+1)}</span>{c&&<><FactionBadge id={c.faction_id} name={c.faction_name} color={c.faction_color} size={14}/><SpeciesBadge c={c}/><SecondaryGroupBadges c={c}/><LegacyClassBadge character={c}/><FameBadge fame={(c as any).fame}/></>}
      <button type="button" className="secondary team-picker-remove" title={tr('Remove from team')} aria-label={tr('Remove from team')+': '+(c?.name??(i+1))} onClick={()=>onChange(selected.filter(x=>x!==id))}><X size={14}/></button>
     </div>
    })}
   </div>
   {!enemy&&content?.agent_identity?.enabled&&<div className="form-grid">{selected.map(id=><CoverSelectionCompact key={id} c={selectedDetails[id]} onChange={value=>{setSelectedDetails(prev=>({...prev,[id]:value}));setRetry(v=>v+1)}}/>)}</div>}
  </div>}
  <div className="team-picker-filters">
   <label>{tr('Search')}<input type="search" aria-label={tr('Search')} placeholder={tr('Search roster…')} value={filters.q} maxLength={100} onChange={e=>change('q',e.target.value)}/></label>
   <label>{tr('Rank')}<select aria-label={tr('Rank')} value={filters.rank} onChange={e=>change('rank',e.target.value)}><option value="">{tr('All ranks')}</option>{getRanks(content).map((r:any)=><option key={r.rank} value={r.rank}>{r.rank}★ {r.name?tr(r.name):''}</option>)}</select></label>
   <label>{tr('Class')}<select aria-label={tr('Class')} value={filters.archetype} onChange={e=>change('archetype',e.target.value)}><option value="">{tr('All classes')}</option>{(filters.compatibleOnly?legalClasses(content,filters.faction):content?.classes??[]).map((c:any)=><option key={c.id} value={c.id}>{tr(c.name)}</option>)}</select></label>
   <label>{tr('Faction')}<select aria-label={tr('Faction')} value={filters.faction} onChange={e=>change('faction',e.target.value)}><option value="">{tr('All factions')}</option>{content?.factions?.map((f:any)=><option key={f.id} value={f.id}>{tr(f.name)}</option>)}</select></label>{!anatomyEnabled(content)&&new Set(Object.values(content?.species??{}).map((x:any)=>x.species)).size>1&&<label>{tr('Species')}<select aria-label={tr('Species')} value={filters.species} onChange={e=>change('species',e.target.value)}><option value="">{tr('All species')}</option>{Array.from(new Set(Object.values(content?.species??{}).map((x:any)=>x.species))).map(v=><option key={v} value={v}>{tr(v)}</option>)}</select></label>}<AnatomyFilters content={content} values={filters.anatomy} onChange={v=>change('anatomy',v)} group={filters.faction}/>{getSecondaryGroups(content).map((g:any)=><label key={g.id}>{tr(g.name)}<select aria-label={tr(g.name)} value={filters.groups[g.id]??''} onChange={e=>{const next={...filters.groups};if(e.target.value)next[g.id]=e.target.value;else delete next[g.id];change('groups',next)}}><option value="">{tr('All')}</option>{g.members.map((m:any)=><option key={m.id} value={m.id}>{tr(m.name)}</option>)}</select></label>)}{content?.career_identity?.enabled&&<label>{tr('Service grade')}<select aria-label={tr('Service grade')} value={filters.careerStage} onChange={e=>change('careerStage',e.target.value)}><option value="">{tr('All')}</option>{content.career_identity.stages.map((x:any,i:number)=><option key={x.id} value={String(i)}>{tr(x.name)}</option>)}</select></label>}{content?.agent_identity?.enabled&&<label>{tr('Active cover')}<select aria-label={tr('Active cover')} value={filters.cover} onChange={e=>change('cover',e.target.value)}><option value="">{tr('All')}</option>{content.agent_identity.covers.map((x:any)=><option key={x.id} value={x.id}>{tr(x.name)}</option>)}</select></label>}{!isGenderless(content)&&<label>{tr('Gender')}<select aria-label={tr('Gender')} value={filters.gender} onChange={e=>change('gender',e.target.value)}><option value="">{tr('All')}</option>{getGenderOptions(content).map(([id,label])=><option key={id} value={id}>{tr(label)}</option>)}</select></label>}
   {filters.faction&&content?.compatibility_matrix?.[filters.faction]&&<label><input type='checkbox' checked={filters.compatibleOnly} onChange={e=>change('compatibleOnly',e.target.checked)}/> {tr('Show compatible class choices only')}</label>}<label>{tr('Sort')}<select aria-label={tr('Sort')} value={filters.sort} onChange={e=>change('sort',e.target.value)}>{sortOptions.map(([v,label])=><option key={v} value={v}>{tr(label)}</option>)}</select></label>
   <label className="team-picker-favorite"><input type="checkbox" aria-label={tr('Favorites only')} checked={filters.favorite} onChange={e=>change('favorite',e.target.checked)}/>{tr('Favorites only')}</label>
   <button type="button" className="secondary team-picker-reset" onClick={()=>{setFilters(initialFilters);setPage(1)}}><RotateCcw size={14}/> {tr('Clear filters')}</button>
  </div>
  <SavedFilters scope="picker" value={filters} onApply={v=>{setFilters({...initialFilters,...v});setPage(1)}}/>
  <div className="team-picker-meta" aria-live="polite">
   <span>{loading?tr('Loading characters…'):currentError?tr('Unable to load characters'):current?.total+' '+tr('matching characters')}</span>
   <div className="row">
    <button type="button" aria-label={tr('Previous page')} className="secondary" disabled={loading||page<=1} onClick={()=>setPage(v=>v-1)}><ChevronLeft size={16}/></button>
    <span>{tr('Page')} {page}/{current?pages:'…'}</span>
    <button type="button" aria-label={tr('Next page')} className="secondary" disabled={loading||page>=pages} onClick={()=>setPage(v=>v+1)}><ChevronRight size={16}/></button>
   </div>
  </div>
  {currentError&&<div className="row"><p className="error">{currentError}</p><button className="secondary" type="button" onClick={()=>setRetry(x=>x+1)}>{tr('Retry')}</button></div>}
  <div className="member-picker" aria-busy={loading}>
   {current?.characters.map(c=><div key={c.id} className="team-picker-card">
    <CharacterCard c={c} selected={selected.includes(c.id)} pressed={selected.includes(c.id)} disabled={!selected.includes(c.id)&&(selected.length>=maxSelected||exclude.includes(c.id))} onClick={()=>toggle(c)}/>
    {selected.includes(c.id)&&<span className="team-picker-check" aria-hidden="true"><Check size={16}/></span>}
   </div>)}
   {!loading&&!currentError&&current?.characters.length===0&&<p className="team-picker-empty">{tr('No matching characters.')}</p>}
  </div>
 </section>;
}
