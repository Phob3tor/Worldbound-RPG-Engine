// The visual timeline consumes authoritative server events. It has no influence on combat.
export type CombatEvent = {
  kind: string; actor?: string; target?: string; targets?: string[];
  ability?: string; name?: string; category?: string; theme?: string;
  amount?: number; delta?: number; absorbed?: number; critical?: boolean; counter?: boolean;
  status?: string; status_kind?: string; resource?:string; summon_id?:string; duration?:number; reason?:string; damage_type?: string; detail?: string; phase?: number; telegraph?: string;
};
export type EffectKind = 'slash'|'tracer'|'flame'|'blast'|'toxin'|'electric'|'mind'|'focus'|'guard'|'heal'|'cleanse'|'drain'|'revive'|'miss'|'down'|'blood'|'shadow'|'wraith'|'sigil'|'rays'|'thrust'|'arrow'|'dust'|'net'|'sparks'|'ice'|'arcane'|'portal'|'vines'|'vortex'|'wave'|'curse';
export type Cue = {
  from?: string; to: string; kind: EffectKind; color: string;
  seed: number; count: number; variant: number; start: number; end: number;
  primary?: boolean; area?: boolean; missed?: boolean; label?: string; critical?: boolean;
};
export type Playback = {id:number; events:CombatEvent[]; speed:number};
export function hash(s:string) {let h=2166136261;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return h>>>0}
const validKinds=new Set<EffectKind>(['slash','tracer','flame','blast','toxin','electric','mind','focus','guard','heal','cleanse','drain','revive','miss','down','blood','shadow','wraith','sigil','rays','thrust','arrow','dust','net','sparks','ice','arcane','portal','vines','vortex','wave','curse']);
export type VfxPalette=Record<string,[string,string]|[string,string][]>;
const isRecipe=(v:any):v is [EffectKind,string]=>Array.isArray(v)&&validKinds.has(v[0] as EffectKind)&&typeof v[1]==='string'&&/^#[0-9a-f]{6}$/i.test(v[1]);
function customRecipes(theme:string|undefined,palette:VfxPalette):[EffectKind,string][]{
 const raw=theme?palette[theme]:undefined;if(isRecipe(raw))return [raw];return Array.isArray(raw)?raw.filter(isRecipe).slice(0,3):[];
}
export function recipe(theme:string|undefined, category?:string,palette:VfxPalette={}):[EffectKind,string] {
 const configured=customRecipes(theme,palette);if(configured.length)return configured[0];

  switch(theme) {
    case 'frost':case 'ice': return ['ice','#8bdcff'];
    case 'arcane':return ['arcane','#ad95ff'];
    case 'nature':return ['vines','#92d7a3'];
    case 'summon':case 'summoning':return ['portal','#ccb4ff'];
    case 'wind':return ['vortex','#d1eadb'];
    case 'water':return ['wave','#76c5f6'];
    case 'lightning':return ['electric','#c7b6ff'];
    case 'melee': case 'bleeding':return category==='buff'?['focus','#ffc977']:['slash','#f9af88'];
    case 'piercing':case 'thrust':return ['thrust','#e1b987'];
    case 'projectile':case 'arrow':return ['arrow','#e2c99e'];
    case 'unarmed':case 'dust':return ['dust','#bba078'];
    case 'net':return ['net','#d7bd91'];
    case 'blunt':case 'sparks':return ['sparks','#d9ae65'];
    case 'slashing':return ['slash','#d8bc86'];
    case 'ballistic':return ['tracer','#ffe392'];
    case 'fire': case 'burning':return ['flame','#ff8a40'];
    case 'explosive':return ['blast','#ffbc65'];
    case 'chemical': case 'poisoned':return ['toxin','#9de65d'];
    case 'technology':return ['electric','#5cddff'];
    case 'psychological':case 'psychic':return ['mind','#da92ff'];
    case 'blood':return ['blood','#d64e73'];
    case 'holy':return ['rays','#f2ddbd'];
    case 'unholy':case 'shadow':case 'fear':return ['shadow','#ad5ce2'];
    case 'spectral':return ['wraith','#a7d7e8'];
    case 'curse':return ['sigil','#be75cc'];
    case 'silver':return ['slash','#dfedff'];
    case 'physical':return ['slash','#c0c5d2'];
    case 'toxic':return ['toxin','#9de65d'];
    case 'barrier':return ['guard','#af9ee9'];
    case 'healing':return ['heal','#9ee0c3'];
    case 'revive':return ['revive','#f9e3ce'];
    case 'guard': case 'defense':return ['guard','#70d7ff'];
    case 'heal': case 'regeneration':return ['heal','#78edb4'];
    default:return category==='support'?['heal','#78edb4']:['focus','#f7ca78'];
  }
}
const positive = new Set(['regeneration','increased_attack','increased_defense','increased_accuracy','increased_evasion','increased_initiative','critical_bonus','resistance_bonus','protected','focused','inspired','shielded','counterattack','temporary_immunity']);
export function planEffects(events: CombatEvent[], translate:(s:string)=>string,palette:VfxPalette={}):Cue[] {
  const cues:Cue[]=[];
  const action=events.find(e=>e.kind==='ability');
  const id=action?.ability??'effect';
  const baseSeed=hash(id);
  const push=(to:string,kind:EffectKind,color:string,start:number,end:number,extras:Partial<Cue>={})=>{
    const seed=hash(id+':'+to+':'+kind+':'+cues.length);
    cues.push({to,kind,color,seed,count:9+seed%9,variant:baseSeed%4,start,end,...extras});
  };
  if(action){
    const hits=events.filter(e=>e.actor===action.actor&&e.target&&['damage','miss','heal','status','shield','ap','revive','cleanse','dispel','immune','resist'].includes(e.kind));
    const targets=action.targets?.length?action.targets:[...new Set(hits.map(e=>e.target!))];
    if(!targets.length&&action.actor)targets.push(action.actor);
    const [kind,color]=recipe(action.theme??hits.find(e=>e.damage_type)?.damage_type, action.category,palette);
    const area=targets.length>1;
    targets.slice(0,8).forEach((to,i)=>{
      const outcomes=hits.filter(e=>e.target===to);
      const missed=outcomes.some(e=>e.kind==='miss')&&!outcomes.some(e=>e.kind==='damage');
      push(to,kind,color,i*.018,.72+i*.013,{from:action.actor,primary:true,area,missed});
      customRecipes(action.theme,palette).slice(1).forEach(([k,col],j)=>push(to,k,col,.13+j*.10+i*.014,.84+j*.035,{from:action.actor,primary:true,area,missed}));
    });
  }
  for(const event of events.filter(e=>e.kind==='boss_mechanic')){
    const [kind,color]=recipe(event.theme,'area',palette);
    for(const to of (event.targets??[event.target??event.actor]).filter(Boolean).slice(0,5) as string[]){
      push(to,kind,color,.34,.92,{from:event.actor,primary:true,area:true});
    }
  }
  // Real secondary effects, including passive procs, blocked hits, and turn-start DOT/HOT.
  const labelIndex=new Map<string,number>();
  for (const e of events.slice(0,90)){
    const to=e.target??(e.kind==='skip'?e.actor:undefined);
    if(!to)continue;
    let kind:EffectKind,color:string,label='';
    const offset=Math.min(.18,(labelIndex.get(to)||0)*.055);
    switch(e.kind){
      case 'summon':kind='portal';color='#c7b1ff';label=translate('Summoned')+' · '+translate(e.name??'');break;
      case 'summon_depart':kind='wraith';color='#b0c2eb';label=translate(e.reason??'Summon departed');break;
      case 'resource':kind=(e.delta??e.amount??0)>0?'focus':'drain';color=(e.delta??e.amount??0)>0?'#abccfb':'#a3b2ff';label=((e.delta??e.amount??0)>0?'+':'')+(e.delta??e.amount??0)+' '+translate(e.resource??'');break;
      case 'damage': {
        [kind,color]=recipe(e.damage_type,undefined,palette);
        if(e.absorbed&&(!e.amount)){kind='guard';color='#8de5ff'}
        label=(e.counter?translate('Counter')+' ':'')+(e.amount?'−'+e.amount:(e.absorbed?'◆ '+e.absorbed:'−0'))+(e.critical?'!':'');
        if(e.amount&&e.absorbed)label+=' · ◆'+e.absorbed;
        break;
      }
      case 'heal':kind='heal';color='#7ff2b0';label='+'+(e.amount??0);break;
      case 'shield':kind='guard';color='#7cdcff';label='◆ +'+(e.amount??0);break;
      case 'revive':kind='revive';color='#acffce';label=translate('Revived')+' +'+(e.amount??0);break;
      case 'status': {
        const pos=e.status_kind?e.status_kind==='positive':positive.has(e.status??'');
        [kind,color]=recipe(e.status, pos?'buff':'debuff',palette);
        if(!['bleeding','burning','poisoned','regeneration','fear','curse','shadow','blood','holy','spectral','barrier'].includes(e.status??'')&&!palette[e.status??'']){kind=pos?'focus':'mind';color=pos?'#f0d484':'#cf9bff'}
        label=(pos?'↑ ':'↓ ')+translate((e.status??'').replaceAll('_',' '));break;
      }
      case 'ap': {const delta=e.delta??e.amount??0;kind=delta>0?'focus':'drain';color=delta>0?'#f5d477':'#a3b2ff';label=(delta>0?'+':'')+delta+' AP';break;}
      case 'cleanse':case 'dispel':kind='cleanse';color='#c1e8ff';label=translate(e.kind==='cleanse'?'Cleansed':'Dispelled');break;
      case 'miss':case 'immune':case 'resist':kind='miss';color='#d9d4e4';label=translate(e.kind==='miss'?'Miss':e.kind==='immune'?'Immune':'Resisted');break;
      case 'skip':kind='mind';color='#cba7ef';label=translate('Stunned');break;
      case 'synergy':kind='focus';color='#9de7f2';label=translate(e.name??'Team synergy');break;
      case 'boss_phase':kind='blast';color='#d999ff';label=translate('Phase')+' '+(e.phase??'')+' · '+translate(e.name??'');break;
      case 'boss_mechanic':kind='electric';color='#ffb08c';label=translate(e.name??'Boss mechanic');break;
      case 'down':kind='down';color='#e19eae';label='KO';break;
      default:continue;
    }
    const idx=labelIndex.get(to)||0;
    labelIndex.set(to,idx+1);
    // Primary motion travels to the target; confirmed impacts and labels follow.
    push(to,kind,color,.24+offset,.93+offset*.3,{label,critical:e.critical,from:e.counter?e.actor:undefined,variant:idx%4});
  }
  return cues;
}
