#!/usr/bin/env python3
"""Deterministic real graph input samples for each installed base module."""
import json
from pathlib import Path
from ud.content import module_scope
from ud.rpg import foundation,image_prompt_data
from ud.generation_settings import default_generation_settings
from ud import art_direction,flux,comfy,mock
R=Path(__file__).resolve().parents[1]
MODS='underworld-dynasty modern-horror arena-of-empires arcane-realms legends-of-olympus galactic-dominion tides-of-fortune ascendant ashes-of-humanity wild-dominion microcosmos dead-mans-frontier the-dreaming midnight-society celestial-bureaucracy the-grand-debate embers_of_resistance great_expedition last_broadcast carnival_of_shadows neon_divide'.split()
extra={'modern-horror':[('vampires','feral','monstrous humanoid'),('werewolves','moonbound','human disguise'),('werewolves','moonbound','hybrid lupine form'),('spirits','poltergeist','floating silhouette'),('angels','radiant','winged celestial humanoid'),('demons','cinderborn','horned humanoid'),('undead','zombie','reanimated humanoid')],'arcane-realms':[('high_elves','starborn',None),('orcs','steppe',None),('constructs','stone_guardian',None),('lizardfolk','saltflat',None)],'last_broadcast':[('living_puppet',None,None),('stop_motion_entity',None,None)],'neon_divide':[('humans',None,None),('androids','androids_crawler_android',None),('digital_entities','digital_entities_luminous_knot',None)],'microcosmos':[('diatoms',None,None),('amoeboids',None,None),('cyanobacteria',None,None)]}
rows=[]
for m in MODS:
 with module_scope(m):
  for i,spec in enumerate([None,*extra.get(m,[])]):
   args={}
   if spec:
    args['faction_id']=spec[0]
    if spec[1]:args['subtype']=spec[1]
    if spec[2]:args['form']=spec[2]
   b=foundation(42,'custom',args);info=image_prompt_data(b);settings=art_direction.image_settings(default_generation_settings(),'character_portrait',subject=b)
   composed=art_direction.compose_prompt(settings,'character_portrait',info['content']);name,p,g,h=flux.image_graph(settings,composed['prompt'],42,composed=True)
   assert not comfy.validate_graph(g,mock.schema());n,k=p['map']['prompt'];text=g[str(n)]['inputs'][k];assert text==p['_effective']['prompt']
   rows.append({'module':m,'sample':i,'seed':42,'body':info['subject'],'age':info['age'],'style':composed['style_id'],'workflow':name,'graph_hash':h,'before_template_same_seed_and_identity':info['original_content'],'actual_graph_prompt':text})
payload=json.dumps(rows,ensure_ascii=False,indent=2)+'\n'
(R/'test-output/freedom-portrait-examples.json').write_text(payload)
(R/'docs/CREATIVE-FREEDOM-PORTRAIT-EXAMPLES.json').write_text(payload)
out=['# Representative composed portrait prompts (1.20)','', 'Every row is built from deterministic seed **42** using the actual ComfyUI graph pipeline. The accompanying [JSON](CREATIVE-FREEDOM-PORTRAIT-EXAMPLES.json) includes the complete final encoder text, previous-template text for the same identity, workflow ID, graph hash, age facts and selected style for every sample. These are text/graph checks, not images. No real GPU inference was performed.','','Official prompt guidance: [Black Forest Labs, FLUX.2 prompting guide](https://docs.bfl.ai/guides/prompting_guide_flux2). The subject and its visual properties lead, then setting, composition and style. Explicit LoRA/workflow inputs remain independent.','','## One representative sample per module','','| Module | Original body | Visible age | Default style |','|---|---|---:|---|']
for row in rows:
 if row['sample']!=0:continue
 b=row['body'];body=b.get('subtype_name') or b.get('variant') or b.get('species_name') or b.get('biological_group') or b.get('taxon_name') or b.get('species') or 'Authored subject';age=row['age'].get('visible_age');out.append(f"| {row['module']} | {body.replace('|','/')} | {age if age is not None else 'Not human age'} | {row['style']} |")
out+=['','## Selected problem subjects: anatomy comes first','', 'Excerpts below are taken directly from the final graph prompt, not newly authored examples. Full text and previous template are in the JSON file.','']
for module,idx in [('modern-horror',1),('modern-horror',3),('modern-horror',4),('arcane-realms',1),('arcane-realms',3),('microcosmos',1),('microcosmos',2),('last_broadcast',1),('neon_divide',3)]:
 r=next(x for x in rows if x['module']==module and x['sample']==idx);body=r['body'];title=body.get('subtype_name') or body.get('variant') or body.get('species_name') or module;txt=r['actual_graph_prompt'];pos=txt.find('. ',min(450,len(txt)//2));pos=pos if pos!=-1 and pos<850 else min(600,len(txt));out.extend([f"### {title} ({module})",'',f'> {txt[:pos+1].strip()} …',''])
(R/'docs/CREATIVE-FREEDOM-PORTRAIT-EXAMPLES.md').write_text('\n'.join(out)+'\n')
print('Validated',len(rows),'real graph inputs across',len(MODS),'modules; no AI inference')
