"""Declarative, intersecting access rules. Deny overrides every allow."""
from .content import read
from .faction_rules import faction_for
import math

TARGETS={'class','ability','equipment','talent','summon'}
VERSION=1

def _peek(name,default):
    # Read-only use: avoid decoding the complete species file for every
    # roster row/ability check. Registry refresh replaces, never mutates records.
    from .content import active_module_id,current_pack
    from .module_registry import get_module
    pack=current_pack()
    if name in pack:return pack[name]
    rec=get_module(active_module_id())
    return rec["data"].get(name,default) if rec and rec.get("valid") else read(name,default)

def config():
    return _peek('compatibility',{})

def facts(state, faction=None):
    f=faction if faction is not None else faction_for(state,_peek("factions",{}))
    out={'faction':f,'species':state.get('species'),'subtype':state.get('subtype'),'class':state.get('archetype'),'group:faction':f}
    out.update({'group:'+k:v for k,v in state.get('groups',{}).items() if k!='faction'})
    from .anatomy import definition_for
    v=definition_for(state)
    if v:out.update(anatomy=v['anatomy_id'],size=v['size_id'],movement=v['movement_ids'],habitat=v['habitat_ids'],taxon=v['taxon_id'],variant_kind=v['variant_kind'])
    return out

def matching(when,identity):
    return all(bool(set(identity.get(field))&set(values)) if isinstance(identity.get(field),list) else identity.get(field) in values for field,values in when.items())

def evaluate(identity,target,identifiers,cfg):
    ids={identifiers} if isinstance(identifiers,str) else {x for x in identifiers if isinstance(x,str)}
    for rule in cfg.get('rules',[]):
        if rule['target']!=target or not matching(rule.get('when',{}),identity):continue
        if ids.intersection(rule.get('deny',[])):return False
        if 'allow' in rule and not ids.intersection(rule['allow']):return False
    return True

def allowed(state,target,identifiers,cfg=None,faction=None):
    cfg=config() if cfg is None else cfg
    if not cfg.get('rules'):return True
    return evaluate(facts(state,faction),target,identifiers,cfg)

def legal_group_choice(identity,cl,cfg,dimensions,supplied=None,seed=None):
    """Choose one compatible secondary grouping tuple. Only dimensions
    involved in class rules are searched; other axes use their own sampler.
    A bounded depth-first search avoids invalid random retries."""
    import random
    supplied=supplied or {}
    rules=[r for r in cfg.get("rules",[]) if r["target"]=="class"]
    involved={k[6:] for r in rules for k in r.get("when",{}) if k.startswith("group:") and k!="group:faction"}
    # Supplied groups also constrain selection according to member class lists.
    dims=[d for d in dimensions if d["id"] in involved or d["id"] in supplied or any(m.get("species") for m in d["members"])]
    # Include predecessor dimensions of constrained axes; ordinary random
    # groups remain assigned by groupings.groups_for, without Cartesian search.
    need={d["id"] for d in dims}
    while True:
        prev=set(need)
        for d in dimensions:
            if d["id"] in need:need.update(d.get("distinct_from",[]))
        if prev==need:break
    dims=[d for d in dimensions if d["id"] in need]
    from .groupings import member_eligible
    choices=[]
    for d in dims:
        key=d["id"];members=[m for m in d["members"] if member_eligible(m,cl,identity.get("faction"),identity.get("species")) and (key in supplied and supplied[key]==m["id"] or key not in supplied and m.get("weight",1)>0)]
        if not members:return None
        if seed is not None:
            rng=random.Random(str(seed)+":"+key+":compatibility")
            members.sort(key=lambda m:rng.random()**(1/max(.001,m.get("weight",1))),reverse=True)
        choices.append((key,[m["id"] for m in members],d.get("distinct_from",[])))
    attempts=0
    def visit(i,fact,g):
        nonlocal attempts
        attempts+=1
        if attempts>20000:return None
        if not evaluate(fact,"class",cl,cfg):return None
        if i==len(choices):
            w=1.
            for rule in rules:
                if matching(rule.get("when",{}),fact):w*=rule.get("weights",{}).get(cl,1)
            return (g,min(w,1e9)) if w>0 else None
        key,vals,distinct=choices[i]
        for v in vals:
            if any(v==g.get(k,fact.get("group:"+k)) for k in distinct):continue
            res=visit(i+1,{**fact,"group:"+key:v},{**g,key:v})
            if res is not None:return res
        return None
    return visit(0,identity,{})

def group_choice(state,overrides):
    cfg=config()
    dims=_peek("groupings",[])
    if not dims:return {}
    f=faction_for(state,_peek("factions",{}))
    identity=facts(state,f)
    v=legal_group_choice(identity,state["archetype"],cfg,dims,overrides.get("groups",{}),state.get("seed"))
    if v is None:raise ValueError("No compatible secondary grouping")
    return v[0]

def candidates(faction,subtype=None,*,data=None,groups=None,only_class=None):
    if data is None:data={k:_peek(k,{} if k!='classes' else []) for k in ('classes','species','compatibility','groupings','anatomy')}
    profiles=data.get('species',{});p=profiles.get(faction,{})
    base=p.get('allowed_classes',[x['id'] for x in data['classes']])
    cfg=data.get('compatibility',{});out={}
    from .anatomy import allowed_class,variant,config as anatomy_config
    v=variant(faction,subtype,data) if anatomy_config(data) else None
    static={"faction":faction,"species":p.get("species"),"subtype":subtype,"group:faction":faction}
    if v:static.update(anatomy=v["anatomy_id"],size=v["size_id"],movement=v["movement_ids"],habitat=v["habitat_ids"],taxon=v["taxon_id"],variant_kind=v["variant_kind"])
    # Avoid scanning unrelated subtype rules for every candidate. Conditions
    # on class and not-yet-selected secondary groupings are still evaluated
    # by the existing bounded group solver.
    cfg={**cfg,"rules":[r for r in cfg.get("rules",[]) if r["target"]=="class" and matching({k:vals for k,vals in r.get("when",{}).items() if k in static},static)]}
    for cl in ([only_class] if only_class is not None and only_class in base else [] if only_class is not None else base):
        if not allowed_class(faction,subtype,cl,data):continue
        identity={'faction':faction,'species':p.get('species'),'subtype':subtype,'class':cl,'group:faction':faction}
        if v:identity.update(anatomy=v['anatomy_id'],size=v['size_id'],movement=v['movement_ids'],habitat=v['habitat_ids'],taxon=v['taxon_id'],variant_kind=v['variant_kind'])
        identity.update({'group:'+k:v for k,v in (groups or {}).items() if k!='faction'})
        selection=legal_group_choice(identity,cl,cfg,data.get("groupings",[]),groups)
        if selection is not None:out[cl]=selection[1]
    return out

def matrix(data=None):
    if data is None:data={k:_peek(k,{} if k!='classes' else []) for k in ('classes','factions','species','compatibility','groupings','anatomy')}
    result={}
    for f in data['factions']['factions']:
        p=data.get('species',{}).get(f,{})
        subs={s['id']:candidates(f,s['id'],data=data) for s in p.get('subtypes',[])}
        ws=candidates(f,data=data)
        if subs:
            ws={cl:max((v.get(cl,0) for v in subs.values())) for cl in p['allowed_classes'] if any(cl in v for v in subs.values())}
        result[f]={'classes':list(ws),'weights':ws,'subtypes':{k:list(v) for k,v in subs.items()}}
    return result

def state_class_allowed(state,cl=None):
    f=faction_for(state,_peek("factions",{}));wanted=cl or state['archetype'];return wanted in candidates(f,state.get('subtype'),groups=state.get('groups'),only_class=wanted)

def legacy_state(state):
    return not state.get('compatibility_version')

def freeze(state):
    if legacy_state(state):
        if read('factions',{}).get('legacy_seed_assignment'):state['faction_id']=faction_for(state,_peek("factions",{}))
        state['legacy_compatibility']={'archetype':state.get('archetype'),'abilities':sorted(state.get('abilities',{})),
              'equipment':sorted(i.get('id','') for i in state.get('equipment',{}).values() if isinstance(i,dict)),'talents':sorted(state.get('talents',{}))}
        state['compatibility_version']=VERSION

def legacy_ids(state,key):
    if legacy_state(state):
        if key=='equipment':return {i.get('id') for i in state.get('equipment',{}).values() if isinstance(i,dict)}
        return set(state.get(key,{}))
    return set(state.get('legacy_compatibility',{}).get(key,[]))

def preserved_class(state):
    return legacy_state(state) or state.get('legacy_compatibility',{}).get('archetype')==state.get('archetype')

def validate(data):
    from .module_registry import require,number
    from .groupings import known_group_requirements
    cfg=data.get('compatibility')
    if cfg is None:return
    require(isinstance(cfg,dict) and cfg.get('version')==VERSION and isinstance(cfg.get('rules'),list) and len(cfg['rules'])<=1000,'Invalid compatibility configuration')
    groups=known_group_requirements(data)
    cl={x['id'] for x in data['classes']};ab={x['id'] for x in data['abilities']}
    profiles=data.get('species',{})
    known={'class':cl,'faction':set(data['factions']['factions']),'species':{p['species'] for p in profiles.values()},'subtype':{s['id'] for p in profiles.values() for s in p['subtypes']},**groups}
    from .anatomy import known_requirements
    anatomy_known=known_requirements(data)
    if anatomy_known:known.update(anatomy=anatomy_known['anatomies'],size=anatomy_known['sizes'],movement=anatomy_known['movements'],habitat=anatomy_known['habitats'],taxon=anatomy_known['taxa'],variant_kind={'species','subspecies','breed'})
    gear=data.get('gear_rules',{});bases=gear.get('bases',{});base_ids=(set(bases)|{v for k,rows in bases.items() for x in rows for v in (x['id'],k+':'+x['id'])}) if isinstance(bases,dict) else {x['id'] for x in bases}
    graph=data['talents'];trees=graph.get('trees',[]) if graph.get('format')=='graph' else [dict(id=cls+'_'+x['id']) for cls,rows in graph.items() for x in rows]
    sm=data.get('summons',{});templates=sm.get('templates',{});summons=set(templates) if isinstance(templates,dict) else {x['id'] for x in templates}
    targets={'class':cl,'ability':ab,'equipment':{x['id'] for x in data['equipment']}|set(gear.get('categories',{}))|base_ids,'talent':{t['id'] for t in trees}|{n['id'] for t in trees for n in t.get('nodes',[])},'summon':summons}
    for r in cfg['rules']:
        require(isinstance(r,dict) and set(r)<={'target','when','allow','deny','weights'} and r.get('target') in TARGETS,'Invalid compatibility rule')
        when=r.get('when',{});require(isinstance(when,dict),'Invalid compatibility selectors')
        for k,values in when.items():
            require(k in known and isinstance(values,list) and values and all(isinstance(v,str) and v in known[k] for v in values),'Unknown compatibility selector '+str(k))
        ids=targets[r['target']]
        for k in ('allow','deny'):
            if k in r:require(isinstance(r[k],list) and all(isinstance(v,str) and v in ids for v in r[k]),'Unknown compatibility '+k+' target')
        weights=r.get('weights',{});require(isinstance(weights,dict) and (not weights or r['target']=='class'),'Invalid compatibility weights')
        for k,v in weights.items():
            require(k in cl,'Unknown weighted class');number(v,0,1000,'class weight')
    m=matrix(data)
    require(set().union(*(set(x['classes']) for x in m.values()))==cl,'Compatibility excludes entire class')
    for f,entry in m.items():
        require(bool(entry['classes']),'No legal class for '+f)
        for sub,ids in entry['subtypes'].items():require(bool(ids),'No legal class for '+f+'/'+sub)
        for sub,ids in (entry['subtypes'].items() if entry['subtypes'] else [(None,entry['classes'])]):
            for cls in ids:
                profile=profiles.get(f,{})
                fact={'class':cls,'faction':f,'group:faction':f,'species':profile.get('species'),'subtype':sub}
                from .anatomy import variant,ability_allowed
                av=variant(f,sub,data) if anatomy_known else None
                if av:fact.update(anatomy=av['anatomy_id'],size=av['size_id'],movement=av['movement_ids'],habitat=av['habitat_ids'],taxon=av['taxon_id'],variant_kind=av['variant_kind'])
                def eligible(a):
                    if a['category']=='passive' or a['rank']!=1 or a['level']!=1:return False
                    for key,v in (('classes',cls),('factions',f),('species',profile.get('species')),('subtypes',sub)):
                        if a.get(key) and v not in a[key]:return False
                    return ability_allowed({'faction_id':f,'subtype':sub},a,data) and evaluate(fact,'ability',a['id'],cfg)
                require(any(eligible(a) for a in data['abilities']),'No starting ability for '+f+'/'+cls)
    def walk(v):
        if isinstance(v,dict):
            if v.get('faction_id') and v.get('archetype') and v['faction_id'] in m:
                require(v['archetype'] in (m[v['faction_id']]['subtypes'].get(v.get('subtype'),[]) if v.get('subtype') else m[v['faction_id']]['classes']),'Illegal authored enemy '+str(v.get('id',v.get('name',''))))
            for x in v.values():walk(x)
        elif isinstance(v,list):
            for x in v:walk(x)
    for k in ('campaign','bosses','raids','world_rules'):walk(data.get(k,{}))
