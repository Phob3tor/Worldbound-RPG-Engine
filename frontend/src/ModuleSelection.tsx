import React,{useEffect,useState} from 'react';
import {AlertTriangle,CheckCircle2,Layers,Shield,RefreshCw} from 'lucide-react';
import {api} from './api';
import {useAssetMap} from './AssetIcon';
import {safeAsset,moduleTranslationFor,type ModuleInfo} from './moduleConfig';
import {t as tr,getLanguage} from './i18n';
import './ModuleTheme.css';

export type ModuleCatalog={modules:ModuleInfo[],engine_version:string,default_module?:string};
const localized=(m:ModuleInfo,key:string)=>moduleTranslationFor(m,key,getLanguage())??tr(key);
const counts=(m:ModuleInfo)=>{
 const c=m.counts??{};
 return [[c.classes,'Classes'],[c.factions,'Factions'],[c.abilities,'Abilities'],[c.missions??c.campaign_missions,'Missions']].filter(([n])=>typeof n==='number');
};
function mechanics(m:ModuleInfo):string[]{
 if(Array.isArray(m.mechanics))return m.mechanics.filter(x=>typeof x==='string');
 return Object.entries(m.mechanics??{}).filter(([,v])=>v===true).map(([k])=>k.replaceAll('_',' '));
}
function ModuleVisual({module:m,active=false,publicPreview}:{module:ModuleInfo,active?:boolean,publicPreview?:string}){
 const assets=useAssetMap(),cover=active?assets['module-cover:cover']:undefined;
 const logo=safeAsset(m.logo),fallback=safeAsset(m.preview),preview=cover?'/api/media/'+encodeURIComponent(cover)+'?thumb=true':safeAsset(publicPreview)??safeAsset(m.preview);
 return <div className="module-card-visual" style={preview?{backgroundImage:'linear-gradient(180deg,transparent 30%,#100e16ec),url("'+preview+'")'+(fallback&&fallback!==preview?',url("'+fallback+'")':'')}:{}}>
  {logo?<img src={logo} alt="" className="module-card-logo"/>:<Layers size={38}/>}
  <div><small>{localized(m,m.genre??'RPG')}</small><strong>{m.name}</strong></div>
 </div>;
}
export function ModuleSelector({catalog,value,onChange,previews={}}:{catalog:ModuleCatalog|null,value:string,onChange:(id:string)=>void,previews?:Record<string,string>}){
 return <fieldset className="module-selector"><legend>{tr("Choose your game world")}</legend>
 {!catalog?<p className="muted">{tr("Loading installed modules…")}</p>:catalog.modules.length===0?<p className="error">{tr("No modules are available. Install a valid module and restart the game.")}</p>:<div className="module-card-grid">
 {catalog.modules.map(m=><label key={m.id} className={'module-option '+(m.id===value?'selected':'')+(m.valid===false?' disabled':'')}>
 <input type="radio" name="module_id" value={m.id} checked={value===m.id} disabled={m.valid===false} onChange={()=>onChange(m.id)} required/>
 <ModuleVisual module={m} publicPreview={previews[m.id]}/><div className="module-card-body">
 <div className="row spread"><span className="badge">v{m.version}</span>{m.valid===false?<span className="module-invalid"><AlertTriangle size={14}/> {tr("Invalid module")}</span>:m.id===value?<span className="module-selected"><CheckCircle2 size={16}/> {tr("Selected")}</span>:null}</div>
 <p>{localized(m,m.description??"")}</p><small>{counts(m).map(([n,k])=>String(n)+' '+localized(m,String(k))).join(' · ')}</small>
 {mechanics(m).length>0&&<div className="module-mechanics">{mechanics(m).slice(0,5).map(k=><span key={k} className="badge">{tr(k)}</span>)}</div>}
 {m.valid===false&&m.errors?.length? <span className="error">{m.errors.join(' · ')}</span>:null}
 </div></label>)}</div>}
 <small>{tr("Your account is permanently bound to one module. Create a separate account to explore another world.")}</small>
 </fieldset>
}
export function ModuleOverview({activeId,previews={}}:{activeId?:string,previews?:Record<string,string>}){
 const [catalog,C]=useState<ModuleCatalog|null>(null),[error,E]=useState('');
 const load=()=>api('/modules').then(C).catch(e=>E(e.message));
 useEffect(()=>{load()},[]);
 return <section className="panel module-overview" data-testid="module-overview"><div className="row spread"><h2><Layers size={20}/> {tr("Installed game modules")}</h2><button className="secondary" onClick={load}><RefreshCw size={15}/> {tr("Refresh")}</button></div>
 <p>{tr("Modules are discovered from the local module directory. Install or update content files there, then restart the engine. Existing profiles retain their original world.")}</p>
 {catalog&&<><span className="badge">Worldbound RPG Engine v{catalog.engine_version}</span>
 <div className="grid module-overview-grid">{catalog.modules.map(m=><article key={m.id} className="module-overview-card">
 <ModuleVisual module={m} active={m.id===activeId} publicPreview={previews[m.id]}/><div className="module-card-body"><div className="row"><span className="badge">v{m.version}</span><span className={'badge '+(m.valid===false?'module-invalid':'module-selected')}>{tr(m.valid===false?'Invalid module':'Available')}</span>{m.id===activeId&&<span className="badge"><Shield size={14}/> {tr("Current profile world")}</span>}</div>
 <p>{localized(m,m.long_description??m.description??"")}</p><dl className="module-details"><dt>{tr("Module ID")}</dt><dd>{m.id}</dd><dt>{tr("Author")}</dt><dd>{m.author??'—'}</dd><dt>{tr("Engine compatibility")}</dt><dd>{Array.isArray(m.engine_versions)?m.engine_versions.join(', '):m.engine_versions??'—'}</dd><dt>{tr("Languages")}</dt><dd>{m.languages?.join(', ').toUpperCase()??'—'}</dd>{m.license&&<><dt>{tr("License")}</dt><dd>{m.license}</dd></>}{counts(m).map(([n,k])=><React.Fragment key={String(k)}><dt>{localized(m,String(k))}</dt><dd>{n}</dd></React.Fragment>)}<dt>{tr("Assets")}</dt><dd>{m.counts?.assets??(typeof m.assets==='number'?m.assets:'—')}</dd></dl>
 {!!mechanics(m).length&&<div className="module-mechanics">{mechanics(m).map(x=><span className="badge" key={x}>{tr(x)}</span>)}</div>}
 {!!m.errors?.length&&<div className="error"><strong>{tr("Validation errors")}</strong><ul>{m.errors.map((e,i)=><li key={i}>{String(e)}</li>)}</ul></div>}
 </div></article>)}</div></>}
 {error&&<p className="error">{error}</p>}
 </section>;
}
