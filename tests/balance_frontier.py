"""Deterministic fictional RPG audit: ordinary team battles and tactical duels.

Every counted result is a completed real engine state. No real-world weapons,
combat advice, or tactics: only authored numerical turn-based game actions.
"""
from __future__ import annotations
import argparse,collections,copy,itertools,json,multiprocessing as mp,os,random,statistics,time
from pathlib import Path
from ud import combat,synergies,combat_resources as resources,gear_rules
from ud.content import module_scope,classes,ranks
from ud.module_registry import get_module
from ud.compatibility import candidates,state_class_allowed
from ud.rpg import ability_available
from ud.world_rules import scene_condition
import balance_wild as b
import balance_microcosmos as m
WORLD='dead-mans-frontier';SEED=1102027
COUNTS={'random':1050,'matched_class':650,'matched_group':650,'rank':300,'phase':600,'pact':450,'curse':450,'dread':350,'revival_extra':150,'control_stress':100,'skill_probe':250}
DUELS={'duel_random':400,'duel_class':250,'duel_identical':150,'duel_pact':100,'duel_curse':100}
PHASES=('dawn','daylight','dusk','midnight','new_moon','full_moon','blood_moon','black_sundown')
PACT_IDS=('pale_watcher','hollow_moon','forgotten_choir','ashen_judge','midnight_passenger','long_silence')
CURSE_IDS=('mourning_lantern','coffin_nail_pendant','borrowed_hour','widows_ring','midnight_pocket_watch','hollow_coin','ashen_spurs')
EXTRA=None
class Plan(m.Plan):
    def __init__(self,data,seed):
        super().__init__(data,seed)
        self.tiers=[b.tier(1,1),b.tier(3,30),b.tier(4,60),b.tier(6,ranks()[6]['max_level'])]
    def legal_probe(self,ab,i,t):
        if not ab.get('groups'):return super().legal_probe(ab,i,t)
        # Authored affiliation requirements are explicitly satisfied through the
        # real group solver rather than hoping deterministic random identity matches.
        from ud.rpg import foundation,finalize,local_bio,slots
        aid=ab['id'];r=max(t[0],int(ab.get('rank',1)));level=min(max(t[1],int(ab.get('level',1))),ranks()[r]['max_level']);variant=i%3
        key=(aid,r,level,variant)
        if key in self.probe_cache:return self.probe_cache[key]
        allowed=ab['groups'];group_options=[dict(zip(allowed,values)) for values in itertools.product(*allowed.values())]
        self.r.shuffle(group_options)
        rows=list(self.rows);self.r.shuffle(rows)
        for g in group_options:
            for row in rows:
                if any(ab.get(k) and row[v] not in ab[k] for k,v in (('factions','faction'),('species','species'),('subtypes','subtype'))):continue
                choices=[c for c in candidates(row['faction'],row['subtype'],data=self.data,groups=g) if not ab.get('classes') or c in ab['classes']]
                for c in choices:
                    rngseed=b.seed_of(SEED,'group_probe',variant)
                    state=foundation(rngseed,'custom',{'faction_id':row['faction'],'subtype':row['subtype'],'archetype':c,'rank':r,'groups':g});state['level']=level;state=finalize(state,local_bio(state))
                    if not ability_available(state,ab):continue
                    base=len(b.POOL);b.POOL.append({'id':'frontier-group-'+str(base),'name':row['taxon_name']+' '+c,'state':state});b.META.append({**row,'class':c,'rank':r,'level':level,'invested':False,'variant':variant,'gear_count':0,'talent_ranks':0})
                    new=copy.deepcopy(state);new['abilities'][aid]=1;new['loadout']=list(dict.fromkeys([aid,*new['loadout']]))[:slots(state)[0]]
                    probe=self.clone(base,new,aid,'probe');self.probe_cache[key]=(probe,base);return probe,base
        self.probe_missing.append(aid);return None
    def clone(self,i,s,tag,kind):
        idx=len(b.POOL);b.POOL.append({'id':'frontier-'+kind+'-'+str(idx),'name':b.POOL[i]['name'],'state':s})
        b.META.append({**b.META[i],kind:tag});return idx
    def phase(self):return self.r.choice(PHASES)
    def scene(self,force=False):return 'phase:'+self.phase()
    def _phase_add(self,kind,left,right,tag,phase=None,seed=None):
        self.add(kind,left,right,'phase:'+(phase or self.phase()),tag=tag,seed=seed)
    def apply_binding(self,state,id,level):
        from ud import frontier_systems as fs
        # Pure binding snapshot accepted only by the actual module validator.
        for _ in range(level):fs.change_binding(state,id)
        fs.validate_state(state);return state
    def binding_pair(self,i,id):
        for trial in range(90):
            t=self.tiers[2+i%2];base=self.r.choice(self.profile_by_tier[t]);state=copy.deepcopy(b.POOL[base]['state'])
            try:state=self.apply_binding(state,id,1+i%3)
            except (ValueError,TypeError):continue
            return self.clone(base,state,id,'binding'),base,t
        raise AssertionError(('No eligible real binding state',id))
    def gear_pair(self,i,id):
        t=self.tiers[2+i%2];r,l=t
        bases=self.data['gear_rules']['bases'];slot=next(k for k,rows in bases.items() if any(x['id']==id for x in rows));key=slot+':'+id
        ordinary=[slot+':'+x['id'] for x in bases[slot] if x['id'] not in CURSE_IDS]
        assert ordinary,(slot,'No ordinary comparison relic')
        for trial in range(90):
            base=self.r.choice(self.profile_by_tier[t]);state=copy.deepcopy(b.POOL[base]['state']);seed=b.seed_of(SEED,'curse',id,i,trial)
            try:
                item=gear_rules.roll_gear(seed,r,l,'hard',force_base=key,force_slot=slot,force_rarity=3+(i+trial)%4,allow_set=False,wearers=[state])
                normal=gear_rules.roll_gear(seed,r,l,'hard',force_base=self.r.choice(ordinary),force_slot=slot,force_rarity=item['rarity'],allow_set=False,wearers=[state])
            except (ValueError,KeyError):continue
            if item.get('base_id')!=key or not all(gear_rules.compatible_gear(x,state,slot) and x['rank']<=r and x['required_level']<=l for x in (item,normal)):continue
            control=copy.deepcopy(state)
            from ud import frontier_systems as fs
            assert fs.curse_for(item) and not fs.curse_for(normal),(item['base_id'],normal['base_id'])
            item['id']='audit-curse-'+str(b.seed_of(i,id,trial));state['equipment'][slot]=gear_rules.equipment_snapshot(item,slot)
            normal['id']='audit-normal-'+str(b.seed_of(i,id,trial));control['equipment'][slot]=gear_rules.equipment_snapshot(normal,slot)
            for st in (state,control):assert len(gear_rules.eligible_equipment(st))==len(st['equipment'])
            return self.clone(base,state,id,'curse'),self.clone(base,control,normal['base_id'],'normal_relic'),t
        raise AssertionError(('No compatible rolled relic pair',id))
    def build(self,counts,duel_counts):
        self.prebuild();print(f'Prebuild base roster {len(b.POOL)} legal profiles',flush=True)
        for i in range(counts['random']):
            t=self.choose_tier();size=self.choose_size((.29,.42,.24,.05))
            self._phase_add('random',self.random_team(t,size),self.random_team(t,size),f'{size}v{size}')
        for i in range(counts['matched_class']):
            c=self.focal_classes[i%len(self.focal_classes)];row=self.r.choice([r for r in self.by_class[c] if len(r['classes'])>=2]);other=self.r.choice([x for x in row['classes'] if x!=c])
            self.matched('matched_class',row,row,c,other,self.choose_tier(),self.choose_size((.43,.47,.10,0)),tag=c+' vs '+other,variant=i%3)
        options={g:[h for h in self.groups if h!=g and self.shared_class_pair(self.focus_by_group[g],self.focus_by_group[h])] for g in self.groups}
        for i in range(counts['matched_group']):
            g=self.groups[i%len(self.groups)];h=self.r.choice(options[g]);a,z,c=self.shared_class_pair(self.focus_by_group[g],self.focus_by_group[h])
            self.matched('matched_group',a,z,c,c,self.choose_tier(),self.choose_size((.43,.47,.10,0)),tag=g+' vs '+h,variant=i%3)
        rank_pairs=[(1,2),(2,3),(3,4),(4,5),(5,6),(1,6),(3,6)]
        for i in range(counts['rank']):
            lo,hi=rank_pairs[i%len(rank_pairs)];level=min(ranks()[lo]['max_level'],22)
            row=self.r.choice(self.rank_rows);cl=self.r.choice(row['classes']);a=self.create(row,cl,lo,level,i%3);z=self.create(row,cl,hi,level,i%3)
            mates=self.companions(self.tiers[1],2) if i%2 else ();self._phase_add('rank',(a,*mates),(z,*mates),f'{lo} vs {hi}')
        print(f'Prebuild base/random/matched {len(b.POOL)} legal profiles',flush=True)
        # Same teams/seeds at two different authored phases, both arms real.
        for i in range(counts['phase']//2):
            t=self.choose_tier();n=self.choose_size((.20,.45,.30,.05));L=self.random_team(t,n);R=self.random_team(t,n);seed=self.r.randrange(1,2**30)
            p=PHASES[i%len(PHASES)];q=PHASES[(i+4)%len(PHASES)]
            self._phase_add('phase',L,R,p+' vs '+q+':first',p,seed);self._phase_add('phase',L,R,p+' vs '+q+':second',q,seed)
        for kind,n,ids,fn in [('pact',counts['pact'],PACT_IDS,self.binding_pair),('curse',counts['curse'],CURSE_IDS,self.gear_pair)]:
            for i in range(n):
                id=ids[i%len(ids)];a,z,t=fn(i,id);mates=self.companions(t,self.choose_size((.35,.45,.18,.02)),(a,z));self._phase_add(kind,(a,*mates),(z,*mates),id)
        print(f'Prebuild ordinary/pact/relic {len(b.POOL)} legal profiles',flush=True)
        # Probe actual authored abilities that manipulate these optional game resources.
        relevant=[a for a in self.data['abilities'] if a['category']!='passive' and any(e.get('resource') in ('resolve','dread') for e in a['effects'])]
        assert relevant,'No authored resolve/dread actions found'
        for i in range(counts['dread']):
            a=relevant[i%len(relevant)];t=self.tiers[1+i%3];pair=self.legal_probe(a,i,t);assert pair,a['id']
            l,z=pair;actual=b.META[l]['rank'],b.META[l]['level'];near=min(self.tiers,key=lambda x:abs(x[0]-actual[0])*100+abs(x[1]-actual[1]))
            mates=self.companions(near,self.choose_size((.35,.45,.18,.02)),(l,z));self._phase_add('dread',(l,*mates),(z,*mates),a['id'])
        # Stress actual revival/extra-action/summon abilities with enough teammates
        # to create legitimate opportunities, not artificial unlimited triggers.
        special=[a for a in self.data['abilities'] if a['category']!='passive' and any(e.get('op') in ('revive','extra_action','summon') for e in a['effects'])]
        active_status=self.data.get('status_effects',{})
        if isinstance(active_status,list):active_status={x['id']:x for x in active_status}
        controls=[a for a in self.data['abilities'] if a['category']=='control' or (a['category']!='passive' and any(e.get('op')=='status' and (e.get('status') in ('stunned','silenced','disarmed') or active_status.get(e.get('status'),{}).get('stun')) for e in a['effects']))]
        assert special and controls
        for label,n,skills in (('revival_extra',counts['revival_extra'],special),('control_stress',counts['control_stress'],controls)):
            for i in range(n):
                ab=skills[i%len(skills)];t=self.tiers[2+i%2];pair=self.legal_probe(ab,i,t);assert pair,ab['id']
                a,z=pair;mates=self.companions(t,(5 if i%5==0 else 3) if label=='revival_extra' else (3 if i%3==0 else 2),(a,z));self._phase_add(label,(a,*mates),(z,*mates),ab['id'])
        print(f'Prebuild dread/control/revival {len(b.POOL)} legal profiles',flush=True)
        active=[a for a in self.data['abilities'] if a['category']!='passive'];self.r.shuffle(active)
        for i in range(counts['skill_probe']):
            t=self.tiers[2+i%2];x=active[(2*i)%len(active)];y=active[(2*i+1)%len(active)]
            a=self.legal_probe(x,i,t);z=self.legal_probe(y,i,t)
            if not a or not z:raise AssertionError(('No legal skill probe',x['id'],y['id']))
            mates=self.companions(t,2 if i%2 else 1);self._phase_add('skill_probe',(a[0],*mates),(z[0],*mates),x['id']+' vs '+y['id'])
        self.combat_pairs=list(self.pairs);self.pairs=[];print(f'Prebuild main combat {len(b.POOL)} legal profiles',flush=True)
        for i in range(duel_counts['duel_random']):
            t=self.choose_tier();self._phase_add('duel_random',self.random_team(t,1),self.random_team(t,1),'random')
        for i in range(duel_counts['duel_class']):
            c=self.focal_classes[i%len(self.focal_classes)];row=self.r.choice([r for r in self.by_class[c] if len(r['classes'])>=2]);other=self.r.choice([x for x in row['classes'] if x!=c]);t=self.choose_tier()
            self.matched('duel_class',row,row,c,other,t,1,tag=c+' vs '+other,variant=i%3)
        for i in range(duel_counts['duel_identical']):
            t=self.choose_tier();a=self.r.choice(self.profile_by_tier[t]);self._phase_add('duel_identical',[a],[a],b.META[a]['class'])
        for kind,n,ids,fn in [('duel_pact',duel_counts['duel_pact'],PACT_IDS,self.binding_pair),('duel_curse',duel_counts['duel_curse'],CURSE_IDS,self.gear_pair)]:
            for i in range(n):
                id=ids[i%len(ids)];a,z,t=fn(i,id);self._phase_add(kind,[a],[z],id)
        self.duel_pairs=list(self.pairs);self.pairs=self.combat_pairs+self.duel_pairs
        return self.pairs

def build_battle(row,swap,optimized):
    kind,L,R,seed,scene,syn,tag=row;left,right=(R,L) if swap else (L,R)
    a=[b.POOL[i] for i in left];z=[b.POOL[i] for i in right];formations={}
    for side,team in (('A',a),('B',z)):
        formations[side]={c['id']:('front' if b.CLASS[c['state']['archetype']].get('role')=='tank' else 'back' if b.CLASS[c['state']['archetype']].get('role') in ('healer','support') else 'mid') for c in team}
    phase=scene.split(':',1)[1] if scene and scene.startswith('phase:') else None
    options={'time_state':phase} if phase else {}
    if kind.startswith('duel_'):options['duel']=True
    return combat.make_battle(a,z,seed,control='ai',difficulty='hard',formations=formations,synergy_enabled=syn,synergy_rules=b.RULES if optimized else None,**options)

_RAW_SIM=combat.simulate

def audit_log(s,kind,actor=None,target=None,**kw):
    if EXTRA is not None:
        if kind=='skip' and actor:
            EXTRA['skip_streak'][actor]+=1;EXTRA['max_skip_streak']=max(EXTRA['max_skip_streak'],EXTRA['skip_streak'][actor]);EXTRA['skip_events']+=1
        elif kind=='ability' and actor:
            EXTRA['skip_streak'][actor]=0;EXTRA['act_by_round'][(actor,s['round'])]+=1
        elif kind=='extra_action':EXTRA['extra_actions']+=1
        elif kind=='revive':EXTRA['revivals']+=1
        if kind.startswith('duel_'):
            EXTRA['duel_events'][kind]+=1
            if kind=='duel_tactic':EXTRA['duel_events']['tactic:'+str(kw.get('action'))]+=1
            if kind=='duel_phase':EXTRA['duel_events']['phase:'+str(kw.get('phase'))]+=1
    return b.log_probe(s,kind,actor,target,**kw)

def audit_change(u,id,delta,*args,**kwargs):
    p=resources_change(u,id,delta,*args,**kwargs)
    if EXTRA is not None and id in ('resolve','dread') and id in u.get('resources',{}):
        point=u['resources'][id];assert 0<=point['current']<=point['max']<=20
        EXTRA['pool_peak'][id]=max(EXTRA['pool_peak'][id],point['current']);EXTRA['pool_changes'][id]+=int(bool(p))
    return p
resources_change=m.resource_change

def audit_sim(s,steps=1000):
    kind=EXTRA['kind'] if EXTRA else '';duel=kind.startswith('duel_')
    if EXTRA is not None:
        for u in s['units']:
            for k,v in u.get('resources',{}).items():
                if k in ('resolve','dread'):EXTRA['pool_peak'][k]=max(EXTRA['pool_peak'][k],v['current'])
        EXTRA['observed_phase']=s.get('time_state',{}).get('id')
        assert EXTRA['observed_phase']==EXTRA['requested_phase'],('Wrong actual phase',EXTRA['requested_phase'],s.get('time_state'))
        EXTRA['initial_duel']=copy.deepcopy(s.get('duel'))
        assert bool(s.get('duel'))==duel,('Wrong battle mode',kind)
        for u in s['units']:
            assert all(abs(v)<=.150001 for v in u.get('time_mods',{}).values())
            assert all(-2<=v<=2 for v in u.get('time_resource_regen',{}).values())
            for k,v in u.get('time_mods',{}).items():EXTRA['time_mod_peak'][k]=max(EXTRA['time_mod_peak'][k],abs(v))
            for k,v in u.get('time_resource_regen',{}).items():EXTRA['time_regen_peak'][k]=max(EXTRA['time_regen_peak'][k],abs(v))
    result=_RAW_SIM(s,steps)
    if EXTRA is not None:
        assert s['status']=='complete' and s['round']<=s['round_limit']
        m.check_summon_bounds(s)
        for u in s['units']:
            assert u.get('revive_count',0)<=s.get('combat_rules',{}).get('revive_cap',100)
            if duel:assert not u.get('summon') and not u.get('revive_count',0)
        EXTRA['actual_winner']=s['winner'];EXTRA['round_limit']=s['round_limit'];EXTRA['max_actions_per_unit_round']=max(EXTRA['act_by_round'].values(),default=0)
        assert EXTRA['max_actions_per_unit_round']<=(1 if duel else 2),('Per-unit natural/extra action cap exceeded',kind,EXTRA['max_actions_per_unit_round'])
        EXTRA['final_duel']=copy.deepcopy(s.get('duel'))
        if duel:
            assert len(s['units'])==2 and s['duel']['phase']=='complete'
            assert all(v in (0,1) for st in s['duel']['stances'].values() for v in st.values())
            assert all(k in s['duel']['stances'] for k in ('A0','B0'))
        # A finite global action bound follows from engine rounds/roster caps;
        # tighter per-unit rules are checked separately in focused tests.
        assert sum(EXTRA['act_by_round'].values())<=2*len(s['units'])*s['round_limit']
    return result

def orientation(row,swap):
    global EXTRA
    EXTRA={'kind':row[0],'requested_phase':row[4].split(':',1)[1],'skip_streak':collections.Counter(),'max_skip_streak':0,'skip_events':0,'act_by_round':collections.Counter(),'extra_actions':0,'revivals':0,'duel_events':collections.Counter(),'pool_peak':collections.Counter(),'pool_changes':collections.Counter(),'time_mod_peak':collections.Counter(),'time_regen_peak':collections.Counter()}
    try:
        result=b.orientation(row,swap,True)
        extra={k:v for k,v in EXTRA.items() if k not in ('skip_streak','act_by_round','initial_duel','final_duel')}
        return {**result,**extra}
    finally:EXTRA=None

def worker_start():
    b.optimize(True);m.instrument(True);resources.change=audit_change;combat.log=audit_log;combat.simulate=audit_sim
    try:os.nice(3)
    except OSError:pass

def worker(row):
    with module_scope(b.WORLD_ID,b.DATA):return [orientation(row,False),orientation(row,True)]

class Report(b.Report):
    def __init__(self):
        super().__init__();self.specific={k:collections.defaultdict(collections.Counter) for k in (*COUNTS,*DUELS)};self.by_phase=collections.defaultdict(collections.Counter);self.by_stratum=collections.defaultdict(collections.Counter);self.by_allegiance=collections.defaultdict(collections.Counter);self.by_species=collections.defaultdict(collections.Counter);self.by_phase_species=collections.defaultdict(collections.Counter)
        self.time_mod_peak=collections.Counter();self.time_regen_peak=collections.Counter();self.pool_peak=collections.Counter();self.pool_changes=collections.Counter();self.duel_events=collections.Counter();self.bounds=collections.Counter();self.side=collections.Counter();self.side_by_scenario=collections.defaultdict(collections.Counter);self.phase_pairs=collections.defaultdict(dict);self.phase_compare=collections.defaultdict(collections.Counter)
    def record(self,row,results):
        super().record(row,results);kind,L,R,seed,phase,syn,tag=row
        if kind=='phase':
            base,arm=tag.rsplit(':',1);match=(seed,tuple(L),tuple(R),base);self.phase_pairs[match][arm]=[x['winner'] for x in results]
            if set(self.phase_pairs[match])=={'first','second'}:
                arms=self.phase_pairs.pop(match);table=self.phase_compare[base]
                for x,y in zip(arms['first'],arms['second']):table[x+'→'+y]+=1
        for out in results:
            w=out['winner'];self.by_phase[phase.split(':',1)[-1]][w]+=1;self.side[out['actual_winner']]+=1;self.side_by_scenario[kind][out['actual_winner']]+=1
            t=b.META[L[0]];key=f'{kind}:{len(L)}v{len(R)}:rank{t["rank"]}:level{t["level"]}'
            self.by_stratum[key][w]+=1;self.by_stratum[key]['cap_draw']+=int(out['round_limit_draw'])
            for ids,side in ((L,'left'),(R,'right')):
                label='draws' if w=='draw' else ('wins' if w==side else 'losses')
                for i in ids:
                    meta=b.META[i];st=b.POOL[i]['state'];self.by_species[st.get('species',meta['species'])][label]+=1;self.by_phase_species[phase.split(':',1)[-1]+':'+str(st.get('species',meta['species']))][label]+=1
                    for axis,v in st.get('groups',{}).items():
                        if axis!='faction':self.by_allegiance[f'{axis}:{v}'][label]+=1
                if kind=='duel_class':self.by_matched[kind+':'+b.META[ids[0]]['class']][label]+=1
            self.pool_changes.update(out['pool_changes']);self.duel_events.update(out['duel_events'])
            for k,v in out['pool_peak'].items():self.pool_peak[k]=max(self.pool_peak[k],v)
            for k,v in out['time_mod_peak'].items():self.time_mod_peak[k]=max(self.time_mod_peak[k],v)
            for k,v in out['time_regen_peak'].items():self.time_regen_peak[k]=max(self.time_regen_peak[k],v)
            for k in ('max_skip_streak','max_actions_per_unit_round'):self.bounds[k]=max(self.bounds[k],out[k])
            for k in ('skip_events','revivals','extra_actions'):self.bounds[k]+=out[k]
            # This measures actual selected phase, checked against requested in adapter.
            if out.get('observed_phase') is not None:self.bounds['phase_visible']+=1
    def report(self,plan,pairs,eq,elapsed,hash_,workers,code_hash):
        original=plan.pairs;plan.pairs=pairs
        try:d=super().summary(plan,eq,elapsed,hash_,workers,code_hash)
        finally:plan.pairs=original
        d.pop('beagle_investment',None);d.update(by_species=self.by_species,by_phase_species=self.by_phase_species,time_mod_peak=self.time_mod_peak,time_regen_peak=self.time_regen_peak,by_allegiance=self.by_allegiance,by_phase=self.by_phase,by_stratum=self.by_stratum,absolute_side_outcomes=self.side,side_by_scenario=self.side_by_scenario,paired_phase_outcome_transitions=self.phase_compare,pool_peak=self.pool_peak,pool_changes=self.pool_changes,duel_events=self.duel_events,control_bounds=self.bounds)
        return d

def checkpoint_key(data_hash,counts,duels):
    root=Path(__file__).resolve().parents[1];names=['rpg','character_rules','compatibility','groupings','talents','gear_rules','frontier_systems','individualization','names','content','module_registry']
    paths=[Path(__file__),Path(b.__file__),Path(m.__file__),*(root/'backend'/'ud'/(n+'.py') for n in names)]
    return b.digest({'data':data_hash,'counts':counts,'duels':duels,'seed':SEED,'sources':{str(x.name):b.digest(x.read_text()) for x in paths}})
def save_checkpoint(path,key,plan):
    if not path:return
    out={'key':key,'pool':b.POOL,'meta':b.META,'combat':plan.combat_pairs,'duels':plan.duel_pairs,'probe_missing':plan.probe_missing}
    encoded=json.dumps(out,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    if json.loads(encoded)['pool']!=b.POOL:print('Not JSON-exact; no checkpoint',flush=True);return
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);temp=p.with_suffix('.tmp');temp.write_text(encoded,encoding='utf-8');temp.replace(p)
    print(f'Exact JSON roster checkpoint {p.stat().st_size/1024/1024:.1f} MiB',flush=True)
def load_checkpoint(path,key,plan):
    if not path or not Path(path).exists():return False
    try:
        d=json.loads(Path(path).read_text());pool=d['pool'];meta=d['meta']
        if d['key']!=key or len(pool)!=len(meta):return False
        if not all(isinstance(x,dict) and {'id','state','name'}<=x.keys() for x in pool):return False
        if not all(isinstance(r,list) and len(r)==7 and all(type(i) is int and 0<=i<len(pool) for i in r[1]+r[2]) for r in d['combat']+d['duels']):return False
        b.POOL[:]=pool;b.META[:]=meta;plan.combat_pairs=d['combat'];plan.duel_pairs=d['duels'];plan.pairs=plan.combat_pairs+plan.duel_pairs;plan.probe_missing=d['probe_missing'];return True
    except (OSError,ValueError,TypeError,KeyError):return False

def run(args):
    rec=get_module(WORLD);assert rec and rec['valid'],rec.get('errors') if rec else WORLD
    b.WORLD_ID=WORLD;b.SEED=SEED;b.DATA=copy.deepcopy(rec['data']);hash_=b.digest(b.DATA)
    b.MECHANIC_FIELDS=tuple(dict.fromkeys((*b.MECHANIC_FIELDS,'frontier_systems','time_states','duel','duel_rules','bindings','curses')))
    b.ENGINE_FILES=tuple(dict.fromkeys((*b.ENGINE_FILES,'frontier_systems','duels','combat_duel','time_states','frontier_combat','temporal')));code_hash=b.engine_hash()
    with module_scope(WORLD,b.DATA):
        b.CLASS=classes();b.RULES=synergies.definitions();plan=Plan(b.DATA,SEED);t0=time.monotonic()
        count={k:max(2,round(v*args.scale)) for k,v in COUNTS.items()};count['phase']+=count['phase']%2
        duels={k:max(2,round(v*args.scale)) for k,v in DUELS.items()}
        key=checkpoint_key(hash_,count,duels)
        if load_checkpoint(args.checkpoint,key,plan):print('Exact legal roster checkpoint reused; every fight runs fresh',flush=True)
        else:plan.build(count,duels);save_checkpoint(args.checkpoint,key,plan)
        b.CONDITIONS={};b.build_battle=build_battle
        print(f'Planned {2*len(plan.combat_pairs)} ordinary fights and {2*len(plan.duel_pairs)} actual tactical duels, {len(b.POOL)} legal profiles; {time.monotonic()-t0:.1f}s prep',flush=True)
        # Exact full-state equality (including the duel-specific state).
        reps=[]
        for kind in sorted({r[0] for r in plan.pairs}):
            selected=[r for r in plan.pairs if r[0]==kind];reps.append(selected[0]);sample=next((x for x in selected if len(x[1])>=3),None)
            if sample:reps.append(sample)
        eq=b.audit_equivalence(reps,n=32)
        out={};start=time.monotonic()
        for label,pairs in [('combat',plan.combat_pairs),('duels',plan.duel_pairs)]:
            ordered=list(pairs);random.Random(SEED+9).shuffle(ordered);report=Report();started=time.monotonic()
            with mp.get_context('fork').Pool(args.workers,initializer=worker_start) as pool:
                for i,(row,results) in enumerate(zip(ordered,pool.imap(worker,ordered,chunksize=8)),1):
                    report.record(row,results)
                    if i%100==0 or i==len(ordered):
                        elapsed=time.monotonic()-started;print(f'{label} {2*i}/{len(ordered)*2} complete, {2*i/max(.001,elapsed):.1f}/s; cap draws {report.round_limit_draws}; skips {report.bounds["skip_events"]}; actions {report.actions}',flush=True)
            out[label]=report.report(plan,pairs,eq,time.monotonic()-started,hash_,args.workers,code_hash)
            assert out[label]['actual_battles']==2*len(pairs)
            Path(args.output).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
        assert args.scale!=1 or out['combat']['actual_battles']==10000 and out['duels']['actual_battles']==2000
        print(f'COMPLETE combat={out["combat"]["actual_battles"]} duels={out["duels"]["actual_battles"]} elapsed={time.monotonic()-start:.1f}s',flush=True)
        return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=5,choices=range(1,6));p.add_argument('--scale',type=float,default=1.);p.add_argument('--output',default='docs/dead-mans-frontier-balance.json');p.add_argument('--checkpoint',default=None,help='Optional exact local JSON roster cache; fight results are never cached');run(p.parse_args())
