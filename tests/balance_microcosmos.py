"""10,000 actual abstract RPG battles in Microcosmos, reproducibly mirrored.

Only fictional game counters, compatibility and authored game statistics.
No biological, clinical or pathogen model. Uses the Wild audit's proven
scoring/unit memoization and checks full-state equivalence again for Microcosmos.
"""
from __future__ import annotations
import argparse,collections,copy,itertools,json,multiprocessing as mp,os,random,statistics,time
from pathlib import Path
from ud import combat,combat_resources as resources,combat_summons as summons,synergies
from ud.content import module_scope,classes,ranks
from ud.module_registry import get_module
from ud.rpg import ability_available,slots
from ud.world_rules import scene_condition
import balance_wild as b

WORLD='microcosmos'
SEED=1902027
COUNTS={'random':1300,'matched_class':700,'matched_group':650,'rank':300,
        'resource':450,'temporary_support':450,'evolution':450,'symbiosis':400,'skill_probe':300}
EXTRA=None
def checkpoint_key(data_hash,counts):
    # Only profile-generation/plan sources affect the prebuilt immutable
    # characters. Pure battle source changes must still re-run all fights and
    # the exact equivalence check, but can safely reuse these actual profiles.
    root=Path(__file__).resolve().parents[1]
    files=['tests/balance_microcosmos.py','tests/balance_wild.py']
    files+=['backend/ud/'+name+'.py' for name in ('rpg','character_rules','anatomy','compatibility','talents','gear_rules','development','names','individualization','groupings','content','module_registry')]
    return b.digest({'module_data':data_hash,'counts':counts,'seed':SEED,'sources':{p:b.digest((root/p).read_text()) for p in files if (root/p).exists()}})
def store_checkpoint(path,key,plan):
    if not path:return
    # JSON, not executable pickle; this is a private local audit checkpoint,
    # never used as a game save or included in release archives.
    state={'key':key,'pool':b.POOL,'meta':b.META,'pairs':plan.pairs,'probe_missing':plan.probe_missing,'path_names':plan.path_names}
    encoded=json.dumps(state,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    # Character snapshots must be exactly the same JSON-safe states the DB
    # persists. Do not reuse a checkpoint that loses data through encoding.
    if json.loads(encoded)['pool']!=b.POOL:
        print('Profile checkpoint not JSON-exact; skipping cache',flush=True);return
    target=Path(path);target.parent.mkdir(parents=True,exist_ok=True)
    temporary=target.with_suffix('.tmp');temporary.write_text(encoded,encoding='utf-8');temporary.replace(target)
    print(f'Prebuild checkpoint saved ({target.stat().st_size/1024/1024:.1f} MiB)',flush=True)
def load_checkpoint(path,key,plan):
    if not path or not Path(path).exists():return False
    try:
        d=json.loads(Path(path).read_text(encoding='utf-8'))
        if d.get('key')!=key or len(d['pool'])!=len(d['meta']):return False
        if not all(isinstance(x,dict) and {'id','state','name'}<=x.keys() for x in d['pool']):return False
        if not all(isinstance(row,list) and len(row)==7 and all(type(i) is int and 0<=i<len(d['pool']) for i in row[1]+row[2]) for row in d['pairs']):return False
        b.POOL[:]=d['pool'];b.META[:]=d['meta'];plan.pairs=d['pairs'];plan.probe_missing=d['probe_missing'];plan.path_names=d['path_names']
        return True
    except (OSError,ValueError,TypeError,KeyError):return False

_RAW_CHANGE=resources.change;_RAW_APPLY=resources.apply;_RAW_SUMMON=summons.summon_units
_RAW_DEPART=summons.depart;_RAW_CAPACITY=summons.capacity

def transfer_totals(u,to):
    result={}
    for id in set(u.get('resources',{}))|set(to.get('resources',{})):
        result[id]=u.get('resources',{}).get(id,{}).get('current',0)+to.get('resources',{}).get(id,{}).get('current',0)
    return result

def resource_change(u,id,delta,*args,**kwargs):
    before=u.get('resources',{}).get(id,{}).get('current',0)
    applied=_RAW_CHANGE(u,id,delta,*args,**kwargs)
    p=u.get('resources',{}).get(id)
    if p is not None:
        assert 0<=p['current']<=p['max']<=20,('Resource bounds during actual action',id,p)
        if EXTRA is not None:
            EXTRA['resource_peak'][id]=max(EXTRA['resource_peak'].get(id,0),p['current'])
            EXTRA['resource_capacity'][id]=max(EXTRA['resource_capacity'].get(id,0),p['max'])
            if p['current']!=before:
                k='resource_gain' if p['current']>before else 'resource_spend'
                EXTRA[k][id]+=abs(p['current']-before)
                EXTRA['resource_changes']+=1
    return applied

def resource_apply(s,u,to,e,log,*args,**kwargs):
    transfer=e.get('op')=='transfer_resource' and to is not u
    before=transfer_totals(u,to) if transfer else None
    own_before=copy.deepcopy(u.get('resources',{})) if transfer else None
    result=_RAW_APPLY(s,u,to,e,log,*args,**kwargs)
    if transfer:
        # Explicit cross-unit transfers move actual integer game counters;
        # conservation is independent of regen, costs and other effects.
        assert transfer_totals(u,to)==before,('Non-conserving RPG resource transfer',e)
        if EXTRA is not None:
            EXTRA['transfer_attempts']+=1
            id=e['resource']
            change=abs(u.get('resources',{}).get(id,{}).get('current',0)-own_before.get(id,{}).get('current',0))
            if change:
                EXTRA['transfer_success']+=1;EXTRA['transfer_amount'][id]+=change
                EXTRA['transfer_directions'][e.get('direction','steal')]+=1
                EXTRA['max_transfer']=max(EXTRA['max_transfer'],change)
    return result

def check_summon_bounds(s):
    rule=s.get('summon_rules',{})
    if not rule:return
    for side in ('A','B'):
        all_=[x for x in s['units'] if x.get('summon') and x['side']==side]
        active=[x for x in all_ if x['hp']>0 and not x.get('summon_departed')]
        assert len(active)<=rule['max_per_team'] and len(all_)<=rule['max_total_per_team']<=40
        assert s.get('summon_totals',{}).get(side,0)==len(all_)
        owners=collections.Counter(x['owner_unit'] for x in active)
        totalowners=collections.Counter(x['owner_unit'] for x in all_)
        assert max(owners.values(),default=0)<=rule['max_per_owner']
        if 'max_total_per_owner' in rule:assert max(totalowners.values(),default=0)<=rule['max_total_per_owner']
        for unit in all_:
            assert unit.get('character') is None,('Temporary support gained roster identity',unit['id'])
            assert 0<=unit['duration_remaining']<=8
            if unit.get('summon_departed'):assert unit['hp']==0
            owner=next((x for x in s['units'] if x['id']==unit['owner_unit']),None)
            assert owner and not owner.get('summon'),('Recursive temporary support owner',unit['id'])
        if EXTRA is not None:
            EXTRA['max_active_team']=max(EXTRA['max_active_team'],len(active))
            EXTRA['max_active_owner']=max(EXTRA['max_active_owner'],max(owners.values(),default=0))
            EXTRA['max_total_team']=max(EXTRA['max_total_team'],len(all_))
            EXTRA['max_total_owner']=max(EXTRA['max_total_owner'],max(totalowners.values(),default=0))
            EXTRA['max_duration']=max(EXTRA['max_duration'],max((x['duration_remaining'] for x in all_),default=0))

def summon_units(s,u,id,count,log,*args,**kwargs):
    capacity=_RAW_CAPACITY(s,u,id)
    result=_RAW_SUMMON(s,u,id,count,log,*args,**kwargs)
    assert len(result)<=capacity and (not u.get('summon') or not result)
    if EXTRA is not None:
        EXTRA['summon_attempts']+=1
        EXTRA['summon_created'][id]+=len(result)
        EXTRA['summon_blocked']+=int(not result)
        EXTRA['recursive_attempts']+=int(bool(u.get('summon')))
    check_summon_bounds(s)
    return result

def summon_depart(s,u,reason,log,*args,**kwargs):
    departed=u.get('summon_departed')
    result=_RAW_DEPART(s,u,reason,log,*args,**kwargs)
    if not departed and u.get('summon_departed') and EXTRA is not None:
        EXTRA['summon_departed'][reason]+=1
    check_summon_bounds(s)
    return result

def instrument(enabled=True):
    resources.change=resource_change if enabled else _RAW_CHANGE
    resources.apply=resource_apply if enabled else _RAW_APPLY
    summons.summon_units=summon_units if enabled else _RAW_SUMMON
    summons.depart=summon_depart if enabled else _RAW_DEPART

class Plan(b.Plan):
    def __init__(self,data,seed):
        super().__init__(data,seed)
        # Reuse actual game profile generator and class/taxon stratification.
        self.probe_cache={}
        self.evolved_cache={}
        self.alternate_cache={}
        self.pair_rules={}
        self.path_names={}
        self.probe_missing=[]
    def create(self,row,cls,r,l,variant=0,invest=False):
        assert not invest,'Microcosmos development audit uses actual evolution branches, never Wild-specific equipment'
        return super().create(row,cls,r,l,variant,False)
    def focus_match(self,kind,left,right,cls,t,variant=0,size=1,tag=''):
        self.matched(kind,left,right,cls,cls,t,size,tag=tag,variant=variant)
    def legal_probe(self,ab,i,t):
        """One legal trained skill in a regular RPG loadout, same level/rank.
        The alternate control is the actual base character's learned loadout.
        """
        from ud.anatomy import ability_allowed
        aid=ab['id']
        r=max(t[0],int(ab.get('rank',1)));level=min(max(t[1],int(ab.get('level',1))),ranks()[r]['max_level'])
        variant=i%3;k=(aid,r,level,variant)
        if k in self.probe_cache:return self.probe_cache[k]
        rs=[x for x in self.rows if (not ab.get('factions') or x['faction'] in ab['factions'])
            and (not ab.get('species') or x['species'] in ab['species'])
            and (not ab.get('subtypes') or x['subtype'] in ab['subtypes'])
            and ability_allowed({'faction_id':x['faction'],'subtype':x['subtype']},ab,self.data)]
        candidates_=[(x,c) for x in rs for c in x['classes'] if not ab.get('classes') or c in ab['classes']]
        self.r.shuffle(candidates_)
        candidates_.sort(key=lambda pair:(pair[0]['faction'],pair[0]['subtype'],pair[1],r,level,variant,False) not in self.ids)
        for row,c in candidates_:
            idx=self.create(row,c,r,level,variant)
            source=b.POOL[idx]['state']
            if not ability_available(source,ab):continue
            state=copy.deepcopy(source);state['abilities'][aid]=1
            state['loadout']=list(dict.fromkeys([aid,*state['loadout']]))[:slots(state)[0]]
            index=len(b.POOL);b.POOL.append({'id':'micro-probe-'+str(index),'name':b.POOL[idx]['name'],'state':state})
            b.META.append({**b.META[idx],'probe':aid})
            self.probe_cache[k]=(index,idx)
            return index,idx
        self.probe_missing.append(aid);return None
    def alternate(self,index,ab,op):
        # A player can choose a different, genuinely legal active loadout;
        # no modified skill definitions, stats or fabricated resources.
        key=(index,op)
        if key in self.alternate_cache:return self.alternate_cache[key]
        original=b.POOL[index]['state'];state=copy.deepcopy(original)
        if not any(e['op']==op for aid in state['loadout'] for e in next(a for a in self.data['abilities'] if a['id']==aid)['effects']):return index
        eligible=[a for a in self.data['abilities'] if a['category']!='passive' and ability_available(state,a) and all(e['op']!=op for e in a['effects'])]
        if not eligible:return index
        defs={a['id']:a for a in self.data['abilities']}
        current=[aid for aid in state['loadout'] if all(e['op']!=op for e in defs[aid]['effects'])]
        for a in eligible:
            if len(current)>=slots(state)[0]:break
            if a['id'] not in current:current.append(a['id']);state['abilities'].setdefault(a['id'],1)
        if not current:return index
        state['loadout']=current
        new=len(b.POOL);b.POOL.append({'id':'micro-alt-'+str(new),'name':b.POOL[index]['name'],'state':state})
        b.META.append({**b.META[index],'alternate':op})
        self.alternate_cache[key]=new
        return new
    def cohorts(self,kind,n,operation):
        ab=[a for a in self.data['abilities'] if a['category']!='passive' and any(e['op']==operation for e in a['effects'])]
        assert ab,kind
        for i in range(n):
            a=ab[i%len(ab)];t=self.tiers[1+i%3]
            pair=self.legal_probe(a,i,t)
            assert pair,(kind,a['id'],'No legal probe')
            left,base=pair;right=self.alternate(base,a,operation)
            size=self.choose_size((.08,.60,.28,.04)) if operation=='transfer_resource' else self.choose_size((.38,.46,.14,.02))
            actual=(b.META[left]['rank'],b.META[left]['level'])
            # Companions identical between arms and near the gated progression.
            ti=min(self.tiers,key=lambda x:abs(x[0]-actual[0])*100+abs(x[1]-actual[1]))
            if operation=='transfer_resource' and size>1:
                wanted={e['resource'] for e in a['effects'] if e['op']=='transfer_resource' and e.get('direction')=='give'}
                rconf=self.data.get('combat_resources',{});pools=rconf.get('classes',{})
                options=[i for i in dict.fromkeys(self.profile_by_tier[ti]) if i not in (left,right) and wanted.intersection(pools.get(b.META[i]['class'],rconf.get('default',[])))]
                if options:
                    mate=self.r.choice(options)
                    pool=[i for i in dict.fromkeys(self.profile_by_tier[ti]) if i not in (left,right,mate)]
                    mates=(mate,*self.r.sample(pool,size-2))
                else:mates=self.companions(ti,size,(left,right))
            else:mates=self.companions(ti,size,(left,right))
            self.add(kind,(left,*mates),(right,*mates),self.scene(),tag=a['id'])
    def evolution_profiles(self):
        from ud import development
        raw=self.data['development']['evolution']['paths']
        paths={p['id']:p for p in raw} if isinstance(raw,list) else raw
        result={}
        self.path_names={k:p.get('name',k) for k,p in paths.items()}
        # Stratified actual base identities are shared across path alternatives.
        for j,row in enumerate(self.rank_rows[:24]):
            cls=row['classes'][j%len(row['classes'])];r=6;l=ranks()[6]['max_level']
            index=self.create(row,cls,r,l,j%3)
            variants={}
            for pid,path in paths.items():
                state=copy.deepcopy(b.POOL[index]['state'])
                # Branch state and allocation are validated by the exact engine.
                nodes=path.get('nodes',[]);nodes=list(nodes.values()) if isinstance(nodes,dict) else nodes
                spent=0;selected=[];snapshots={}
                # Store valid prerequisite-respecting prefixes. Comparisons
                # intersect the actual costs of different paths, not fake TP.
                for _ in range(len(nodes)):
                    possible=[n for n in nodes if n['id'] not in selected and set(n.get('requires',[]))<=set(selected)
                              and n.get('rank',1)<=r and n.get('level',1)<=l]
                    if not possible:break
                    n=min(possible,key=lambda n:(n.get('cost',1),n.get('level',1),n['id']))
                    try:cost=development.unlock_state(state,n['id'])
                    except ValueError:break
                    assert cost==n['cost']
                    selected.append(n['id']);spent+=cost
                    development.validate_state(state)
                    idx=len(b.POOL);b.POOL.append({'id':'micro-evolution-'+str(idx),'name':b.POOL[index]['name'],'state':copy.deepcopy(state)})
                    b.META.append({**b.META[index],'evolution':pid,'evolution_points':spent,'evolution_nodes':len(selected)})
                    snapshots[spent]=idx
                if snapshots:variants[pid]=snapshots
            if len(variants)>=2:result[index]=variants
        return result
    def evolution_cases(self,n):
        cases=self.evolution_profiles();assert cases,'No legal alternative evolution paths'
        pairs=[]
        for base,vs in cases.items():
            for a,c in itertools.combinations(sorted(vs),2):
                common=sorted(set(vs[a])&set(vs[c]))
                if common:
                    # Deepest exactly equal actual cost. Each path is legal.
                    cost=common[-1]
                    pairs.append((vs[a][cost],vs[c][cost],a,c))
        assert pairs,'No equal-budget alternative evolution paths'
        self.r.shuffle(pairs)
        for i in range(n):
            left,right,a,c=pairs[i%len(pairs)]
            mates=self.companions(self.tiers[-1],self.choose_size((.45,.43,.12,0)),(left,right))
            self.add('evolution',(left,*mates),(right,*mates),self.scene(),tag=a+' vs '+c)
    def symbiosis_cases(self,n):
        from ud import development
        by_tier={}
        for tier_ in self.tiers:
            pool=list(dict.fromkeys(self.profile_by_tier[tier_]))
            # Precompute actual compatibility from the authoritative rule.
            eligible=[]
            for a,c in itertools.combinations(pool,2):
                rule=development.symbiosis_rule(b.POOL[a]['state'],b.POOL[c]['state'])
                if rule:
                    rid=rule['id'] if isinstance(rule,dict) else str(rule)
                    eligible.append((a,c,rid))
            if eligible:by_tier[tier_]=eligible
        assert by_tier,'No compatible symbiosis pairs'
        for i in range(n//2):
            t=self.r.choice(list(by_tier));a,c,rid=self.r.choice(by_tier[t]);size=5 if i%10==0 else (3 if i%3==0 else 2)
            pool=[x for x in dict.fromkeys(self.profile_by_tier[t]) if x not in (a,c)]
            mates=tuple(self.r.sample(pool,size-2));left=(a,c,*mates)
            right=tuple(self.r.sample([x for x in pool if x not in left],size))
            seed=self.r.randrange(1,2**30);scene=self.scene()
            # Same exact teams and seed; only a legitimate earned pair differs.
            self.add('symbiosis_on',left,right,scene,True,tag=rid,seed=seed)
            self.add('symbiosis_off',left,right,scene,True,tag=rid,seed=seed)
    def skill_probes(self,n):
        active=[ab for ab in self.data['abilities'] if ab['category']!='passive'];self.r.shuffle(active)
        t=self.tiers[-1];items=[]
        for i in range(max(len(active),2*n) if n>=100 else 2*n):
            result=self.legal_probe(active[i%len(active)],i,t)
            if result:items.append(result[0])
        assert items
        for i in range(n):
            left=items[(2*i)%len(items)];right=items[(2*i+1)%len(items)]
            mates=self.companions(t,2,(left,right)) if i%4!=0 else ()
            self.add('skill_probe',(left,*mates),(right,*mates),self.scene(),tag=b.META[left]['probe']+' vs '+b.META[right]['probe'])
    def build(self,counts):
        self.prebuild()
        for i in range(counts['random']):
            t=self.choose_tier();size=self.choose_size((.29,.43,.24,.04))
            self.add('random',self.random_team(t,size),self.random_team(t,size),self.scene(),tag=f'{size}v{size}')
        for i in range(counts['matched_class']):
            c=self.focal_classes[i%len(self.focal_classes)]
            row=self.r.choice([r for r in self.focus_by_class[c] if len(r['classes'])>=2] or [r for r in self.by_class[c] if len(r['classes'])>=2])
            other=self.r.choice([k for k in row['classes'] if k!=c])
            self.matched('matched_class',row,row,c,other,self.choose_tier(),self.choose_size((.40,.48,.12,0)),tag=c+' vs '+other,variant=i%3)
        group_options={g:[h for h in self.groups if h!=g and self.shared_class_pair(self.focus_by_group[g],self.focus_by_group[h])] for g in self.groups}
        for i in range(counts['matched_group']):
            g=self.groups[i%len(self.groups)];h=self.r.choice(group_options[g])
            a,c,cls=self.shared_class_pair(self.focus_by_group[g],self.focus_by_group[h])
            self.focus_match('matched_group',a,c,cls,self.choose_tier(),i%3,self.choose_size((.4,.48,.12,0)),g+' vs '+h)
        ranks_=[(1,2),(2,3),(3,4),(4,5),(5,6),(1,6),(3,6)]
        for i in range(counts['rank']):
            lo,hi=ranks_[i%len(ranks_)];l=min(22,ranks()[lo]['max_level'])
            row=self.r.choice(self.rank_rows);cls=self.r.choice(row['classes'])
            a=self.create(row,cls,lo,l,i%3);c=self.create(row,cls,hi,l,i%3)
            mates=self.companions(self.tiers[1],2) if i%2 else ()
            self.add('rank',(a,*mates),(c,*mates),tag=f'{lo} vs {hi}')
        self.cohorts('resource',counts['resource'],'transfer_resource')
        self.cohorts('temporary_support',counts['temporary_support'],'summon')
        self.evolution_cases(counts['evolution'])
        self.symbiosis_cases(counts['symbiosis'])
        self.skill_probes(counts['skill_probe'])
        return self.pairs

def build_battle(row,swap,optimized):
    kind,L,R,seed,scene,syn,tag=row
    left,right=(R,L) if swap else (L,R)
    a=[b.POOL[i] for i in left];c=[b.POOL[i] for i in right]
    formations={}
    role=lambda x:b.CLASS[x['state']['archetype']].get('role','')
    for side,team in (('A',a),('B',c)):
        formations[side]={x['id']:('front' if role(x)=='tank' else 'back' if role(x) in ('healer','support') else 'mid') for x in team}
    pairs=[{'members':[b.POOL[L[0]]['id'],b.POOL[L[1]]['id']],'together':15,'affinity':75}] if kind=='symbiosis_on' else None
    return combat.make_battle(a,c,seed,control='ai',difficulty='hard',formations=formations,synergy_enabled=syn,
                synergy_rules=b.RULES if optimized else None,relationship_pairs=pairs,**b.make_scene(scene))

def orientation(row,swap):
    global EXTRA
    EXTRA={'resource_peak':{},'resource_capacity':{},'resource_gain':collections.Counter(),'resource_spend':collections.Counter(),
           'resource_changes':0,'transfer_attempts':0,'transfer_success':0,'transfer_amount':collections.Counter(),'transfer_directions':collections.Counter(),'max_transfer':0,
           'summon_attempts':0,'summon_created':collections.Counter(),'summon_blocked':0,'recursive_attempts':0,'summon_departed':collections.Counter(),
           'max_active_team':0,'max_active_owner':0,'max_total_team':0,'max_total_owner':0,'max_duration':0}
    b.TRACE={'events':collections.Counter(),'damage':collections.Counter(),'absorbed':collections.Counter(),
             'status':collections.Counter(),'resist':collections.Counter(),'synergy':collections.Counter(),'max_combo':0}
    s=build_battle(row,swap,True)
    loaded=collections.Counter(aid for u in s['units'] for aid in u['abilities'])
    mod_caps=collections.defaultdict(float);syn_ids=collections.Counter()
    bond_rules=collections.Counter();bond_max=collections.defaultdict(float)
    for side in ('A','B'):
        z=s.get('synergies',{}).get(side,{})
        for synergy in z.get('active',[]):syn_ids[synergy['id']]+=1
        for mods in z.get('modifiers',{}).values():
            for stat,v in mods.items():mod_caps[stat]=max(mod_caps[stat],v)
        for rel in z.get('relationships',{}).get('pairs',[]):
            # Preserve the actual server-resolved relationship type, level,
            # and bounded modifiers. No invented bond multiplier.
            k=rel.get('symbiosis') or rel.get('type','unknown')
            if isinstance(k,dict):k=k.get('id',k.get('name','symbiosis'))
            bond_rules[str(k)]+=1
            for mod in rel.get('bonus',{}).values():
                for stat,v in mod.items():bond_max[stat]=max(bond_max[stat],v)
    pool_units=0
    for u in s['units']:
        if u.get('resources'):pool_units+=1
        for key,p in u.get('resources',{}).items():
            assert 0<=p['current']<=p['max']<=20 and 0<=p['regen']<=5
            EXTRA['resource_peak'][key]=max(EXTRA['resource_peak'].get(key,0),p['current'])
            EXTRA['resource_capacity'][key]=max(EXTRA['resource_capacity'].get(key,0),p['max'])
    combat.simulate(s)
    assert s['status']=='complete' and s['winner'] in ('A','B','draw') and s['round']<=s['round_limit'],('Incomplete actual RPG encounter',row,swap)
    check_summon_bounds(s)
    for u in s['units']:
        assert 0<=u['hp']<=u['max_hp'] and 0<=u['ap']<=5 and u['shield']>=0
        assert all(0<=p['current']<=p['max']<=20 for p in u.get('resources',{}).values())
        for ef in u['effects']:
            assert 0<ef['turns']<=6 and 0<ef['stacks']<=s['statuses'][ef['id']].get('stack',1),('Invalid game status',ef)
        if u.get('summon'):assert u.get('character') is None
    winner=s['winner'];out='draw' if winner=='draw' else ('left' if (winner=='A')!=swap else 'right')
    uses=collections.Counter()
    for u in s['units']:uses.update(u['record']['uses'])
    result={'winner':out,'round':s['round'],'actions':sum(uses.values()),'round_limit_draw':winner=='draw' and s['round']>=s['round_limit'],
            'loaded':loaded,'uses':uses,'events':b.TRACE['events'],'damage':b.TRACE['damage'],'absorbed':b.TRACE['absorbed'],
            'status':b.TRACE['status'],'resist':b.TRACE['resist'],'synergy_proc':b.TRACE['synergy'],'max_combo':b.TRACE['max_combo'],
            'active_synergy':syn_ids,'synergy_max':dict(mod_caps),'bond_rules':bond_rules,'bond_max':dict(bond_max),'pool_units':pool_units,**EXTRA}
    EXTRA=None;b.TRACE=None
    return result

def worker_start():
    try:os.nice(3)
    except OSError:pass
    b.optimize(True);instrument(True)

def worker(row):
    with module_scope(b.WORLD_ID,b.DATA):
        return [orientation(row,False),orientation(row,True)]

class Report(b.Report):
    def __init__(self):
        super().__init__()
        self.specific={k:collections.defaultdict(collections.Counter) for k in ('matched_class','matched_group','rank','resource','temporary_support','evolution','symbiosis_on','symbiosis_off')}
        self.resource_peak={};self.resource_capacity={}
        self.resource_gain=collections.Counter();self.resource_spend=collections.Counter();self.transfer_amount=collections.Counter();self.transfer_directions=collections.Counter()
        self.summon_created=collections.Counter();self.summon_departed=collections.Counter()
        self.bond_rules=collections.Counter();self.bond_max={}
        self.extra_counts=collections.Counter();self.extra_max=collections.defaultdict(int);self.extra_by_scenario=collections.defaultdict(collections.Counter)
        self.evolution_focus=collections.defaultdict(collections.Counter)
        self.evolution_costs=collections.defaultdict(set)
    def record(self,row,results):
        super().record(row,results)
        kind,L,R,*_=row
        for out in results:
            sc=self.extra_by_scenario[kind]
            for k,table in (('resource_gain',self.resource_gain),('resource_spend',self.resource_spend),('transfer_amount',self.transfer_amount),
                            ('summon_created',self.summon_created),('summon_departed',self.summon_departed),('bond_rules',self.bond_rules),('transfer_directions',self.transfer_directions)):
                table.update(out[k]);sc[k]+=sum(out[k].values())
            for k,table in (('resource_peak',self.resource_peak),('resource_capacity',self.resource_capacity),('bond_max',self.bond_max)):
                for id,v in out[k].items():table[id]=max(table.get(id,0),v)
            for k in ('resource_changes','transfer_attempts','transfer_success','summon_attempts','summon_blocked','recursive_attempts','pool_units'):
                self.extra_counts[k]+=out[k];sc[k]+=out[k]
            self.extra_counts['resource_battles']+=int(out['pool_units']>0)
            self.extra_counts['support_battles']+=int(sum(out['summon_created'].values())>0)
            self.extra_counts['transfer_battles']+=int(out['transfer_success']>0)
            self.extra_counts['upkeep_events']+=out['events'].get('resource_upkeep',0)
            self.extra_counts['upkeep_expired']+=out['events'].get('resource_status_expired',0)
            for k in ('max_transfer','max_active_team','max_active_owner','max_total_team','max_total_owner','max_duration'):
                self.extra_max[k]=max(self.extra_max[k],out[k])
            if kind=='evolution':
                for ids,side in ((L,'left'),(R,'right')):
                    m=b.META[ids[0]];path=m['evolution'];self.evolution_focus[path]['draws' if out['winner']=='draw' else ('wins' if out['winner']==side else 'losses')]+=1
                    self.evolution_costs[path].add(m['evolution_points'])
    def summary_micro(self,plan,eq,elapsed,hash_,workers,code_hash):
        d=super().summary(plan,eq,elapsed,hash_,workers,code_hash)
        d.pop('beagle_investment',None);d['module']=WORLD;d['seed']=SEED
        d['resources']={'peak_game_counter':self.resource_peak,'max_capacity':self.resource_capacity,'gain':self.resource_gain,
                        'spend':self.resource_spend,'transferred_amount':self.transfer_amount,'transfer_directions':self.transfer_directions,'max_transfer':self.extra_max['max_transfer'],
                        'transfer_attempts':self.extra_counts['transfer_attempts'],'transfer_success':self.extra_counts['transfer_success'],
                        'transfer_battles':self.extra_counts['transfer_battles'],'resource_changes':self.extra_counts['resource_changes'],
                        'resource_battles':self.extra_counts['resource_battles'],'initial_pool_units':self.extra_counts['pool_units'],
                        'upkeep_events':self.extra_counts['upkeep_events'],'upkeep_expired':self.extra_counts['upkeep_expired']}
        d['temporary_support']={'battles':self.extra_counts['support_battles'],'attempts':self.extra_counts['summon_attempts'],
                                'blocked':self.extra_counts['summon_blocked'],'recursive_attempts':self.extra_counts['recursive_attempts'],
                                'created':self.summon_created,'departures':self.summon_departed,
                                **{k:self.extra_max[k] for k in ('max_active_team','max_active_owner','max_total_team','max_total_owner','max_duration')},
                                'configured_limits':{k:v for k,v in b.DATA.get('summons',{}).items() if k.startswith('max_')}}
        d['symbiosis']={'resolved_pair_types':self.bond_rules,'max_per_pair_modifier':self.bond_max}
        d['evolution']={'scores':self.evolution_focus,'equal_budget_costs':{k:sorted(v) for k,v in self.evolution_costs.items()},'path_names':plan.path_names}
        d['mechanic_counters_by_scenario']=self.extra_by_scenario
        return d

def run(args):
    record=get_module(WORLD);assert record and record['valid'],record.get('errors') if record else WORLD
    b.WORLD_ID=WORLD;b.SEED=SEED;b.DATA=copy.deepcopy(record['data']);hash_=b.digest(b.DATA)
    # Include the new optional progression configuration and actual relationship
    # source in the frozen mechanic fingerprint, not just old combat fields.
    b.MECHANIC_FIELDS=tuple(dict.fromkeys((*b.MECHANIC_FIELDS,'development')))
    b.ENGINE_FILES=tuple(dict.fromkeys((*b.ENGINE_FILES,'development','relationships')))
    code_hash=b.engine_hash()
    with module_scope(WORLD,b.DATA):
        b.CLASS=classes();b.RULES=synergies.definitions()
        plan=Plan(b.DATA,SEED)
        counts=COUNTS if args.scale==1 else {k:max(2,round(v*args.scale)) for k,v in COUNTS.items()}
        counts['symbiosis']+=counts['symbiosis']%2
        t0=time.monotonic();key=checkpoint_key(hash_,counts)
        if load_checkpoint(args.checkpoint,key,plan):print('Reused exact legal prebuild checkpoint; all battles will run fresh',flush=True)
        else:
            plan.build(counts);store_checkpoint(args.checkpoint,key,plan)
        b.CONDITIONS={s:scene_condition(s) for s in plan.scenes}
        print(f'Planned {len(plan.pairs)*2} actual battles with {len(b.POOL)} legal profiles across {len(plan.rows)} variants; prep {time.monotonic()-t0:.1f}s; digest {hash_}',flush=True)
        b.build_battle=build_battle
        representatives=[]
        for kind in sorted(set(row[0] for row in plan.pairs)):
            subset=[r for r in plan.pairs if r[0]==kind]
            representatives.append(subset[0])
            sample=next((r for r in subset if len(r[1])>=3 and r[4]),None)
            if sample:representatives.append(sample)
        # Compare actual full state incl resource and temporary-support fields.
        eq=b.audit_equivalence(representatives,n=24 if args.scale==1 else 12)
        report=Report();started=time.monotonic();pairs=list(plan.pairs);random.Random(SEED+9).shuffle(pairs)
        with mp.get_context('fork').Pool(args.workers,initializer=worker_start) as pool:
            for i,(row,results) in enumerate(zip(pairs,pool.imap(worker,pairs,chunksize=8)),1):
                report.record(row,results)
                if i%100==0 or i==len(pairs):
                    elapsed=time.monotonic()-started
                    print(f'{2*i}/{len(pairs)*2} actual battles complete; {2*i/max(.001,elapsed):.1f}/s; cap draws {report.round_limit_draws}; temporary support {sum(report.summon_created.values())}; transfers {report.extra_counts["transfer_success"]}',flush=True)
        result=report.summary_micro(plan,eq,time.monotonic()-started,hash_,args.workers,code_hash)
        assert result['actual_battles']==2*len(pairs)
        assert args.scale!=1 or result['actual_battles']>=10000
        out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
        if args.scale==1:
            from render_microcosmos_balance import render
            (out.parent/'MICROCOSMOS-BALANCE.de.md').write_text(render(result),encoding='utf-8')
        print('COMPLETE',result['actual_battles'],out,flush=True)
        return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--workers',type=int,default=5,choices=range(1,6))
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--output',default='docs/microcosmos-balance.json')
    p.add_argument('--checkpoint',default=None,help='Optional trusted-local JSON cache of exact legal initial profiles; never skips actual battles')
    args=p.parse_args()
    if not 0<args.scale<=1.:p.error('scale must be (0,1]')
    run(args)
