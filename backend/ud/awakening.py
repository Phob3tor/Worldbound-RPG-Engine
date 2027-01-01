"""Optional Power Awakening is a presentation of existing talent graph paths.

There is no second point currency, allocation table, stat pipeline or save
migration. Authored paths link actual graph nodes, sharing its exclusivity,
prerequisites, refunds, rank/level gates and combat caps.
"""
from __future__ import annotations
from fastapi import APIRouter,Depends
from .auth import account
from .db import get_db
from .content import read
from . import talent_graph as graph
import math,re

router=APIRouter(prefix='/api/characters')
ID=re.compile(r'^[a-z][a-z0-9_-]{1,79}$')

def cfg():return read('awakening',{})
def enabled():return bool(cfg().get('enabled',False))
def require(ok,message):
    if not ok:raise ValueError(message)
def _id(x):return isinstance(x,str) and bool(ID.fullmatch(x))
def _text(x,n=400):return isinstance(x,str) and bool(x.strip()) and len(x)<=n
def _label(row):return all(_text(row.get(k),100) for k in ('name','name_de'))

def validate(data):
    raw=data.get('awakening',{});require(isinstance(raw,dict),'Invalid awakening configuration')
    if not raw:return raw
    require(set(raw)<={'enabled','stages','paths'},'Unknown awakening configuration field')
    require(type(raw.get('enabled',False)) is bool,'Invalid awakening enabled flag')
    if not raw.get('enabled'):return raw
    talent=data.get('talents',{});require(isinstance(talent,dict) and talent.get('format')=='graph' and talent.get('enabled',True),'Awakening needs an enabled talent graph')
    classes={c['id'] for c in data['classes']};abilities={a['id']:a for a in data['abilities']}
    rarity={r['rank']:r['max_level'] for r in data['rarity']};rank_cap=max(rarity)
    stages=raw.get('stages');require(isinstance(stages,list) and 2<=len(stages)<=8,'Invalid awakening stages')
    stage_map={};previous=(1,1)
    for i,stage in enumerate(stages):
        require(isinstance(stage,dict) and set(stage)<={'id','name','name_de','description','description_de','rank','level'},'Invalid awakening stage')
        id=stage.get('id');require(_id(id) and id not in stage_map and _label(stage) and _text(stage.get('description')) and _text(stage.get('description_de')),'Invalid awakening stage label')
        rank,level=stage.get('rank'),stage.get('level');require(type(rank) is int and rank in rarity and type(level) is int and 1<=level<=rarity[rank],'Unreachable awakening rank/level gate')
        require((rank,level)==(1,1) if i==0 else rank>=previous[0] and level>=previous[1] and (rank,level)!=previous,'Awakening stages must begin at rank 1, level 1 and progress monotonically')
        previous=(rank,level);stage_map[id]=stage
    gated=list(stage_map)[1:];trees={t['id']:t for t in talent['trees']};paths=raw.get('paths')
    require(isinstance(paths,list) and 1<=len(paths)<=200,'Invalid awakening path count')
    paths_seen=set();node_seen=set();exclusive_by_class={};roots_by_class={};
    for path in paths:
        require(isinstance(path,dict) and set(path)<={'id','class_id','tree_id','name','name_de','description','description_de','milestones'},'Invalid awakening path fields')
        pid=path.get('id');cid=path.get('class_id');tid=path.get('tree_id')
        require(_id(pid) and pid not in paths_seen and cid in classes and tid in trees and _label(path) and _text(path.get('description')) and _text(path.get('description_de')),'Invalid awakening path identity')
        paths_seen.add(pid);tree=trees[tid];nodes={n['id']:n for n in tree['nodes']}
        require(not tree.get('classes') or cid in tree['classes'],'Awakening incompatible with talent tree class')
        ms=path.get('milestones');require(isinstance(ms,dict) and set(ms)==set(gated),'Path must map every non-latent stage')
        previous_node=None;totals={};root_group=None;unlock_count=0
        for stage_id in gated:
            nid=ms[stage_id];stage=stage_map[stage_id]
            require(_id(nid) and nid in nodes and nid not in node_seen,'Unknown or duplicated awakening node')
            node_seen.add(nid);n=nodes[nid]
            require(n.get('cap')==1 and n.get('rank',1)>=stage['rank'] and n.get('level',1)>=stage['level'],'Awakening node must be single-rank and respect stage gate')
            require(n.get('rank',1) in rarity and n.get('level',1)<=rarity[n.get('rank',1)],'Unreachable awakening node')
            allowed=n.get('classes',tree.get('classes',[]));require(allowed==[cid] or set(allowed)=={cid},'Awakening node must belong exclusively to its declared class')
            if previous_node is None:
                root_group=n.get('exclusive_group');require(_id(root_group),'Awakening path roots need an exclusive group')
                require(not n.get('requires'),'Awakening choice must start at milestone, not an unrelated talent prerequisite')
                require(exclusive_by_class.setdefault(cid,root_group)==root_group,'Awakening choices of one class must be mutually exclusive')
                roots_by_class.setdefault(cid,[]).append(nid)
            else:
                require(any(r.get('id')==previous_node and r.get('ranks')==1 for r in n.get('requires',[])) and not n.get('exclusive_group'),'Awakening upgrades must depend on previous stage of their own path')
            previous_node=nid
            for e in n['effects']:
                k=e['stat'];v=e['amount'];require(type(v) in (float,int) and math.isfinite(v) and v>0,'Invalid awakening effect')
                totals[k]=totals.get(k,0)+v
                if k.startswith(('unlock_ability:','ability_level:')):
                    aid=k.split(':',1)[1];ab=abilities.get(aid)
                    require(ab and (not ab.get('classes') or cid in ab['classes']) and ab['rank']<=n.get('rank',1) and ab['level']<=n.get('level',1) and v==1,'Awakening ability must match class, rank and level gate')
                    if k.startswith('unlock_ability:'):unlock_count+=1
                elif k in ('hp','attack','defense','initiative','healing_power','shield_power'):
                    require(v<=.045,'Awakening stat bonus exceeds per-node limit')
                elif k.startswith(('damage_bonus:','damage_resistance:','status_resistance:','attribute:')):
                    require(v<=.05,'Awakening typed bonus exceeds per-node limit')
                elif k in ('accuracy','evasion','crit','crit_damage','status_accuracy','status_resistance','resistance'):
                    require(v<=.025,'Awakening probability bonus exceeds per-node limit')
                elif k in ('opening_shield','round_heal','team_attack'):
                    require(v<=.04,'Awakening support effect exceeds per-node limit')
                else:raise ValueError('Unsupported awakening effect '+k)
        require(unlock_count<=2,'Awakening can unlock at most two additional abilities per path')
        for k,v in totals.items():
            cap=2 if k.startswith('ability_level:') else 1 if k.startswith('unlock_ability:') else .06 if k in ('accuracy','evasion','crit','status_accuracy','status_resistance','resistance') else .10 if k in ('round_heal','team_attack','opening_shield') else .12
            require(v<=cap+1e-8,'Cumulative awakening path bonus exceeds limit: '+k)
    require(len(set(exclusive_by_class.values()))==len(exclusive_by_class),'Awakening exclusive groups must not be shared between classes')
    return raw


def milestone_for(node_id):
    raw=cfg()
    if not raw.get('enabled'):return None
    stages={x['id']:x for x in raw.get('stages',[])}
    for p in raw.get('paths',[]):
        for stage,nid in p['milestones'].items():
            if nid==node_id:return {'path_id':p['id'],'path':p['name'],'path_de':p['name_de'],'stage_id':stage,'stage':stages[stage]['name'],'stage_de':stages[stage]['name_de']}
    return None


def view(state):
    raw=cfg()
    if not raw.get('enabled'):return {'enabled':False,'paths':[],'stages':[]}
    talent=read('talents');stages=raw['stages'];used=graph.alloc(talent,state)
    trees={t['id']:t for t in graph.trees_for(talent,state)}
    stage_index={x['id']:i for i,x in enumerate(stages)};learned=0;selected=None;paths=[]
    eligible=max((i for i,x in enumerate(stages) if x['rank']<=state['rank'] and x['level']<=state['level']),default=0)
    for path in raw['paths']:
        if path['class_id']!=state['archetype'] or path['tree_id'] not in trees:continue
        tree=trees[path['tree_id']];nodes={x['id']:x for x in tree['nodes']};details=[];chosen=False
        for stage in stages[1:]:
            nid=path['milestones'][stage['id']];node=nodes[nid];current=used.get(nid,0);reason=graph.reason(talent,state,tree,node,used)
            if current:chosen=True;learned=max(learned,stage_index[stage['id']]);selected=path['id']
            details.append({'id':nid,'stage_id':stage['id'],'name':node['name'],'name_de':node.get('name_de',node['name']),
                            'description':node.get('description',''),'description_de':node.get('description_de',node.get('description','')),
                            'rank':node.get('rank',1),'level':node.get('level',1),'cost':node.get('cost',1),'effects':node['effects'],
                            'current':current,'can_allocate':not reason,'reason':reason})
        paths.append({k:path[k] for k in ('id','name','name_de','description','description_de','class_id')}|{'selected':chosen,'nodes':details})
    points=graph.points_for(talent,state['level'],state['rank'],state);spent=graph.spent(talent,used)
    return {'enabled':bool(paths),'paths':paths,'stages':[{**stage,'reached':i<=eligible,'attained':i<=learned} for i,stage in enumerate(stages)],
            'stage':stages[learned],'eligible_stage':stages[eligible],'selected_path':selected,'points':points,'remaining':points-spent,
            'currency':'talent_points','refund_enabled':talent['points'].get('refund_enabled',True)}

@router.get('/{id}/awakening')
def character_view(id:str,db=Depends(get_db),a=Depends(account)):
    from .roster import own
    return view(own(db,id,a.id,True).state)
