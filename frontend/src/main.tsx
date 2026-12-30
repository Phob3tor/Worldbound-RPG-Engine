import {CraftingPage} from "./Crafting";
import {ModuleSelector,ModuleOverview,type ModuleCatalog} from "./ModuleSelection";
import {setModule,setModuleContent,safeAsset} from "./moduleConfig";
import {HeaderAvatar} from "./ProfileAvatar";
import {CollectionGallery} from "./CollectionGallery";
import {NotificationCenter} from "./NotificationCenter";
import {ChallengesPage} from "./Challenges";
import {FactionsPage} from "./Factions";
import {MarketPage} from "./Market";
import {BountiesPage} from "./Bounties";
import {AssetProvider,AssetIcon} from "./AssetIcon";
import {MasteryPage} from "./Mastery";
import {TowerPage} from './Tower';
import {ContractsPage} from './Contracts';
import {ExpeditionsPage} from './Expeditions';
import {GameModeContext} from "./GameMode";
import {GearPage} from './Gear';
import {BossesPage} from './Bosses';
import {RaidsPage} from './Raids';
import {t as tr,abilityName,setLanguage} from './i18n';
import React,{useEffect,useState,useRef} from 'react';import{createRoot}from'react-dom/client';
import{api,setProfile}from'./api';import './style.css';import{SettingsPage,RecruitPage}from'./Generation';import{RosterPage}from'./Roster';import{TeamsPage,BattlePage,CampaignPage}from'./Battle';import{InventoryPage,EntriesPage,WorkshopGame}from'./Management';import{StatisticsPage,ContentBackups}from'./Extras';import{Shield,Lock,User,LogOut,Skull,Users,Swords,ChartNoAxesCombined,Settings,Building2,Package,BookOpen,Wrench,Target,UserPlus}from'lucide-react';
const nav=[['Headquarters',Building2],['Recruit',UserPlus],['Roster',Users],['Teams',Shield],['Battle',Swords],['Campaign',BookOpen],['Arena',Target],['Dungeons',Skull],['Raids',Swords],['Tower',Building2],['Expeditions',Target],['Contracts',BookOpen],['Factions',Skull],['Black market',Package],['Bounties',Target],['Rotating Challenges',Target],['Training arena',Shield],['Inventory',Package],['Crafting',Wrench],['Collection',BookOpen],['Training',Target],['Mastery',Target],['Statistics',ChartNoAxesCombined],['Workshop',Wrench],['Settings',Settings]] as const;
const optionalNav:Record<string,string[]>={Campaign:['campaign'],Arena:['arena'],Dungeons:['dungeons'],Raids:['raids'],Tower:['tower'],Expeditions:['expeditions'],Contracts:['contracts','achievements'],Factions:['reputation'], 'Black market':['shops'],Bounties:['bounties'],'Rotating Challenges':['daily_boss','weekly_trial'],Mastery:['mastery'],Crafting:['crafting']};
const hasFeature=(m:any,n:string)=>{const requirements=optionalNav[n];return !requirements||!Array.isArray(m?.mechanics)||requirements.some(x=>m.mechanics.includes(x))};
function InventoryHub({refresh,initialCharacter}:{refresh:()=>void,initialCharacter?:string}){
 const[tab,Tab]=useState('loot');
 return <div className="grid"><div className="row tabs"><button className={tab==='loot'?'':'secondary'} onClick={()=>Tab('loot')}>{tr('Loot & gear')}</button><button className={tab==='shop'?'':'secondary'} onClick={()=>Tab('shop')}>{tr('Quartermaster')}</button></div>{tab==='loot'?<GearPage refresh={refresh} initialCharacter={initialCharacter}/>:<InventoryPage refresh={refresh}/>}</div>
}
function FactionsHub({content,refresh}:{content:any,refresh:()=>void}){
 const[tab,Tab]=useState("reputation");
 return <div className="grid"><div className="row tabs"><button className={tab==="reputation"?"":"secondary"} onClick={()=>Tab("reputation")}>{tr("Faction reputation")}</button><button className={tab==="families"?"":"secondary"} onClick={()=>Tab("families")}>{tr("Custom families")}</button></div>{tab==="reputation"?<FactionsPage refresh={refresh}/>:<EntriesPage kind="faction" content={content} refresh={refresh}/>}</div>
}
function App(){
 const[a,setA]=useState<any>(null),[checking,setChecking]=useState(true),[reg,setReg]=useState(false),[gameMode,GameMode]=useState('progression'),[username,U]=useState(''),[password,P]=useState(''),[key,K]=useState(''),[error,E]=useState(''),[page,Page]=useState('Headquarters'),[content,Content]=useState<any>(null);
 const activeId=useRef('');
 const[catalog,Catalog]=useState<ModuleCatalog|null>(null),[moduleId,ModuleID]=useState(''),[avatarAfter,AvatarAfter]=useState(false),[moduleError,ModuleError]=useState('');
 const[loginLanguage,LoginLanguage]=useState(localStorage.getItem('ud-language')||'en');
 useEffect(()=>{api('/modules').then((x:ModuleCatalog)=>{Catalog(x);ModuleID(old=>old||(x.modules.find(m=>m.id===x.default_module&&m.valid!==false)??x.modules.find(m=>m.valid!==false))?.id||'')}).catch(e=>ModuleError(e.message))},[]);
 const[gearCharacter,GearCharacter]=useState('');
 const[loginReady,LoginReady]=useState(false);
 useEffect(()=>{if(!a){LoginReady(false);return}let mounted=true;const check=()=>api('/contracts/login').then(x=>{if(mounted)LoginReady(x.claimable)}).catch(()=>{});check();const timer=setInterval(check,60000);return()=>{mounted=false;clearInterval(timer)}},[a?.id,a?.points,a?.training]);
 function auth(x:any){activeId.current=x.id;setProfile(x.id);setModule(x.module??null);setLanguage(x.settings.language||"en");LoginLanguage(x.settings.language||"en");setA(x)}
 const refresh=()=>api('/auth/me').then(x=>{if(activeId.current===x.id)auth(x)}).catch(()=>{});
 useEffect(()=>{let mounted=true;if(a)api('/content').then(x=>{if(mounted){Content(x);setModuleContent(x)}}).catch(()=>{});return()=>{mounted=false}},[a?.id]);
 useEffect(()=>{api('/auth/me').then(auth).catch(()=>api('/auth/status').then(x=>setReg(x.first))).finally(()=>setChecking(false))},[]);
 async function login(e:React.FormEvent){e.preventDefault();E('');try{auth(await api('/auth/'+(reg?'register':'login'),'POST',{username,password,setup_key:key,...(reg?{game_mode:gameMode,module_id:moduleId,language:loginLanguage}:{})}));P('');setReg(false);Page(reg&&avatarAfter?'Settings':'Headquarters')}catch(e:any){E(e.message)}}
 if(checking)return <div className="loading">WORLDBOUND / connecting…</div>;
 if(!a)return <main className={'login engine-login '+(reg?'registering':'')}>
 <div className="login-art"><span>{tr("YOUR WORLD. YOUR STORY.")}</span><div className="engine-wordmark"><Shield size={40}/><span>WORLD ENGINE / LOCAL</span></div><h1>WORLDBOUND<i>RPG ENGINE</i></h1><p>{tr("Build your roster. Shape your legacy.")}</p><p className="muted">{tr("Choose a world. Discover its own factions, stories and challenges.")}</p></div>
 <div className="login-form-wrap"><form onSubmit={login}><Shield size={34}/><h2>{tr(reg?'Create profile':'Sign in')}</h2>
 <label><User size={16}/>{tr("Username")}<input autoComplete="username" value={username} onChange={e=>U(e.target.value)} required minLength={3}/></label>
 <label><Lock size={16}/>{tr("Password")}<input type="password" autoComplete={reg?'new-password':'current-password'} value={password} onChange={e=>P(e.target.value)} required minLength={8}/></label>
 {reg&&<><ModuleSelector catalog={catalog} value={moduleId} onChange={ModuleID}/>{moduleError&&<p className="error">{moduleError}</p>}
 <label>{tr("Game mode")}<select value={gameMode} onChange={e=>GameMode(e.target.value)}><option value="progression">{tr("Progression (earn tokens)")}</option><option value="sandbox">{tr("Sandbox (unlimited recruitment)")}</option></select></label>
 <p className="muted">{tr(gameMode==='progression'?'Start with 10 Standard tokens. Win battles to earn more.':'Unlimited free draws and the full character editor.')}</p>
 <small>{tr("Mode is permanent for this profile. You can create a separate profile for the other mode.")}</small>
 <label><span><input type="checkbox" checked={avatarAfter} onChange={e=>AvatarAfter(e.target.checked)}/> {tr("Set up my profile picture after registration")}</span></label>
 <label>{tr("Setup key (if configured)") }<input value={key} onChange={e=>K(e.target.value)}/></label></>}
 <button disabled={reg&&(!moduleId||!catalog?.modules.some(m=>m.id===moduleId&&m.valid!==false))}>{tr(reg?'Create account':'Sign in')}</button>{error&&<p className="error">{error}</p>}
 <button type="button" className="secondary" onClick={()=>setReg(!reg)}>{tr(reg?'Already have an account?':'Create an account')}</button>
 <label>{tr("Interface language")}<select value={loginLanguage} onChange={e=>{LoginLanguage(e.target.value);setLanguage(e.target.value)}}>{[['en','English'],['de','Deutsch'],['fr','Français'],['es','Español'],['it','Italiano']].map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></label>
 </form>{!reg&&<details className="login-modules"><summary>{tr("Installed game modules")}</summary><ModuleOverview/></details>}</div></main>;
 const moduleName=a.module?.name??'Worldbound RPG Engine',moduleLogo=safeAsset(a.module?.logo),brandWords=moduleName.split(" "),brandMain=brandWords.length>1?brandWords.slice(0,-1).join(" "):moduleName,brandSub=brandWords.length>1?brandWords[brandWords.length-1]:'RPG';
 if(a.module&&a.module.valid===false)return <main className="module-unavailable panel"><h1>{tr("Game world unavailable")}</h1><p>{moduleName} · {a.module_id}</p><p>{tr("The module required by this account is missing or invalid. Your saved game remains unchanged. Restore the module and restart the game.")}</p>{a.module.errors?.map((e:string)=><p key={e} className="error">{e}</p>)}<ModuleOverview activeId={a.module_id}/><button onClick={async()=>{await api('/auth/logout','POST');activeId.current='';setA(null);setProfile('');setModule(null)}}>{tr("Sign out")}</button></main>;
 return <AssetProvider key={a.id} accountId={a.id}><GameModeContext.Provider value={a.game_mode||"sandbox"}><div className="app"><aside><div className="brand">{moduleLogo?<img className="module-brand-logo" src={moduleLogo} alt=""/>:<Skull size={32}/>}<div className="module-brand-name">{brandMain.toUpperCase()}<small>{brandSub.toUpperCase()}</small></div></div><nav>{nav.filter(([n])=>hasFeature(a.module,n)).map(([n,Icon])=><button key={n} title={tr(n)} aria-label={tr(n)} aria-current={page===n?"page":undefined} className={page===n?'active':''} onClick={()=>{GearCharacter('');Page(n)}}><Icon size={18}/><span className="nav-label">{tr(n)}</span></button>)}</nav><button title={tr("Sign out")} aria-label={tr("Sign out")} onClick={async()=>{await api('/auth/logout','POST');activeId.current='';setA(null);setProfile('');setModule(null);setModuleContent(null);Content(null);GearCharacter('');Page('Headquarters');setReg(false);GameMode('progression');E('')}}><LogOut size={18}/> {tr("Sign out")}</button></aside><div className="workspace"><header><span>{tr("WORLD")} / {tr(page).toUpperCase()}</span><div><NotificationCenter accountId={a.id} go={Page}/>{loginReady&&<button className="secondary daily-header" onClick={()=>Page("Contracts")} title={tr("Daily login reward available")}>🎁 {tr("Daily reward")}</button>} <span className="badge">{tr(a.game_mode==="progression"?"Progression":"Sandbox")}</span> {a.game_mode==="progression"&&<span className="badge"><AssetIcon assetKey="token:standard" fallback="✦" size={18}/>{Object.values(a.recruit_tokens??{}).reduce((sum:number,n:any)=>sum+Number(n),0)} {tr("tokens")}</span>} <AssetIcon assetKey="currency:promotion" fallback="◆" size={18}/> {a.points} {tr("PP")}　 <AssetIcon assetKey="currency:training" fallback="⚡" size={18}/> {a.training} {tr("TP")}　 <HeaderAvatar account={a} open={()=>Page("Settings")}/></div></header><main><div className="eyebrow">{tr("PERSONAL NETWORK // OFFLINE")}</div><h1>{tr(page)}</h1>{page==="Settings"?<SettingsPage account={a} refresh={refresh}/>:page==="Recruit"?<RecruitPage account={a} refresh={refresh}/>:page==="Headquarters"||page==="Statistics"?<StatisticsPage account={a} refresh={refresh} home={page==="Headquarters"} go={Page}/>:page==="Teams"?<TeamsPage/>:page==="Collection"?<CollectionGallery/>:page==="Crafting"?<CraftingPage refresh={refresh}/>:page==="Inventory"?<InventoryHub key={gearCharacter} refresh={refresh} initialCharacter={gearCharacter}/>:page==="Factions"&&content?<FactionsHub content={content} refresh={refresh}/>:page==="Workshop"&&content?<WorkshopGame content={content} refresh={refresh} wallet={a} backup={<ContentBackups account={a} refresh={refresh} refreshContent={()=>api("/content").then(x=>{Content(x);setModuleContent(x)})}/>}/>:page==="Campaign"?<CampaignPage refresh={refresh}/>:page==="Dungeons"?<BossesPage refresh={refresh}/>:page==="Raids"?<RaidsPage refresh={refresh}/>:page==="Expeditions"?<ExpeditionsPage refresh={refresh}/>:page==="Tower"?<TowerPage refresh={refresh}/>:page==="Contracts"?<ContractsPage refresh={refresh}/>:page==="Mastery"?<MasteryPage/>:page==="Black market"?<MarketPage refresh={refresh}/>:page==="Bounties"?<BountiesPage refresh={refresh}/>:page==="Rotating Challenges"?<ChallengesPage refresh={refresh}/>:page==="Training arena"?<BattlePage key={page} defaultMode="training" refresh={refresh}/>:page==="Battle"||page==="Arena"?<BattlePage key={page} defaultMode={page==="Arena"?"arena":"roster"} refresh={refresh}/>:(page==="Roster"||page==="Training")&&content?<RosterPage content={content} refresh={refresh} wallet={a} training={page==="Training"} openGear={id=>{GearCharacter(id);Page("Inventory")}}/>:<div className="panel"><h2>{moduleName}</h2><p>{tr("Loading…")}</p></div>}</main></div></div></GameModeContext.Provider></AssetProvider>
}
createRoot(document.getElementById('root')!).render(<App/>);
