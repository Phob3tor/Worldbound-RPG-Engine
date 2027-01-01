import React,{useEffect,useState} from 'react';
import {Package,Shield,Wrench} from 'lucide-react';
import {api,getProfile} from './api';
import {t as tr} from './i18n';
import {SafeMediaImage} from './SafeMediaImage';
import './EquipmentThumb.css';

type Result={id:string|null,owner:string,image:string|null};
type Callback=(image:string|null)=>void;
let owner='',timer:number|undefined;
const pending=new Map<string,Callback[]>();
function requestImage(account:string,id:string,callback:Callback){
 if(owner!==account){pending.clear();owner=account;if(timer!==undefined)window.clearTimeout(timer);timer=undefined}
 const listeners=pending.get(id)??[];listeners.push(callback);pending.set(id,listeners);
 if(timer!==undefined)return;
 timer=window.setTimeout(async()=>{
  timer=undefined;const batch=new Map(pending);pending.clear();
  const ids=[...batch.keys()];
  for(let i=0;i<ids.length;i+=100){
   const keys=ids.slice(i,i+100);
   try{const response=await api('/gear/media?ids='+encodeURIComponent(keys.join(',')));
    if(getProfile()===account)for(const key of keys)for(const cb of batch.get(key)??[])cb(response.images?.[key]??null)
   }catch{/* retain the last good image on a transient connection failure */}
  }
 },20)
}
export function EquipmentThumb({item,slot}:{item:any,slot:string}){
 const id=item?.generated===true?item.id:null,account=getProfile();
 const [result,R]=useState<Result>({id:null,owner:'',image:null});
 useEffect(()=>{let active=true;R({id,owner:account,image:null});if(!id)return;
  const load=()=>{if(document.visibilityState==='hidden')return;requestImage(account,id,image=>{if(active)R(old=>old.id===id&&old.owner===account&&old.image===image?old:{id,owner:account,image})})};
  load();const timer=window.setInterval(load,10000);document.addEventListener('visibilitychange',load);
  return()=>{active=false;window.clearInterval(timer);document.removeEventListener('visibilitychange',load)}
 },[id,account]);
 const image=result.id===id&&result.owner===account?result.image:null;
 const fallback=<div className="gear-equipped-thumb-placeholder" title={item?.name||tr('Empty')}>{slot==='armor'?<Shield size={23}/>:slot==='tool'?<Wrench size={23}/>:<Package size={23}/>}</div>;
 return <SafeMediaImage className="gear-equipped-thumb" data-equipped-gear-id={id} src={image?'/api/media/'+encodeURIComponent(image)+'?thumb=true':undefined} alt={item?.name||tr(slot)} fallback={fallback}/>;
}
