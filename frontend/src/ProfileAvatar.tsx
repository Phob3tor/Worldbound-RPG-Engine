import {useEffect,useState} from 'react';
import {User,Image,RefreshCw,Sparkles} from 'lucide-react';
import {api} from './api';
import {t as tr} from './i18n';
import './ProfileAvatar.css';

type AvatarState={avatar:string|null,subject?:string,job:null|{id:string,status:string,step:string,error:string|null,subject:string,applied:boolean|null}};
const src=(id:string)=>'/api/media/'+id+'?thumb=true';

function useAvatar(initial:string|null,accountId:string,interval=1800){
 const [state,State]=useState<AvatarState>({avatar:initial,job:null}),[error,Error]=useState('');
 const load=()=>api('/profile/avatar').then((x:AvatarState)=>{State(x);Error('')}).catch(e=>Error(e.message));
 useEffect(()=>{
  let stopped=false;const tick=()=>api('/profile/avatar').then((x:AvatarState)=>{if(!stopped){State(x);Error('')}}).catch(e=>{if(!stopped)Error(e.message)});
  tick();const timer=setInterval(tick,interval);return()=>{stopped=true;clearInterval(timer)};
 },[accountId,interval]);
 return {state,State,error,load};
}

export function HeaderAvatar({account,open}:{account:any,open:()=>void}){
 const {state}=useAvatar(account.settings.avatar??null,account.id,3000);
 return <button type="button" className="header-account" onClick={open} title={tr("Profile picture")} aria-label={tr("Profile picture")+": "+account.display}>
  {state.avatar?<img data-testid="header-profile-avatar" className="header-avatar" src={src(state.avatar)} alt={tr("Profile picture")}/>:<span className="header-avatar-placeholder"><User size={19}/></span>}
  <b>{account.display}</b>
 </button>;
}

export function ProfileAvatarPanel({account,save,refresh}:{account:any,save:()=>Promise<any>,refresh:()=>void}){
 const {state,State,error,load}=useAvatar(account.settings.avatar??null,account.id);
 const [defaultSubject,DefaultSubject]=useState('');useEffect(()=>{api('/profile/avatar/default').then(x=>DefaultSubject(x.subject??'')).catch(()=>{})},[account.id]);
 const [prompt,Prompt]=useState(''),[busy,Busy]=useState(false),[actionError,ActionError]=useState('');
 const running=state.job?.status==='running'||state.job?.status==='queued';
 useEffect(()=>{if(state.avatar&&state.avatar!==account.settings.avatar)refresh()},[state.avatar,account.settings.avatar]);
 const action=async(fn:()=>Promise<AvatarState>)=>{
  Busy(true);ActionError('');try{State(await fn());await Promise.resolve(refresh())}catch(e:any){ActionError(e.message)}finally{Busy(false)}
 };
 const upload=(file:File)=>{
  const fd=new FormData();fd.append('file',file);
  return action(async()=>{const r=await api('/media','POST',fd);await api('/settings','PATCH',{avatar:r.id});return api('/profile/avatar')});
 };
 return <section className="panel profile-avatar-panel" data-testid="profile-avatar-panel">
  <div className="row spread"><h2><User size={20}/> {tr("Profile picture")}</h2><button className="secondary" title={tr("Refresh")} onClick={load}><RefreshCw size={16}/></button></div>
  <div className="profile-avatar-content">
   <div className="profile-avatar-preview">{state.avatar?<img src={src(state.avatar)} alt={tr("Profile picture")} data-testid="profile-avatar-preview"/>:<User size={54}/>}</div>
   <div className="profile-avatar-controls"><p className="muted">{tr("Generate your own avatar with the current local ComfyUI portrait workflow. No tokens or resources are spent.")}</p>
    <label>{tr("Avatar appearance (optional)")}<textarea rows={3} maxLength={1000} value={prompt} onChange={e=>Prompt(e.target.value)} placeholder={defaultSubject||state.subject||tr("e.g. elegant noir woman with silver hair and a black coat")}/></label>
    <div className="row"><button disabled={busy||running} onClick={()=>action(async()=>{await save();return api('/profile/avatar','POST',{prompt})})}><Sparkles size={16}/> {tr(state.avatar?"Regenerate profile picture":"Generate profile picture")}</button>
    {state.job?.status==='queued'&&<button className="secondary" disabled={busy} onClick={()=>action(()=>api('/profile/avatar/cancel','POST'))}>{tr("Cancel")}</button>}</div>
    <label><Image size={16}/> {tr("Upload profile picture")}<input type="file" accept="image/png,image/jpeg,image/webp" disabled={busy||running} onChange={e=>{const f=e.target.files?.[0];if(f)upload(f);e.target.value=''}}/></label>
   </div>
  </div>
  {running&&<p role="status" className="gold">{tr("Profile picture generation")}: {tr(state.job?.status??'queued')} · {state.job?.step}</p>}
  {state.job?.status==='complete'&&state.job.applied===false&&<p className="muted">{tr("Generated image was not applied because your profile picture changed meanwhile.")}</p>}
  {(actionError||error||state.job?.error)&&<p className="error">{actionError||error||state.job?.error}</p>}
 </section>;
}
