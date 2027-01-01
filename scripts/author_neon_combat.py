"""Neon Divide original, abstract RPG combat catalogue. No real-world technical procedures."""
import json,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/neon_divide/content';OUT.mkdir(parents=True,exist_ok=True)
LANGS=('de','fr','es','it');L={l:{} for l in LANGS}
def tr(en,*v):
 for l,x in zip(LANGS,v):L[l][en]=x
 return en
def save(k,v):(OUT/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def icon(n):return f'One centered original fictional futuristic neon enamel pictogram for {n}, vivid turquoise-magenta accents on medium neutral gray, simple readable silhouette, no text or logos.'
# id, tactical role, damage type, primary pool, localised class title; identities are independent.
C=[
('street_samurai','damage','physical','stamina','Street Samurai','Straßensamurai','Samouraï des rues','Samurái callejero','Samurai di strada'),
('urban_mercenary','damage','ballistic','stamina','Urban Mercenary','Stadtsöldner','Mercenaire urbain','Mercenario urbano','Mercenario urbano'),
('corporate_enforcer','tank','kinetic','stamina','Corporate Enforcer','Konzernwächter','Agent corporatif','Agente corporativo','Agente corporativo'),
('chrome_brawler','damage','kinetic','power_supply','Chrome Brawler','Chromkämpfer','Bagarreur chromé','Luchador cromado','Lottatore cromato'),
('tactical_marksman','damage','ballistic','focus','Tactical Marksman','Präzisionskämpfer','Tireur tactique','Tirador táctico','Tiratore tattico'),
('security_specialist','tank','energy','focus','Security Specialist','Sicherheitsspezialist','Spécialiste de sécurité','Especialista en seguridad','Specialista della sicurezza'),
('bodyguard','tank','physical','stamina','Bodyguard','Leibwächter','Garde du corps','Guardaespaldas','Guardia del corpo'),
('drone_commander','summoner','energy','power_supply','Drone Commander','Drohnenkoordinator','Coordinateur de drones','Coordinador de drones','Coordinatore droni'),
('neural_operative','controller','digital','neural_headroom','Neural Operative','Neuralagent','Agent neuronal','Agente neuronal','Agente neurale'),
('signal_hacker','controller','digital','digital_integrity','Signal Hacker','Signalartist','Spécialiste du signal','Especialista de señal','Specialista del segnale'),
('digital_analyst','support','digital','digital_integrity','Digital Analyst','Digitalanalyst','Analyste numérique','Analista digital','Analista digitale'),
('network_guardian','tank','digital','digital_integrity','Network Guardian','Netzwächter','Gardien numérique','Guardián digital','Guardiano digitale'),
('cyber_intelligence_specialist','controller','digital','focus','Cyber Intelligence Specialist','Cyberintelligenz-Spezialist','Spécialiste cyber intelligence','Especialista de inteligencia digital','Specialista intelligenza digitale'),
('virtual_duelist','damage','digital','digital_integrity','Virtual Duelist','Virtueller Duellant','Duelliste virtuel','Duelista virtual','Duellante virtuale'),
('synthetic_controller','controller','electrical','power_supply','Synthetic Controller','Synthkontrolleur','Contrôleur synthétique','Controlador sintético','Controllore sintetico'),
('signal_disruptor','controller','energy','digital_integrity','Signal Disruptor','Signalstörer','Perturbateur de signal','Disruptor de señal','Perturbatore di segnale'),
('cybernetic_surgeon','healer','electrical','power_supply','Cybernetic Surgeon','Kybernetischer Chirurg','Chirurgien cybernétique','Cirujano cibernético','Chirurgo cibernetico'),
('implant_engineer','support','energy','power_supply','Implant Engineer','Implantatingenieur','Ingénieur implants','Ingeniero de implantes','Ingegnere impianti'),
('biotechnician','healer','biological','adaptation','Biotechnician','Biotechniker','Biotechnicien','Biotécnico','Biotecnico'),
('field_medic','healer','biological','adaptation','Field Medic','Feldsanitäter','Soigneur de terrain','Médico de campo','Medico da campo'),
('robotics_engineer','healer','electrical','power_supply','Robotics Engineer','Robotikingenieur','Ingénieur robotique','Ingeniero de robótica','Ingegnere robotico'),
('systems_technician','support','digital','power_supply','Systems Technician','Systemtechniker','Technicien systèmes','Técnico de sistemas','Tecnico di sistemi'),
('augmentation_specialist','support','chemical','adaptation','Augmentation Specialist','Augmentierungsspezialist','Spécialiste augmentation','Especialista en aumento','Specialista aumenti'),
('drone_engineer','summoner','energy','power_supply','Drone Engineer','Drohneningenieur','Ingénieur drones','Ingeniero de drones','Ingegnere droni'),
('corporate_negotiator','support','energy','focus','Corporate Negotiator','Konzernvermittler','Négociateur corporatif','Negociador corporativo','Negoziatore corporativo'),
('information_broker','support','digital','focus','Information Broker','Informationsvermittler','Courtier en information','Agente de información','Intermediario informativo'),
('urban_nomad','damage','physical','stamina','Urban Nomad','Stadtnomade','Nomade urbain','Nómada urbano','Nomade urbano'),
('underground_journalist','controller','digital','focus','Underground Journalist','Untergrundjournalist','Journaliste clandestin','Periodista clandestino','Giornalista indipendente'),
('bioadaptation_specialist','healer','biological','adaptation','Bioadaptation Specialist','Bioadaptationsspezialist','Spécialiste bioadaptation','Especialista bioadaptación','Specialista bioadattamento'),
('synthetic_philosopher','support','energy','digital_integrity','Synthetic Philosopher','Synthetischer Philosoph','Philosophe synthétique','Filósofo sintético','Filosofo sintetico')]
CL=[r[0] for r in C]
types=['physical','ballistic','electrical','thermal','chemical','digital','kinetic','biological','energy'];save('damage_types',types)
for row in [('physical','Physisch','Physique','Físico','Fisico'),('ballistic','Ballistisch','Balistique','Balístico','Balistico'),('electrical','Elektrisch','Électrique','Eléctrico','Elettrico'),('thermal','Thermisch','Thermique','Térmico','Termico'),('chemical','Chemisch','Chimique','Químico','Chimico'),('digital','Digital','Numérique','Digital','Digitale'),('kinetic','Kinetisch','Cinétique','Cinético','Cinetico'),('biological','Biologisch','Biologique','Biológico','Biologico'),('energy','Energie','Énergie','Energía','Energia')]:tr(*row)
# Classes authored early, with exact class IDs and ordinary roles. Compatibility is owned by shared module matrix.
attrs={'damage':['strength','agility','dexterity'],'tank':['endurance','strength','discipline'],'controller':['intelligence','dexterity','perception'],'summoner':['intelligence','discipline','perception'],'healer':['intelligence','discipline','endurance'],'support':['charisma','discipline','intelligence']}
# actual character attribute ids: use common module attributes from baseline when possible.
cr=(OUT/'character_rules.json')
if cr.exists():
 raw=json.loads(cr.read_text());print('attribute schema',list(raw))
classes=[]
for cid,role,typ,res,*n in C:
 name=tr(*n)
 classes.append(dict(id=cid,name=name,role=role,role_label=role.title(),description=f'{name} uses abstract fictional {typ} effects and cooperative tactics; specialization rewards a distinct role.',preferred=attrs[role],tags=[role,typ,'neon'],mastery=[name+' Expertise','uses','initiative'],icon={'damage':'target','tank':'shield','controller':'zap','summoner':'bot','healer':'heart','support':'users'}[role],portrait_hint=f'Original futuristic professional {name}; costume and silhouette matching the actual body form. No unrecorded visible implants.',icon_prompt=icon(name),gear_recommendation='Compatible fictional urban equipment; modular components only for a suitable body.',resource=res))
save('classes',classes)
resources=[
('stamina','Stamina','#b2d8a1',12,8,2,0,'Ausdauer','Endurance','Resistencia','Resistenza','Physical energy for organic and biomechanical actions.'),
('focus','Focus','#a4da83',12,8,2,0,'Fokus','Concentration','Concentración','Concentrazione','Precision and attention restored each round.'),
('power_supply','Power Supply','#ffd278',12,8,2,0,'Energieversorgung','Alimentation','Suministro de energía','Alimentazione','Available fictional component energy, spent by active technology.'),
('heat_headroom','Thermal Headroom','#ff9678',12,11,2,0,'Thermische Reserve','Marge thermique','Margen térmico','Margine termico','Remaining thermal capacity: lower means hotter; 0 means maximum Heat. Cooling restores headroom.'),
('neural_headroom','Neural Headroom','#ae9fff',12,10,1,0,'Neuronale Reserve','Marge neuronale','Margen neural','Margine neurale','Remaining neural capacity: lower means higher Neural Load; 0 means maximum load. Focused recovery restores capacity.'),
('digital_integrity','Digital Integrity','#77e4ea',12,9,1,0,'Digitale Integrität','Intégrité numérique','Integridad digital','Integrità digitale','Stability of fictional digital effects; low integrity weakens precision.'),
('adaptation','Adaptation','#7cdba6',12,6,2,0,'Anpassung','Adaptation','Adaptación','Adattamento','Renewable organic adaptation reserve for recovery and biological skills.')]
R={id:tr(n,g,f,e,i) for id,n,c,m,st,r,a,g,f,e,i,desc in resources}
all_pools=['focus','neural_headroom']
technical=set(CL[3:4]+CL[7:18]+CL[20:22]+CL[23:24]+CL[29:30])
body_pools={'humans':['stamina','adaptation'],'lightly_augmented_humans':['stamina','adaptation','power_supply','heat_headroom'],'cyborgs':['stamina','power_supply','heat_headroom'],'full_conversion_cyborgs':['power_supply','heat_headroom','digital_integrity'],'androids':['power_supply','heat_headroom','digital_integrity'],'synthetic_organisms':['stamina','adaptation','power_supply'],'bioengineered_humans':['stamina','adaptation'],'clones':['stamina','adaptation'],'transferred_minds':['power_supply','heat_headroom','digital_integrity'],'digital_entities':['digital_integrity'],'holographic_beings':['digital_integrity','power_supply'],'autonomous_machines':['power_supply','heat_headroom','digital_integrity']}
pool_by_cl={cid:list(dict.fromkeys(all_pools+[res]+(['power_supply','heat_headroom','digital_integrity'] if cid in technical else []))) for cid,role,typ,res,*_ in C}
save('combat_resources',dict(definitions=[dict(id=id,name=n,color=c,max=m,start=st,regen=r,action_gain=a,regen_timing='round',description=desc,icon_prompt=icon(n)) for id,n,c,m,st,r,a,g,f,e,i,desc in resources],classes=pool_by_cl,default=all_pools,species=body_pools,ap_mode='both',threshold_statuses=[dict(resource='heat_headroom',max=2,status='overheated'),dict(resource='neural_headroom',max=2,status='neural_overload'),dict(resource='digital_integrity',max=2,status='low_integrity')]))
def S(id,labels,kind,typ,mods=None,dot=0,hot=0,**flags):
 n=tr(*labels);mods=mods or {};parts=[f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()]
 if dot:parts.append(f'{dot*100:.1f}% maximum HP lost per turn')
 if hot:parts.append(f'{hot*100:.1f}% maximum HP restored per turn')
 if flags.get('stun'):parts.append('Skips one turn; repeated stun has built-in guard')
 if flags.get('silence'):parts.append('Blocks special actions')
 if flags.get('counter'):parts.append('Allows a bounded counter action')
 if flags.get('immunity'):parts.append('Blocks negative status application')
 if flags.get('disarm'):parts.append('Blocks selected abstract physical actions')
 if flags.get('suppress_tags'):parts.append('Suppresses complex fictional electronic/implant actions')
 if flags.get('resource_condition'):
  co=flags['resource_condition'];parts.append(f'Active only while {R[co["resource"]]} is {co.get("min",0)}–{co.get("max",20)}')
 return dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=n+': '+'; '.join(parts or ['Bounded temporary RPG effect']),icon_prompt=icon(n),**flags)
status=[
S('stunned',('Stunned','Betäubt','Étourdi','Aturdido','Stordito'),'negative','kinetic',stun=True),
S('silenced',('Silenced','Verstummt','Silence','Silenciado','Silenziato'),'negative','digital',silence=True),
S('weakened',('Weakened','Geschwächt','Affaibli','Debilitado','Indebolito'),'negative','physical',{'attack':-.12}),
S('exposed',('Exposed','Entblößt','Exposé','Expuesto','Esposto'),'negative','energy',{'defense':-.12}),
S('marked',('Marked','Markiert','Marqué','Marcado','Marcato'),'negative','digital',{'damage_taken':.09}),
S('slowed',('Slowed','Verlangsamt','Ralenti','Ralentizado','Rallentato'),'negative','kinetic',{'initiative':-.12}),
S('guarded',('Guarded','Geschützt','Gardé','Protegido','Guardato'),'positive','physical',{'defense':.13}),
S('inspired',('Inspired','Inspiriert','Inspiré','Inspirado','Ispirato'),'positive','energy',{'accuracy':.04,'status_resistance':.07}),
S('protected',('Protected','Abgeschirmt','Protégé','Protegido','Protetto'),'positive','energy',{'damage_taken':-.10}),
S('focused',('Focused','Fokussiert','Concentré','Concentrado','Concentrato'),'positive','digital',{'accuracy':.09,'crit':.04}),
S('haste',('Accelerated','Beschleunigt','Accéléré','Acelerado','Accelerato'),'positive','kinetic',{'initiative':.12}),
S('counterattack',('Reaction Guard','Reaktionsschutz','Garde réactive','Guardia reactiva','Guardia reattiva'),'positive','physical',counter=True),
S('temporary_immunity',('Continuity Ward','Kontinuitätsschutz','Protection de continuité','Protección de continuidad','Difesa continuità'),'positive','energy',immunity=True),
S('overheated',('Overheated','Überhitzt','Surchauffe','Sobrecalentado','Surriscaldato'),'negative','thermal',{'initiative':-.10,'accuracy':-.09},suppress_tags=['implant_active','neon_overclock'],resource_condition={'resource':'heat_headroom','min':0,'max':2}),
S('system_glitch',('System Glitch','Systemstörung','Incident système','Fallo de sistema','Guasto sistema'),'negative','digital',{'accuracy':-.08,'status_accuracy':-.06}),
S('neural_overload',('Neural Overload','Neuronale Überlastung','Surcharge neuronale','Sobrecarga neural','Sovraccarico neurale'),'negative','digital',{'status_accuracy':-.12,'initiative':-.07},suppress_tags=['neon_complex'],resource_condition={'resource':'neural_headroom','min':0,'max':2}),
S('signal_disrupted',('Signal Disrupted','Signal gestört','Signal perturbé','Señal alterada','Segnale disturbato'),'negative','digital',{'status_resistance':-.12}),
S('temporarily_disabled',('Temporarily Disabled','Vorübergehend deaktiviert','Temporairement désactivé','Desactivado temporalmente','Disattivato temporaneamente'),'negative','digital',{'attack':-.08,'accuracy':-.05},suppress_tags=['implant_active']),
S('shielded',('Shielded','Abgeschirmt','Blindé','Escudado','Schermato'),'positive','energy',{'damage_taken':-.10}),
S('reinforced',('Reinforced','Verstärkt','Renforcé','Reforzado','Rinforzato'),'positive','kinetic',{'defense':.12}),
S('overclocked',('Overclocked','Übertaktet','Surcadencé','Acelerado','Sovralimentato'),'positive','electrical',{'initiative':.12,'accuracy':.06},resource_upkeep={'resource':'heat_headroom','amount':1,'timing':'round'}),
S('regenerating',('Regenerating','Regenerierend','Régénération','Regeneración','Rigenerazione'),'positive','biological',{},hot=.026),
S('rebooting',('Rebooting','Neustart','Redémarrage','Reinicio','Riavvio'),'positive','digital',{'status_resistance':.08},hot=.018),
S('electrified',('Electrified','Elektrisiert','Électrifié','Electrificado','Elettrificato'),'negative','electrical',{},dot=.016),
S('power_drain',('Power Drain','Energieentzug','Drain d’énergie','Drenaje de energía','Drenaggio energia'),'negative','energy',{'attack':-.09}),
S('system_optimized',('System Optimized','System optimiert','Système optimisé','Sistema optimizado','Sistema ottimizzato'),'positive','digital',{'accuracy':.06,'status_accuracy':.05}),
S('bioadapted',('Bioadapted','Bioangepasst','Bioadapté','Bioadaptado','Bioadattato'),'positive','biological',{'status_resistance':.10},hot=.015),
S('synthetic_repair',('Synthetic Repair','Synthreparatur','Réparation synthétique','Reparación sintética','Riparazione sintetica'),'positive','mechanical' if False else 'electrical',{'defense':.06},hot=.022),
S('hidden',('Phantom Veil','Phantomschleier','Voile fantôme','Velo fantasma','Velo fantasma'),'positive','digital',{'evasion':.11}),
S('bleeding',('Vital Strain','Vitalbelastung','Stress vital','Tensión vital','Sforzo vitale'),'negative','physical',{},dot=.013),
S('poisoned',('Chemical Stress','Chemische Belastung','Stress chimique','Estrés químico','Stress chimico'),'negative','chemical',{},dot=.014),
S('burning',('Thermal Stress','Wärmebelastung','Stress thermique','Estrés térmico','Stress termico'),'negative','thermal',{},dot=.014),
S('disarmed',('Action Interrupted','Aktion unterbrochen','Action interrompue','Acción interrumpida','Azione interrotta'),'negative','physical',disarm=True),
S('warded',('Warded','Abgewehrt','Protégé','Resguardado','Protetto'),'positive','energy',{'status_resistance':.12}),
S('fortified',('Fortified','Befestigt','Fortifié','Fortificado','Fortificato'),'positive','kinetic',{'defense':.13}),
S('coordinated',('Coordinated','Koordiniert','Coordonné','Coordinado','Coordinato'),'positive','digital',{'initiative':.08,'evasion':.03}),
S('low_integrity',('Low Integrity','Geringe Integrität','Faible intégrité','Baja integridad','Bassa integrità'),'negative','digital',{'status_accuracy':-.10,'defense':-.04},resource_condition={'resource':'digital_integrity','min':0,'max':2}),
S('high_integrity',('High Integrity','Hohe Integrität','Intégrité élevée','Integridad alta','Integrità alta'),'positive','digital',{'status_resistance':.08},resource_condition={'resource':'digital_integrity','min':8}),
S('thermal_stress',('Residual Heat','Restwärme','Chaleur résiduelle','Calor residual','Calore residuo'),'negative','thermal',{'healing':-.08}),
S('neural_fatigue',('Neural Fatigue','Neuronale Ermüdung','Fatigue neuronale','Fatiga neural','Fatica neurale'),'negative','digital',{'accuracy':-.08,'initiative':-.04}),
S('phantom_decoy',('Phantom Decoy','Phantomattrappe','Leurre fantôme','Señuelo fantasma','Esca fantasma'),'positive','energy',{'evasion':.08,'damage_taken':-.04}),
S('energy_surge',('Energy Surge','Energieschub','Afflux énergétique','Impulso de energía','Impulso energetico'),'positive','energy',{'attack':.10,'crit':.035})]
save('status_effects',status)
# Twelve optional scene conditions are fictional game-state modifiers, never real computer/network techniques.
stages=[
('neon_crossroads','Neon Crossroads','Neonkreuzung','Carrefour néon','Cruce neón','Incrocio neon',{'accuracy':.04},CL[:8],'A clear abstract zone improves precision.'),
('virtual_arena','Virtual Arena','Virtuelle Arena','Arène virtuelle','Arena virtual','Arena virtuale',{'status_accuracy':.065},CL[8:16],'Simulated patterns reward controlled digital effects.'),
('heat_haze','Heat Haze','Hitzeflimmern','Brume thermique','Bruma térmica','Foschia termica',{'initiative':-.04},CL[16:24],'A fictional heat haze reduces thermal recovery.'),
('cooling_interval','Cooling Interval','Kühlintervall','Intervalle de refroidissement','Intervalo de enfriamiento','Intervallo di raffreddamento',{'defense':.04},CL[16:24],'A quiet cooling interval restores thermal capacity.'),
('charge_window','Charge Window','Ladefenster','Fenêtre de charge','Ventana de carga','Finestra di carica',{'status_resistance':.04},CL[3:8]+CL[16:24],'Available fictional energy improves recovery.'),
('ghost_layer','Ghost Layer','Geisterebene','Couche fantôme','Capa fantasma','Livello fantasma',{'evasion':.055},CL[8:16],'An abstract visual distortion shifts perception.'),
('organic_refuge','Organic Refuge','Organischer Zufluchtsort','Refuge organique','Refugio orgánico','Rifugio organico',{'healing':.09},CL[18:20]+CL[24:30],'A resting zone favors biological recovery equally for both teams.'),
('integrity_field','Integrity Field','Integritätsfeld','Champ d’intégrité','Campo de integridad','Campo di integrità',{'status_resistance':.065},CL[8:16]+CL[29:30],'The fictional integrity field restores digital stability.'),
('power_flicker','Power Flicker','Energieschwankung','Fluctuation d’énergie','Fluctuación energética','Oscillazione energetica',{'accuracy':-.04},CL[16:24],'A fluctuating fictional field strains available energy.'),
('quiet_exchange','Quiet Exchange','Ruhiger Austausch','Échange calme','Intercambio tranquilo','Scambio tranquillo',{'healing':.045,'status_accuracy':.04},CL[24:30],'A moment of coordination rewards supportive actions.'),
('neural_rest','Neural Rest','Neuronale Ruhe','Repos neuronal','Reposo neural','Riposo neurale',{'defense':.045},CL[8:16],'The temporary rest period restores concentration.'),
('chroma_finale','Chroma Finale','Chromafinale','Final chromatique','Final cromático','Finale cromatico',{'attack':.07},CL[:8]+CL[13:14]+CL[26:27],'The concluding fictional phase rewards committed actions.')]
G={r[0]:r for r in stages};keys=list(G)
rules=[]
for id,n,g,f,e,i,mods,cls,desc in stages:
 tr(n,g,f,e,i);extra={}
 if id=='heat_haze':extra={'resource_regen':{'heat_headroom':-1}}
 elif id=='cooling_interval':extra={'resource_regen':{'heat_headroom':2},'clear_statuses':['thermal_stress']}
 elif id=='charge_window':extra={'resource_regen':{'power_supply':1}}
 elif id=='organic_refuge':extra={'resource_regen':{'adaptation':1}}
 elif id=='integrity_field':extra={'resource_regen':{'digital_integrity':1}}
 elif id=='power_flicker':extra={'resource_regen':{'power_supply':-1}}
 elif id=='neural_rest':extra={'resource_regen':{'neural_headroom':1,'focus':1},'clear_statuses':['neural_fatigue']}
 rules.append(dict(id=id,name=n,description=desc,duration=3,priority=60,conflicts=[x for x in keys if x!=id]+[x+'_specialty' for x in keys if x!=id],mods=mods,**extra))
 suffix=tr('Discipline','Disziplin','Discipline','Disciplina','Disciplina');name=n+' · '+suffix
 tr(name,*[r+' · '+L[l][suffix] for l,r in zip(LANGS,(g,f,e,i))])
 rules.append(dict(id=id+'_specialty',name=name,description='Compatible specialists receive a small additional bonus.',duration=3,priority=50,classes=list(dict.fromkeys(cls)),conflicts=[x+'_specialty' for x in keys if x!=id],mods={'accuracy':.04} if id in ('neon_crossroads','virtual_arena','quiet_exchange') else {'status_resistance':.04}))
scenes=['glass_district','chrome_quarter','neon_market','lower_city','synthetic_gardens','signal_district','old_metro','industrial_basin','biosector','nomad_perimeter','entertainment_mile','null_zone','underground_clinic','cyberware_workshop','robotics_laboratory','signal_control_center','cybernetics_research_department','biotech_laboratory','training_facility','drone_workshop','medical_center','information_exchange','equipment_storage','virtual_simulation_room','residential_quarters','operations_center','neon_hub']
opening=['neon_crossroads','charge_window','quiet_exchange','ghost_layer','organic_refuge','integrity_field','power_flicker','heat_haze','organic_refuge','neon_crossroads','chroma_finale','virtual_arena','neural_rest','cooling_interval','charge_window','integrity_field','virtual_arena','organic_refuge','neon_crossroads','charge_window','neural_rest','quiet_exchange','power_flicker','virtual_arena','quiet_exchange','integrity_field','neon_crossroads']
layers={}
for j,(scene,ini) in enumerate(zip(scenes,opening)):
 seq=[ini,'heat_haze' if ini!='heat_haze' else 'power_flicker','cooling_interval',keys[(j+3)%12],'neural_rest','chroma_finale']
 for k in range(1,len(seq)):
  if seq[k]==seq[k-1]:seq[k]=keys[(keys.index(seq[k])+1)%12]
 rows=[]
 for k,(id,rnd) in enumerate(zip(seq,(1,4,7,10,14,18))):
  row=dict(id=f'zone_{k+1}',name=G[id][1],description=G[id][-1],background=scene,rules=[id,id+'_specialty'])
  if k:row['trigger_round']=rnd
  if id=='heat_haze':row['resource_delta']={'heat_headroom':-1}
  if id=='cooling_interval':row['resource_delta']={'heat_headroom':2}
  if id=='neural_rest':row['resource_delta']={'neural_headroom':2}
  rows.append(row)
 layers[scene]=rows
save('encounter_layers',layers)
hazard_rows=[
('neon_glare','Neon Glare','Bright fictional light momentarily distracts participants.','system_glitch','energy',['security_specialist','tactical_marksman'],['androids'],'energy',['glass_district','entertainment_mile']),
('thermal_wave','Heat Wave','A stylized ambient wave briefly strains fictional resources.','thermal_stress','thermal',['implant_engineer','systems_technician'],['autonomous_machines'],'thermal',['industrial_basin','chrome_quarter']),
('ghost_echo','Ghost Echo','A simulated visual echo disturbs abstract precision.','neural_fatigue','digital',['digital_analyst','network_guardian'],['digital_entities'],'digital',['null_zone','virtual_simulation_room']),
('chemical_mist','Colored Mist','A fictional colored haze temporarily reduces agility.','power_drain','chemical',['biotechnician','bioadaptation_specialist'],['synthetic_organisms'],'chemical',['biosector','lower_city']),
('flicker_field','Flicker Field','The imaginary local energy field briefly fluctuates.','signal_disrupted','energy',['signal_disruptor','synthetic_controller'],['holographic_beings'],'energy',['signal_district','old_metro']),
('kinetic_pulse','Kinetic Pulse','A stylized environmental rhythm changes movement timing.','slowed','kinetic',['urban_nomad','street_samurai'],['cyborgs'],'kinetic',['nomad_perimeter'])]
hazards={'definitions':{},'scenes':{}}
for id,n,desc,st,typ,cls,species,boost,ss in hazard_rows:
 hazards['definitions'][id]=dict(name=n,description=desc,countermeasures='Compatible fictional specialists and resistance reduce this symmetric exposure.',status=st,duration=1,interval=6,resistance_type=typ,class_protection={c:.22 for c in cls},species_protection={x:.22 for x in species},resource_penalty=0,damage_modifiers={boost:.05})
 hazards['scenes'].update({x:id for x in ss})
save('hazards',hazards)
forms=[('ordinary_form','Original Form',{'defense':.035}),('alternate_form','Alternate Presentation',{'status_resistance':.055,'evasion':.045}),('phantom_form','Phantom Projection',{'evasion':.085,'attack':.025}),('guard_form','Guarded Projection',{'defense':.10,'initiative':-.035}),('adaptive_form','Adaptive Aura',{'healing':.08,'evasion':.04}),('focused_form','Focused Projection',{'accuracy':.075,'defense':.025})]
combos=[dict(id='neon_combo_'+str(i),name=n,required_statuses=[sid],damage_types=[typ],require_partner=True,bonus_damage=.07,effects=[dict(op='status',status=ex,duration=1,chance=.65)],consume_statuses=[sid],cooldown=2,max_per_turn=1) for i,(sid,typ,ex,n) in enumerate([('system_glitch','digital','signal_disrupted','Abstract Signal Cue'),('marked','physical','exposed','Coordinated Cue'),('slowed','kinetic','weakened','Rhythm Shift'),('electrified','energy','power_drain','Energy Echo'),('neural_fatigue','digital','system_glitch','Virtual Echo'),('thermal_stress','thermal','exposed','Chroma Cue')])]
thresholds=[dict(id=id,name=n,at=at,description='Temporary abstract civic attention during a fictional encounter.',mods=mods,opponent_intel=0) for id,n,at,mods in [('low_profile','Low Profile',0,{}),('observed','Observed',35,{}),('public_attention','Public Attention',70,{'evasion':-.025})]]
save('combat_rules',dict(basic_type='physical',basic_name='Fallback Move',disarm_types=['physical','kinetic','ballistic'],revive_cap=1,enforce_ability_classes=True,effect_aware_ai=True,attrition=dict(start=9,damage_per_round=.05,damage_cap=.85,recovery_per_round=.08,recovery_cap=.8),max_combo_chain=2,status_combos=combos,forms=[dict(id=id,name=n,mods=mods,abilities=[],replace_abilities=False) for id,n,mods in forms],encounter=dict(stability_name='Zone Stability',initial_stability=80,individual_initial=75,round_delta=-1,individual_round_delta=-1,stability_affinity={cl:'stable' for cl in CL},max_active=2,max_layers=6,rules=rules,replace_active_on_layer=True,default_scene='neon_hub'),operations=dict(opt_in=True,intel_resource='focus',influence_resource='neural_headroom',team_intel_max=20,team_intel_start=0,team_influence_max=20,team_influence_start=0,exposure_start=0,exposure_thresholds=thresholds,negotiation=dict(enabled=True,round_limit=12,goal=14))))
summon_rows=[
('neon_support_drone','Support Drone','A miniature hovering fictional utility orb with glowing geometric shell.','drone_commander','energy','shield'),
('neon_decoy','Holographic Decoy','A translucent original geometric human-shaped silhouette, clearly artificial.','virtual_duelist','digital','shield'),
('neon_medical_drone','Recovery Companion','A hovering fictional medical companion, rounded and non-weaponized.','field_medic','biological','heal'),
('neon_shield_drone','Shield Companion','A floating fictional protective lantern-like orb.','security_specialist','energy','shield'),
('neon_repair_drone','Repair Companion','A tiny stylized maintenance orb with brightly colored display.','drone_engineer','electrical','heal'),
('neon_projection','Signal Companion','A temporary abstract luminous geometric shape with no physical parts.','synthetic_controller','digital','damage'),
('neon_recon_drone','Observation Companion','A tiny stylized fictional lantern-orb that shares abstract awareness, without cameras or targeting.','digital_analyst','energy','shield')]
summons=[]
for id,n,desc,cl,typ,op in summon_rows:
 power=.42 if op=='damage' else .08
 summons.append(dict(id=id,name=n,description=desc,portrait_hint=desc,animation=typ,archetype=cl,duration=2,owner_death='remove',order='after_owner',target_priority='normal',resources=['power_supply'],stats=dict(hp=.25,attack=.30,defense=.52,initiative=.84),damage_type=typ,basic_action=op,basic_power=power,abilities=[],ai_priority='balanced',skills=[dict(id='summon_skill_'+id,name=n+' Aid',description='Bounded fictional temporary support effect.',target='enemy' if op=='damage' else 'ally',category='direct' if op=='damage' else 'support',ap=2,cooldown=2,accuracy=.94,critical=False,animation=typ,resource_costs={'power_supply':1},effects=([dict(op='resource',resource='focus',power=2),dict(op='shield',power=.05)] if id=='neon_recon_drone' else [dict(op=op,power=power,**({'type':typ} if op=='damage' else {}))]) )]))
save('summons',dict(max_per_team=3,max_per_owner=1,max_total_per_team=8,max_total_per_owner=2,lifetime='rounds',templates=summons))
LEX={
'shot':('Opening Move','Eröffnungszug','Action initiale','Acción inicial','Mossa iniziale'),
'precision':('Optical Focus','Optischer Fokus','Focalisation optique','Foco óptico','Fuoco ottico'),
'control':('Rhythm Shift','Rhythmuswechsel','Changement de rythme','Cambio de ritmo','Cambio di ritmo'),
'area':('Chroma Wave','Chromawelle','Onde chromatique','Onda cromática','Onda cromatica'),
'heal':('Recovery Pulse','Erholungsimpuls','Impulsion de récupération','Pulso de recuperación','Impulso di recupero'),
'teamheal':('Shared Recovery','Gemeinsame Erholung','Récupération partagée','Recuperación compartida','Recupero condiviso'),
'protect':('Guard Companion','Begleitschutz','Protection compagnon','Protección del compañero','Protezione compagno'),
'guard':('Defensive Focus','Defensivfokus','Focus défensif','Foco defensivo','Focus difensivo'),
'teamguard':('Collective Shield','Kollektivschild','Bouclier collectif','Escudo colectivo','Scudo collettivo'),
'rally':('Neural Synchronization','Neuronale Synchronisation','Synchronisation neurale','Sincronización neural','Sincronizzazione neurale'),
'cleanse':('Emergency Reboot','Notneustart','Redémarrage d’urgence','Reinicio de emergencia','Riavvio di emergenza'),
'repair':('Renewed Capacity','Erneuerte Kapazität','Capacité renouvelée','Capacidad renovada','Capacità rinnovata'),
'dispel':('Unravel Illusion','Illusion auflösen','Dissiper illusion','Disipar ilusión','Dissolvere illusione'),
'drain':('Energy Drain','Energieentzug','Drain d’énergie','Drenaje de energía','Drenaggio energia'),
'feed':('Energy Redistribution','Energieumverteilung','Redistribution énergétique','Redistribución energética','Redistribuzione energetica'),
'technical':('Abstract Alignment','Abstrakte Abstimmung','Alignement abstrait','Alineación abstracta','Allineamento astratto'),
'links':('Conceptual Link','Konzeptverbindung','Lien conceptuel','Enlace conceptual','Legame concettuale'),
'social':('Common Ground','Gemeinsame Basis','Terrain commun','Terreno común','Terreno comune'),
'item':('Recover the Token','Marke wiederfinden','Retrouver le jeton','Recuperar la ficha','Recuperare il gettone'),
'reserve':('Thermal Pause','Thermische Pause','Pause thermique','Pausa térmica','Pausa termica'),
'cool':('Cooling Interval','Kühlintervall','Intervalle de refroidissement','Intervalo de enfriamiento','Intervallo di raffreddamento'),
'restore':('Integrity Restore','Integrität erneuern','Rétablir l’intégrité','Restaurar integridad','Ripristino integrità'),
'passive':('Measured Precision','Bedachte Präzision','Précision mesurée','Precisión medida','Precisione misurata'),
'respassive':('Neural Efficiency','Neuronale Effizienz','Efficacité neurale','Eficiencia neural','Efficienza neurale'),
'focuspassive':('Calm Concentration','Ruhige Konzentration','Concentration calme','Concentración tranquila','Concentrazione calma'),
'reaction':('Backup Protocol','Sicherungsprotokoll','Protocole de secours','Protocolo de respaldo','Protocollo di backup'),
'counter':('Counter Guard','Gegenschutz','Contre-garde','Contraguardia','Controguardia'),
'mimic':('Virtual Echo','Virtuelles Echo','Écho virtuel','Eco virtual','Eco virtuale'),
'form':('Phantom Protocol','Phantomprotokoll','Protocole fantôme','Protocolo fantasma','Protocollo fantasma'),
'extra':('Reflex Surge','Reflexschub','Afflux réflexe','Impulso reflejo','Impulso riflesso'),
'summon':('Drone Deployment','Begleiterprojektion','Déploiement de compagnon','Despliegue de compañero','Proiezione del compagno'),
'burst':('Chroma Impact','Chroma-Impuls','Impact chromatique','Impacto cromático','Impatto cromatico'),
'surge':('Kinetic Rhythm','Kinetischer Rhythmus','Rythme cinétique','Ritmo cinético','Ritmo cinetico'),
'momentum':('Neural Overclock','Neuronale Übertaktung','Surcadence neuronale','Sobrecadencia neural','Sovralimentazione neurale'),
'uncanny':('System Disruption','Systemstörung','Perturbation système','Perturbación de sistema','Disturbo sistema'),
'joke':('Abstract Static','Abstraktes Rauschen','Parasite abstrait','Estática abstracta','Statica astratta'),
'final':('Beyond the Flesh','Jenseits des Fleisches','Au-delà de la chair','Más allá de la carne','Oltre la carne'),
'final_area':('Neon Horizon','Neonhorizont','Horizon néon','Horizonte neón','Orizzonte neon'),
'final_heal':('Collective Renewal','Kollektive Erneuerung','Renouvellement collectif','Renovación colectiva','Rinnovamento collettivo'),
'final_protect':('Lasting Sanctuary','Dauerhafte Zuflucht','Sanctuaire durable','Santuario duradero','Santuario duraturo'),
'final_support':('Shared Future','Gemeinsame Zukunft','Avenir partagé','Futuro compartido','Futuro condiviso')}
OPEN={'damage':['shot','precision','control','guard'],'controller':['shot','control','links','technical'],'healer':['shot','heal','protect','cleanse'],'support':['shot','rally','social','protect'],'tank':['shot','guard','protect','counter'],'summoner':['shot','summon','guard','technical']}
PATHS={'damage':['passive','reserve','area','dispel','burst','reaction','mimic','form','extra','drain','momentum','surge','final','final_area'],'controller':['respassive','reserve','uncanny','dispel','area','focuspassive','mimic','form','drain','item','joke','burst','final_area','final_support'],'healer':['passive','reserve','teamheal','repair','cool','reaction','feed','form','restore','item','teamguard','technical','final_heal','final_protect'],'support':['focuspassive','reserve','teamheal','feed','cool','passive','mimic','form','links','item','teamguard','technical','final_heal','final_support'],'tank':['reaction','reserve','teamguard','dispel','repair','passive','form','extra','drain','guard','teamheal','burst','final_protect','final_area'],'summoner':['respassive','reserve','feed','dispel','uncanny','reaction','mimic','form','drain','links','restore','burst','final_area','final_support']}
SUMMON_MAP={'drone_commander':'neon_support_drone','virtual_duelist':'neon_decoy','field_medic':'neon_medical_drone','security_specialist':'neon_shield_drone','drone_engineer':'neon_repair_drone','synthetic_controller':'neon_projection','digital_analyst':'neon_recon_drone'}
SIGNATURES=[
('Measured Strike','Bedachter Impuls','Frappe mesurée','Impulso medido','Impulso misurato'),
('Street Resolve','Straßenentschlossenheit','Résolution de rue','Resolución urbana','Risolutezza urbana'),
('Corporate Bulwark','Konzernbollwerk','Rempart corporatif','Baluarte corporativo','Baluardo corporativo'),
('Chrome Strike','Chromimpuls','Frappe chromée','Impacto cromado','Impatto cromato'),
('Optical Enhancement','Optische Verbesserung','Amélioration optique','Mejora óptica','Miglioramento ottico'),
('Protective Circle','Schutzkreis','Cercle protecteur','Círculo protector','Cerchio protettivo'),
('Shield Companion','Schutzgefährte','Compagnon protecteur','Compañero protector','Compagno protettivo'),
('Drone Coordination','Begleiterkoordination','Coordination compagnon','Coordinación compañero','Coordinazione compagno'),
('Neural Overclock','Neuronale Übertaktung','Surcadence neuronale','Sobrecadencia neural','Sovralimentazione neurale'),
('Phantom Protocol','Phantomprotokoll','Protocole fantôme','Protocolo fantasma','Protocollo fantasma'),
('Conceptual Analysis','Konzeptanalyse','Analyse conceptuelle','Análisis conceptual','Analisi concettuale'),
('Integrity Ward','Integritätsschutz','Garde d’intégrité','Protección de integridad','Difesa integrità'),
('Abstract Insight','Abstrakte Einsicht','Intuition abstraite','Perspectiva abstracta','Intuizione astratta'),
('Holographic Decoy','Holografische Attrappe','Leurre holographique','Señuelo holográfico','Esca olografica'),
('Synthetic Coordination','Synthkoordination','Coordination synthétique','Coordinación sintética','Coordinazione sintetica'),
('System Disruption','Systemstörung','Perturbation système','Perturbación de sistema','Disturbo sistema'),
('Synthetic Repair','Synthreparatur','Réparation synthétique','Reparación sintética','Riparazione sintetica'),
('Thermal Venting','Thermische Entlastung','Ventilation thermique','Ventilación térmica','Ventilazione termica'),
('Adaptive Metabolism','Adaptiver Stoffwechsel','Métabolisme adaptatif','Metabolismo adaptativo','Metabolismo adattivo'),
('Biological Recovery','Biologische Erholung','Récupération biologique','Recuperación biológica','Recupero biologico'),
('Restorative Components','Regenerative Komponenten','Composants réparateurs','Componentes restauradores','Componenti riparatori'),
('Emergency Reboot','Notneustart','Redémarrage d’urgence','Reinicio de emergencia','Riavvio di emergenza'),
('Neural Synchronization','Neuronale Synchronisation','Synchronisation neurale','Sincronización neural','Sincronizzazione neurale'),
('Energy Redistribution','Energieumverteilung','Redistribution énergétique','Redistribución energética','Redistribuzione energetica'),
('Mutual Accord','Gegenseitige Einigung','Accord mutuel','Acuerdo mutuo','Accordo reciproco'),
('Trusted Exchange','Vertrauter Austausch','Échange de confiance','Intercambio de confianza','Scambio fidato'),
('Independent Momentum','Unabhängige Dynamik','Élan indépendant','Impulso independiente','Slancio indipendente'),
('Unclouded Perspective','Ungetrübte Perspektive','Perspective claire','Perspectiva clara','Prospettiva chiara'),
('Adaptive Recovery','Adaptive Erholung','Récupération adaptative','Recuperación adaptativa','Recupero adattativo'),
('Shared Consciousness','Geteiltes Bewusstsein','Conscience partagée','Conciencia compartida','Coscienza condivisa')]
def d(op,power,**kw):return dict(op=op,power=power,**kw)
def st(s,duration=2,chance=.7,**kw):return dict(op='status',status=s,duration=duration,chance=chance,**kw)
NS={x['id']:x['name'] for x in status}
skills=[];seen=set()
levels=[(1,1)]*4+[(1,5),(1,8),(1,10),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)]
for i,(cid,role,typ,res,*hook) in enumerate(C):
 plan=OPEN[role]+PATHS[role]
 if cid in ('virtual_duelist','field_medic','security_specialist','synthetic_controller','digital_analyst'):plan[8]='summon'
 if cid in ('neural_operative','synthetic_controller','signal_disruptor'):plan[15]='momentum'
 tech=cid in technical
 for j,code in enumerate(plan,1):
  labels=SIGNATURES[i] if j==3 else LEX[code]
  names=list(labels) if j==3 and labels[0] not in seen else [f'{hook[k]} · {labels[k]}' for k in range(5)]
  if names[0] in seen:names=[n+' '+str(j) for n in names]
  name=tr(*names);seen.add(name)
  factor=.97+((i*18+j)/540)*.06;p=lambda x:round(x*factor,5)
  h=lambda power,**kw:d('damage',p(power),type=typ,**kw)
  neg=['system_glitch','signal_disrupted','neural_fatigue','power_drain','thermal_stress','exposed','weakened','marked','electrified'][i%9]
  pos=['focused','coordinated','system_optimized','warded','inspired','protected','synthetic_repair','energy_surge','reinforced'][i%9]
  cat,target,ap,cd='direct','enemy',2,1
  costs={res:1};ef=[];enc=None;op=None;kind='active';tags=[typ,cid]
  if code=='shot':ef=[h(1.12 if role in ('damage','tank') else 1.03),st(neg,1,.48)]
  elif code=='precision':ef=[h(1.25,crit_bonus=.08),st('marked',1,.50)];costs={'focus':1}
  elif code=='control':cat='control';cd=2;ef=[h(.62 if role=='controller' else .75),st(neg,2,.75),d('drain_ap',1)]
  elif code=='area':cat,target,ap,cd='area','all_enemies',3,2;costs={res:2};ef=[h(.64),st(neg,1,.55)]
  elif code=='heal':cat,target='support','ally';ef=[d('heal',p(.20)),st(pos,1,1)]
  elif code=='teamheal':cat,target,ap,cd='support','all_allies',3,3;costs={res:2};ef=[d('heal',p(.092)),st('regenerating',2,1)]
  elif code=='protect':cat,target,cd='support','ally',2;ef=[d('shield',p(.165)),st(pos,2,1)]
  elif code=='guard':cat,target,cd='buff','self',2;ef=[d('shield',p(.19)),st('guarded',2,1)]
  elif code=='teamguard':cat,target,ap,cd='support','all_allies',3,3;costs={res:2};ef=[d('shield',p(.085)),st('shielded',1,1)]
  elif code=='rally':cat,target,cd='buff','all_allies',2;ef=[st('inspired',2,1),st(pos,1,1),d('shield',p(.045))];op={'team_influence_delta':1}
  elif code=='cleanse':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('cleanse',2),d('heal',p(.08)),st('warded',1,1)]
  elif code=='repair':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('resource',2,resource='neural_headroom'),d('resource',1,resource='heat_headroom'),d('heal',p(.10))];enc={'individual_delta':8,'stability_delta':3}
  elif code=='dispel':cat,cd='control',2;ef=[h(.77),d('dispel',1),st(neg,1,.55)]
  elif code=='drain':cat,cd='debuff',2;ef=[h(.78),d('drain_resource',2,resource='digital_integrity'),d('drain_resource',1,resource='neural_headroom')];enc={'individual_delta':4}
  elif code=='feed':cat,target,ap,cd='support','ally',1,2;costs={'focus':1};ef=[d('resource',2,resource='focus'),d('resource',1,resource='neural_headroom'),d('shield',p(.04))]
  elif code=='technical':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('shield',p(.11)),st('coordinated',2,1)];op={'objective_progress':{'technical':1+i%2},'team_intel_delta':1}
  elif code=='links':cat,target,cd='support','self',2;costs={'focus':1};ef=[st('focused',2,1),d('shield',p(.05))];op={'objective_progress':{'links':1+i%2},'team_intel_delta':1}
  elif code=='social':cat,target,cd='support','ally',2;ef=[d('heal',p(.075)),st('inspired',2,1)];op={'team_influence_delta':2,'negotiation_power':2}
  elif code=='item':cat,target,cd='support','self',2;costs={'focus':1};ef=[d('shield',p(.08)),st('warded',2,1)];op={'objective_progress':{'item':1+i%2},'team_intel_delta':1}
  elif code=='reserve':
   cat,target,ap,cd='buff','self',1,3;costs={};ef=[d('resource',2,resource='neural_headroom'),d('resource',2,resource='heat_headroom' if tech else res),d('shield',p(.045))]
  elif code=='cool':
   cat,target,ap,cd='support','all_allies',2,4;costs={res:2};ef=[d('heal',p(.055)),d('resource',2,resource='heat_headroom'),d('resource',1,resource='focus')];enc={'activate':'cooling_interval','stability_delta':5}
  elif code=='restore':
   cat,target,ap,cd='support','all_allies',3,4;costs={res:2};ef=[d('resource',2,resource='digital_integrity'),d('resource',1,resource='neural_headroom'),d('shield',p(.055))];enc={'activate':'integrity_field','individual_delta':12,'stability_delta':8}
  elif code in ('passive','respassive','focuspassive','reaction'):
   cat,target,ap,cd,costs='passive','self',0,0,{};kind='reaction' if code=='reaction' else 'passive'
   if code=='reaction':ef=[d('survive',p(.13)),d('passive_mod',p(.025),stat='defense')]
   elif code=='respassive':ef=[d('passive_mod',p(.065),stat='status_resistance',resource_condition={'resource':'neural_headroom','min':7}),d('passive_type',p(.045),type=typ)]
   elif code=='focuspassive':ef=[d('passive_mod',p(.06),stat='status_accuracy',resource_condition={'resource':'focus','min':7}),d('passive_mod',p(.035),stat='initiative')]
   else:ef=[d('passive_mod',p(.04),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),d('passive_type',p(.052),type=typ)]
  elif code=='counter':cat,target,cd='buff','self',2;ef=[st('counterattack',2,1),d('shield',p(.10))]
  elif code=='mimic':cat,ap,cd='control',2,4;costs={'neural_headroom':2};ef=[dict(op='mimic',duration=2,power=1),h(.45)]
  elif code=='form':cat,target,cd='buff','self',4;costs={'neural_headroom':2};ef=[dict(op='shapeshift',form='phantom_form' if tech else 'alternate_form',duration=2,power=1,to='self'),d('shield',p(.07))]
  elif code=='extra':cat,target,ap,cd='buff','self',3,4;costs={res:3};ef=[d('extra_action',1,to='self'),st(pos,1,1),d('shield',p(.025))]
  elif code=='summon':cat,target,ap,cd='support','self',3,4;costs={res:3};ef=[dict(op='summon',summon=SUMMON_MAP[cid],power=1),d('shield',p(.04))]
  elif code=='burst':ap,cd=3,3;costs={res:3};ef=[h(1.46,execute=.11),st(neg,2,.7)]
  elif code=='surge':cat,target,ap,cd='area','all_enemies',3,3;costs={res:2};ef=[h(.73),st('slowed',1,.7),st('energy_surge',1,1,to='self')]
  elif code=='momentum':
   cat,target,cd='buff','self',3
   costs={'focus':1,'neural_headroom':2};ef=[st('energy_surge',2,1),d('shield',p(.04))]
   if tech:costs.update({'power_supply':2,'heat_headroom':3});ef.append(st('overclocked',2,1));tags.append('neon_overclock')
   else:ef.append(st('haste',2,1))
  elif code=='uncanny':
   cat,cd='control',3;costs={'neural_headroom':2};ef=[h(.68),st('system_glitch',2,.76),d('drain_resource',1,resource='digital_integrity')];enc={'activate':'ghost_layer','stability_delta':-4} if tech else {'counter':'ghost_layer','individual_delta':8}
  elif code=='joke':cat,target,cd='control','all_enemies',3;ap=3;costs={res:2};ef=[h(.42),st('neural_fatigue',2,.78)]
  elif code.startswith('final'):
   kind='ultimate';ap=4;cd=4;costs={res:4};costs['neural_headroom']=max(costs.get('neural_headroom',0),3)
   if tech:costs['heat_headroom']=3;costs['power_supply']=max(costs.get('power_supply',0),2)
   if code=='final':ef=[h(1.64,execute=.15),st(neg,2,.72)]
   elif code=='final_area':cat,target='area','all_enemies';ef=[h(.88),d('damage',p(.16),type='energy'),st(neg,2,.58)]
   elif code=='final_heal':cat,target='support','all_allies';ef=[d('heal',p(.15)),d('cleanse',1),st('regenerating',2,1)];enc={'individual_delta':12,'stability_delta':8}
   elif code=='final_protect':cat,target='support','all_allies';ef=[d('shield',p(.14)),st('shielded',2,1),d('resource',1,resource='neural_headroom')]
   elif code=='final_support':cat,target='support','all_allies';ef=[d('heal',p(.08)),d('shield',p(.10)),st('coordinated',2,1)];op={'team_influence_delta':2}
  else:raise ValueError(code)
  # A bespoke real signature for each profession, in accessible early kits.
  if j==3:
   cat,target,ap,cd='support','ally',2,2;enc=None;op=None;costs={res:1}
   if cid=='street_samurai':cat,target='direct','enemy';ef=[h(.96),st('focused',2,1,to='self'),st('marked',1,.65)]
   elif cid=='urban_mercenary':cat,target='buff','self';ef=[d('cleanse',1),st('guarded',2,1),d('resource',2,resource='stamina')]
   elif cid=='corporate_enforcer':cat,target='support','all_allies';ap=3;ef=[d('shield',p(.075)),st('reinforced',1,1)]
   elif cid=='chrome_brawler':cat,target='direct','enemy';costs={'power_supply':2,'heat_headroom':2};ef=[h(1.14),st('exposed',1,.75),d('shield',p(.04),to='self')]
   elif cid=='tactical_marksman':cat,target='buff','self';ef=[st('focused',2,1),st('system_optimized',2,1),d('resource',1,resource='focus')]
   elif cid=='security_specialist':ef=[d('shield',p(.16)),st('shielded',1,1),st('warded',1,1)]
   elif cid=='bodyguard':ef=[d('shield',p(.13)),st('guarded',2,1),d('cleanse',1)]
   elif cid=='drone_commander':cat,target='buff','all_allies';ef=[st('coordinated',2,1),d('resource',1,resource='power_supply')]
   elif cid=='neural_operative':cat,target='buff','self';costs={'power_supply':1,'heat_headroom':3,'neural_headroom':2};ef=[st('overclocked',2,1),st('energy_surge',1,1)];tags.append('neon_overclock')
   elif cid=='signal_hacker':cat,target='buff','self';ef=[st('hidden',2,1),d('resource',2,resource='digital_integrity'),d('shield',p(.045))]
   elif cid=='digital_analyst':cat,target='buff','all_allies';ef=[st('system_optimized',1,1),d('resource',1,resource='focus')];op={'team_intel_delta':2}
   elif cid=='network_guardian':ef=[d('shield',p(.14)),d('resource',2,resource='digital_integrity'),st('high_integrity',2,1)]
   elif cid=='cyber_intelligence_specialist':cat,target='control','enemy';ef=[h(.7),st('signal_disrupted',2,.8),d('dispel',1)]
   elif cid=='virtual_duelist':cat,target='buff','self';ef=[st('phantom_decoy',2,1),d('shield',p(.10)),st('haste',1,1)]
   elif cid=='synthetic_controller':cat,target='control','enemy';ef=[h(.73),st('system_glitch',2,.75),d('drain_resource',1,resource='neural_headroom')]
   elif cid=='signal_disruptor':cat,target='control','enemy';ef=[h(.65),st('temporarily_disabled',1,.7),d('drain_resource',2,resource='digital_integrity')];cd=3
   elif cid=='cybernetic_surgeon':ef=[d('heal',p(.17)),st('synthetic_repair',2,1),d('resource',1,resource='power_supply')]
   elif cid=='implant_engineer':cat,target='support','all_allies';ap=3;ef=[d('resource',2,resource='heat_headroom'),d('resource',1,resource='power_supply'),d('shield',p(.04))]
   elif cid=='biotechnician':ef=[d('heal',p(.12)),st('bioadapted',2,1),d('resource',1,resource='adaptation')]
   elif cid=='field_medic':cat,target,ap='support','all_allies',3;ef=[d('heal',p(.08)),d('cleanse',1),st('regenerating',1,1)]
   elif cid=='robotics_engineer':ef=[d('heal',p(.14)),st('reinforced',2,1),d('resource',1,resource='power_supply')]
   elif cid=='systems_technician':ef=[d('cleanse',2),st('rebooting',2,1),d('resource',1,resource='digital_integrity')]
   elif cid=='augmentation_specialist':cat,target='buff','all_allies';ef=[st('coordinated',2,1),d('resource',1,resource='neural_headroom')]
   elif cid=='drone_engineer':ef=[d('transfer_resource',2,resource='power_supply',direction='give'),d('shield',p(.09)),st('system_optimized',1,1)]
   elif cid=='corporate_negotiator':ef=[d('heal',p(.08)),st('inspired',2,1),d('resource',1,resource='focus')];op={'team_influence_delta':2,'negotiation_power':2}
   elif cid=='information_broker':ef=[d('shield',p(.10)),d('resource',2,resource='focus')];op={'team_intel_delta':2,'objective_progress':{'links':1}}
   elif cid=='urban_nomad':cat,target='direct','enemy';ef=[h(.91),st('haste',2,1,to='self'),d('resource',1,resource='stamina',to='self')]
   elif cid=='underground_journalist':cat,target='control','enemy';ef=[h(.68),d('dispel',1),st('weakened',2,.65)];op={'team_intel_delta':1}
   elif cid=='bioadaptation_specialist':ef=[d('heal',p(.13)),st('bioadapted',2,1),d('cleanse',1)]
   elif cid=='synthetic_philosopher':cat,target='buff','all_allies';ef=[st('warded',2,1),d('resource',1,resource='focus'),d('shield',p(.035))]
  # Ensure every authored effect family is reachable in ordinary combat.
  extra={('neural_operative',9):('stunned',1,.42),('signal_hacker',8):('silenced',1,.52),('urban_mercenary',2):('bleeding',2,.50),('augmentation_specialist',1):('poisoned',2,.48),('chrome_brawler',7):('burning',1,.55),('security_specialist',12):('temporary_immunity',1,1.),('corporate_enforcer',2):('fortified',2,1.),('bodyguard',13):('disarmed',1,.48),('virtual_duelist',8):('phantom_decoy',2,1.),('field_medic',2):('bioadapted',2,1.),('systems_technician',9):('rebooting',2,1.),('synthetic_controller',2):('electrified',1,.52)}
  if (cid,j) in extra:
   sid,dur,ch=extra[(cid,j)];positive=next(x['kind']=='positive' for x in status if x['id']==sid)
   hostile=target in ('enemy','all_enemies')
   if (positive or hostile) and cat!='passive':
    ef.append(st(sid,dur,ch,**({'to':'self'} if positive and hostile else {})))
    if sid in ('stunned','silenced'):cd=max(cd,3)
  # Specialized recovery is more efficient on compatible fictional bodies,
  # but retains baseline healing on every target (no absolute exclusion).
  if cid in ('cybernetic_surgeon','robotics_engineer','systems_technician','biotechnician','field_medic','bioadaptation_specialist'):
   compatible=['androids','cyborgs','full_conversion_cyborgs','transferred_minds','autonomous_machines','synthetic_organisms'] if cid in ('cybernetic_surgeon','robotics_engineer','systems_technician') else ['humans','lightly_augmented_humans','bioengineered_humans','clones','synthetic_organisms']
   for e in ef:
    if e['op']=='heal':e['body_bonus']={'forms':compatible,'power':.15}
  if j>=11 and cat!='passive':
   tags.append('neon_complex');costs.setdefault('neural_headroom',1)
   if tech and (cat in ('direct','area','control','debuff') or kind=='ultimate'):costs.setdefault('heat_headroom',1)
  if code=='momentum' and tech:tags.append('neon_overclock')
  rank,level=levels[j-1]
  cp=j in (1,2) and not enc and not op and cat!='passive' and all(e['op'] in ('damage','status','heal','shield','cleanse','dispel') for e in ef)
  desc=[];trans={l:[] for l in LANGS}
  for e in ef:
   opid=e['op'];value=e.get('power',0)
   if opid=='status':
    title=NS[e['status']];v=[f'{title} ({e["duration"]} rounds, {round(e["chance"]*100)}%)']+[f'{L[l].get(title,title)} ({e["duration"]} {r}, {round(e["chance"]*100)}%)' for l,r in zip(LANGS,('Runden','tours','rondas','turni'))]
   else:
    labs={'damage':('Damage','Schaden','Dégâts','Daño','Danno'),'heal':('Healing','Heilung','Soins','Curación','Cura'),'shield':('Shield','Schild','Bouclier','Escudo','Scudo'),'passive_mod':('Passive modifier','Passiver Modifikator','Modificateur passif','Modificador pasivo','Modificatore passivo'),'passive_type':('Passive damage bonus','Passiver Schadensbonus','Bonus dégâts passif','Bono de daño pasivo','Bonus danni passivo'),'survive':('Survive once','Einmal überleben','Survivre une fois','Sobrevivir una vez','Sopravvivere una volta'),'resource':('Restore','Wiederherstellen','Restaurer','Restaurar','Ripristinare'),'drain_resource':('Drain','Entziehen','Drainer','Drenar','Drenare'),'transfer_resource':('Transfer','Übertragen','Transférer','Transferir','Trasferire'),'drain_ap':('Action points removed','Aktionspunkte entzogen','Points d’action retirés','Puntos de acción retirados','Punti azione rimossi'),'cleanse':('Remove negative effects','Negative Effekte entfernen','Dissiper effets négatifs','Eliminar efectos negativos','Rimuovere effetti negativi'),'dispel':('Remove positive effects','Positive Effekte entfernen','Dissiper effets positifs','Eliminar efectos positivos','Rimuovere effetti positivi'),'summon':('Temporary companion','Temporärer Begleiter','Compagnon temporaire','Compañero temporal','Compagno temporaneo'),'mimic':('Bounded echo','Begrenztes Echo','Écho limité','Eco limitado','Eco limitato'),'shapeshift':('Temporary projection','Temporäre Projektion','Projection temporaire','Proyección temporal','Proiezione temporanea'),'extra_action':('One bounded extra action','Eine begrenzte Zusatzaktion','Une action supplémentaire limitée','Una acción adicional limitada','Un’azione extra limitata')}[opid]
    val=f'{value:.2f}×' if opid=='damage' else f'{value*100:.1f}%' if opid in ('heal','shield','passive_mod','passive_type','survive') else str(e.get('duration',2) if opid in ('summon','mimic','shapeshift') else value)
    v=[f'{lab}: {val} '+(R.get(e.get('resource')) or str(e.get('stat',e.get('type','')))) for lab in labs]
   if e.get('body_bonus'):
    forms=', '.join(e['body_bonus']['forms']);v[0]+=' · +15% for '+forms
    for k,l in enumerate(LANGS):v[k+1]+=' · +15% '+forms
   desc.append(v[0]);[trans[l].append(v[k+1]) for k,l in enumerate(LANGS)]
  if enc:desc.append('Zone effects: '+str(enc));[trans[l].append('Zone: '+str(enc)) for l in LANGS]
  if op:desc.append('Objective support: '+str(op));[trans[l].append('Objective: '+str(op)) for l in LANGS]
  description=tr(name+': '+'; '.join(desc),*[names[k+1]+': '+'; '.join(trans[l]) for k,l in enumerate(LANGS)])
  a=dict(id=f'neon_{cid}_{j}',name=name,description=description,category=cat,target=target,rank=rank,level=level,ap=ap,cooldown=cd,max_level=5,accuracy=.94 if target in ('enemy','all_enemies') else 1.,critical=target in ('enemy','all_enemies'),effects=ef,tags=list(dict.fromkeys(tags)),weight=1.6 if j<=4 else 1.,icon=cat,animation='summon' if code=='summon' else 'healing' if any(e['op']=='heal' for e in ef) else 'barrier' if target not in ('enemy','all_enemies') else typ,icon_prompt=icon(name),classes=[cid],ability_type=kind)
  if costs:a['resource_costs']=costs
  if cp:a['copyable']=True
  if enc:a['encounter_effect']=enc
  if op:a['operation_effect']=op
  if j==15 and (OUT/'groupings.json').exists():
   config=json.loads((OUT/'groupings.json').read_text());members=next(row['members'] for row in config if row['id']=='affiliation')
   eligible=[x['id'] for x in members if cid in x.get('classes',[])]
   if len(eligible)>1:a['groups']={'affiliation':[eligible[0]]}
  skills.append(a)
assert len(skills)==540 and len({a['id'] for a in skills})==540 and len({a['name'] for a in skills})==540
def signature(a):return json.dumps({k:a.get(k) for k in ('target','effects','resource_costs','encounter_effect','operation_effect')},sort_keys=True)

assert len({signature(a) for a in skills})==540
save('abilities',skills)
# Explicit branching class and affiliation talent trees.
points=json.loads((ROOT/'modules/carnival_of_shadows/content/talents.json').read_text())['points']
trees=[]
def effect(stat,amount,mode='relative'):return dict(stat=stat,label=stat.replace('_',' ').replace(':',': ').title(),mode=mode,amount=amount)
def node(id,name,x,y,cap,cost,level,rank,requires,effects,**kwargs):return dict(id=id,name=name,description='A bounded fictional specialization.',position=dict(x=x,y=y),cap=cap,cost=cost,level=level,rank=rank,requires=[dict(id=k,ranks=v) for k,v in requires],effects=effects,icon_prompt=icon(name),**kwargs)
paths_by_role={'damage':('attack','crit','initiative','defense'),'controller':('status_accuracy','accuracy','initiative','status_resistance'),'healer':('healing_power','shield_power','initiative','status_resistance'),'support':('healing_power','status_accuracy','initiative','shield_power'),'tank':('defense','shield_power','attack','status_resistance'),'summoner':('attack','initiative','evasion','shield_power')}
for i,(cid,role,typ,res,*hook) in enumerate(C):
 tid='neon_tree_'+cid;root=tid+'_root';title=hook[0]+' Specialization'
 tr(title,*[hook[k]+' – '+lab for k,lab in zip(range(1,5),('Spezialisierung','spécialisation','especialización','specializzazione'))])
 nodes=[node(root,title+' Foundation',475,45,2,1,1,1,[],[effect('initiative',.009)])]
 for j,stat in enumerate(paths_by_role[role]):
  pid=f'{tid}_path{j}';n=hook[0]+' · '+['Precision','Resilience','Adaptability','Coordination'][j]
  nodes.append(node(pid,n,120+j*240,210,3,1,8,1,[(root,1)],[effect(stat,.012 if stat not in ('attack','defense') else .017)]))
  nodes.append(node(pid+'_mastery',n+' Mastery',120+j*240,400,1,2,27,2,[(pid,2)],[effect(stat,.026),effect('resource_start:'+res,1,'add')],exclusive_group=tid+'_exclusive'))
 trees.append(dict(id=tid,name=title,description='Select one advanced discipline. Every class has four branching paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=icon(title),background_prompt='Dark original futuristic neon geometric texture, no lettering.'))
NETWORKS=['megacorporations','street_syndicates','ghost_network','chrome_legion','organic_resistance','synthetic_collective','black_market_federation','neon_nomads','biotech_consortium','corporate_security','underground_clinics','digital_ascendants']
network_stats=['status_accuracy','evasion','status_resistance','attack','healing_power','initiative','crit','accuracy','healing_power','defense','shield_power','status_accuracy']
for nid,stat in zip(NETWORKS,network_stats):
 title=nid.replace('_',' ').title()+' Discipline';tid='neon_affiliation_'+nid;root=tid+'_root'
 trees.append(dict(id=tid,name=title,description='A shared affiliation discipline.',classes=[],groups={'affiliation':[nid]},cap=3,nodes=[node(root,title,320,45,2,1,1,1,[],[effect(stat,.009,'add')]),node(tid+'_reserve',title+' Reserve',320,240,1,2,20,2,[(root,2)],[effect('resource_max:focus',1,'add')])],icon_prompt=icon(title),background_prompt='Dark original neon geometric lines.'))
save('talents',dict(format='graph',enabled=True,points=points,trees=trees))
save('synergies',[dict(id='neon_synergy_'+nid,name=nid.replace('_',' ').title()+' Coordination',description='Two compatible members of this affiliation gain a bounded team advantage.',groups=[],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,group_conditions={'affiliation':{'members':{nid:2}}},effects=[dict(type='stat',stat='healing' if stat=='healing_power' else 'defense' if stat=='shield_power' else stat,power=.022)]) for nid,stat in zip(NETWORKS,network_stats)])
tr('Zone Stability','Zonenstabilität','Stabilité de zone','Estabilidad de zona','Stabilità della zona')
tr('Remaining thermal capacity: lower means hotter; 0 means maximum Heat. Cooling restores headroom.','Verbleibende thermische Kapazität: weniger bedeutet mehr Hitze; 0 bedeutet maximale Hitze. Kühlung stellt Reserve wieder her.','Capacité thermique restante : moins signifie plus chaud ; 0 signifie chaleur maximale. Le refroidissement rétablit la marge.','Capacidad térmica restante: menos significa más calor; 0 significa calor máximo. Enfriar restaura margen.','Capacità termica residua: meno significa più caldo; 0 indica calore massimo. Il raffreddamento ripristina margine.')
tr('Remaining neural capacity: lower means higher Neural Load; 0 means maximum load. Focused recovery restores capacity.','Verbleibende neuronale Kapazität: weniger bedeutet höhere Belastung; 0 bedeutet maximale Last. Erholung stellt Kapazität wieder her.','Capacité neurale restante : moins signifie une charge plus élevée ; 0 signifie charge maximale. Le repos restaure la capacité.','Capacidad neural restante: menos significa más carga; 0 significa carga máxima. El descanso restaura capacidad.','Capacità neurale residua: meno significa carico maggiore; 0 indica carico massimo. Il recupero ripristina capacità.')
(ROOT/'scripts/neon-combat-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print('Authored',len(skills),'abilities,',len(status),'statuses,',len(trees),'talent trees,',len(layers),'zone scenes,',len(summons),'temporary companions.')
