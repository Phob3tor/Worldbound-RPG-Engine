import copy
from ud.balance import encounter_rewards
from ud.farm_marks import reward_chance

def state(rank=1,level=1,size=1,difficulty='normal',rounds=1,mode='arena'):
    return {'mode':mode,'enemy_params':{'rank':rank,'level':level,'size':size},'difficulty':difficulty,'reward_value':8+rank*3,'winner':'A','wave':1,'round':rounds}

def test_rewards_scale_with_real_challenge_and_bound_stall():
    low=encounter_rewards(state());high=encounter_rewards(state(6,150,5,'expert',20))
    assert high['promotion']>3*low['promotion'] and high['training']>3*low['training'] and high['xp']>4*low['xp']
    same=state(6,150,5,'expert',100)
    assert encounter_rewards(same)==high
    same['winner']='B'
    assert encounter_rewards(same)=={k:round(v*.3) for k,v in high.items()}
    authored=state(6,150,5,'expert',20,mode='campaign');authored['reward_value']=400
    assert encounter_rewards(authored)['promotion']==400

def test_new_challenges_only_first_clear_can_drop_mark():
    for mode in ('daily_boss','weekly_challenge'):
        s={'mode':mode,'challenge_eligible':False}
        assert reward_chance(s)==0
        s['challenge_eligible']=True
        assert 0<reward_chance(s)<=2500
