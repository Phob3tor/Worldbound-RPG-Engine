let profile='';
export function setProfile(id:string){profile=id}
export async function api(path:string, method='GET', body?:unknown):Promise<any>{
 const headers:Record<string,string>={'X-UD-Profile':profile};
 if(body!==undefined && !(body instanceof FormData))headers['Content-Type']='application/json';
 const r=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:body instanceof FormData?body:JSON.stringify(body)});
 if(!r.ok){let msg:string=r.statusText;try {const x=await r.json();msg=typeof x.detail==='string'?x.detail:JSON.stringify(x.detail)}catch{}throw Error(msg)}
 return r.json()
}
