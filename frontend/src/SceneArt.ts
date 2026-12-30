import {themeColor} from "./moduleConfig";
import type {CSSProperties} from 'react';
export function sceneArt(id?:string|null):CSSProperties {
 return id?{backgroundImage:'linear-gradient(180deg,'+themeColor('#0d0a1352')+','+themeColor('#0d0a13d9')+'),url("/api/media/'+encodeURIComponent(id)+'")',backgroundSize:'cover',backgroundPosition:'center'}:{};
}

// Rewards use a slightly denser text-safe overlay than mission scenery.
export function rewardArt(id?:string|null):CSSProperties {
 return id?{backgroundImage:'linear-gradient(180deg,'+themeColor('#0d0a1394')+','+themeColor('#0d0a13ed')+'),url("/api/media/'+encodeURIComponent(id)+'?thumb=true")',backgroundSize:'cover',backgroundPosition:'center'}:{};
}
