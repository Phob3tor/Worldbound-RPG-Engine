/** A local per-account presentation preference; never affects game/profile data. */
function key(module:string,profile:string){return 'wb-crt:'+module+':'+profile}
export function readBroadcastDisplay(module?:string,profile?:string){
 if(!module||!profile)return false;
 try{return localStorage.getItem(key(module,profile))==='on'}catch{return false}
}
export function applyBroadcastDisplay(module?:string,profile?:string,available=false){
 if(available&&readBroadcastDisplay(module,profile))document.documentElement.dataset.crtBezel='on';
 else delete document.documentElement.dataset.crtBezel;
}
export function saveBroadcastDisplay(module:string,profile:string,enabled:boolean){
 try{localStorage.setItem(key(module,profile),enabled?'on':'off')}catch{}
 if(enabled)document.documentElement.dataset.crtBezel='on';
 else delete document.documentElement.dataset.crtBezel;
}
