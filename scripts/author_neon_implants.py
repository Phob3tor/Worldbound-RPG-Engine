"""Original, fictional mechanical game component definitions; no technical instructions."""
import json
from pathlib import Path
forms='humans lightly_augmented_humans cyborgs full_conversion_cyborgs androids synthetic_organisms bioengineered_humans clones transferred_minds digital_entities holographic_beings autonomous_machines'.split()
human='brain left_eye right_eye ears nervous_system spine heart lungs skin skeleton left_arm right_arm left_leg right_leg internal_power_system auxiliary_interface'.split()
machine='core_logic optical_array sensor_array chassis manipulator_a manipulator_b locomotion_a locomotion_b power_core thermal_core interface_bus memory_bank'.split()
digital='logic_core signal_anchor memory_bank identity_matrix interface_bus virtual_sensor virtual_shell power_core thermal_core'.split()
slots={s:{'name':s.replace('_',' ').title(),'visible':s in ['left_eye','right_eye','skin','left_arm','right_arm','left_leg','right_leg','auxiliary_interface','optical_array','sensor_array','chassis','manipulator_a','manipulator_b','locomotion_a','locomotion_b','interface_bus','virtual_shell','signal_anchor']} for s in dict.fromkeys(human+machine+digital)}
body={f:{'slots':human,'capacity':12} for f in forms}
for f in ['lightly_augmented_humans','bioengineered_humans','synthetic_organisms']:body[f]['capacity']=14
for f in ['cyborgs','full_conversion_cyborgs','androids','transferred_minds']:body[f]['capacity']=18
for f in ['digital_entities','holographic_beings']:body[f]={'slots':digital,'capacity':18}
body['autonomous_machines']={'slots':machine,'capacity':20}
# slot-specific silhouettes remain abstract fictional cosmetic data.
visual={s:('left' if s.startswith('left') else 'right' if s.startswith('right') else '') for s in slots}
specs=[
('optical_implants','Optical Implants','Optic Assembly','left_eye right_eye optical_array virtual_sensor','precision signal','accuracy','Enhanced Targeting','enemy','damage','energy'),
('neural_processors','Neural Processors','Neural Processor','brain nervous_system core_logic logic_core identity_matrix','neural speed','initiative','Accelerated Response','self','shield',''),
('cybernetic_limbs','Cybernetic Limbs','Chrome Actuator','left_arm right_arm left_leg right_leg manipulator_a manipulator_b locomotion_a locomotion_b','speed biomechanical','attack','Chrome Impact','enemy','damage','kinetic'),
('synthetic_organs','Synthetic Organs','Synthetic Vitality Module','heart lungs internal_power_system power_core','synthetic efficiency','hp','Emergency Circulation','self','heal',''),
('subdermal_systems','Subdermal Systems','Adaptive Surface','skin chassis virtual_shell','defense synthetic','defense','Reactive Protection','self','shield',''),
('structural_reinforcements','Structural Reinforcements','Structural Frame','skeleton spine chassis virtual_shell','defense biomechanical','defense','Stabilizing Frame','ally','shield',''),
('power_modules','Power Modules','Pulse Core','internal_power_system heart power_core','efficiency synthetic','initiative','Energy Surge','self','resource','power_supply'),
('cooling_systems','Cooling Systems','Thermal Buffer','skin lungs spine thermal_core','thermal_management efficiency','status_resistance','Emergency Heat Release','self','resource','heat_headroom'),
('signal_interfaces','Signal Interfaces','Signal Interface','auxiliary_interface ears interface_bus signal_anchor','signal neural','status_accuracy','Digital Shield','ally','shield',''),
('sensor_packages','Sensor Packages','Sensor Package','ears left_eye right_eye sensor_array virtual_sensor','precision signal','accuracy','Panoramic Insight','self','shield',''),
('biomechanical_components','Biomechanical Components','Kinetic Matrix','left_arm right_arm left_leg right_leg spine manipulator_a manipulator_b locomotion_a locomotion_b','biomechanical organic_compatibility','evasion','Adaptive Motion','self','heal',''),
('bioengineered_enhancements','Bioengineered Enhancements','Adaptive Tissue','skin lungs heart nervous_system','organic_compatibility thermal_management','healing_power','Restorative Adaptation','ally','heal',''),
('auxiliary_processors','Auxiliary Processors','Auxiliary Processor','auxiliary_interface brain core_logic logic_core interface_bus identity_matrix','neural efficiency','shield_power','Flow Synchronization','self','resource','neural_headroom'),
('digital_memory_modules','Digital Memory Modules','Memory Module','brain auxiliary_interface memory_bank logic_core identity_matrix','signal neural','crit','Recall Echo','enemy','damage','digital')
]
cats={}
for i,(id,name,noun,sl,tags,stat,ability,target,op,kind) in enumerate(specs):
    eff={'op':op,'power':(.75 if op=='damage' else .17 if op=='heal' else .20 if op=='shield' else 3)}
    if op=='damage':eff['type']=kind
    if op=='resource':eff['resource']=kind
    # power core is tactical overclock: resource recovery coupled with thermal + neural load.
    costs={'power_supply':2,'heat_headroom':2,'neural_headroom':1}
    if op=='resource' and kind=='power_supply':costs.pop('power_supply')
    if op=='resource' and kind=='heat_headroom':costs.pop('heat_headroom')
    if op=='resource' and kind=='neural_headroom':costs.pop('neural_headroom')
    ab={'id':'implant_'+id,'name':ability,'category':'direct' if op=='damage' else 'support','target':target,'ap':2,'cooldown':4,'rank':1,'level':1,'accuracy':.9,'weight':1,'max_level':1,'classes':[],'description':'Temporary fictional component gift. Consumes limited combat resources. Removed when the component is not installed.','animation':'energy','effects':[eff],'resource_costs':costs}
    if id=='power_modules':ab['effects'].append({'op':'status','status':'overclocked','duration':2,'chance':1});ab['tags']=['neon_overclock'];ab['description']='Temporary fictional energy surge boosts initiative and accuracy for two rounds; consumes heat and neural headroom. Removed with the component.'
    allowed=forms if id!='bioengineered_enhancements' else forms[:3]+['synthetic_organisms','bioengineered_humans','clones']
    cats[id]={'name':name,'noun':noun,'slots':sl.split(),'forms':allowed,'tags':tags.split(),'stat':stat,'active':ab,'organic':id=='bioengineered_enhancements','visible':id not in ['synthetic_organs','power_modules','cooling_systems','structural_reinforcements','auxiliary_processors','digital_memory_modules']}
prefixes=['Spectral','Helix','Chromium','Aurora','Phantom','Adaptive','Silent Pulse','Lumen','Gossamer','Prismatic','Ivory Circuit','Eclipse','Obsidian','Velvet Ion','Glass Meridian','Cobalt Veil','Vesper','Amber Flux','Cerulean','Moonlit','Sable','Aether','Polaris','Mosaic']
makers=['Astercoil Atelier','Vesper Loom Cooperative','Slate Meridian Works','Kiteglass Assembly','Mooncoil Fabrication','Cinderveil Collective','Opal Current Studio','Lattice & Lark','Saffron Arc Foundry','Northlight Mosaic','Murmur Bloom Lab','Ivory Knot Guild']
models=['Arc','Crest','Echo','Orbit','Bloom','Rift','Vale','Nova','Dawn','Sable','Lattice','Morrow']
tags='precision efficiency speed defense signal thermal_management biomechanical synthetic neural organic_compatibility'.split()
organic=[{'id':i,'name':i.replace('_',' ').title(),'stat':k} for i,k in zip('reflex_training advanced_conditioning biological_adaptation natural_resistance mental_discipline enhanced_recovery tactical_experience organic_specialization'.split(),'initiative hp evasion status_resistance accuracy healing_power attack defense'.split())]
cfg={'enabled':True,'slots':slots,'bodies':body,'categories':cats,'prefixes':prefixes,'manufacturers':makers,'models':models,'tags':tags,'organic_paths':organic,'max_inventory':600,'max_presets':40,'upgrade_material':'technical_components','repair_material':'cyberware_materials','organic_material':'biotech_resources','condition_labels':['Worn','Functional','Excellent'],'capacity_classes':['implant_engineer','augmentation_specialist','cybernetic_surgeon','biotechnician','bioadaptation_specialist','robotics_engineer']}
p=Path('modules/neon_divide/content/implants.json');p.write_text(json.dumps(cfg,indent=2,ensure_ascii=False)+'\n')
