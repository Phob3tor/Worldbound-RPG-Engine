import {SafeMediaImage} from './SafeMediaImage';
import React,{createContext,useContext,useEffect,useState} from 'react';
import {api} from './api';
import {safeAsset} from './moduleConfig';
import './AssetIcons.css';

export type AssetMap=Record<string,string>;
const EMPTY:AssetMap={};
const AssetContext=createContext<AssetMap>(EMPTY);
const BundledContext=createContext<AssetMap>(EMPTY);
const DescriptionContext=createContext<AssetMap>(EMPTY);

export function AssetProvider({accountId,children}:{accountId?:string|null,children:React.ReactNode}){
 const [state,Set]=useState<{accountId:string|null,assets:AssetMap,bundled:AssetMap,descriptions:AssetMap}>({accountId:null,assets:EMPTY,bundled:EMPTY,descriptions:EMPTY});
 useEffect(()=>{
  let active=true,inflight=false;
  if(!accountId){Set({accountId:null,assets:EMPTY,bundled:EMPTY,descriptions:EMPTY});return}
  Set({accountId,assets:EMPTY,bundled:EMPTY,descriptions:EMPTY});
  const load=async()=>{
   if(inflight||document.visibilityState==='hidden')return;inflight=true;
   try{
    const r=await api('/mission-backgrounds/map');
    if(active)Set(old=>old.accountId===accountId&&JSON.stringify(old.assets)===JSON.stringify(r.assets??{})&&JSON.stringify(old.bundled)===JSON.stringify(r.shared??{})&&JSON.stringify(old.descriptions)===JSON.stringify(r.descriptions??{})?old:{accountId,assets:r.assets??EMPTY,bundled:r.shared??EMPTY,descriptions:r.descriptions??EMPTY});
   }catch{/* No generated assets is a valid fallback; keep last good owner-local map. */}finally{inflight=false}
  };
  load();const timer=window.setInterval(load,5000);document.addEventListener('visibilitychange',load);
  return()=>{active=false;window.clearInterval(timer);document.removeEventListener('visibilitychange',load)};
 },[accountId]);
 // A profile switch must not leak the prior profile's asset identifiers
 // even during the render before its effect runs.
 return <AssetContext.Provider value={state.accountId===accountId?state.assets:EMPTY}><BundledContext.Provider value={state.accountId===accountId?state.bundled:EMPTY}><DescriptionContext.Provider value={state.accountId===accountId?state.descriptions:EMPTY}>{children}</DescriptionContext.Provider></BundledContext.Provider></AssetContext.Provider>
}
export const useAssetMap=()=>useContext(AssetContext);
export const useAssetDescriptions=()=>useContext(DescriptionContext);

type Props={assetKey:string,mediaId?:string|null,fallback?:React.ReactNode,size?:number,title?:string,alt?:string,className?:string};
export function AssetIcon({assetKey,mediaId,fallback=null,size=24,title,alt='',className=''}:Props){
 const assets=useAssetMap(),bundled=useContext(BundledContext),id=mediaId||assets[assetKey],src=id?'/api/media/'+encodeURIComponent(id)+'?thumb=true':safeAsset(bundled[assetKey]);
 if(!src)return fallback==null?null:<span className={'asset-icon-fallback '+className} title={title}>{fallback}</span>;
 return <SafeMediaImage fallback={fallback==null?null:<span className={'asset-icon-fallback '+className} title={title}>{fallback}</span>} className={'asset-icon '+className} data-asset-key={assetKey} src={src} width={size} height={size} style={{width:size,height:size}} alt={alt} title={title} loading="lazy"/>;
}
