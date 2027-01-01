#!/usr/bin/env python3
"""Module-configured weights with class/ancestry rules. No saved state touched."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
# Percentages in explicit adult cohorts: 18–24, 25–30, 31–40, 41–50, 51–60, 61–75.
RANGES=[(18,24),(25,30),(31,40),(41,50),(51,60),(61,75)]
def bands(w):return [dict(min=a,max=b,weight=n) for (a,b),n in zip(RANGES,w)]
BASE=[10,30,40,13,5,2];YOUNG=[22,38,32,6,2,0];OLDER=[3,15,37,27,13,5];SENIOR=[5,14,30,27,17,7]
MODULES={
'arena-of-empires':(YOUNG,'medicus tactician',OLDER), 'midnight-society':([8,30,46,12,3,1],'handler strategist scientist diplomat medical_officer',OLDER), 'the-grand-debate':([5,14,28,25,20,8],'mentor historian scholar contemplative',SENIOR),'great_expedition':([13,27,35,16,7,2],'historian archaeologist relic_researcher expedition_leader linguist',OLDER),'underworld-dynasty':(BASE,'mastermind strategist medic',OLDER),'modern-horror':(BASE,'exorcist occultist guardian',OLDER),'arcane-realms':(BASE,'mage priest runemaster alchemist',OLDER),'legends-of-olympus':(YOUNG,'oracle priest divine_smith',OLDER),'galactic-dominion':(BASE,'field_commander nanite_surgeon psionic_adept',OLDER),'tides-of-fortune':(BASE,'captain surgeon quartermaster',OLDER),'ascendant':(BASE,'time_manipulator power_nullifier',OLDER),'ashes-of-humanity':(BASE,'field_commander medic engineer',OLDER),'wild-dominion':(BASE,'',OLDER),'microcosmos':(BASE,'',OLDER),'dead-mans-frontier':(BASE,'frontier_doctor undertaker preacher',OLDER),'the-dreaming':(BASE,'memory_keeper dream_composer',OLDER),'celestial-bureaucracy':(BASE,'senior_bureaucrat department_director archive_keeper',OLDER),'embers_of_resistance':(BASE,'veteran doctor teacher diplomat',OLDER),'last_broadcast':(BASE,'news_anchor talk_show_host television_scientist documentary_presenter',OLDER),'carnival_of_shadows':(BASE,'ringmaster storyteller stage_actor fortune_teller spirit_medium clockwork_artisan prop_master stage_technician',OLDER),'neon_divide':(BASE,'cyber_intelligence_specialist cybernetic_surgeon implant_engineer biotechnician robotics_engineer corporate_negotiator synthetic_philosopher',OLDER)}
YOUNGER={'carnival_of_shadows':'acrobat trapeze_artist tightrope_walker contortionist juggler stunt_performer','neon_divide':'street_samurai urban_mercenary chrome_brawler urban_nomad','great_expedition':'adventurer explorer wilderness_guide mountaineer','last_broadcast':'stunt_performer action_hero sports_champion','midnight-society':'field_agent infiltrator driver pilot close_combat_specialist'}
for m,(base,older,ow) in MODULES.items():
 d=R/'modules'/m;man=json.loads((d/'manifest.json').read_text());cl={x['id'] for x in json.loads((d/man['content']['classes']).read_text())};sp=json.loads((d/man['content']['species']).read_text()) if 'species' in man['content'] else {}
 cfg={'version':1,'default':bands(base),'classes':{x:bands(ow) for x in older.split() if x in cl},'species':{},'subtypes':{}}
 cfg['classes'].update({x:bands(YOUNG) for x in YOUNGER.get(m,'').split() if x in cl})
 for id,p in sp.items():
  visual=p.get('visual',{});nonbio=p.get('nonbiological') or p.get('biological') is False;mode='material' if nonbio else 'nonhuman' if visual.get('nonhumanoid') or visual.get('genderless') else 'humanlike';cap=p.get('actual_age_max',100)
  rule={'mode':mode}
  if mode=='humanlike' and cap>100:rule.update(actual_min=60,actual_max=cap)
  if m=='last_broadcast':rule={'mode':'humanlike' if id in ('live_action_human','cel_animated_human') else 'material','actual_max':100}
  if m=='carnival_of_shadows' and id in ('vampires','revenants','cursed_ones'):rule.update(actual_min=70,actual_max=500 if id=='vampires' else 350)
  if m=='neon_divide':
   if id in ('full_conversion_cyborgs','androids','transferred_minds','lightly_augmented_humans','cyborgs','bioengineered_humans'):rule={'mode':'humanlike','actual_min':45,'actual_max':180}
   elif id in ('humans','clones'):rule={'mode':'humanlike','actual_max':100}
   for s in p.get('subtypes',[]):
    if s.get('visual',{}).get('nonhumanoid'):cfg['subtypes'][s['id']]={'mode':'material' if nonbio else 'nonhuman'}
  if m=='ashes-of-humanity' and id=='humans':rule={'mode':'humanlike','actual_max':100}
  cfg['species'][id]=rule
  # Deliberately separate disguise/manifestation modes via authoritative form
  # metadata, not random face tags; explicit nonhuman subtype overrides only.
  for s in p.get('subtypes',[]):
   v=s.get('visual',{})
   if v.get('nonhumanoid') is True and mode=='humanlike':cfg['subtypes'][s['id']]={'mode':'material' if nonbio else 'nonhuman'}
 path=d/'content/age_distribution.json';path.write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n');man['content']['age_distribution']='content/age_distribution.json';(d/'manifest.json').write_text(json.dumps(man,ensure_ascii=False,indent=2)+'\n')
print('Age configurations:',len(MODULES))
