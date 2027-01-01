"""Reproducible Wild Dominion audit: 5,000 mirrored actual-engine matchups.

No reduced combat model or inferred fight counts. The only optional acceleration
memoizes PURE move-scoring stats and repeated exact initial unit snapshots; an
unoptimized vs optimized full-state comparison is required before sampling.
All scenarios, seeds, profile IDs and aggregate outputs are reproducible.
"""
from __future__ import annotations
import argparse,collections,copy,hashlib,itertools,json,math,multiprocessing as mp,os,random,statistics,time
from pathlib import Path
from ud import combat,synergies
from ud.content import module_scope,read,ranks,classes
from ud.module_registry import get_module
from ud.rpg import foundation,finalize,local_bio,ability_available,slots
from ud.compatibility import candidates
from ud.world_rules import scene_condition

WORLD='wild-dominion'
SEED=1072027
VERSION=1
MECHANIC_FIELDS=('classes','abilities','status_effects','rarity','balancing','species','compatibility','anatomy','character_rules','damage_types','combat_rules','combat_resources','summons','synergies','talents','individualization','gear_rules','factions','groupings','mastery','world_rules','hazards','environment_hazards','patrons','progression')
ENGINE_FILES=('combat','anatomy','rpg','compatibility','synergies','individualization','gear_rules','talents','combat_extended','combat_resources','combat_summons','tactics','environment_hazards','world_rules')
def mechanic_hash(data):
    return digest({k:data.get(k) for k in MECHANIC_FIELDS})
def engine_hash():
    root=Path(__file__).resolve().parents[1]/'backend'/'ud'
    return digest({k:hashlib.sha256((root/(k+'.py')).read_bytes()).hexdigest() for k in ENGINE_FILES if (root/(k+'.py')).exists()})

SCENARIOS={'random':1700,'matched_class':600,'matched_group':600,'size':350,'venom':300,'flight':300,'rank':300,'synergy':400,'beagle':150,'skill_probe':300}
# Module-wide fixed data and character prototypes inherited by forked workers.
DATA={};POOL=[];META=[];SPEC=[];CLASS={};RULES=[];CONDITIONS={};WORLD_ID=WORLD
_RAW_RANKED=combat.ranked_actions;_RAW_MODS=combat.mods;_RAW_VAL=combat.val;_RAW_UNIT=combat.make_unit;_RAW_LOG=combat.log
_UNIT_CACHE=collections.OrderedDict();TRACE=None
def digest(value):return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()
def seed_of(*parts):return int(digest(parts)[:8],16)
def norm(s):return str(s).lower().replace('-','_').replace(' ','_')
def isflight(row):return any(norm(m) in {'fly','flight','flying','air','aerial'} for m in row['movement'])
def is_small(row):return norm(row['size']) in {'tiny','small'}
def is_big(row):return norm(row['size']) in {'large','huge','colossal'}
def name(row):return str(row['taxon_name']).casefold()
def is_beagle(row):return 'beagle' in name(row) or 'beagle' in row['subtype']
def is_venom(cls):return 'venom' in cls or 'poison' in cls
def tier(rank,level):
    return int(rank),min(int(level),ranks()[int(rank)]['max_level'])
def censored(state):
    return {k:v for k,v in state.items() if k not in ('started_at','duration')}

def cached_ranked(s,u,available,valid_targets,estimate,val,mods,has):
    # No combat state writes occur during ranked_actions. Cache exists strictly
    # inside that calculation and is discarded before executing the action.
    mcache={};vcache={}
    def cached_m(s,u):
        k=u['id']
        if k not in mcache:mcache[k]=_RAW_MODS(s,u)
        return mcache[k]
    def cached_v(s,u,stat):
        k=(u['id'],stat)
        if k not in vcache:vcache[k]=_RAW_VAL(s,u,stat)
        return vcache[k]
    combat.mods=cached_m;combat.val=cached_v
    try:return _RAW_RANKED(s,u,available,valid_targets,estimate,cached_v,cached_m,has)
    finally:combat.mods=_RAW_MODS;combat.val=_RAW_VAL

def cached_unit(c,side,index,formation,defs,resource_rules=None):
    k=(c['id'],side,index,formation)
    if k in _UNIT_CACHE:
        _UNIT_CACHE.move_to_end(k);return copy.deepcopy(_UNIT_CACHE[k])
    result=_RAW_UNIT(c,side,index,formation,defs,resource_rules)
    _UNIT_CACHE[k]=copy.deepcopy(result)
    if len(_UNIT_CACHE)>6000:_UNIT_CACHE.popitem(last=False)
    return result

def log_probe(s,kind,actor=None,target=None,**kw):
    if TRACE is not None:
        TRACE['events'][kind]+=1
        if kind=='damage':
            TRACE['damage'][kw.get('damage_type','unknown')]+=kw.get('amount',0)
            TRACE['absorbed'][kw.get('damage_type','unknown')]+=kw.get('absorbed',0)
        elif kind in ('status','resist'):TRACE[kind][kw.get('status','unknown')]+=1
        elif kind=='synergy':
            TRACE['synergy'][kw.get('synergy','unknown')]+=1
            TRACE['max_combo']=max(TRACE['max_combo'],kw.get('bonus',0))
    return _RAW_LOG(s,kind,actor,target,**kw)

def optimize(enabled=True):
    combat.ranked_actions=cached_ranked if enabled else _RAW_RANKED
    combat.make_unit=cached_unit if enabled else _RAW_UNIT
    combat.log=log_probe if enabled else _RAW_LOG
    if not enabled:_UNIT_CACHE.clear()

def metadata(data):
    rows=[]
    for fid,p in data['species'].items():
        for sub in p.get('subtypes',[]):
            allowed=tuple(candidates(fid,sub['id'],data=data))
            if not allowed or sub.get('weight',1)<=0:continue
            def prop(key,default):
                return sub.get(key,p.get(key,default))
            movements=prop('movement_ids',[])
            habitats=prop('habitat_ids',[])
            rows.append({'faction':fid,'species':p.get('species',fid),'subtype':sub['id'],'taxon':prop('taxon_id',sub['id']),
                         'taxon_name':prop('taxon_name',sub.get('name',sub['id'])),
                         'size':prop('size_id','unknown'),'movement':tuple(movements),
                         'habitat':tuple(habitats),'anatomy':prop('anatomy_id','unknown'),'classes':allowed})
    return rows

class Plan:
    def __init__(self,data,seed):
        self.data=data;self.r=random.Random(seed);self.rows=metadata(data);self.ids={}
        self.by_class=collections.defaultdict(list);self.by_group=collections.defaultdict(list);self.by_size=collections.defaultdict(list)
        for row in self.rows:
            for c in row['classes']:self.by_class[c].append(row)
            self.by_group[row['faction']].append(row);self.by_size[row['size']].append(row)
        self.tiers=[tier(1,1),tier(3,22),tier(4,43),tier(6,80)]
        self.scenes=list(data.get('world_rules',{}).get('scene_conditions',{}))
        self.scenes += [scene for h in data.get('anatomy',{}).get('habitats',{}).values() for scene in h.get('scene_ids',[])]
        # Prefer actual habitat-scene mappings, if present.
        for key in ('hazards','environment_hazards'):
            raw=data.get(key,{})
            if isinstance(raw,dict):self.scenes+=list(raw.get('scenes',{}))
        self.scenes=list(dict.fromkeys(self.scenes))
        self.probe_missing=[]
        self.pairs=[]
        self.profile_by_tier=collections.defaultdict(list)
        self.focal_classes=sorted(self.by_class);self.groups=sorted(self.by_group)
        self.sizes=sorted(self.by_size)
        # Controlled tests intentionally reuse a diversified representative
        # roster; all actual taxa still enter the general profile pool.
        def focus(rows,limit):
            rows=list(rows);self.r.shuffle(rows);chosen=[];covered=set()
            while rows and len(chosen)<limit:
                index=max(range(len(rows)),key=lambda i:len(set(rows[i]['classes'])-covered)+int(rows[i]['faction'] not in {x['faction'] for x in chosen})*.5)
                row=rows.pop(index);chosen.append(row);covered.update(row['classes'])
            return chosen
        self.focus_by_class={k:focus(v,12) for k,v in self.by_class.items()}
        self.focus_by_group={k:focus(v,12) for k,v in self.by_group.items()}
        self.focus_by_size={k:focus(v,15) for k,v in self.by_size.items()}
        self.rank_rows=focus(self.rows,48)
        self.focus_fly=focus([r for r in self.rows if isflight(r)],20)
        self.focus_ground=focus([r for r in self.rows if not isflight(r)],24)
    def create(self,row,cls,r,l,variant=0,invest=False):
        k=(row['faction'],row['subtype'],cls,r,l,variant,invest)
        if k in self.ids:return self.ids[k]
        rngseed=seed_of(SEED,'individual',variant)
        b=foundation(rngseed,'custom',{'faction_id':row['faction'],'subtype':row['subtype'],'archetype':cls,'rank':r})
        b['level']=l;b=finalize(b,local_bio(b))
        if invest:
            from balance_arena import invest_talents
            from ud.content import settings
            cap=settings()['max_training_per_attribute']
            b['training']={k:min(10,cap) for k in b['training']}
            from ud import talents
            if talents.config():invest_talents(b)
            from ud.gear_rules import roll_gear,compatible_gear,equipment_snapshot,enhanced_bonuses,eligible_equipment,conflicting_anchors,loadout_occupancy
            # The three universal physical enhancements are real rolled items,
            # checked against anatomy and all module restrictions.
            for j,slot in enumerate(('muscles','senses','resilience')):
                if slot in loadout_occupancy(b['equipment']):continue
                for attempt in range(24):
                    try:item=roll_gear(seed_of(rngseed,j,attempt),r,l,'normal',force_slot=slot)
                    except (ValueError,KeyError):continue
                    if item['rank']>r or item['required_level']>l or not compatible_gear(item,b,slot):continue
                    if conflicting_anchors(b['equipment'],item,slot):continue
                    item['id']='audit-gear-'+str(seed_of(k,j))
                    item['upgrade_level']=2;item['bonuses']=enhanced_bonuses(item['base_bonuses'],2)
                    b['equipment'][slot]=equipment_snapshot(item,slot);break
            assert len(eligible_equipment(b))==len(b['equipment'])
        i=len(POOL);POOL.append({'id':'audit-'+str(i),'name':row['taxon_name']+' '+cls,'state':b})
        META.append({**row,'class':cls,'rank':r,'level':l,'invested':invest,'variant':variant,'gear_count':len(b.get('equipment',{})),'talent_ranks':sum(b.get('talents',{}).values())})
        self.ids[k]=i;return i
    def choose_tier(self):return self.r.choices(self.tiers,[.37,.30,.23,.10])[0]
    def prebuild(self):
        # Every valid subtype is represented; distribute the initial roster
        # evenly across tiers instead of creating four redundant copies.
        # Targeted rank tests and all-class profiles fill each tier.
        for j,row in enumerate(self.rows):
            perms=list(row['classes']);self.r.shuffle(perms)
            k=j%len(self.tiers);r,l=self.tiers[k];cls=perms[k%len(perms)]
            i=self.create(row,cls,r,l,variant=j%3)
            self.profile_by_tier[(r,l)].append(i)
        for j,cls in enumerate(self.focal_classes):
            for r,l in self.tiers:
                for v in range(2):
                    row=self.r.choice(self.focus_by_class[cls])
                    i=self.create(row,cls,r,l,variant=(j+v)%6)
                    self.profile_by_tier[(r,l)].append(i)
    def random_team(self,t,size):
        pool=list(dict.fromkeys(self.profile_by_tier[t]))
        return tuple(self.r.sample(pool,size))
    def choose_size(self,weights=(.30,.42,.23,.05)):
        return self.r.choices((1,2,3,5),weights)[0]
    def companions(self,t,size,avoid=()):
        pool=[i for i in dict.fromkeys(self.profile_by_tier[t]) if i not in avoid]
        return tuple(self.r.sample(pool,max(0,size-1)))
    def scene(self,force=False):
        return self.r.choice(self.scenes) if self.scenes and (force or self.r.random()<.30) else None
    def add(self,kind,left,right,scene=None,enabled=True,tag='',seed=None):
        if not left or not right:raise ValueError('Empty scenario '+kind)
        seed=self.r.randrange(1,2**30) if seed is None else seed
        self.pairs.append((kind,tuple(left),tuple(right),seed,scene,enabled,tag))
    def matched(self,kind,a,b,ca,cb,t,size,tag='',variant=0,force_scene=False):
        # Shared individual seeds and (when applicable) shared companion
        # builds control noise. Actual stats/loadouts still arise from rules.
        r,l=t;left=self.create(a,ca,r,l,variant);right=self.create(b,cb,r,l,variant)
        other=self.companions(t,size,(left,right))
        self.add(kind,(left,*other),(right,*other),self.scene(force_scene),tag=tag)
    def shared_class_pair(self,left_rows,right_rows):
        overlap=sorted({c for row in left_rows for c in row['classes']} & {c for row in right_rows for c in row['classes']})
        if not overlap:return None
        cls=self.r.choice(overlap)
        return self.r.choice([r for r in left_rows if cls in r['classes']]),self.r.choice([r for r in right_rows if cls in r['classes']]),cls
    def build(self,counts):
        self.prebuild()
        for i in range(counts['random']):
            t=self.choose_tier();size=self.choose_size()
            self.add('random',self.random_team(t,size),self.random_team(t,size),self.scene(),tag=f'{size}v{size}')
        for i in range(counts['matched_class']):
            c=self.focal_classes[i%len(self.focal_classes)]
            row=self.r.choice([r for r in self.focus_by_class[c] if len(r['classes'])>=2] or [r for r in self.by_class[c] if len(r['classes'])>=2])
            other=self.r.choice([k for k in row['classes'] if k!=c]);t=self.choose_tier()
            self.matched('matched_class',row,row,c,other,t,self.choose_size((.43,.47,.10,0)),tag=c+' vs '+other,variant=i%3)
        group_options={g:[h for h in self.groups if h!=g and self.shared_class_pair(self.focus_by_group[g],self.focus_by_group[h])] for g in self.groups}
        for i in range(counts['matched_group']):
            g=self.groups[i%len(self.groups)]
            h=self.r.choice(group_options[g]);a,b,c=self.shared_class_pair(self.focus_by_group[g],self.focus_by_group[h]);t=self.choose_tier()
            self.matched('matched_group',a,b,c,c,t,self.choose_size((.43,.47,.10,0)),tag=g+' vs '+h,variant=i%3)
        sizes=[(a,b) for a,b in itertools.combinations(self.sizes,2) if self.shared_class_pair(self.focus_by_size[a],self.focus_by_size[b])]
        for i in range(counts['size']):
            a,b=sizes[i%len(sizes)];l,r,c=self.shared_class_pair(self.focus_by_size[a],self.focus_by_size[b]);t=self.choose_tier()
            self.matched('size',l,r,c,c,t,self.choose_size((.68,.27,.05,0)),tag=a+' vs '+b,variant=i%3)
        venom_classes=[c for c in self.focal_classes if is_venom(c)]
        assert venom_classes,'No venomous class found'
        for i in range(counts['venom']):
            c=self.r.choice(venom_classes);a=self.r.choice(self.focus_by_class[c]);other_choices=[k for k in a['classes'] if not is_venom(k)]
            if other_choices:b=a;d=self.r.choice(other_choices)
            else:d=self.r.choice([k for k in self.focal_classes if not is_venom(k)]);b=self.r.choice(self.by_class[d])
            self.matched('venom',a,b,c,d,self.choose_tier(),self.choose_size((.35,.49,.16,0)),tag=c+' vs '+d,variant=i%3)
        flyers=self.focus_fly;ground=self.focus_ground
        assert flyers and ground,'Missing flying or ground taxa'
        for i in range(counts['flight']):
            a,b,c=self.shared_class_pair(flyers,ground)
            self.matched('flight',a,b,c,c,self.choose_tier(),self.choose_size((.35,.49,.16,0)),tag=a['taxon']+' vs '+b['taxon'],variant=i%3,force_scene=i%3==0)
        rank_pairs=[(1,2),(2,3),(3,4),(4,5),(5,6),(1,6),(3,6)]
        for i in range(counts['rank']):
            lo,hi=rank_pairs[i%len(rank_pairs)];level=min(ranks()[lo]['max_level'],22)
            row=self.r.choice(self.rank_rows);cls=self.r.choice(row['classes']);a=self.create(row,cls,lo,level,i%3);b=self.create(row,cls,hi,level,i%3)
            # One equal-rank companion in half the battles, so rank is the
            # primary controlled factor rather than a full team size advantage.
            mates=self.companions(self.tiers[1],2) if i%2 else ()
            self.add('rank',(a,*mates),(b,*mates),tag=f'{lo} vs {hi}')
        # Compare actual specialized lineups with the SAME matchups once more
        # without synergies. Both arms are actual engine simulations.
        for i in range(counts['synergy']//2):
            t=self.choose_tier();n=5 if i%5==0 else 3;g=self.groups[i%len(self.groups)]
            r,l=t;chosen=[]
            pool=list(self.focus_by_group[g]);self.r.shuffle(pool)
            for j in range(n):
                row=pool[j%len(pool)];opts=[c for c in row['classes'] if c not in [META[x]['class'] for x in chosen]] or list(row['classes'])
                chosen.append(self.create(row,self.r.choice(opts),r,l,(i+j)%6))
            mixed=self.random_team(t,n);seed=self.r.randrange(1,2**30);scene=self.scene()
            self.add('synergy_on',chosen,mixed,scene,True,tag=g,seed=seed)
            self.add('synergy_off',chosen,mixed,scene,False,tag=g,seed=seed)
        # Exact familiar breeds vs much larger animals. Same-level mythic vs
        # mythic, both developed; and mythic vs lower rarity, both developed.
        beagles=[r for r in self.rows if is_beagle(r)];large=[r for r in self.rows if is_big(r)]
        assert beagles and large,'Beagle or large taxa missing'
        focused=[r for r in large if any(k in name(r) for k in ('elephant','lion','rhinoceros','hippopotamus','bear'))] or large
        for i in range(counts['beagle']):
            row=beagles[i%len(beagles)];other=self.r.choice(focused if i%3 else large)
            common=sorted(set(row['classes'])&set(other['classes']));cls=self.r.choice(common or list(row['classes']));oc=cls if common else self.r.choice(other['classes'])
            rk=6 if i%3 else 4
            l=ranks()[6]['max_level'];ol=l if rk==6 else ranks()[rk]['max_level']
            a=self.create(row,cls,6,l,i%3,True);b=self.create(other,oc,rk,ol,i%3,True)
            tag='mythic_vs_mythic' if rk==6 else 'mythic_vs_epic'
            self.add('beagle',(a,),(b,),self.scene(),tag=tag+':'+other['taxon'])
        self.probes(counts['skill_probe'])
        return self.pairs
    def probe(self,ab,i,t):
        aid=ab['id']
        from ud.anatomy import ability_allowed
        rs=[x for x in self.rows if (not ab.get('factions') or x['faction'] in ab['factions'])
            and (not ab.get('species') or x['species'] in ab['species'])
            and (not ab.get('subtypes') or x['subtype'] in ab['subtypes'])
            and ability_allowed({'faction_id':x['faction'],'subtype':x['subtype']},ab,self.data)]
        candidates_=[(x,c) for x in rs for c in x['classes'] if not ab.get('classes') or c in ab['classes']]
        self.r.shuffle(candidates_)
        level=max(t[1],int(ab.get('level',1)));r=max(t[0],int(ab.get('rank',1)));level=min(level,ranks()[r]['max_level'])
        variant=i%3
        candidates_.sort(key=lambda pair:(pair[0]['faction'],pair[0]['subtype'],pair[1],r,level,variant,False) not in self.ids)
        for row,c in candidates_:
            idx=self.create(row,c,r,level,variant)
            source=POOL[idx]['state']
            if not ability_available(source,ab):continue
            state=copy.deepcopy(source)
            state['abilities'][aid]=1
            state['loadout']=list(dict.fromkeys([aid,*state['loadout']]))[:slots(state)[0]]
            index=len(POOL);POOL.append({'id':'audit-probe-'+str(index),'name':POOL[idx]['name'],'state':state})
            META.append({**META[idx],'probe':aid})
            return index
        self.probe_missing.append(aid);return None
    def probes(self,n):
        active=[ab for ab in self.data['abilities'] if ab['category']!='passive']
        self.r.shuffle(active)
        t=self.tiers[-1]
        probes=[]
        for i in range(max(len(active),2*n) if n>=100 else 2*n):
            p=self.probe(active[i%len(active)],i,t)
            if p is not None:probes.append(p)
        if not probes:raise ValueError('No legal skill probe profiles')
        for i in range(n):
            a=probes[(2*i)%len(probes)];b=probes[(2*i+1)%len(probes)]
            # Match the actual gated rank/level if the probe required a late
            # ability; otherwise regular mythic progression. Companion builds
            # are identical and legal; no fabricated stats.
            mates=self.companions(t,2,(a,b)) if i%4!=0 else ()
            self.add('skill_probe',(a,*mates),(b,*mates),self.scene(),tag=META[a].get('probe','')+' vs '+META[b].get('probe',''))

def make_scene(scene):
    if not scene:return {}
    # Anatomy implementation exposes scene identity through the normal battle
    # context. Use the actual environment condition, never a custom modifier.
    condition=CONDITIONS.get(scene)
    return {'scene_condition':condition} if condition else {}

def build_battle(row,swap,optimized):
    kind,L,R,seed,scene,syn,tag=row
    left,right=(R,L) if swap else (L,R)
    a=[POOL[i] for i in left];b=[POOL[i] for i in right]
    # Real repeated characters can appear across sides in the matched setups:
    # IDs are side-specific only at this stage (stats and identity unchanged).
    # Common companions therefore do not create accidental membership links.
    formations={}
    role=lambda c:CLASS[c['state']['archetype']].get('role','')
    for side,team in (('A',a),('B',b)):
        formations[side]={c['id']:('front' if role(c)=='tank' else 'back' if role(c) in ('healer','support') else 'mid') for c in team}
    options=make_scene(scene)
    return combat.make_battle(a,b,seed,control='ai',difficulty='hard',formations=formations,synergy_enabled=syn,
               synergy_rules=RULES if optimized else None,**options)

def orientation(row,swap,optimized=True):
    global TRACE
    TRACE={'events':collections.Counter(),'damage':collections.Counter(),'absorbed':collections.Counter(),
           'status':collections.Counter(),'resist':collections.Counter(),'synergy':collections.Counter(),'max_combo':0}
    s=build_battle(row,swap,optimized)
    loaded=collections.Counter(aid for u in s['units'] for aid in u['abilities'])
    mod_caps=collections.defaultdict(float);syn_ids=collections.Counter()
    for side in ('A','B'):
        for synergy in s.get('synergies',{}).get(side,{}).get('active',[]):syn_ids[synergy['id']]+=1
        for mods in s.get('synergies',{}).get(side,{}).get('modifiers',{}).values():
            for stat,v in mods.items():mod_caps[stat]=max(mod_caps[stat],v)
    combat.simulate(s)
    if s['status']!='complete' or s['winner'] not in ('A','B','draw') or s['round']>s['round_limit']:
        raise AssertionError(('Unfinished actual battle',row,swap,s['status'],s['round'],s['round_limit']))
    for u in s['units']:
        assert 0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and u['shield']>=0,('Invalid combat state',row,u['id'])
        assert all(0<=p['current']<=p['max'] for p in u.get('resources',{}).values())
        for ef in u['effects']:
            assert 0<ef['turns']<=6 and 0<ef['stacks']<=s['statuses'][ef['id']].get('stack',1),('Invalid effect bounds',ef)
    winner=s['winner']
    out='draw' if winner=='draw' else ('left' if (winner=='A')!=swap else 'right')
    uses=collections.Counter()
    for u in s['units']:uses.update(u['record']['uses'])
    result={'winner':out,'round':s['round'],'actions':sum(uses.values()),'round_limit_draw':winner=='draw' and s['round']>=s['round_limit'],
            'loaded':loaded,'uses':uses,'events':TRACE['events'],'damage':TRACE['damage'],'absorbed':TRACE['absorbed'],
            'status':TRACE['status'],'resist':TRACE['resist'],'synergy_proc':TRACE['synergy'],'max_combo':TRACE['max_combo'],
            'active_synergy':syn_ids,'synergy_max':dict(mod_caps)}
    TRACE=None
    return result

def audit_equivalence(rows,n=12):
    """Compare entire battle states with and without all harness caches."""
    subset=[];seen=set()
    # Diverse sizes/scenes/ranks incl venom and flying.
    for row in rows:
        k=(row[0],len(row[1]))
        if k not in seen:
            subset.append(row);seen.add(k)
        if len(subset)>=n:break
    for row in subset:
        optimize(False);s=build_battle(row,False,False);combat.simulate(s)
        optimize(True);t=build_battle(row,False,True);combat.simulate(t)
        assert censored(s)==censored(t),('Acceleration changed actual battle',row)
        # Second cached orientation compares reuse as well as fresh snapshots.
        t2=build_battle(row,False,True);combat.simulate(t2)
        assert censored(s)==censored(t2),('Repeated exact unit cache changed result',row)
    print(f'Exact entire-state equivalence: {len(subset)} baseline vs 2 cached simulations; excluding timestamps only',flush=True)
    optimize(False)
    return len(subset)*3

def worker_start():
    # A forked worker runs one actual combat simulation at a time. Lower CPU
    # priority when other build tasks are active; no shortcut or analytic count.
    try:os.nice(3)
    except OSError:pass
    optimize(True)

def worker(row):
    # Request-local content pack is the strict registry snapshot inherited at
    # fork, preventing unrelated module refreshes or concurrent authoring from
    # changing any battle halfway through the audit.
    with module_scope(WORLD_ID,DATA):
        return [orientation(row,False),orientation(row,True)]

class Report:
    def __init__(self):
        self.by_scenario=collections.defaultdict(collections.Counter)
        self.by_class=collections.defaultdict(collections.Counter);self.by_group=collections.defaultdict(collections.Counter)
        self.by_size=collections.defaultdict(collections.Counter);self.by_rank=collections.defaultdict(collections.Counter)
        self.by_taxon=collections.defaultdict(collections.Counter);self.by_variant=collections.defaultdict(collections.Counter);self.by_movement=collections.defaultdict(collections.Counter)
        self.by_matched=collections.defaultdict(collections.Counter)
        self.specific={k:collections.defaultdict(collections.Counter) for k in ('matched_class','matched_group','size','rank','beagle','venom','flight','synergy_on','synergy_off')}
        self.loaded=collections.Counter();self.uses=collections.Counter();self.actions=0
        self.events=collections.Counter();self.damage=collections.Counter();self.absorbed=collections.Counter()
        self.status=collections.Counter();self.resist=collections.Counter();self.active_synergy=collections.Counter();self.synergy_proc=collections.Counter()
        self.synergy_max=collections.defaultdict(float);self.max_combo=0
        self.rounds=[];self.by_team_size=collections.Counter();self.round_limit_draws=0
        self.matched_rounds=collections.defaultdict(list);self.scene_counts=collections.Counter()
        self.rows=0
    @staticmethod
    def add(table,key,out):table[key][out]+=1
    def record(self,row,results):
        kind,L,R,seed,scene,syn,tag=row
        self.rows+=len(results)
        for out in results:
            w=out['winner'];self.by_scenario[kind][w]+=1
            self.by_team_size[f'{len(L)}v{len(R)}']+=1
            self.rounds.append(out['round']);self.matched_rounds[kind].append(out['round'])
            self.actions+=out['actions'];self.round_limit_draws+=int(out['round_limit_draw'])
            if scene:self.scene_counts[scene]+=1
            for key,table in (('loaded',self.loaded),('uses',self.uses),('events',self.events),('damage',self.damage),('absorbed',self.absorbed),
                              ('status',self.status),('resist',self.resist),('active_synergy',self.active_synergy),('synergy_proc',self.synergy_proc)):table.update(out[key])
            for k,v in out['synergy_max'].items():self.synergy_max[k]=max(self.synergy_max[k],v)
            self.max_combo=max(self.max_combo,out['max_combo'])
            if kind in self.specific:self.specific[kind][tag][w]+=1
            # Mixed-team outcomes credit initial roster appearances, including
            # draws. Matched comparisons separately credit only focal animals.
            for ids,side in ((L,'left'),(R,'right')):
                label='draws' if w=='draw' else ('wins' if w==side else 'losses')
                for i in ids:
                    m=META[i]
                    for table,field in ((self.by_class,'class'),(self.by_group,'faction'),(self.by_size,'size'),(self.by_rank,'rank'),(self.by_taxon,'taxon'),(self.by_variant,'subtype')):
                        self.add(table,str(m[field]),label)
                    for move in m['movement']:self.add(self.by_movement,move,label)
                if kind in ('matched_class','matched_group','size','rank'):
                    field={'matched_class':'class','matched_group':'faction','size':'size','rank':'rank'}[kind]
                    self.add(self.by_matched,kind+':'+str(META[ids[0]][field]),label)
    def summary(self,plan,equivalence,elapsed,hash_,workers,code_hash):
        active={ab['id']:ab for ab in DATA['abilities'] if ab['category']!='passive'}
        never=[{'id':k,'name':v['name'],'loadout_appearances':self.loaded[k]} for k,v in active.items() if not self.uses[k]]
        never.sort(key=lambda x:(-x['loadout_appearances'],x['id']))
        exposed=len([k for k in active if self.loaded[k]])
        used=len([k for k in active if self.uses[k]])
        return {'method_version':VERSION,'module':WORLD_ID,'seed':SEED,'content_sha256':hash_,'mechanics_sha256':mechanic_hash(DATA),'engine_sha256':code_hash,'engine_sha256_after':engine_hash(),'workers':workers,'elapsed_seconds':round(elapsed,2),
                'actual_battles':self.rows,'additional_equivalence_battles':equivalence,'unique_matchups':len({(tuple(sorted(a)),tuple(sorted(b))) for _,a,b,*_ in plan.pairs}),'profiles':len(POOL),'taxa':len(plan.rows),'classes':len(plan.by_class),'groups':len(plan.by_group),
                'sizes':len(plan.by_size),'team_sizes':self.by_team_size,'scenarios':self.by_scenario,'by_class':self.by_class,'by_group':self.by_group,'by_size':self.by_size,
                'by_rank':self.by_rank,'by_taxon':self.by_taxon,'by_variant':self.by_variant,'by_movement':self.by_movement,'controlled_focal_comparisons':self.by_matched,'specific':self.specific,
                'rounds':{'mean':round(statistics.mean(self.rounds),3),'median':statistics.median(self.rounds),'max':max(self.rounds),'p95':sorted(self.rounds)[int(.95*(len(self.rounds)-1))],
                          'round_limit_draws':self.round_limit_draws,'per_scenario_mean':{k:round(statistics.mean(v),3) for k,v in self.matched_rounds.items()}},
                'actions':self.actions,'event_counts':self.events,'damage_by_type':self.damage,'absorbed_by_type':self.absorbed,'status_applications':self.status,'status_resists':self.resist,'scene_counts':self.scene_counts,
                'synergies':{'active_count':self.active_synergy,'combos':self.synergy_proc,'max_per_unit_modifier':self.synergy_max,'max_single_combo_log':self.max_combo},
                'abilities':{'active_catalog':len(active),'passive_catalog':len(DATA['abilities'])-len(active),'appeared':exposed,'used':used,'not_used':never,'probe_unreachable':sorted(set(plan.probe_missing)),
                             'uses':self.uses,'loadout_appearances':self.loaded},
                'beagle_investment':{'profiles':sum(m['invested'] and is_beagle(m) for m in META),'max_gear_count':max((m['gear_count'] for m in META if m['invested'] and is_beagle(m)),default=0),
                                     'max_talent_ranks':max((m['talent_ranks'] for m in META if m['invested'] and is_beagle(m)),default=0)}}

def run(args):
    global DATA,CLASS,RULES,CONDITIONS,WORLD_ID
    WORLD_ID=args.module
    rec=get_module(WORLD_ID);assert rec and rec['valid'],rec.get('errors') if rec else WORLD_ID
    DATA=copy.deepcopy(rec['data']);hash_=digest(DATA);code_hash=engine_hash()
    with module_scope(WORLD_ID,DATA):
        CLASS=classes();RULES=synergies.definitions()
        plan=Plan(DATA,SEED)
        if args.scale!=1:
            counts={k:max(2,round(v*args.scale)) for k,v in SCENARIOS.items()};counts['synergy']+=counts['synergy']%2
        else:counts=SCENARIOS
        t0=time.monotonic();plan.build(counts)
        CONDITIONS={scene:scene_condition(scene) for scene in plan.scenes}
        print(f'Planned {len(plan.pairs)*2} actual battles with {len(POOL)} profiles across {len(plan.rows)} taxa, prebuild {time.monotonic()-t0:.1f}s; digest {hash_}',flush=True)
        # Include all scenario families in equivalence, not simply initial
        # random battles. Also cover each team-size encountered.
        representatives=[]
        for kind in sorted(set(r[0] for r in plan.pairs)):
            subset=[r for r in plan.pairs if r[0]==kind]
            representatives.append(subset[0])
            sample=next((r for r in subset if len(r[1])>=3 and r[4]),None)
            if sample:representatives.append(sample)
        eq=audit_equivalence(representatives,n=24 if args.scale==1 else 8)
        if args.check_only:return {'equivalence_battles':eq}
        report=Report();started=time.monotonic()
        # Stable interleaving avoids one expensive final block of 5v5 work.
        pairs=list(plan.pairs);random.Random(SEED+9).shuffle(pairs)
        with mp.get_context('fork').Pool(args.workers,initializer=worker_start) as pool:
            for i,(row,results) in enumerate(zip(pairs,pool.imap(worker,pairs,chunksize=8)),1):
                report.record(row,results)
                if i%100==0 or i==len(pairs):
                    elapsed=time.monotonic()-started
                    print(f'{2*i}/{len(pairs)*2} actual battles complete; {2*i/max(.001,elapsed):.1f}/s; round-cap draws {report.round_limit_draws}',flush=True)
        result=report.summary(plan,eq,time.monotonic()-started,hash_,args.workers,code_hash)
        assert result['actual_battles']==2*len(pairs)
        assert args.scale!=1 or result['actual_battles']>=10000
        out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
        if args.scale==1:
            from render_wild_balance import render
            (out.parent/'WILD-DOMINION-BALANCE.de.md').write_text(render(result),encoding='utf-8')
        print('COMPLETE',result['actual_battles'],out,flush=True)
        return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--module',default=WORLD)
    p.add_argument('--workers',type=int,default=4,choices=range(1,6))
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--check-only',action='store_true')
    p.add_argument('--output',default='docs/wild-dominion-balance.json')
    args=p.parse_args()
    if not 0<args.scale<=1.:p.error('scale must be (0,1]')
    run(args)
