"""Finite actual-action stress: every authored scene, full 45 rounds, hostile
and restorative programme changes, temporary guests, replays and extra turns.
Artificially high HP/filled resource bars are isolated stress fixtures, not
included in normal balancing statistics or a playable profile."""
import copy,json,collections
from pathlib import Path
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud import combat,encounter_rules as rules,combat_extended as ext,synergies
from test_neon_combat import recruit,valid_build
from ud import implants
def run():
    record=get_module('neon_divide');assert record['valid'],record.get('errors')
    report={'scenes':{},'actions':0,'events':collections.Counter(),'completed':0}
    with module_scope('neon_divide',record['data']):
        a=[recruit('neural_operative',1,body='cyborgs',loadout=['neon_neural_operative_3','neon_neural_operative_6','neon_neural_operative_16']),
           recruit('drone_commander',2,body='androids',loadout=['neon_drone_commander_2','neon_drone_commander_1','neon_drone_commander_12']),
           recruit('street_samurai',3,body='humans',loadout=['neon_street_samurai_13','neon_street_samurai_11','neon_street_samurai_12'])]
        b=[recruit('implant_engineer',4,body='cyborgs',loadout=['neon_implant_engineer_3','neon_implant_engineer_9','neon_implant_engineer_12']),
           recruit('signal_disruptor',5,body='transferred_minds',loadout=['neon_signal_disruptor_3','neon_signal_disruptor_11','neon_signal_disruptor_16']),
           recruit('drone_engineer',6,body='androids',loadout=['neon_drone_engineer_2','neon_drone_engineer_1','neon_drone_engineer_12'])]
        for c in [a[0],a[1],b[0],b[1],b[2]]:c['state']=valid_build(c['state'],count=6)
        a[2]['state']['organic_development']={x['id']:3 for x in implants.cfg()['organic_paths'][:4]}
        report['installed_fixtures']=[{'class':c['state']['archetype'],'count':len(implants.active(c['state'])),'capacity':implants.capacity(c['state']),'used':sum(x['facts']['capacity'] for x in implants.active(c['state']).values())} for c in [*a,*b]]
        for x in report['installed_fixtures']:assert x['used']<=x['capacity']
        for idx,scene in enumerate(read('encounter_layers')):
            s=combat.make_battle(a,b,5000+idx,control='both',max_rounds=45,scene_condition={'scene':scene},synergy_rules=synergies.definitions())
            for u in s['units']:
                u['max_hp']=u['hp']=50000
            counts=collections.Counter();actions=0;last=0
            while s['status']=='active':
                u=combat.active(s)
                if not u:break
                u['ap']=5
                for id,pool in u.get('resources',{}).items():
                    if id not in ('heat_headroom','neural_headroom'):pool['current']=pool['max']
                opts=combat.available(s,u)
                def priority(a):
                    ops={x['op'] for x in a['effects']}
                    return (6 if a.get('implant_granted') and 'neon_overclock' in a.get('tags',[]) else 5 if 'neon_overclock' in a.get('tags',[]) else 4 if a.get('encounter_effect') else 3 if ops&{'extra_action','summon'} else 2 if ops&{'mimic','shapeshift'} else 2 if a.get('implant_granted') else 1 if a['id'] not in ('basic','wait') else 0)
                candidate=sorted(opts,key=lambda x:(priority(x),x['id']),reverse=True)
                option=next((x for x in candidate if combat.valid_targets(s,u,x)),None)
                assert option
                combat.action(s,option['id'],combat.valid_targets(s,u,option)[0]['id'])
                actions+=1;counts.update(e['kind'] for e in s['last_events']);counts['implant_use']+=int(bool(option.get('implant_granted')))
                counts.update('threshold_'+e['id'] for u0 in s['units'] for e in combat.resources.threshold_statuses(u0))
                d=s['encounter'];assert last<=d['layer']<=d['layer_count']-1;last=d['layer']
                assert len(d['active_rules'])<=2 and all(v<=3 for v in d['activations'].values())
                assert 0<=d['stability']<=100 and all(0<=v['hp']<=v['max_hp'] for v in s['units'])
                assert all(0<=p['current']<=p['max'] for v in s['units'] for p in v.get('resources',{}).values())
                assert all(0<=p['current']<=p['max'] for u0 in s['units'] for p in u0.get('resources',{}).values())
                assert all(n<=s['summon_rules']['max_total_per_team'] for n in s['summon_totals'].values())
                if u.get('in_extra_action'):assert not ext.can_extra(s,u)
                assert actions<1300
            assert s['status']=='complete' and s['round']<=46
            assert s['encounter']['layer']==5
            report['actions']+=actions;report['events'].update(counts);report['completed']+=1
            report['scenes'][scene]={'actions':actions,'rounds':s['round'],'winner':s['winner'],'layer':s['encounter']['layer']+1,'activations':s['encounter']['activations'],'events':dict(counts)}
            print(scene,actions,s['round'],flush=True)
    assert report['completed']==27
    assert report['events']['encounter_layer']>=27*5 and report['events']['extra_action']>0 and report['events']['mimic']>0 and report['events']['shapeshift']>0 and report['events']['summon']>0 and report['events']['threshold_overheated']>0 and report['events']['implant_use']>0
    Path('docs/neon-zone-stress.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('Completed stress',report['completed'],report['actions'],dict(report['events']),flush=True)
if __name__=='__main__':run()
