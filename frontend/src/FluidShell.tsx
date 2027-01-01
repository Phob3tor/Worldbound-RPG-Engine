import React,{createContext,useCallback,useContext,useEffect,useRef,useState} from 'react';
import {Search,PanelLeftClose,PanelLeftOpen,ChevronDown,ChevronRight,X,SlidersHorizontal} from 'lucide-react';
import {api,getProfile} from './api';
import {t as tr} from './i18n';
import './Fluid.css';

export type FluidPreferences={
 rosterView:'small'|'medium'|'large'|'compact'|'list';rosterDetails:boolean;
 inventoryView:'compact'|'detailed'|'list';inventoryDensity:'comfortable'|'dense';
 navCollapsed:boolean;navGroups:string[];page:string;animationSpeed:.5|1|2|3|5;
 battleEffects:boolean;battleLog:boolean;battleReport:'compact'|'detailed';widgets:string[];
}
export const DEFAULT_WIDGETS=['resources','favorites','teams','recent','rewards','daily','expeditions','battles','generation','campaign'];
const DEFAULTS:FluidPreferences={rosterView:'medium',rosterDetails:true,inventoryView:'detailed',inventoryDensity:'comfortable',navCollapsed:false,navGroups:[],page:'Headquarters',animationSpeed:1,battleEffects:true,battleLog:true,battleReport:'detailed',widgets:DEFAULT_WIDGETS};
type ContextType={preferences:FluidPreferences;patch:(p:Partial<FluidPreferences>)=>void;loaded:boolean;error:string}
const FluidContext=createContext<ContextType>({preferences:DEFAULTS,patch:()=>{},loaded:true,error:''});
export function useFluidPreferences(){return useContext(FluidContext)}
export function FluidProvider({accountId,children,initial}:{accountId:string;children:React.ReactNode;initial?:Partial<FluidPreferences>}){
 const[preferences,P]=useState<FluidPreferences>({...DEFAULTS,...initial}),[loaded,L]=useState(false),[error,E]=useState('');
 const pending=useRef<Partial<FluidPreferences>>({}),seq=useRef(0),working=useRef(false),alive=useRef(true);
 const flush=useCallback(async()=>{
  if(working.current)return;
  working.current=true;
  try{
   while(alive.current&&getProfile()===accountId&&Object.keys(pending.current).length){
    const changes=pending.current;pending.current={};const version=++seq.current;
    try{const result=await api('/ui/preferences','PATCH',changes);if(alive.current&&getProfile()===accountId&&seq.current===version){P({...DEFAULTS,...result,...pending.current});E('')}}
    catch(e:any){if(alive.current&&getProfile()===accountId){E(e.message);try{const current=await api('/ui/preferences');if(alive.current&&getProfile()===accountId)P({...DEFAULTS,...current,...pending.current})}catch{}}}
   }
  }finally{working.current=false}
 },[accountId]);
 const patch=useCallback((changes:Partial<FluidPreferences>)=>{
  if(!alive.current||getProfile()!==accountId)return;
  P(v=>({...v,...changes}));pending.current={...pending.current,...changes};void flush()
 },[accountId,flush]);
 useEffect(()=>{
  alive.current=true;const version=seq.current;
  api('/ui/preferences').then(result=>{if(alive.current&&getProfile()===accountId&&version===seq.current)P({...DEFAULTS,...result,...pending.current})}).catch(e=>{if(alive.current&&getProfile()===accountId)E(e.message)}).finally(()=>{if(alive.current&&getProfile()===accountId)L(true)});
  const remember=(e:Event)=>{const d=(e as CustomEvent).detail;if(d?.accountId===accountId&&typeof d.page==='string')patch({page:d.page})};
  window.addEventListener('wb-fluid-page',remember);return()=>{alive.current=false;pending.current={};window.removeEventListener('wb-fluid-page',remember)}
 },[accountId,patch]);
 return <FluidContext.Provider value={{preferences,patch,loaded,error}}>{children}</FluidContext.Provider>
}
/** Called on explicit user navigation, never on a restored initial page. */
export function rememberFluidPage(accountId:string,page:string){window.dispatchEvent(new CustomEvent('wb-fluid-page',{detail:{accountId,page}}))}
export function FluidRestore({allowed,restore,enabled=true}:{allowed:readonly string[];restore:(page:string)=>void;enabled?:boolean}){
 const {preferences,loaded}=useFluidPreferences(),done=useRef(false);
 useEffect(()=>{const explicit=()=>{done.current=true};window.addEventListener('wb-fluid-page',explicit);return()=>window.removeEventListener('wb-fluid-page',explicit)},[]);
 useEffect(()=>{if(!loaded||done.current)return;done.current=true;if(enabled&&allowed.includes(preferences.page))restore(preferences.page)},[loaded,enabled,allowed,preferences.page,restore]);
 return null
}

type NavItem=readonly [string,React.ComponentType<any>];
const GROUPS:[string,string,string[]][]=[
 ['home','Overview',['Headquarters','Statistics','Settings']],
 ['roster','Characters',['Recruit','Roster','Teams','Training','Mastery','Collection','Bestiary']],
 ['combat','Encounters',['Battle','Campaign','Arena','Dungeons','Raids','Tower','Rotating Challenges','Bounties','Training arena','Nemeses','Crisis Events']],
 ['world','World',['Settlement','Internal Work Orders','Scholarly Works','Compendium of Wisdom','Regional Events','Regional Campaign','Recurring Dreams','Dream Composer','Dream Journal','Agent Operations','The Network','Classified Archive','Colonies','Expeditions','Global Expeditions','Grand Performances','Museum','Discovery Journal']],
 ['progression','Progress & resources',['Rewards Center','Contracts','Factions','Black market','Inventory','Crafting','Cyberware']],
 ['workshop','Management',['Workshop']]
]
export function FluidNavigation({items,page,go}:{items:readonly NavItem[];page:string;go:(page:string)=>void}){
 const {preferences,patch,error}=useFluidPreferences(),ref=useRef<HTMLDivElement>(null);
 useEffect(()=>{const app=ref.current?.closest('.app');app?.classList.toggle('fluid-nav-collapsed',preferences.navCollapsed);return()=>app?.classList.remove('fluid-nav-collapsed')},[preferences.navCollapsed]);
 const listed=new Set(GROUPS.flatMap(g=>g[2]));
 const groups=[...GROUPS.map(([id,label,names])=>({id,label,items:names.flatMap(name=>items.filter(([n])=>n===name))})),{id:'other',label:'Other',items:items.filter(([n])=>!listed.has(n))}].filter(x=>x.items.length);
 return <><div className="fluid-nav-tools" ref={ref}><button type="button" className="secondary fluid-nav-toggle" aria-expanded={!preferences.navCollapsed} aria-controls="world-nav" title={tr(preferences.navCollapsed?'Expand navigation':'Collapse navigation')} aria-label={tr(preferences.navCollapsed?'Expand navigation':'Collapse navigation')} onClick={()=>patch({navCollapsed:!preferences.navCollapsed})}>{preferences.navCollapsed?<PanelLeftOpen size={19}/>:<PanelLeftClose size={19}/>}<span>{tr(preferences.navCollapsed?'Expand navigation':'Collapse navigation')}</span></button></div>
 <nav id="world-nav" aria-label={tr("World navigation")} className="fluid-navigation">{groups.map(group=>{
    const collapsed=!preferences.navCollapsed&&preferences.navGroups.includes(group.id);
    return <section className="fluid-nav-group" key={group.id}>
      {!preferences.navCollapsed&&<button type="button" className="fluid-group-toggle" aria-expanded={!collapsed} aria-controls={'nav-group-'+group.id} onClick={()=>{if(group.id==='other')return;patch({navGroups:preferences.navGroups.includes(group.id)?preferences.navGroups.filter(x=>x!==group.id):[...preferences.navGroups,group.id]})}}>{collapsed?<ChevronRight size={14}/>:<ChevronDown size={14}/>}<span>{tr(group.label)}</span></button>}
      {!collapsed&&<div id={'nav-group-'+group.id}>{group.items.map(([n,Icon])=><button key={n} type="button" title={tr(n)} aria-label={tr(n)} aria-current={page===n?'page':undefined} className={page===n?'active':''} onClick={()=>go(n)}><Icon size={18}/><span className="nav-label">{tr(n)}</span></button>)}</div>}
    </section>
 })}</nav>{error&&<small className="error fluid-pref-error" role="status">{tr("Preference could not be saved")}</small>}</>
}

export type SearchHit={category:string;id:string;title:string;detail:string;page:string;target:string};
type SearchGroup={category:string;results:SearchHit[];more:boolean};
const groupNames:Record<string,string>={characters:'Characters',equipment:'Equipment',abilities:'Abilities',classes:'Classes',factions:'Factions',custom_factions:'Custom families',species:'Species',missions:'Campaign missions',achievements:'Achievements',areas:'Game areas'};
export function GlobalSearch({go,allowed}:{go:(page:string,target?:SearchHit)=>void;allowed?:readonly string[]}){
 const[open,O]=useState(false),[query,Q]=useState(''),[groups,G]=useState<SearchGroup[]>([]),[loading,L]=useState(false),[error,E]=useState('');
 const dialog=useRef<HTMLDialogElement>(null),input=useRef<HTMLInputElement>(null),button=useRef<HTMLButtonElement>(null);
 const close=useCallback(()=>{O(false);Q('');G([]);E('');L(false);button.current?.focus()},[]);
 useEffect(()=>{const shortcut=(e:KeyboardEvent)=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();O(true)}};window.addEventListener('keydown',shortcut);return()=>window.removeEventListener('keydown',shortcut)},[]);
 useEffect(()=>{if(open){if(dialog.current&&!dialog.current.open)dialog.current.showModal();input.current?.focus()}else if(dialog.current?.open)dialog.current.close()},[open]);
 useEffect(()=>{
  if(!open||query.trim().length<2){G([]);L(false);return}
  let active=true;const controller=new AbortController(),owner=getProfile();L(true);E('');
  // Cancel both the debounce and actual request on new input/profile dialog close.
  const timer=window.setTimeout(async()=>{try{const response=await fetch('/api/search?'+new URLSearchParams({q:query,limit:'8'}),{headers:{'X-UD-Profile':owner},signal:controller.signal});
    if(!response.ok)throw Error(tr('Search unavailable'));
    const result=await response.json();if(active&&getProfile()===owner)G(result.groups??[])
   }catch(e:any){if(active&&e.name!=='AbortError'&&getProfile()===owner){E(e.message);G([])}}finally{if(active&&getProfile()===owner)L(false)}},250)
  return()=>{active=false;window.clearTimeout(timer);controller.abort()}
 },[query,open]);
 const shown=groups.map(g=>({...g,results:g.results.filter(r=>!allowed||allowed.includes(r.page))})).filter(g=>g.results.length);
 function choose(result:SearchHit){close();go(result.page,result)}
 return <><button ref={button} className="secondary fluid-search-button" type="button" aria-label={tr('Global search')} title={tr('Global search')+' (Ctrl+K)'} onClick={()=>O(true)}><Search size={18}/><span>{tr('Search')}</span><kbd>Ctrl K</kbd></button>
 <dialog ref={dialog} className="fluid-search-dialog" aria-label={tr('Global search')} onCancel={e=>{e.preventDefault();close()}} onClose={()=>{if(open)close()}}>
  <div className="row spread"><h2><Search size={20}/> {tr('Global search')}</h2><button className="secondary" type="button" aria-label={tr('Close')} onClick={close}><X size={20}/></button></div>
  <label>{tr('Search this profile')}<input ref={input} value={query} maxLength={100} onChange={e=>Q(e.target.value)} placeholder={tr('Names, abilities, equipment, missions…')}/></label>
  <div aria-live="polite" className="fluid-search-status">{error?<p role="alert" className="error">{error}</p>:query.trim().length<2?<small>{tr('Enter at least two characters')}</small>:loading?<small>{tr('Searching…')}</small>:!shown.length?<p>{tr('No matching results')}</p>:<small>{tr('Choose a result to open its view')}</small>}</div>
  <div className="fluid-search-results">{shown.map(g=><section key={g.category}><h3>{tr(groupNames[g.category]??g.category)}</h3>{g.results.map(r=><button type="button" key={r.id} className="secondary fluid-search-hit" onClick={()=>choose(r)}><div><b>{tr(r.title)}</b>{r.detail&&<small>{tr(r.detail)}</small>}</div><span className="badge">{tr(r.page)}</span><ChevronRight size={16}/></button>)}{g.more&&<small>{tr('Refine your search for more results')}</small>}</section>)}</div>
 </dialog></>
}
export function FluidPreferencesPanel(){
 const {preferences:p,patch,error}=useFluidPreferences();
 return <section className="panel fluid-preferences"><h2><SlidersHorizontal size={22}/> {tr('Display options')}</h2><p>{tr('These presentation choices belong to this profile and do not change game rules.')}</p>
 <div className="form-grid">
  <label>{tr('Character cards')}<select value={p.rosterView} onChange={e=>patch({rosterView:e.target.value as FluidPreferences['rosterView']})}>{[['small','Small cards'],['medium','Medium cards'],['large','Large cards'],['compact','Compact view'],['list','List view']].map(([id,name])=><option key={id} value={id}>{tr(name)}</option>)}</select></label>
  <label><span><input type="checkbox" checked={p.rosterDetails} onChange={e=>patch({rosterDetails:e.target.checked})}/> {tr('Show additional character information')}</span></label>
  <label>{tr('Inventory display')}<select value={p.inventoryView} onChange={e=>patch({inventoryView:e.target.value as FluidPreferences['inventoryView']})}>{[['compact','Compact cards'],['detailed','Detailed cards'],['list','List view']].map(([id,name])=><option key={id} value={id}>{tr(name)}</option>)}</select></label>
  <label>{tr('Information density')}<select value={p.inventoryDensity} onChange={e=>patch({inventoryDensity:e.target.value as FluidPreferences['inventoryDensity']})}><option value="comfortable">{tr('Comfortable')}</option><option value="dense">{tr('Dense')}</option></select></label>
  <label>{tr('Animation speed')}<select value={p.animationSpeed} onChange={e=>patch({animationSpeed:Number(e.target.value) as FluidPreferences['animationSpeed']})}>{[.5,1,2,3,5].map(x=><option key={x} value={x}>{x}×</option>)}</select></label>
  <label>{tr('Battle report')}<select value={p.battleReport} onChange={e=>patch({battleReport:e.target.value as FluidPreferences['battleReport']})}><option value="compact">{tr('Compact report')}</option><option value="detailed">{tr('Detailed report')}</option></select></label>
  <label><span><input type="checkbox" checked={p.battleEffects} onChange={e=>patch({battleEffects:e.target.checked})}/> {tr('Battle effects')}</span></label>
  <label><span><input type="checkbox" checked={p.battleLog} onChange={e=>patch({battleLog:e.target.checked})}/> {tr('Show combat log')}</span></label>
 </div>{error&&<p role="alert" className="error">{error}</p>}</section>
}
