"""Assign role and allegiance access without changing any ability's numerical effects."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'modules'/'underworld-dynasty'
p=root/'content/abilities.json';abilities=json.loads(p.read_text())
M={
 'close_quarters':['brawler','enforcer','infiltrator','bodyguard'],
 'precision_shot':['marksman','enforcer','infiltrator'],
 'thermal_surge':['technician','saboteur','enforcer'],
 'shockwave':['saboteur','technician','enforcer','brawler'],
 'chemical_pressure':['saboteur','technician','medic','infiltrator'],
 'system_override':['hacker','technician','saboteur','mastermind'],
 'mind_games':['negotiator','mastermind','strategist','infiltrator'],
 'calculated_strike':['marksman','strategist','mastermind','infiltrator'],
 'bleeding_cut':['brawler','enforcer','infiltrator'],
 'ember_mark':['technician','saboteur','enforcer'],
 'long_game':['saboteur','strategist','medic','infiltrator'],
 'pressure_point':['negotiator','mastermind','infiltrator'],
 'fault_line':['hacker','technician','saboteur'],
 'concussion':['brawler','enforcer','bodyguard'],
 'signal_lock':['hacker','saboteur','technician'],
 'off_balance':['brawler','bodyguard','infiltrator'],
 'suppression':['marksman','enforcer','bodyguard'],
 'intimidation':['negotiator','mastermind','enforcer'],
 'slowdown':['hacker','saboteur','strategist'],
 'adrenaline_rush':['brawler','enforcer','infiltrator','medic'],
 'defensive_formation':['bodyguard','technician','strategist'],
 'focused_attack':['marksman','strategist','mastermind'],
 'quick_thinking':['hacker','technician','strategist','mastermind'],
 'iron_will':['bodyguard','medic','negotiator','mastermind'],
 'exposed':['negotiator','mastermind','infiltrator','strategist'],
 'weakening':['saboteur','medic','technician'],
 'blind_spot':['hacker','saboteur','infiltrator','marksman'],
 'defense_fracture':['brawler','enforcer','bodyguard'],
 'recovery_lock':['medic','saboteur','mastermind'],
 'emergency_treatment':['medic','technician'],
 'reinforced_guard':['bodyguard','technician','medic'],
 'second_wind':['medic','bodyguard','negotiator'],
 'countermeasures':['technician','hacker','medic','bodyguard'],
 'last_stand':['medic','bodyguard','strategist'],
 'melee_specialist':['brawler','enforcer','infiltrator'],
 'ballistic_specialist':['marksman','enforcer','infiltrator'],
 'fire_specialist':['technician','saboteur','enforcer'],
 'explosive_specialist':['technician','saboteur','enforcer'],
 'chemical_specialist':['medic','saboteur','technician'],
 'technology_specialist':['hacker','technician','saboteur'],
 'psychological_specialist':['negotiator','mastermind','strategist'],
 'counterstrike':['brawler','bodyguard','infiltrator'],
 'survivor':['bodyguard','brawler','medic'],
 'field_medic':['medic','technician'],
 'opening_gambit':['infiltrator','strategist','hacker'],
 'finishing_instinct':['marksman','enforcer','infiltrator'],
 'team_spirit':['strategist','negotiator','medic']
}
# Basic shared moves are deliberately not locked, so even low-rank off-role
# recruits have viable offensive, protection, support and passive options.
U={'close_quarters','calculated_strike','precision_shot','bleeding_cut','off_balance','adrenaline_rush','defensive_formation','focused_attack','quick_thinking','iron_will','exposed','emergency_treatment','reinforced_guard','second_wind','countermeasures','last_stand','emergency_treatment_personal','reinforced_guard_personal','second_wind_personal','countermeasures_personal','last_stand_personal','close_quarters_reversal','calculated_strike_reversal','concussion_feint','off_balance_feint','exposed_deep','adrenaline_rush_partner','iron_will_partner','defensive_formation_partner','focused_attack_partner','close_quarters_arc','defense_fracture','recovery_lock','resilient','hardened','alert','precise','evasive','driven','steady','focused_mind','deep_breath','tenacious','first_move','force_of_will'}
# First signature move per faction is independent of class; second combines
# role and allegiance. All eight allegiances get equal signature counts.
F={
 'velvet_circuit':('system_override_reversal','quick_thinking_command'),
 'iron_harbor':('defensive_formation_command','reinforced_guard_team'),
 'glass_ward':('second_wind_team','emergency_treatment_recovery'),
 'midnight_ledger':('mind_games_reversal','focused_attack_command'),
 'ember_union':('thermal_surge_reversal','ember_mark_attrition'),
 'violet_quorum':('iron_will_command','intimidation_field'),
 'silver_routes':('precision_shot_reversal','blind_spot_network'),
 'obsidian_lantern':('pressure_point_exposure','off_balance_sequence')
}
for a in abilities:
 id=a['id'];family=next((k for k in sorted(M,key=len,reverse=True) if id==k or id.startswith(k+'_')),None)
 a['classes']=[] if id in U or not family else M[family]
 a['factions']=[]
 for faction,(first,second) in F.items():
  if id in (first,second):
   a['factions']=[faction]
   if id==first:a['classes']=[]
p.write_text(json.dumps(abilities,ensure_ascii=False,indent=2)+'\n')
rules={'basic_type':'melee','enforce_ability_classes':True,'grandfather_existing_abilities':True,'ability_access_version':1}
(root/'content/combat_rules.json').write_text(json.dumps(rules,indent=2)+'\n')
f=root/'manifest.json';m=json.loads(f.read_text());m['content']['combat_rules']='content/combat_rules.json';f.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print('unrestricted',sum(not a['classes'] and not a['factions'] for a in abilities),'class',sum(bool(a['classes']) for a in abilities),'faction',sum(bool(a['factions']) for a in abilities))
