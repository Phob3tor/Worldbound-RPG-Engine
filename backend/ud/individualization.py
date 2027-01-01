"""Bounded, declarative character traits and individual attribute growth.

The RNG domains for traits and potential are separate from rarity, names and
other identity rolls. Actual immutable choices are persisted once. An original
save with no individualization fields is always effect-free and neutral C;
looking at or serializing it never backfills new stats. Runtime effects are
recomputed from the bounded authored catalog, not user/LLM-supplied values.
"""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import hashlib,json,math,random,re

VERSION=1
GRADES=('F','E','D','C','B','A','S','SS')
COLORS=('#9a8f8b','#ad958d','#a9a2c6','#a2beb9','#69c2a3','#55a7ef','#bb8af6','#ffd576')
DEFAULT_WEIGHTS=dict(zip(GRADES,(4,8,17,32,24,10,4,1)))
DEFAULT_MULTIPLIERS=dict(zip(GRADES,(.84,.90,.96,1.,1.04,1.08,1.14,1.20)))
COUNT_WEIGHTS={'0':10,'1':35,'2':40,'3':15}
KINDS=('positive','negative','mixed')
KIND_WEIGHTS={'positive':45,'negative':25,'mixed':30}
MAX_TRAITS=4
ID=re.compile(r'^[a-z][a-z0-9_]{0,95}$')
RELATIVE={'hp','attack','defense','initiative'}
POINTS={'accuracy','evasion','crit','status_accuracy','status_resistance','resistance','crit_damage'}
# Hard global caps; modules can configure lower caps, not increase them.
CAPS={**{k:.10 for k in RELATIVE},**{k:.05 for k in POINTS},'crit_damage':.10,
      'xp':.15,'expedition_reward':.15,'team_synergy':.08,'team_support':.06,
      'resource_regen':.25,'low_hp_healing':.12,'low_hp_damage':.12,
      'last_ally_damage':.12,'support_healing':.12}
EFFECT_LABELS={
 'hp':('Maximum HP','Maximale LP'), 'attack':('Attack','Angriff'),'defense':('Defense','Verteidigung'),
 'initiative':('Initiative','Initiative'),'accuracy':('Accuracy','Genauigkeit'),'evasion':('Evasion','Ausweichen'),
 'crit':('Critical chance','Kritische Trefferchance'),'crit_damage':('Critical damage','Kritischer Schaden'),
 'status_accuracy':('Status accuracy','Statusgenauigkeit'),'status_resistance':('Status resistance','Statusresistenz'),
 'resistance':('General damage resistance','Allgemeine Schadensresistenz'),'xp':('Experience gained','Erfahrungsgewinn'),
 'expedition_reward':('Expedition materials & points','Expeditionsmaterialien & Punkte'),
 'team_synergy':('Established team synergies','Bestehende Teamsynergien'),
 'team_support':('Living allies’ attack & defense','Angriff & Verteidigung lebender Verbündeter'),
 'resource_regen':('Resource regeneration','Ressourcenregeneration'),
 'low_hp_healing':('Healing received below 35% HP','Erhaltene Heilung unter 35 % LP'),
 'low_hp_damage':('Direct damage below 35% HP','Direkter Schaden unter 35 % LP'),
 'last_ally_damage':('Direct damage as last surviving recruit','Direkter Schaden als letzter lebender Rekrut'),
 'support_healing':('Healing provided to other allies','Heilung anderer Verbündeter')}
ATTR_LABELS={'strength':('Strength','Stärke'),'vitality':('Vitality','Vitalität'),'agility':('Agility','Beweglichkeit'),
 'dexterity':('Dexterity','Geschicklichkeit'),'intelligence':('Intelligence','Intelligenz'),'perception':('Perception','Wahrnehmung'),
 'charisma':('Charisma','Charisma'),'endurance':('Endurance','Ausdauer'),'willpower':('Willpower','Willenskraft')}
RESTRICTIONS=('classes','class_tags','species','subtypes','factions')

def _attrs(data=None):
    from .character_rules import attribute_ids
    return tuple(attribute_ids(data))
def _damage(data=None):
    if data is not None:return tuple(data.get('damage_types',[]))
    from .content import DAMAGE
    return tuple(DAMAGE)

def _hard_cap(key,attrs,damage):
    if key in CAPS:return CAPS[key]
    if key.startswith('attribute:') and key[10:] in attrs:return .06
    if key.startswith('resistance:') and key[11:] in damage:return .12
    return None

@lru_cache(maxsize=1)
def generic_definitions():
    raw=json.loads(Path(__file__).with_name('individualization_traits.json').read_text(encoding='utf-8'))
    return {r['id']:r for r in raw}

def config(data=None):
    if data is None:
        from .content import read
        raw=read('individualization',{})
    else:raw=data.get('individualization',{})
    return {'traits_enabled':raw.get('traits_enabled',True),'potential_enabled':raw.get('potential_enabled',True),
        'include_biography':raw.get('include_biography',True),
        'trait_count_weights':raw.get('trait_count_weights',COUNT_WEIGHTS),'kind_weights':{**KIND_WEIGHTS,**raw.get('kind_weights',{})},
        'potential_weights':{**DEFAULT_WEIGHTS,**raw.get('potential_weights',{})},
        'potential_multipliers':{**DEFAULT_MULTIPLIERS,**raw.get('potential_multipliers',{})},
        'exclude_traits':raw.get('exclude_traits',[]),'traits':raw.get('traits',[]),'caps':raw.get('caps',{})}

def definitions(cfg=None,*,include_excluded=False):
    cfg=config() if cfg is None else cfg
    result={**generic_definitions(),**{r['id']:r for r in cfg['traits']}}
    if not include_excluded:
        for k in cfg['exclude_traits']:result.pop(k,None)
    return result

def _require(ok,msg):
    if not ok:raise ValueError(msg)

def _num(v,lo,hi):return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi

def _validate_weights(raw,allowed,label):
    _require(isinstance(raw,dict) and bool(raw) and set(raw)<=set(allowed),f'Invalid {label} keys')
    _require(all(_num(v,0,1000) for v in raw.values()) and sum(raw.values())>0,f'Invalid {label} weights')

def validate(data):
    """Strictly validate optional world configuration; generic rows are trusted
    packaged data, checked against canonical ids in the tests. No execution of
    module code, expressions, or arbitrary statistics is supported here.
    """
    raw=data.get('individualization',{})
    _require(isinstance(raw,dict),'Invalid individualization configuration')
    _require(set(raw)<={'traits_enabled','potential_enabled','include_biography','trait_count_weights','kind_weights','potential_weights','potential_multipliers','exclude_traits','traits','caps'},'Unknown individualization setting')
    for key in ('traits_enabled','potential_enabled','include_biography'):
        if key in raw:_require(type(raw[key]) is bool,'Invalid '+key)
    if 'trait_count_weights' in raw:_validate_weights(raw['trait_count_weights'],[str(i) for i in range(MAX_TRAITS+1)],'trait count')
    if 'kind_weights' in raw:
        _require(isinstance(raw['kind_weights'],dict) and set(raw['kind_weights'])<=set(KINDS) and all(_num(v,0,1000) for v in raw['kind_weights'].values()),'Invalid trait kind weights')
    if 'potential_weights' in raw:
        _require(isinstance(raw['potential_weights'],dict) and set(raw['potential_weights'])<=set(GRADES) and all(_num(v,0,1000) for v in raw['potential_weights'].values()),'Invalid potential weights')
    if 'potential_multipliers' in raw:_require(isinstance(raw['potential_multipliers'],dict) and set(raw['potential_multipliers'])<=set(GRADES),'Invalid potential multipliers')
    cfg=config(data)
    _validate_weights(cfg['kind_weights'],KINDS,'trait kind')
    _validate_weights(cfg['potential_weights'],GRADES,'potential')
    mult=cfg['potential_multipliers']
    _require(all(_num(v,.80,1.25) for v in mult.values()) and mult['C']==1 and all(mult[a]<=mult[b] for a,b in zip(GRADES,GRADES[1:])), 'Potential curve must be ordered within .80–1.25 and C must equal 1')
    attrs=_attrs(data);damage=_damage(data)
    caps=cfg['caps'];_require(isinstance(caps,dict) and len(caps)<=len(CAPS)+len(attrs)+len(damage),'Invalid trait caps')
    for k,v in caps.items():
        hard=_hard_cap(k,attrs,damage);_require(hard is not None and _num(v,0,hard),'Trait cap exceeds safe hard limit: '+k)
    definitions_raw=cfg['traits'];_require(isinstance(definitions_raw,list) and len(definitions_raw)<=300,'Too many module traits')
    generic=generic_definitions();custom={}
    for row in definitions_raw:
        _require(isinstance(row,dict),'Invalid trait definition')
        id=row.get('id');_require(isinstance(id,str) and ID.fullmatch(id) and id not in generic and id not in custom,'Duplicate or invalid trait ID: '+str(id));custom[id]=row
    ids=set(generic)|set(custom)
    exclusion=cfg['exclude_traits'];_require(isinstance(exclusion,list) and len(exclusion)<=len(ids) and all(isinstance(v,str) and v in ids for v in exclusion) and len(set(exclusion))==len(exclusion),'Invalid excluded trait IDs')
    known={'classes':{x['id'] for x in data.get('classes',[])},'class_tags':{tag for x in data.get('classes',[]) for tag in x.get('tags',[])},
           'species':{p['species'] for p in data.get('species',{}).values()}|({'human'} if not data.get('species') else set()),
           'subtypes':{x['id'] for p in data.get('species',{}).values() for x in p.get('subtypes',[])},'factions':set(data.get('factions',{}).get('factions',{}))}
    from .groupings import known_group_requirements
    known_groups=known_group_requirements(data)
    for id,row in custom.items():
        _require(set(row)<={'id','name','name_de','description','description_de','kind','effects','weight','excludes','groups',*RESTRICTIONS},'Unknown trait field: '+id)
        for key in ('name','name_de','description','description_de'):
            text=row.get(key);_require(isinstance(text,str) and bool(text.strip()) and len(text)<=(500 if key.startswith('description') else 100),'Missing or invalid localized trait text: '+id)
        _require(row.get('kind') in KINDS,'Unknown trait kind: '+id)
        _require(_num(row.get('weight',1),0,1000),'Invalid trait weight: '+id)
        for key in RESTRICTIONS:
            vals=row.get(key,[]);_require(isinstance(vals,list) and len(vals)<=100 and all(isinstance(v,str) and v in known[key] for v in vals) and len(vals)==len(set(vals)),'Unknown trait '+key+': '+id)
        group_rule=row.get('groups',{});_require(isinstance(group_rule,dict) and len(group_rule)<=12 and all(isinstance(k,str) and 'group:'+k in known_groups and isinstance(v,list) and v and len(v)<=100 and all(isinstance(x,str) and x in known_groups['group:'+k] for x in v) and len(v)==len(set(v)) for k,v in group_rule.items()),'Invalid trait grouping restriction: '+id)
        exc=row.get('excludes',[]);_require(isinstance(exc,list) and len(exc)<=len(ids) and all(isinstance(x,str) and x in ids and x!=id for x in exc),'Invalid trait exclusions: '+id)
        effects=row.get('effects');_validate_effects(effects,row['kind'],attrs,damage,id)
    return cfg

def _validate_effects(effects,kind,attrs,damage,id):
    _require(isinstance(effects,dict) and 1<=len(effects)<=6,'Invalid trait effects: '+id)
    for key,v in effects.items():
        cap=_hard_cap(key,attrs,damage);_require(cap is not None and _num(v,-cap,cap) and v!=0,'Unknown or excessive trait effect: '+id+' / '+key)
    pos=any(v>0 for v in effects.values());neg=any(v<0 for v in effects.values())
    _require((kind=='positive' and pos and not neg) or (kind=='negative' and neg and not pos) or (kind=='mixed' and pos and neg),'Trait effects do not match polarity: '+id)

def _seed(state,domain):
    # Separate stable hash, not Python's randomized hash or shared RNG state.
    return int.from_bytes(hashlib.sha256(f'Worldbound/individualization/{VERSION}/{domain}/{state["seed"]}'.encode()).digest()[:8],'big')

def _eligible(row,state,attrs,damage,class_tags=None):
    value={'classes':state.get('archetype'),'species':state.get('species','human'),'subtypes':state.get('subtype'),'factions':state.get('faction_id')}
    if any(row.get(k) and value[k] not in row[k] for k in value):return False
    if row.get('groups'):
        from .groupings import matches_group_requirements
        if not matches_group_requirements(state,row['groups']):return False
    if row.get("class_tags"):
        if class_tags is None:
            from .content import classes
            class_tags=set(classes().get(state.get("archetype"),{}).get("tags",[]))
        if not set(row["class_tags"]).intersection(class_tags):return False
    # An authored generic trait referencing an absent attribute is excluded
    # rather than silently presenting a decorative or partly inert trait.
    if any(_hard_cap(k,attrs,damage) is None for k in row['effects']):return False
    return True

def assign(state):
    """Assign once to newly created recruits or explicitly migrated old saves.

    Never reroll existing choices, not even when rank, class or name changes.
    """
    if 'individualization_version' in state:return False
    cfg=config()
    if not (cfg['traits_enabled'] or cfg['potential_enabled']):return False
    attrs=_attrs();damage=_damage();selected=[]
    if cfg['traits_enabled']:
        r=random.Random(_seed(state,'traits'))
        counts=cfg['trait_count_weights'];count=int(r.choices(sorted(counts),[counts[x] for x in sorted(counts)])[0])
        lookup=definitions(cfg)
        from .content import classes
        tags=set(classes().get(state.get("archetype"),{}).get("tags",[]))
        pool=[row for _,row in sorted(lookup.items()) if row.get("weight",1)>0 and _eligible(row,state,attrs,damage,tags)]
        for _ in range(count):
            eligible=[x for x in pool if x['id'] not in selected and not set(x.get('excludes',[])).intersection(selected) and not any(x['id'] in lookup[k].get('excludes',[]) for k in selected)]
            if not eligible:break
            # Roll polarity first, so number of authored traits per polarity or
            # a module's relative trait count cannot accidentally bias rarity.
            kinds=[k for k in KINDS if cfg['kind_weights'][k]>0 and any(x['kind']==k for x in eligible)]
            if not kinds:break
            kind=r.choices(kinds,[cfg['kind_weights'][k] for k in kinds])[0]
            matches=[x for x in eligible if x['kind']==kind]
            chosen=r.choices(matches,[x.get('weight',1) for x in matches])[0]
            selected.append(chosen['id'])
    potential={}
    if cfg['potential_enabled']:
        for a in attrs:
            # Per-attribute domain preserves the grades of the other attributes
            # when a later module release adds another attribute or reorders it.
            r=random.Random(_seed(state,'potential:'+a))
            potential[a]=r.choices(GRADES,[cfg['potential_weights'][g] for g in GRADES])[0]
    state['individualization_version']=VERSION;state['traits']=selected;state['attribute_potential']=potential
    return True

def validate_state(state):
    """Validate persisted, inert IDs/grades; no implicit assignment on import."""
    keys={'individualization_version','traits','attribute_potential','individualized_at'}
    if not (keys & state.keys()):return
    _require(type(state.get('individualization_version')) is int and state['individualization_version']==VERSION,'Unsupported individualization state version')
    ids=state.get('traits');lookup=definitions(include_excluded=True)
    _require(isinstance(ids,list) and len(ids)<=MAX_TRAITS and all(isinstance(x,str) and x in lookup for x in ids) and len(set(ids))==len(ids),'Invalid saved traits')
    for id in ids:_require(not set(lookup[id].get('excludes',[])).intersection(ids),'Conflicting saved traits')
    potential=state.get('attribute_potential')
    _require(isinstance(potential,dict) and len(potential)<=40 and set(potential)<=set(_attrs()) and all(isinstance(x,str) and x in GRADES for x in potential.values()),'Invalid saved attribute potential')
    if 'individualized_at' in state:_require(_num(state['individualized_at'],0,1e12),'Invalid individualization timestamp')


def effect_caps(cfg=None):
    cfg=config() if cfg is None else cfg
    attrs=_attrs();damage=_damage();all_caps={**CAPS,**{'attribute:'+a:.06 for a in attrs},**{'resistance:'+d:.12 for d in damage}}
    return {k:min(v,cfg['caps'].get(k,v)) for k,v in all_caps.items()}
def trait_views(state,cfg=None):
    if not state.get('traits'):return []
    cfg=config() if cfg is None else cfg;lookup=definitions(cfg,include_excluded=True);attrs=_attrs();damage=_damage();out=[]
    from .content import classes
    tags=set(classes().get(state.get("archetype"),{}).get("tags",[]))
    for id in state['traits'][:MAX_TRAITS]:
        if not isinstance(id,str) or id not in lookup:continue
        row=lookup[id]
        active=bool(cfg['traits_enabled'] and id not in cfg['exclude_traits'] and _eligible(row,state,attrs,damage,tags))
        out.append({**row,'active':active})
    return out

def aggregate_effects(state,cfg=None):
    if not state.get('traits'):return {}
    cfg=config() if cfg is None else cfg
    if not cfg['traits_enabled']:return {}
    caps=effect_caps(cfg);total={}
    for row in trait_views(state,cfg):
        if not row['active']:continue
        for k,v in row['effects'].items():total[k]=total.get(k,0)+v
    return {k:round(max(-caps[k],min(caps[k],v)),6) for k,v in total.items() if k in caps and v}

def effective_potential(state,cfg=None):
    cfg=config() if cfg is None else cfg
    grade_map=state.get('attribute_potential',{}) if cfg['potential_enabled'] else {}
    return {a:grade_map.get(a,'C') if grade_map.get(a,'C') in GRADES else 'C' for a in _attrs()}
def growth_multipliers(state,cfg=None):
    if not state.get('attribute_potential'):return {}
    cfg=config() if cfg is None else cfg
    if not cfg['potential_enabled']:return {}
    return {a:cfg['potential_multipliers'][grade] for a,grade in effective_potential(state,cfg).items()}

def average_score(state,cfg=None):
    pot=effective_potential(state,cfg)
    return round(sum(GRADES.index(g) for g in pot.values())/max(1,len(pot)),4)
def overview(state):
    cfg=config();pot=effective_potential(state,cfg);score=average_score(state,cfg)
    high=sorted((a for a,g in pot.items() if GRADES.index(g)>=GRADES.index('A')),key=lambda a:(-GRADES.index(pot[a]),a))
    low=sorted((a for a,g in pot.items() if GRADES.index(g)<=GRADES.index('E')),key=lambda a:(GRADES.index(pot[a]),a))
    initialized=state.get('individualization_version')==VERSION
    return {'traits_enabled':bool(cfg['traits_enabled']),'potential_enabled':bool(cfg['potential_enabled']),
            'initialized':initialized,'eligible':not initialized and bool(cfg['traits_enabled'] or cfg['potential_enabled']),
            'traits':trait_views(state,cfg),'potential':pot,'average_score':score,'average_grade':GRADES[min(7,max(0,int(math.floor(score+.5))))],
            'strongest':high,'weakest':low,'specialization':high[:3],'aggregate_effects':aggregate_effects(state,cfg)}

def catalog():
    cfg=config();attrs=_attrs();damage=_damage();labels={}
    for k,vals in EFFECT_LABELS.items():labels[k]={'en':vals[0],'de':vals[1],'unit':'points' if k in POINTS else 'percent'}
    for a in attrs:
        name=ATTR_LABELS.get(a,(a.replace('_',' ').title(),a.replace('_',' ').title()))
        labels['attribute:'+a]={'en':name[0],'de':name[1],'unit':'percent'}
    for d in damage:
        name=d.replace('_',' ').title();labels['resistance:'+d]={'en':f'{name} resistance','de':f'{name}-Resistenz','unit':'points'}
    traits=[v for _,v in sorted(definitions(cfg).items()) if all(_hard_cap(k,attrs,damage) is not None for k in v['effects'])] if cfg['traits_enabled'] else []
    counts=[int(k) for k,v in cfg['trait_count_weights'].items() if v>0]
    return {'traits_enabled':cfg['traits_enabled'],'potential_enabled':cfg['potential_enabled'],'include_biography':cfg['include_biography'],'traits':traits,
            'potential_grades':[{'id':g,'weight':cfg['potential_weights'][g],'multiplier':cfg['potential_multipliers'][g],'color':color} for g,color in zip(GRADES,COLORS)],
            'max_traits':max(counts,default=0),'effect_labels':labels,'effect_caps':effect_caps(cfg),'trait_count_weights':cfg['trait_count_weights'],'kind_weights':cfg['kind_weights']}

def biography_traits(state,language='en'):
    """No numerical stats leave the game rules. Model may only mention the
    immutable existing characteristics; parse_bio never accepts a trait field.
    """
    cfg=config()
    if not cfg['traits_enabled'] or not cfg['include_biography']:return []
    return [{'id':r['id'],'name':r['name'],'description':r['description'],'name_de':r['name_de'],'description_de':r['description_de']} for r in trait_views(state,cfg)]

def apply_stats(stats,state):
    active=aggregate_effects(state)
    if not active:return
    for k in RELATIVE:
        if k in stats and k in active:stats[k]=max(1,round(stats[k]*(1+active[k]),3))
    # Bound trait additions themselves and preserve higher gear/talent bonuses;
    # the usual effective combat clamps remain authoritative.
    chance_bounds={'accuracy':(.05,1.2),'evasion':(0,.8),'crit':(0,.8),'status_accuracy':(.05,1.2),'status_resistance':(0,.95),'resistance':(-.5,.75),'crit_damage':(1,4)}
    for k,(lo,hi) in chance_bounds.items():
        if k in stats and k in active:
            before=stats[k];after=before+active[k]
            stats[k]=round(max(min(lo,before),min(max(hi,before),after)),6)

def xp_amount(state,xp):
    base=max(0,int(xp));return max(0,int(math.floor(base*(1+aggregate_effects(state).get('xp',0))+.5)))

def expedition_bonus(states):
    return round(max(-.15,min(.15,sum(aggregate_effects(s).get('expedition_reward',0) for s in states))),6)
def apply_expedition_bonus(reward,bonus):
    if not _num(bonus,-.15,.15):raise ValueError('Invalid expedition trait bonus')
    def adjusted(v):return max(0,int(math.floor(v*(1+bonus)+.5)))
    return {**reward,**{k:adjusted(reward[k]) for k in ('promotion','training') if k in reward},'materials':{k:adjusted(v) for k,v in reward.get('materials',{}).items()}}

# Conditional battle effects operate only on snapshotted combat units. No
# existing active battle acquires a new bonus during a release migration.
def healing_multiplier(source,target):
    receiving=target.get('trait_effects',{}).get('low_hp_healing',0) if target['hp']<.35*target['max_hp'] else 0
    supporting=source.get('trait_effects',{}).get('support_healing',0) if source and source is not target and source.get('side')==target.get('side') else 0
    return (1+receiving)*(1+supporting)
def damage_multiplier(unit,living_team):
    effects=unit.get('trait_effects',{})
    low=effects.get('low_hp_damage',0) if unit['hp']<.35*unit['max_hp'] else 0
    alone=effects.get('last_ally_damage',0) if not unit.get('summon') and not any(x is not unit and not x.get('summon') for x in living_team) else 0
    return 1+max(-.15,min(.15,low+alone))

def regeneration_amount(unit,id,base):
    """Integral resources with fractional carry preserve small %-modifiers
    over multiple turns. No extra randomness, no negative regeneration.
    """
    bonus=unit.get('trait_effects',{}).get('resource_regen',0)
    if not bonus or base<=0:return base
    carry=unit.setdefault('trait_regen_carry',{})
    v=max(0,base*(1+bonus)+carry.get(id,0));amount=math.floor(v+1e-8)
    carry[id]=round(v-amount,8)
    return amount
