"""Wild Dominion's module content must preserve animal identity and anatomy."""
import pytest
from ud.content import module_scope,read
from ud.module_registry import get_module
from ud.world_validation import validate_world
from ud.module_economy import validate_economy
from ud.crafting_validation import validate_crafting
from ud.compatibility import candidates
from ud.gear_rules import roll_gear,compatible_gear,validate_gear
from ud.rpg import foundation,finalize,local_bio

@pytest.fixture(scope='module')
def wild_data():
    m=get_module('wild-dominion')
    assert m and m['valid'],m.get('errors')
    return m['data']

@pytest.fixture
def wild(wild_data):
    with module_scope('wild-dominion',wild_data):
        yield wild_data

def test_world_exploration_content_and_natural_encounters(wild):
    c=validate_world(wild)
    assert c['bosses']==16 and c['raids']==8 and c['expeditions']==12
    assert len(wild['campaign'])==8
    assert sum(len(ch['missions']) for ch in wild['campaign'])==40
    assert len(wild['prompts']['catalog']['scenes'])==36
    assert wild['world_rules']['tower']['total']==40
    assert not wild['world_rules'].get('expedition_vehicles',{}).get('enabled')
    assert not wild['world_rules'].get('scene_conditions')
    all_scenes=set(wild['prompts']['catalog']['scenes'])
    for chapter in wild['campaign']:
        for mission in chapter['missions']:
            assert mission['background'] in all_scenes
            for individual in mission['encounter']:
                assert individual['portrait_subject_override']
                assert individual['archetype'] in candidates(individual['faction_id'],individual['subtype'],data=wild)
    for boss in wild['bosses']:
        assert boss['subtype'] and boss['minion_subtype'] and boss['portrait_subject_override']
        assert boss['form'] and len(boss['phases'])==3
        assert boss['archetype'] in candidates(boss['faction_id'],boss['subtype'],data=wild)
        assert boss['minion_archetype'] in candidates(boss['minion_faction_id'],boss['minion_subtype'],data=wild)
        assert 'no clothing' in boss['portrait_hint'].lower()

def test_natural_adaptations_economy_and_symbols(wild):
    assert validate_economy(wild) and validate_crafting(wild)
    gear=wild['gear_rules']
    assert len(gear['slots'])==16
    assert len(wild['equipment'])==80
    assert len(wild['crafting']['recipes'])==48
    assert len(gear['sets'])>=55
    for i,(slot,bases) in enumerate(gear['bases'].items()):
        for j,b in enumerate(bases):
            item=roll_gear(i*100+j,force_slot=slot,force_base=f'{slot}:{b["id"]}',force_rarity=6,allow_set=False)
            item['id']=f'test-{i}-{j}'
            assert validate_gear(item,item['id'])
            assert item['slot']==slot
            assert b['name'] in item['name']
            assert 'emblem' in b['visual'].lower()
            assert 'no detached body part' in b['visual'].lower()

def _animal(wild,group,needle):
    s=next(s for s in wild['species'][group]['subtypes'] if s['id'].endswith(needle))
    cl=sorted(candidates(group,s['id'],data=wild))[0]
    f=foundation(42,'custom',{'rank':6,'faction_id':group,'archetype':cl,'subtype':s['id']})
    state=finalize(f,local_bio(f));state['level']=100
    return state

def test_natural_adaptation_slot_compatibility(wild):
    beagle=_animal(wild,'canids','beagle')
    eagle=_animal(wild,'birds_of_prey','golden_eagle')
    anaconda=_animal(wild,'serpents','green_anaconda')
    elephant=_animal(wild,'giants','african_bush_elephant')
    def item(slot):
        b=wild['gear_rules']['bases'][slot][0]
        return roll_gear(124,force_slot=slot,force_base=f'{slot}:{b["id"]}',force_rarity=6,allow_set=False)
    assert compatible_gear(item('fur'),beagle)
    assert not compatible_gear(item('feathers'),beagle)
    assert not compatible_gear(item('beak'),beagle)
    assert compatible_gear(item('feathers'),eagle)
    assert compatible_gear(item('beak'),eagle)
    assert not compatible_gear(item('fur'),eagle)
    assert compatible_gear(item('scales'),anaconda)
    assert not compatible_gear(item('claws'),anaconda)
    assert not compatible_gear(item('venom'),anaconda)
    assert not compatible_gear(item('antlers'),elephant)
    assert not compatible_gear(item('beak'),elephant)
    for animal in (beagle,eagle,anaconda,elephant):
        assert compatible_gear(item('resilience'),animal)

def test_authored_encounters_preserve_subtype(wild):
    from ud.campaign_elites import opponents
    from ud.bosses import opponents as boss_opponents
    for chapter in wild['campaign']:
        mission=chapter['missions'][-1]
        generated=opponents(mission)
        for authored,actual in zip(mission['encounter'],generated):
            assert actual['state']['subtype']==authored['subtype']
    for boss in wild['bosses']:
        generated=boss_opponents(boss,dict(size=2,rank=boss['rank'],level=boss['level']),1234)
        assert generated[0]['state']['subtype']==boss['subtype']
        assert generated[1]['state']['subtype']==boss['minion_subtype']

def test_every_variant_and_slot_and_targeted_roll(wild):
    slots=wild['gear_rules']['slots']
    # Each item is canonical and independent of the tested variant.
    items={slot:roll_gear(123,force_slot=slot,force_base=f'{slot}:{wild["gear_rules"]["bases"][slot][0]["id"]}',force_rarity=6,allow_set=False) for slot in slots}
    checked=0
    for group,profile in wild['species'].items():
        for sub in profile['subtypes']:
            state={'faction_id':group,'species':profile['species'],'subtype':sub['id'],'archetype':sorted(candidates(group,sub['id'],data=wild))[0],'rank':6,'level':100,'seed':123}
            for slot,item in items.items():
                assert compatible_gear(item,state)==(slot in sub['natural_slots']),(sub['id'],slot)
                checked+=1
            for seed in range(2):
                generated=roll_gear(seed,force_rarity=6,wearers=[state])
                assert compatible_gear(generated,state),sub['id']
    assert checked>=250*16
