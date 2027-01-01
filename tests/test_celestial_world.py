"""Celestial Bureaucracy content, exact authored identities and actual gameplay."""
import pytest
from ud.content import module_scope
from ud.module_registry import get_module
from ud.world_validation import validate_world
from ud.compatibility import candidates

@pytest.fixture(scope='module')
def celestial():
    m=get_module('celestial-bureaucracy')
    assert m and m['valid'],m.get('errors') if m else None
    with module_scope('celestial-bureaucracy',m['data']):
        yield m['data']

def missions(data):return [m for c in data['campaign'] for m in c['missions']]

def test_story_and_world_catalog(celestial):
    rows=missions(celestial)
    assert len(celestial['campaign'])==10 and len(rows)==50
    assert len({x['id'] for x in rows})==len({x['name'] for x in rows})==len({x['story'] for x in rows})==50
    assert len({x['background'] for x in rows})>=16
    assert validate_world(celestial)==dict(bosses=16,raids=8,authored_enemies=165,expeditions=12)
    assert all(len(x['encounter'])==x['size'] for x in rows)
    goals={o['kind'] for m in rows for o in m.get('conditions',{}).get('operations',{}).get('objectives',[])}
    assert {'applications_executed','workload_at_most','approvals_at_least','appeals_resolved','audits_completed','karma_balanced'}<=goals
    assert len([m for m in rows if m.get('conditions',{}).get('operations',{}).get('negotiation')])>=7
    assert len([m for m in rows if m.get('duel')])>=1
    assert all(m['conditions']['operations']['allow_defeat'] is False for m in rows if m.get('conditions',{}).get('operations',{}).get('negotiation'))
    assert len(celestial['world_rules']['crises']['templates'])==16
    assert len(celestial['encounter_layers'])==24
    assert all(1<len(rows)<=6 for rows in celestial['encounter_layers'].values())
    infinite_printer=next(b for b in celestial['bosses'] if b['id']=='boss_infinite_printer')
    assert any(p['mechanic']=='summon' and p['summon']=='printer_sprite' for p in infinite_printer['phases'])
    assert infinite_printer['portrait_subject_override']
    assert all(x['name'] and x['telegraph'] for b in celestial['bosses'] for x in b['phases'])

def test_every_authored_identity_constructs(celestial):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    seen=set()
    for mission in missions(celestial):
        rows=opponents(mission)
        for authored,row in zip(mission['encounter'],rows):
            state=row['state']
            assert authored['archetype'] in candidates(authored['faction_id'],authored['subtype'],groups=authored['groups'],data=celestial,only_class=authored['archetype'])
            assert state['archetype']==authored['archetype']
            assert state['subtype']==authored['subtype']
            assert state['groups']['department']==authored['groups']['department']
            seen.add(authored['faction_id'])
    assert seen==set(celestial['species'])
    for b in celestial['bosses']:
        a,b2=boss_opponents(b,dict(size=2,rank=b['rank'],level=b['level']),1234)
        assert a['state']['subtype']==b['subtype']
        assert b2['state']['subtype']==b['minion_subtype']
        assert a['state']['groups']['department']==b['groups']['department']
        assert b2['state']['groups']['department']==b['minion_groups']['department']

def test_raid_tower_bounty_routes(celestial):
    from ud import raids,tower,bounties,challenges
    from ud.rivalries import validate as rivals_validate
    from ud.temporal import validate as temporal_validate
    from ud.encounter_rules import validate as layer_validate
    rivals_validate(celestial);temporal_validate(celestial);layer_validate(celestial)
    signatures=set()
    for r in raids.definitions():
        assert len(r['stages'])==3
        sel=raids.selection(r,len(r['stages'])-1,867)
        boss,_=raids.boss_setup(sel)
        sig=tuple(p['mechanic'] for p in boss['phases']);assert len(sig)==4;signatures.add(sig)
    assert len(signatures)==8
    for floor in range(1,41):
        spec=tower.floor_spec(floor)
        assert all(x['state']['archetype'] in {c['id'] for c in celestial['classes']} for x in tower.opponents(spec))
    for slot in bounties.SLOT_IDS:
        spec=bounties.spec('2026-12-31',slot)
        assert spec['set_id']=='celestial_bounty_set'
        assert len(bounties.opponents(spec))==spec['size']
    assert challenges.spec('daily_boss','2026-12-31','boss')['boss_id'] in {x['id'] for x in celestial['bosses']}

def test_real_campaign_progress_and_reward(celestial):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from ud.db import Base,Account,Character,Battle
    from ud import arena
    from ud.rpg import foundation,finalize,local_bio
    from ud.progression import starter_tokens
    from ud.combat import simulate
    db_engine=create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(db_engine)
    with sessionmaker(db_engine,expire_on_commit=False)() as db:
        a=Account(username='celestial-world-test',display='World test',password='test',module_id='celestial-bureaucracy',game_mode='progression',recruit_tokens=starter_tokens())
        db.add(a);db.flush();ids=[]
        # Support-rich reference team. High level makes this specifically a
        # campaign/settlement integration test, not a balance result.
        for i,cl in enumerate(['underpaid_intern','miracle_administrator','union_representative','filing_assistant','stamp_master']):
            b=foundation(5000+i,'custom',{'rank':6,'archetype':cl});b['level']=150
            st=finalize(b,local_bio(b))
            row=Character(owner=a.id,name=f'Office tester {i}',rank=6,level=150,archetype=st['archetype'],state=st)
            db.add(row);db.flush();ids.append(row.id)
        db.commit()
        for mission in missions(celestial)[:9]:
            members=ids[:1] if mission.get('duel') else ids
            s=arena.build(db,a,arena.Start(mode='campaign',members=members,mission=mission['id'],control='auto'))
            assert s['encounter']['scene']==mission['background']
            if mission['id']=='queue_ticket_zero':assert s['processes']['sides']['A']['workload']==65
            simulate(s);assert s['status']=='complete' and s['winner']=='A'
            if mission.get('conditions',{}).get('operations',{}).get('negotiation'):
                assert s['operation']['negotiation'] and not any(e['kind']=='damage' for e in s['log'])
            row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush()
            arena.settle(db,a,row,s);db.commit()
            assert mission['id'] in arena.campaign(db,a)['completed']
            assert s['rewards']['first_clear']
        # Existing profile is not rewarded twice for the same first-clear.
        replay=missions(celestial)[0]
        s=arena.build(db,a,arena.Start(mode='campaign',members=ids,mission=replay['id'],control='auto'))
        simulate(s);assert s['winner']=='A'
        row=Battle(owner=a.id,mode='campaign',state=s,status='active');db.add(row);db.flush()
        arena.settle(db,a,row,s);db.commit()
        assert not s['rewards'].get('first_clear',False)

def test_printer_boss_creates_bounded_document_summon(celestial):
    from ud import bosses
    from ud.combat import make_battle,damage_raw,heal_raw,log
    from ud.combat_summons import advance_round
    from ud.rpg import foundation,finalize,local_bio
    definition=next(x for x in celestial['bosses'] if x['id']=='boss_infinite_printer')
    tier={'id':'street','label':'Routine Incident','rank':definition['rank'],'level':definition['level'],'size':2}
    right=bosses.opponents(definition,tier,649)
    ob=foundation(991,'custom',{'rank':5,'archetype':'office_technician'});ob['level']=50
    left=[{'id':None,'name':'Printer QA Tester','state':finalize(ob,local_bio(ob)),'portrait':None}]
    s=make_battle(left,right,771,'boss',control='auto',boss_setup=(definition,tier),scene_condition={'scene':definition['background']})
    u=next(x for x in s['units'] if x['id']=='B0')
    for _ in range(12):
        for __ in range(3):bosses.boss_turn(s,u,damage_raw,heal_raw)
        s['round']+=3;advance_round(s,log)
    assistants=[x for x in s['units'] if x.get('summon') and x['side']=='B']
    assert assistants and len(assistants)<=celestial['summons']['max_total_per_owner']
    assert all(x['summon_id']=='printer_sprite' for x in assistants)
    assert s['summon_owner_totals'][u['id']]<=celestial['summons']['max_total_per_owner']
