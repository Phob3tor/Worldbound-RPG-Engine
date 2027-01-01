let profile='';
let epoch=0;
const pending=new Map<string,Promise<any>>();
function invalidate(){epoch++;pending.clear()}
export function setProfile(id:string){if(profile!==id){profile=id;invalidate()}}
export function getProfile(){return profile}

/** Join only identical outstanding reads in the same profile/epoch. This is
 * not a response cache: completed results are never retained. A write starts
 * and ends a new epoch, so post-write reads cannot join older in-flight reads. */
export function api(path:string, method='GET', body?:unknown):Promise<any>{
 const verb=method.toUpperCase();
 const owner=profile;
 const read=verb==='GET'&&body===undefined;
 if(!read)invalidate();
 const key=owner+'\u0000'+epoch+'\u0000'+path;
 if(read){const prior=pending.get(key);if(prior)return prior}
 const headers:Record<string,string>={'X-UD-Profile':owner};
 if(body!==undefined && !(body instanceof FormData))headers['Content-Type']='application/json';
 const task=(async()=>{
   let r:Response;
   try{r=await fetch('/api'+path,{method:verb,headers,body:body===undefined?undefined:body instanceof FormData?body:JSON.stringify(body)})}
   catch(e){if(e instanceof DOMException&&e.name==='AbortError')throw e;throw Error('Worldbound could not be reached. Check the connection and try again.')}
   if(!r.ok){let msg:string=r.statusText||'Request failed';try {const x=await r.json();msg=typeof x.detail==='string'?x.detail:JSON.stringify(x.detail)??msg}catch{}throw Error(msg)}
   return r.json()
 })();
 if(read&&pending.size<128){pending.set(key,task);const cleanup=()=>{if(pending.get(key)===task)pending.delete(key)};void task.then(cleanup,cleanup)}
 if(!read){const cleanup=()=>invalidate();void task.then(cleanup,cleanup)}
 return task;
}
