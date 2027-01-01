"""Actual one-action probes for every authored active and passive class skill.
This is isolated from ordinary-fight statistics and never creates account rewards.
"""
import json,copy,collections
from pathlib import Path
from ud.content import module_scope,classes,abilities
from ud.module_registry import get_module
from ud import combat,combat_extended as ext,synergies
from ud.rpg import ability_available
from test_last_broadcast_combat import recruit,battle
def run():
    rec=get_module('last_broadcast');assert rec['valid'],rec['errors']
    report={'active':0,'passive':0,'events':collections.Counter(),'classes':{},'failed':[]}
    with module_scope('last_broadcast',rec['data']):
        defs=abilities();dummy=recruit('cartoon_hero',999,loadout=['broadcast_cartoon_hero_1'])
        for i,cl in enumerate(classes()):
            own=[a for a in defs.values() if cl in a.get('classes',[])]
            network=next(a['groups']['network'][0] for a in own if a.get('groups'))
            actor=recruit(cl,100+i,loadout=['broadcast_'+cl+'_1'],network=network)
            baseline=battle([actor],[dummy])
            result={'active':0,'passive':0}
            for a in own:
                assert ability_available(actor['state'],a,False),(cl,a['id'])
                id=a['id']
                if a['category']=='passive':
                    b=copy.deepcopy(actor);b['state']['passives']=[id];b['state']['abilities'][id]=1
                    s=battle([b],[dummy]);u=s['units'][0]
                    signatures=[(e['op'],e.get('power'),e.get('stat'),e.get('type')) for e in u['passive_effects']]
                    assert all((e['op'],e.get('power',0),e.get('stat'),e.get('type')) in signatures for e in a['effects']),(id,signatures)
                    result['passive']+=1;report['passive']+=1;continue
                s=copy.deepcopy(baseline)
                if id=='broadcast_cartoon_hero_1':s['units'][1]['abilities']=['broadcast_cartoon_hero_1']
                u=s['units'][0];u['abilities']=[id];u['ability_levels']={id:1};u['effects']=[];u['ap']=5;u['cooldowns']={}
                for p in u['resources'].values():p['current']=p['max']
                s['abilities'][id]=a;s['order']=['A0','B0'];s['turn']=0;ext.begin_turn(s,u)
                # Full health and no inherited debuffs can make healing
                # intentionally zero; use realistic missing HP to exercise it.
                u['hp']=max(1,round(u['max_hp']*.75))
                enemy=s['units'][1];enemy['effects']=[]
                enemy['hp']=max(1,round(enemy['max_hp']*.8))
                u['stats']['accuracy']=1.;enemy['stats']['evasion']=0.
                available={v['id']:v for v in combat.available(s,u)}
                assert id in available,(id,u['resources'],available.keys())
                targets=combat.valid_targets(s,u,a);assert targets,id
                combat.action(s,id,targets[0]['id'])
                assert u['record']['uses'].get(id)==1,id
                if any(e['op']=='extra_action' for e in a['effects']):
                    assert u.get('in_extra_action') and not ext.can_extra(s,u),id
                if any(e['op']=='shapeshift' for e in a['effects']):assert u.get('temporary_form'),id
                if any(e['op']=='summon' for e in a['effects']):assert any(v.get('summon') for v in s['units']),id
                report['events'].update(x['kind'] for x in s['last_events'])
                assert all(0<=v['hp']<=v['max_hp'] for v in s['units']),id
                assert all(0<=p['current']<=p['max'] for v in s['units'] for p in v.get('resources',{}).values()),id
                result['active']+=1;report['active']+=1
            report['classes'][cl]=result
            print(cl,result,flush=True)
    assert report['active']+report['passive']==540
    Path('docs/last-broadcast-ability-probes.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('All authored skills probed:',report['active'],report['passive'],flush=True)
if __name__=='__main__':run()
