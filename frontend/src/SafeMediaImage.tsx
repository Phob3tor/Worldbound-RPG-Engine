import React,{useState} from 'react';
/** A failed/corrupt/missing image stays a stable placeholder until its URL changes.
 * All owner-local image requests are lazy by default, full-size only on demand. */
export function SafeMediaImage({fallback=null,src,loading='lazy',...props}:React.ImgHTMLAttributes<HTMLImageElement>&{fallback?:React.ReactNode}){
 const [failed,F]=useState<string|null>(null),[loaded,L]=useState<string|null>(null);
 if(!src||failed===src)return <>{fallback}</>;
 return <img {...props} src={src} loading={loading} decoding="async" aria-busy={loaded!==src} style={loaded===src?props.style:{backgroundColor:"var(--wb-color-c1a1621,#1a1621)",...props.style}} onLoad={e=>{L(src);props.onLoad?.(e)}} onError={e=>{F(src);props.onError?.(e)}}/>;
}
