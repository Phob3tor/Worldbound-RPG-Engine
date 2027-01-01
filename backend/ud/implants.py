"""Optional server-authoritative fictional body component inventory. No real-world procedures."""
from __future__ import annotations
import copy, hashlib, json, random, secrets, asyncio, math
from collections import Counter
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import select
from .db import Account,Character,Entry,Media,Session,get_db,uid,now
from .auth import account
from .content import read,module_scope
from .gear_rules import gear_lock
from .progression import is_progression
from .crafting import _cost,charge,refund,balance,affordable
router=APIRouter(prefix='/api/implants')
KIND='implant';PRESET='implant_preset'
STAT_KEYS={'attack','defense','initiative','hp','precision','healing_power','shield_power','status_accuracy','status_resistance','accuracy','evasion','crit'}
POOLS={'power_supply','heat_headroom','neural_headroom','stamina','focus','digital_integrity','adaptation'}
def cfg(data=None):
    from .compatibility import _peek
    raw=_peek('implants',{}) if data is None else data.get('implants',{})
    return raw if raw.get('enabled') is True else {}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def validate(data):
    c=cfg(data)
    if not c:return {}
    need(set(c)=={'enabled','slots','bodies','categories','prefixes','manufacturers','models','tags','organic_paths','max_inventory','max_presets','upgrade_material','repair_material','organic_material','condition_labels','capacity_classes'},'Invalid implant configuration')
    slots=c['slots'];bodies=c['bodies'];cats=c['categories'];tags=c['tags']
    need(16<=len(slots)<=80 and all(isinstance(s,dict) and set(s)=={'name','visible'} and isinstance(s['name'],str) and type(s['visible']) is bool for s in slots.values()),'Invalid implant slots')
    need(1<=len(bodies)<=80 and all(set(b)=={'slots','capacity'} and len(b['slots'])==len(set(b['slots'])) and set(b['slots'])<=set(slots) and type(b['capacity']) is int and 6<=b['capacity']<=30 for b in bodies.values()),'Invalid component architecture')
    need(1<=len(cats)<=40 and len(set(tags))==len(tags),'Invalid implant categories')
    for key,v in cats.items():
        need(set(v)=={'name','noun','slots','forms','tags','stat','active','organic','visible'} and set(v['slots'])<=set(slots) and set(v['forms'])<=set(bodies) and set(v['tags'])<=set(tags) and v['stat'] in STAT_KEYS,'Invalid category')
        a=v['active'];need(a['id']=='implant_'+key and a['category'] in ('direct','support') and a['target'] in ('enemy','self','ally') and a['ap']==2 and a['cooldown']>=3 and a['classes']==[] and a['max_level']==1 and set(a['resource_costs'])<=POOLS and all(type(n) is int and 1<=n<=4 for n in a['resource_costs'].values()),'Invalid component ability')
        for e in a['effects']:
            if e['op']=='status':
                need(e.get('status')=='overclocked' and e.get('duration')==2 and e.get('chance')==1 and key=='power_modules','Invalid implant overclock')
                continue
            need(e['op'] in ('heal','shield','damage','resource') and isinstance(e['power'],(float,int)) and 0<e['power']<=(3 if e['op']=='resource' else 1),'Invalid component effect')
            if e['op']=='resource':need(e['resource'] in POOLS,'Invalid resource')
    for key in ('prefixes','manufacturers','models'):need(len(set(c[key]))==len(c[key]) and 1<=len(c[key])<=200 and all(isinstance(x,str) and 1<=len(x)<=80 for x in c[key]),'Invalid name pools')
    need(1<=c['max_inventory']<=1500 and 1<=c['max_presets']<=100 and len(c['condition_labels'])==3 and 1<=len(c['organic_paths'])<=20 and all(x['stat'] in STAT_KEYS for x in c['organic_paths']),'Invalid limits')
    return c
def require():
    if not cfg():raise HTTPException(404,'Cyberware is disabled for this module')
def ability_defs():
    return {v['active']['id']:copy.deepcopy(v['active']) for v in cfg().get('categories',{}).values()}
def original_form(state):
    return state.get('neon_identity',{}).get('orig_body_form') or state.get('faction_id') or state.get('species')
def architecture(state):
    c=cfg();b=c.get('bodies',{}).get(original_form(state),{});slots=b.get('slots',[])
    # Identity form may choose explicit nonhumanoid profile architecture.
    profile=str(state.get('form',''))+' '+str(state.get('subtype',''))
    if original_form(state) in ('androids','transferred_minds','full_conversion_cyborgs') and (state.get('anatomy_id')=='machine' or any(t in profile.lower() for t in ('nonhumanoid','non_humanoid','quadruped','arachnid','crawler','drone','orbital'))):
        b=c['bodies'].get('autonomous_machines',b);slots=b.get('slots',[])
    return list(slots)
def capacity(state):
    c=cfg();b=c.get('bodies',{}).get(original_form(state),{})
    if not b:return 0
    base=b['capacity']+min(5,max(0,int(state.get('level',1))-1)//12)+min(3,max(0,int(state.get('rank',1))-1)//2)
    if state.get('archetype') in c['capacity_classes']:base+=2
    # Authored individualization (traits/talents/potential contribute only bounded bonuses).
    try:
        traits=set(state.get('traits',[]));potential=state.get('attribute_potential',{})
        base+=min(3,2*int('neon_trait_high_compatibility' in traits)+int('neon_trait_cybernetic_affinity' in traits))-int('neon_trait_technological_skeptic' in traits)
        base+=int(bool(state.get('talents')))+int(isinstance(potential,dict) and sum(x in ('S','A') for x in potential.values())>=3)
    except (TypeError,ValueError):pass
    return min(32,max(6,base))
def roll(seed,quality,category=None):
    c=cfg();r=random.Random(seed);cats=c['categories'];random_category=r.choice(list(cats));category=category or random_category;d=cats[category]
    rarity=max(1,min(6,int(quality)+r.choice([-1,0,0,0,1])));manufacturer=r.choice(c['manufacturers']);model=r.choice(c['models']);prefix=r.choice(c['prefixes'])
    power=1+r.randrange(3);heat=1+r.randrange(3);need_=1+(rarity+1)//3+r.randrange(2)
    tags=list(d['tags']);tag=r.choice(c['tags'])
    if tag not in tags:tags.append(tag)
    stat=d['stat'];bonus=round(.018+.005*rarity+r.randrange(4)*.003,3)
    drawback=r.choice(['','', 'focus','heat_headroom','neural_headroom','power_supply']) if rarity>=3 else ''
    return {'category':category,'name':f'{prefix} {d["noun"]} · {model} {r.randrange(10,100)}','manufacturer':manufacturer,'rarity':rarity,'capacity':need_,'power':power,'heat':heat,'stat':stat,'base_bonus':bonus,'tags':tags,'drawback':drawback,'ability':d['active']['id'] if rarity>=2 else None,'organic':d['organic'],'level':1}
def compatible(state,f,slot):
    d=cfg().get('categories',{}).get(f.get('category'),{})
    return bool(slot in architecture(state) and slot in d.get('slots',[]) and original_form(state) in d.get('forms',[]))
def canonical_summary(data,id):
    return {'id':id,'seed':data['seed'],'quality':data['quality'],'facts':copy.deepcopy(data['facts']),'level':data['level'],'condition':data['condition']}
def verified_summary(x):
    try:
        f=roll(x['seed'],x['quality'],x['facts']['category'])
        return set(x)=={'id','seed','quality','facts','level','condition'} and isinstance(x['id'],str) and type(x['seed']) is int and 0<=x['seed']<=2**53-1 and type(x['quality']) is int and 1<=x['quality']<=6 and f==x['facts'] and type(x['condition']) is int and 0<=x['condition']<=100 and type(x['level']) is int and 1<=x['level']<=5
    except (ValueError,TypeError,KeyError):return False
def active(state):
    if not cfg():return {}
    raw=state.get('implants',{})
    if not isinstance(raw,dict):return {}
    out={};ids=set();used=0
    for slot,x in sorted(raw.items()):
        if not isinstance(x,dict) or not verified_summary(x) or not compatible(state,x['facts'],slot) or x['id'] in ids:continue
        used+=x['facts']['capacity']
        if used>capacity(state):break
        out[slot]=x;ids.add(x['id'])
    return out
def visible_fragments(state):
    out=[]
    c=cfg()
    for slot,x in active(state).items():
        d=c['categories'][x['facts']['category']]
        if c['slots'][slot]['visible'] and d['visible'] and not d['organic']:
            out.append(f'Visible fictional {d["noun"].lower()} at {c["slots"][slot]["name"].lower()}, integrated into body silhouette; no exposed internal anatomy')
    return out
def current_body_form(state):
    orig=original_form(state)
    if orig not in ('humans','clones','bioengineered_humans','lightly_augmented_humans','cyborgs'):return orig
    count=sum(not x['facts']['organic'] for x in active(state).values())
    derived='full_conversion_cyborgs' if count>=10 else 'cyborgs' if count>=4 else 'lightly_augmented_humans' if count else orig
    order={'humans':0,'clones':0,'bioengineered_humans':0,'lightly_augmented_humans':1,'cyborgs':2,'full_conversion_cyborgs':3}
    return derived if count and order.get(derived,0)>order.get(orig,0) else orig
def organic_state(state):
    raw=state.get('organic_development',{})
    c=cfg();known={x['id'] for x in c.get('organic_paths',[])}
    if not isinstance(raw,dict) or len(raw)>len(known):return {}
    values={k:v for k,v in raw.items() if k in known and type(v) is int and 1<=v<=3}
    if sum(values.values())>12:return {}
    return values
def implant_effects(state):
    if not cfg():return None
    loadout=active(state);mods=Counter();pools=Counter();tags=Counter();abilities=set();power=heat=0;by_cat=Counter();c=cfg()
    for slot,x in loadout.items():
        f=x['facts'];power+=f['power'];heat+=f['heat']
        if x['condition']<15:continue
        by_cat[f['category']]+=1
        factor=(.65+min(100,x['condition'])/285)*(1+.12*(x['level']-1))/by_cat[f['category']]
        mods[f['stat']]+=f['base_bonus']*factor;tags.update(f['tags'])
        if f['ability']:abilities.add(f['ability'])
        if f['drawback']:pools[f['drawback']]-=1
    # Every two differently installed compatible categories activate a capped pair synergy.
    map_={'precision':'accuracy','speed':'initiative','defense':'defense','signal':'status_accuracy','neural':'status_accuracy','biomechanical':'evasion','synthetic':'hp','organic_compatibility':'healing_power'}
    synergies=[]
    for tag,num in tags.items():
        if num<2:continue
        synergies.append(tag)
        if tag in map_:mods[map_[tag]]+=.012
        elif tag=='efficiency':pools['power_supply']+=1
        elif tag=='thermal_management':pools['heat_headroom']+=1
    if power>=9:pools['power_supply']-=1
    if heat>=9:pools['heat_headroom']-=1
    if len(loadout)>=5:pools['neural_headroom']-=1
    traits=set(state.get('traits',[]))
    if loadout:
        for trait,pool in [('neon_trait_neural_efficiency','neural_headroom'),('neon_trait_heat_tolerant','heat_headroom'),('neon_trait_efficient_power_usage','power_supply')]:
            if trait in traits:pools[pool]+=1
        if 'neon_trait_systems_fragility' in traits:pools['heat_headroom']-=1
        if 'neon_trait_overclock_enthusiast' in traits:pools['power_supply']+=1;pools['heat_headroom']-=1
    # Trained organic characters retain comparable finite benefits. Reduce crossover rather than hard banning.
    organic=organic_state(state);mult=1 if len(loadout)==0 else .7 if len(loadout)<=2 else .35
    if 'neon_trait_adaptive_biology' in traits or 'neon_trait_organic_resilience' in traits:mult*=1.15
    for d in c['organic_paths']:mods[d['stat']]+=.033*organic.get(d['id'],0)*mult
    mastery=sum(organic.values())/12*mult
    passives=[]
    if mastery:
        passives=[{'op':'round_heal','power':round(min(.035,.022*mastery+.003*organic.get('enhanced_recovery',0)*mult),4)}, {'op':'opening_shield','power':round(min(.10,.06*mastery+.012*organic.get('natural_resistance',0)*mult),4)}]
        for k,v in {'attack':.06,'hp':.06,'defense':.06,'initiative':.05,'accuracy':.05,'evasion':.04}.items():mods[k]+=v*mastery
        for pool in ('stamina','focus','adaptation'):pools[pool]+=int(2*mastery)
    # Equipment changes selected permanent class actions, never edits learned list.
    modifiers={}
    if tags['precision']>=2 or tags['efficiency']>=2 or mastery:
        from .compatibility import _peek
        known={x['id'] for x in _peek('abilities',[])}
        learned=[x for x in state.get('abilities',[]) if x in known] if isinstance(state.get('abilities'),(dict,list)) else []
        if learned and mastery:
            for k in learned:modifiers[k]={'power_bonus':round(min(.12,.10*mastery),4)}
        if learned and tags['precision']>=2:modifiers[learned[0]]={'power_bonus':min(.12,modifiers.get(learned[0],{}).get('power_bonus',0)+.04)}
        if learned and tags['efficiency']>=2:modifiers[learned[-1]]={**modifiers.get(learned[-1],{}),'costs':{'power_supply':-1}}
    return {'mods':{k:round(max(-.12,min(.12,v)),4) for k,v in mods.items() if v},'abilities':sorted(abilities),'resource_mods':{k:max(-3,min(3,v)) for k,v in pools.items() if v},'ability_modifiers':modifiers,'passive_effects':passives,'tags':sorted(tags),'synergies':sorted(synergies),'power_use':power,'heat_load':heat,'capacity_used':sum(x['facts']['capacity'] for x in loadout.values()),'capacity':capacity(state),'organic':organic,'current_body_form':current_body_form(state),'visible':visible_fragments(state)}
def snapshot(db,a,c):
    return implant_effects(c.state) if cfg() and c.owner==a.id else None
def rows(db,a,kind=KIND):
    return list(db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==kind).order_by(Entry.created,Entry.id)))
def entry(db,a,id,kind=KIND):
    r=db.get(Entry,id)
    if not r or r.owner!=a.id or r.kind!=kind:raise HTTPException(404,'Cyberware record not found')
    return r
def owner(db,a,id):
    from .roster import own
    c=own(db,id,a.id)
    if c.enemy or c.archived:raise HTTPException(409,'Choose an active owned character')
    return c
def available(db,a,c):
    from .expeditions import busy_members
    if c.id in busy_members(db,a):raise HTTPException(409,'Character is busy')
    # Current battle snapshot cannot change during combat.
    from .db import Battle
    for b in db.scalars(select(Battle).where(Battle.owner==a.id,Battle.status=='active')):
        if c.id in json.dumps(b.state):raise HTTPException(409,'Character is in an active battle')
def new_item(db,a,seed,quality,source,cat=None):
    c=cfg();allrows=rows(db,a)
    if len(allrows)>=c['max_inventory']:return None
    if any(x.data['seed']==seed and x.data['source']==source for x in allrows):return None
    facts=roll(seed,quality,cat);d={'version':1,'seed':seed,'quality':quality,'facts':facts,'source':source,'level':1,'condition':random.Random(seed^0xABC).randint(65,100),'installed':None,'favorite':False,'locked':False,'archived':False,'revision':0,'image':None,'description':None,'generation':{'status':'idle'}}
    e=Entry(id=uid(),owner=a.id,kind=KIND,name=facts['name'],data=d);db.add(e);db.flush();return e
def award(db,a,seed,quality,source,chance_override=None):
    if not cfg():return None
    seed=int(seed)%(2**53);quality=max(1,min(6,int(quality)))
    rate=.40 if source.get('mode') in ('raid','boss') else .25
    if chance_override is not None:rate=chance_override
    if random.Random(seed^0x119).random()>=rate:return None
    e=new_item(db,a,seed,quality,source)
    return {'id':e.id,'name':e.name,'category':e.data['facts']['category'],'rarity':e.data['facts']['rarity']} if e else None
def public(e):
    return {'id':e.id,'name':e.name,**{k:copy.deepcopy(v) for k,v in e.data.items() if k!='generation'},'generation':{k:v for k,v in e.data['generation'].items() if k in ('status','step','error')}}
def wallet_cost(a,material=None,n=0,tp=0):
    return _cost({'training':tp,'materials':{material:n} if material and n else {}}) if is_progression(a) else _cost({})
def sync_char(db,a,c,plan,*,record=True):
    old=copy.deepcopy(c.state);s=copy.deepcopy(old);prev=old.get('implants',{});s['implants']={slot:canonical_summary(e.data,e.id) for slot,e in plan.items()}
    for slot,e in plan.items():
        d=copy.deepcopy(e.data);d['installed']={'character':c.id,'slot':slot};d['revision']+=1;e.data=d
    for slot,x in prev.items():
        if x['id'] not in {e.id for e in plan.values()}:
            e=entry(db,a,x['id']);d=copy.deepcopy(e.data);d['installed']=None;d['revision']+=1;e.data=d
    if record and prev!=s['implants']:
        from .chronicle import record as chron
        chron(s,'neon_body_modification',key=uid(),details={'previous_form':str(current_body_form(old)),'current_form':str(current_body_form(s)),'installed':len(plan),'label':'Cyberware configuration changed'})
    c.state=s
def plan_for(db,a,c,items):
    if len(items)>len(architecture(c.state)) or len(set(items.values()))!=len(items):raise ValueError('Duplicate or invalid implant slots')
    result={}
    for slot,id in items.items():
        e=entry(db,a,id);d=e.data
        need(not d['archived'] and (not d['installed'] or d['installed']['character']==c.id),'Implant is archived or installed on another character')
        need(compatible(c.state,d['facts'],slot),'Incompatible body slot or form')
        result[slot]=e
    used=sum(e.data['facts']['capacity'] for e in result.values());need(used<=capacity(c.state),'Augmentation capacity exceeded')
    old=c.state.get('implants',{})
    for slot,x in old.items():
        e=entry(db,a,x['id'])
        if e.data['locked'] and (slot not in result or result[slot].id!=e.id):raise ValueError('Locked installed implant')
    v=copy.deepcopy(c.state);v['implants']={slot:canonical_summary(e.data,e.id) for slot,e in result.items()}
    return result,implant_effects(v)
class Plan(BaseModel):
    character:str;items:dict[str,str]=Field(max_length=80)
class Action(BaseModel):
    action:str;revision:int=Field(ge=0,strict=True)
class Preset(Plan):
    name:str=Field(min_length=1,max_length=100)
class Acquire(BaseModel):
    category:str|None=None
class Organic(BaseModel):
    character:str;path:str;reset:bool=False
@router.get('')
def catalog(db=Depends(get_db),a:Account=Depends(account)):
    require();return {'items':[public(e) for e in rows(db,a)],'characters':[{'id':x.id,'name':x.name,'portrait':x.portrait,'form':original_form(x.state),'slots':architecture(x.state),'installed':x.state.get('implants',{}),'effects':implant_effects(x.state)} for x in db.scalars(select(Character).where(Character.owner==a.id,Character.deleted.is_(False),Character.enemy.is_(False),Character.archived.is_(False)))],'presets':[{'id':e.id,**e.data} for e in rows(db,a,PRESET)],'slots':cfg()['slots'],'categories':cfg()['categories'],'organic_paths':cfg()['organic_paths'],'wallet':balance(db,a),'limit':cfg()['max_inventory'],'sandbox':not is_progression(a)}
@router.post('/acquire')
def acquire(b:Acquire,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        db.refresh(a)
        if b.category is not None and b.category not in cfg()['categories']:raise HTTPException(422,'Unknown implant category')
        if len(rows(db,a))>=cfg()['max_inventory']:raise HTTPException(409,'Cyberware inventory full')
        cost=wallet_cost(a,cfg()['repair_material'],3,2);charge(db,a,cost)
        e=new_item(db,a,secrets.randbelow(2**53),random.randint(1,4) if is_progression(a) else random.randint(1,6),{'mode':'clinic'},b.category);db.commit();return public(e)
@router.post('/preview')
def preview(b:Plan,db=Depends(get_db),a:Account=Depends(account)):
    require();c=owner(db,a,b.character)
    try:_,effects=plan_for(db,a,c,b.items);return {'allowed':True,'before':implant_effects(c.state),'after':effects}
    except ValueError as exc:return {'allowed':False,'reason':str(exc),'before':implant_effects(c.state)}
@router.post('/apply')
def apply(b:Plan,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        c=owner(db,a,b.character);available(db,a,c)
        try:plan,effects=plan_for(db,a,c,b.items)
        except ValueError as exc:raise HTTPException(409,str(exc))
        sync_char(db,a,c,plan);db.commit();return effects
@router.post('/presets')
def save_preset(b:Preset,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        c=owner(db,a,b.character)
        try:plan_for(db,a,c,b.items)
        except ValueError as exc:raise HTTPException(409,str(exc))
        if len(rows(db,a,PRESET))>=cfg()['max_presets']:raise HTTPException(409,'Implant preset limit reached')
        e=Entry(owner=a.id,kind=PRESET,name=b.name,data=b.model_dump());db.add(e);db.commit();return {'id':e.id,**e.data}
@router.delete('/presets/{id}')
def delete_preset(id:str,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:db.delete(entry(db,a,id,PRESET));db.commit();return {'deleted':True}
@router.post('/organic')
def organic(b:Organic,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        c=owner(db,a,b.character);available(db,a,c);db.refresh(a);s=copy.deepcopy(c.state)
        d=organic_state(s)
        if original_form(s) in ('androids','autonomous_machines','digital_entities','holographic_beings','transferred_minds','full_conversion_cyborgs'):raise HTTPException(409,'Organic development requires biological form')
        if b.reset:d={}
        else:
            if b.path not in {x['id'] for x in cfg()['organic_paths']} or d.get(b.path,0)>=3 or sum(d.values())>=12:raise HTTPException(409,'Organic training limit reached')
            charge(db,a,wallet_cost(a,cfg()['organic_material'],1+d.get(b.path,0),1));d[b.path]=d.get(b.path,0)+1
        s['organic_development']=d;c.state=s;db.commit();return implant_effects(s)
@router.post('/item/{id}/action')
def item_action(id:str,b:Action,db=Depends(get_db),a:Account=Depends(account)):
    require()
    with gear_lock:
        db.refresh(a);e=entry(db,a,id);d=copy.deepcopy(e.data)
        if d['revision']!=b.revision:raise HTTPException(409,'Cyberware revision changed')
        action=b.action
        if d['installed']:c=owner(db,a,d['installed']['character']);available(db,a,c)
        else:c=None
        if action in ('favorite','locked'):d[action]=not d[action]
        elif action=='archive':
            if c or d['locked']:raise HTTPException(409,'Remove and unlock implant first')
            d['archived']=not d['archived']
        elif action=='sell':
            if c or d['locked'] or d['favorite'] or d['generation']['status'] in ('queued','running'):raise HTTPException(409,'Remove and unlock implant before selling')
            if is_progression(a):refund(db,a,_cost({'materials':{cfg()['repair_material']:1}}))
            for p in rows(db,a,PRESET):
                if id in p.data['items'].values():db.delete(p)
            db.delete(e);db.commit();return {'sold':True}
        elif action in ('upgrade','maintain','repair'):
            if d['archived']:raise HTTPException(409,'Restore archived implant first')
            if action=='upgrade':
                if d['level']>=5:raise HTTPException(409,'Maximum component level')
                charge(db,a,wallet_cost(a,cfg()['upgrade_material'],d['level']+1,d['level']));d['level']+=1
            else:
                if d['condition']>=100:raise HTTPException(409,'Already in excellent condition')
                charge(db,a,wallet_cost(a,cfg()['repair_material'],1 if action=='maintain' else 2));d['condition']=min(100,d['condition']+(25 if action=='maintain' else 100))
        else:raise HTTPException(422,'Unknown cyberware action')
        d['revision']+=1;e.data=d
        if c:
            s=copy.deepcopy(c.state);s['implants'][d['installed']['slot']]=canonical_summary(d,e.id);c.state=s
        db.commit();return public(e)
def wear(db,a,c,receipt_id):
    """Bounded once per settled encounter; no permanent destruction."""
    if not cfg() or not c.state.get('implants'):return
    s=copy.deepcopy(c.state)
    if s.get('implant_last_wear')==receipt_id:return
    s['implant_last_wear']=receipt_id
    for slot,x in active(s).items():
        e=db.get(Entry,x['id'])
        if not e or e.owner!=a.id or e.kind!=KIND or e.data.get('installed')!={'character':c.id,'slot':slot}:continue
        d=copy.deepcopy(e.data);d['condition']=max(1,d['condition']-1);d['revision']+=1;e.data=d;s['implants'][slot]=canonical_summary(d,e.id)
    c.state=s
def detach_character(db,a,c):
    if not cfg():return
    for x in c.state.get('implants',{}).values():
        e=db.get(Entry,x['id'])
        if e and e.owner==a.id and e.kind==KIND:
            d=copy.deepcopy(e.data);d['installed']=None;d['revision']+=1;e.data=d
    for p in rows(db,a,PRESET):
        if p.data['character']==c.id:db.delete(p)
    s=copy.deepcopy(c.state);s['implants']={};c.state=s
def ensure_capacity(state):
    if cfg() and state.get('implants') and state['implants']!=active(state):raise ValueError('Remove implants before reducing augmentation capacity or changing body compatibility')
def validate_state(s):
    if not cfg():
        need(not any(k in s for k in ('implants','organic_development','implant_last_wear')),'Cyberware unavailable in this world');return
    need(s.get('implants',{})==active(s),'Invalid installed implant snapshot or capacity')
    organic=s.get('organic_development',{});need(organic==organic_state(s) and sum(organic.values())<=12,'Invalid organic development')
    if organic:need(original_form(s) not in ('androids','autonomous_machines','digital_entities','holographic_beings','transferred_minds','full_conversion_cyborgs'),'Incompatible organic development')
    if 'implant_last_wear' in s:need(isinstance(s['implant_last_wear'],str) and len(s['implant_last_wear'])<=100,'Invalid wear receipt')
def portable_export(d,media):
    d=copy.deepcopy(d);d['generation']={'status':'complete' if d['image'] in media and d['description'] else 'idle'}
    if d['image'] not in media:d['image']=None
    return d
def portable_records(entries,characters,media):
    records={};char={x['id']:x for x in characters};expected={};count=0;pcount=0
    for x in characters:
        validate_state(x['state'])
        for slot,s in x['state'].get('implants',{}).items():
            need(s['id'] not in expected,'Duplicate implant link');expected[s['id']]=(x['id'],slot,s)
    for e in entries:
        if e.get('kind') not in (KIND,PRESET):continue
        need(cfg() and e['id'] not in records and e['id'] not in char and e['id'] not in media,'Invalid cyberware record')
        d=e['data']
        if e['kind']==KIND:
            count+=1;need(set(d)=={'version','seed','quality','facts','source','level','condition','installed','favorite','locked','archived','revision','image','description','generation'} and d['version']==1 and verified_summary(canonical_summary(d,e['id'])),'Invalid implant roll')
            need(all(type(d[k]) is bool for k in ('favorite','locked','archived')) and type(d['revision']) is int and 0<=d['revision']<=10**9 and (d['image'] is None or d['image'] in media) and (d['description'] is None or isinstance(d['description'],str) and len(d['description'])<=1200),'Invalid implant metadata')
            need(isinstance(d['source'],dict) and len(json.dumps(d['source']))<=1000 and d['generation'] in ({'status':'idle'},{'status':'complete'}),'Invalid implant provenance or generation')
            if d['installed']:
                link=expected.pop(e['id'],None)
                need(link and d['installed']=={'character':link[0],'slot':link[1]} and canonical_summary(d,e['id'])==link[2] and not d['archived'],'Invalid implant binding')
            else:need(e['id'] not in expected,'Missing implant binding')
        else:pcount+=1
        records[e['id']]=(e['kind'],d)
    need(not expected,'Missing installed implant inventory record')
    if cfg():need(count<=cfg()['max_inventory'] and pcount<=cfg()['max_presets'],'Cyberware storage limits exceeded')
    for kind,d in records.values():
        if kind!=PRESET:continue
        need(set(d)=={'character','items','name'} and d['character'] in char and isinstance(d['name'],str) and 1<=len(d['name'])<=100 and isinstance(d['items'],dict) and len(set(d['items'].values()))==len(d['items']),'Invalid implant preset')
        state=char[d['character']]['state'];used=0
        for slot,id in d['items'].items():
            need(id in records and records[id][0]==KIND and compatible(state,records[id][1]['facts'],slot),'Invalid preset component')
            used+=records[id][1]['facts']['capacity']
        need(used<=capacity(state),'Preset exceeds augmentation capacity')
    return records

class Generate(BaseModel):
    replace:bool=False
@router.post('/item/{id}/generate')
def generate(id:str,b:Generate=Generate(),db=Depends(get_db),a:Account=Depends(account)):
    from .gear_generation import _settings
    require()
    with gear_lock:
        db.refresh(a);e=entry(db,a,id);d=copy.deepcopy(e.data);g=d['generation']
        if g.get('status') in ('queued','running'):return public(e)
        if sum(x.data['generation'].get('status') in ('queued','running') for x in rows(db,a))>=30:raise HTTPException(409,'Cyberware generation queue full')
        if not b.replace and d['image'] and d['description']:return public(e)
        retry=g.get('status')=='failed';d['generation']={'status':'queued','step':'waiting','settings':_settings(a),'replace':bool(g.get('replace')) if retry else b.replace}
        if retry:
            for k in ('image_done','lore_done'):
                if g.get(k):d['generation'][k]=True
        e.data=d;db.commit();return public(e)
def _update(id,patch,fields=None):
    with gear_lock,Session() as db:
        e=db.get(Entry,id)
        if not e or e.kind!=KIND:return False
        d=copy.deepcopy(e.data);d['generation'].update(patch);d.update(fields or {});e.data=d;db.commit();return True
def resume_jobs():
    with gear_lock,Session() as db:
        for e in db.scalars(select(Entry).where(Entry.kind==KIND,Entry.data['generation']['status'].as_string()=='running')):
            d=copy.deepcopy(e.data);g=d['generation']
            if g.get('portrait_prompt_id_submitting') or g.get('bio_submitting'):g.update(status='failed',step='failed',error='Generation interrupted; retry manually')
            else:g.update(status='queued',step='resuming')
            e.data=d
        db.commit()
def claim_job():
    with gear_lock,Session() as db:
        e=db.scalar(select(Entry).where(Entry.kind==KIND,Entry.data['generation']['status'].as_string()=='queued').order_by(Entry.created,Entry.id).limit(1))
        if not e:return None
        d=copy.deepcopy(e.data);d['generation'].update(status='running',step='starting');e.data=d;db.commit();return e.id
async def execute_job(id):
    from .art_direction import image_settings,compose_prompt
    from .flux import image_graph,image_client,wait_image,download_image,release_after_image
    from .comfy import profile_graph,extract_output,validate_graph,WorkflowError
    from .gear_generation import _client
    from .media import store_image
    from . import llm_management as llm
    with Session() as db:
        e=db.get(Entry,id)
        if not e or e.kind!=KIND:return
        a=db.get(Account,e.owner)
        if not a:return
        module=a.module_id;owner=a.id;d=copy.deepcopy(e.data)
    try:
        with module_scope(module):
            require();g=d['generation'];s=g['settings'];f=d['facts'];cat=cfg()['categories'][f['category']];seed=d['seed']
            facts={'name':f['name'],'category':cat['name'],'manufacturer':f['manufacturer'],'rarity':f['rarity'],'description':'Original fictional cyberpunk game component. No real-world design or medical instructions.'}
            if (not d['image'] or g.get('replace')) and not g.get('image_done'):
                settings=image_settings({**s,'height':s.get('width',256)},'equipment')
                prompt=(f"Depict one original fictional cyberpunk collectible component, {f['name']}, in the {cat['name']} category from the invented manufacturer {f['manufacturer']}. "
                        "Its actual visible silhouette is a complete, intact sealed artistic prop; the decorative external surfaces are legible, with a restrained futuristic material palette. "
                        "The single isolated object is centered horizontally and vertically on a uniform medium-gray background, with balanced margins and soft, even studio illumination. "
                        "Show only its unlettered exterior, as a fictional collectible object. No person, anatomical cutaway, diagram, practical procedure or other props.")
                actual=compose_prompt(settings,'equipment',prompt);settings['negative_prompt']=actual['negative_prompt'] or settings.get('negative_prompt','')
                _,p,graph,_=image_graph(settings,actual['prompt'],seed,composed=True)
                client=image_client(settings);out=await wait_image(client,graph,settings,g,persist=lambda patch,step:_update(id,{**patch,'step':step}))
                image=await download_image(client,extract_output(out,p),settings)
                with gear_lock,Session() as db:
                    e=db.get(Entry,id)
                    if not e or e.owner!=owner:return
                    updated=copy.deepcopy(e.data);updated['image']=store_image(db,owner,image,'implant-'+id+'.jpg',quality=settings.get('jpeg_quality',80),format=settings.get('output_format','jpeg'),compression=settings.get('image_compression',True));updated['generation'].update(image_done=True,step='image complete');e.data=updated;db.commit()
                await release_after_image(client,settings)
            if (not d['description'] or g.get('replace')) and not g.get('lore_done'):
                language={'en':'English','de':'German','es':'Spanish','fr':'French','it':'Italian'}.get(s.get('bio_language'),'English')
                user=f"WORLDBOUND_ARTIFACT_DESCRIPTION. Compose 2–3 short sentences of original fictional object flavor in {language}; no real technical or medical instructions, no mechanical game numbers. Object facts: {json.dumps(facts,ensure_ascii=False)}. Return only JSON object with description."
                system='You write original fictional RPG flavor text; never propose real-world procedures. Return JSON.'
                from .generation_timing import begin_phase
                begin_phase('text',s)
                cl=_client(s);cl.timeout=llm.timeout(s)
                for attempt in range(llm.retry_count(s)):
                    params=llm.llm_params(s,system,user,seed,attempt=attempt,token_cap=512,truncated=g.get("bio_truncated",False));name=llm.profile_name(s);p,graph,_=profile_graph(name,s.get('workflow_overrides',{}).get(name),params)
                    pid=g.get('bio_prompt_id')
                    if not pid:
                        errors=validate_graph(graph,await cl.objects())
                        if errors:raise WorkflowError('; '.join(errors))
                        _update(id,{'bio_submitting':True,'step':'lore submitting'});pid=await cl.submit(graph);_update(id,{'bio_submitting':False,'bio_prompt_id':pid,'step':'lore submitted'})
                    outputs=await cl.wait(pid);raw=extract_output(outputs,p)
                    try:desc=llm.description_result(raw)[:1200]
                    except (ValueError,TypeError):
                        g['bio_prompt_id']=None;g['bio_truncated']=llm.likely_truncated(raw,llm.extract_metrics(outputs,p));_update(id,{'bio_prompt_id':None,'bio_truncated':g['bio_truncated']})
                        if attempt==llm.retry_count(s)-1:
                            if not llm.fallback_enabled(s):raise WorkflowError('Cyberware lore JSON invalid; existing implant preserved')
                            from .narrative_text import fallback_description
                            desc=fallback_description(s.get('bio_language','en'),facts['name']);_update(id,{'bio_fallback':True})
                        else:continue
                    _update(id,{'lore_done':True},{'description':desc});break
            _update(id,{'status':'complete','step':'complete','settings':None,'error':None})
    except asyncio.CancelledError:raise
    except Exception as exc:_update(id,{'status':'failed','step':'failed','error':str(exc)[:300]})
def signature(state):
    return hashlib.sha256(json.dumps(visible_fragments(state),sort_keys=True).encode()).hexdigest()
@router.get('/portrait/{id}')
def portrait_preview(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .db import Job
    from .rpg import image_prompt
    require();c=owner(db,a,id)
    job=db.scalar(select(Job).where(Job.owner==a.id,Job.payload['implant_preview'].as_string()==id).order_by(Job.created.desc()).limit(1))
    return {'current':c.portrait,'visible':visible_fragments(c.state),'prompt':image_prompt(c.state),'candidate':job.result.get('portrait') if job and job.status=='complete' else None,'job':job.id if job else None,'status':job.status if job else 'idle','error':job.error if job else None,'stale':bool(job and (job.payload['implant_signature']!=signature(c.state) or job.payload.get('source_image')!=c.portrait)),'reference_supported':False}
@router.post('/portrait/{id}')
def queue_portrait(id:str,db=Depends(get_db),a:Account=Depends(account)):
    from .db import Job
    from .jobs import queue_lock
    from .art_direction import image_settings,compose_prompt
    from .rpg import image_prompt
    from .flux import image_graph,queue_limit
    from .generation_settings import normalize_generation_settings
    require()
    with queue_lock,gear_lock:
        c=owner(db,a,id);s=normalize_generation_settings(a.settings)
        existing=list(db.scalars(select(Job).where(Job.owner==a.id,Job.status.in_(('queued','running','paused')))))
        if any(j.payload.get('implant_preview')==id or j.payload.get('target')==id for j in existing):raise HTTPException(409,'Wait for existing portrait job')
        if len(existing)>=queue_limit(s):raise HTTPException(409,'Generation queue full')
        eff=image_settings(s,'character_portrait',subject=c.state)
        prompt=image_prompt(c.state)+' Actual installed visible modifications only: '+('; '.join(visible_fragments(c.state)) or 'none')+'. Preserve identity; no exposed internal components.'
        actual=compose_prompt(eff,'character_portrait',prompt);eff['negative_prompt']=actual['negative_prompt'] or eff.get('negative_prompt','')
        _,p,graph,_=image_graph(eff,actual['prompt'],c.state['seed'],composed=True)
        j=Job(id=uid(),owner=a.id,payload={'asset_preview':True,'test':True,'implant_preview':id,'implant_signature':signature(c.state),'source_image':c.portrait,'settings':eff,'profile':p,'graph':graph,'module_id':a.module_id},result={});db.add(j);db.commit();return portrait_preview(id,db,a)
class AcceptPortrait(BaseModel):
    job:str
@router.post('/portrait/{id}/accept')
def accept_portrait(id:str,b:AcceptPortrait,db=Depends(get_db),a:Account=Depends(account)):
    from .db import Job
    from .private_art import _apply
    require()
    with gear_lock:
        c=owner(db,a,id);j=db.get(Job,b.job)
        if not j or j.owner!=a.id or j.payload.get('implant_preview')!=id or j.status!='complete' or j.payload['implant_signature']!=signature(c.state) or j.payload.get('source_image')!=c.portrait:raise HTTPException(409,'Portrait preview is stale or unavailable')
        mid=j.result.get('portrait');media=db.get(Media,mid)
        if not media or media.owner!=a.id:raise HTTPException(409,'Candidate is missing')
        _apply(c,'private_character',{'id':mid,'metadata':j.result.get('metadata',{}),'created':now(),'manual':False});db.commit();return portrait_preview(id,db,a)
