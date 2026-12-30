"""v1.7 economy curve: rewards depend on encounter scale, not stalling.
Only new Progression battles get this version. Fixed first-clear rewards and
Sandbox remain unchanged and existing active snapshots retain prior economics.
"""
from .content import ranks

VERSION=1

def encounter_rewards(state):
    p=state['enemy_params'];rank=max(1,min(max(ranks()),int(p['rank'])));level=max(1,min(int(p['level']),ranks()[rank]['max_level']));size=max(1,min(5,int(p['size'])))
    difficulty=state.get('difficulty','normal');wave=max(1,min(10,int(state.get('wave',1))))
    # Scale only adjustable Arena/Survival currency. Authored campaign and
    # dungeon currency has its own deliberate progression and remains intact.
    bonus=2*((level-1)//8)+3*(size-1)+2*{'easy':0,'normal':1,'hard':2,'expert':3}.get(difficulty,1) if state['mode'] in ('arena','survival') else 0
    base=int(state['reward_value'])+bonus
    xp=65+6*min(12,max(1,int(state.get('round',1))))+2*level+8*(rank-1)+12*(size-1)
    factor=1 if state.get('winner')=='A' else .3
    return {'promotion':round(base*factor*wave),'training':round((base+4)*factor*wave),'xp':round(xp*factor*wave)}
