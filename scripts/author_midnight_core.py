#!/usr/bin/env python3
"""Original alternate 1960s–1970s fictional thriller game data.
All combat, information, negotiation and gadget behavior uses abstract RPG values.
No realistic surveillance, access, sabotage, deception or weapon techniques."""
import copy,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/midnight-society'; OLD=ROOT/'modules/dead-mans-frontier'
def orig(k): return json.loads((OLD/k).read_text())
def save(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def title(s):return s.replace('_',' ').title()
de={};fr={};es={};it={}
def tr(e,g=None,f=None,s=None,i=None):
 de[e]=g or e;fr[e]=f or e;es[e]=s or e;it[e]=i or e;return e
palette=['#c8af86','#a3766d','#86aeb2','#a68d98','#909bb2','#b3afb3','#9ebda3','#b8949a','#d7c3a2','#858c95','#bec8c6','#a18e85']
C=[
('Field Agent','Feldagent','damage','support','tactical physical','dexterity agility perception','Adaptable specialist coordinating diverse abstract challenges','tailored dark wool travel suit and simple vintage accessory'),
('Infiltrator','Infiltrator','damage','controller','tactical disruptive','agility dexterity perception','Reduces fictional attention and uses game-state mobility','unmarked period evening clothes in charcoal, understated silhouette'),
('Counterintelligence Officer','Gegenaufklärungsoffizier','controller','support','technical disruptive','intelligence perception discipline','Reveals predefined opposing bonuses and counters abstract effects','neat muted wool suit and unmarked archival folder'),
('Intelligence Analyst','Nachrichtenanalyst','support','controller','technical pressure','intelligence perception willpower','Builds Intel and supports allies using known game facts','classic 1970s glasses and patterned tie'),
('Cryptographer','Kryptograf','controller','support','technical disruptive','intelligence discipline perception','Connects abstract information markers; not actual codebreaking','period scholarly suit, non-readable abstract paper motifs'),
('Diplomat','Diplomat','support','healer','social pressure','charisma intelligence discipline','Uses Influence and supports alternative objectives','elegant period formal attire with subtle personal accessories'),
('Negotiator','Verhandlungsführer','controller','support','social pressure','charisma willpower perception','Uses fictional persuasion points and de-escalation','well-kept retro formal jacket, calm expression'),
('Gadgeteer','Gadgetentwickler','controller','damage','technical tactical','intelligence dexterity perception','Uses original imaginary gadget effects as numerical game bonuses','tweed jacket and compact closed retro device with no technical detail'),
('Engineer','Ingenieur','tank','support','technical impact','intelligence discipline endurance','Restores abstract protective effects and gadget charges','vintage technical work jacket with brass-tone details, no diagrams'),
('Scientist','Wissenschaftler','support','controller','technical disruptive','intelligence willpower perception','Provides research-themed support and bounded progress markers','classic laboratory coat over period clothes, opaque notebook'),
('Investigator','Ermittler','controller','damage','pressure precision','perception intelligence dexterity','Reveals evidence markers and removes opposing advantages','classic trench-style coat adapted to personal taste'),
('Marksman','Präzisionsagent','damage','controller','precision tactical','perception dexterity discipline','High accuracy abstract attacks and target markers','period-appropriate charcoal field coat, no identifiable weapon'),
('Bodyguard','Leibwächter','tank','support','impact physical','vitality endurance discipline','Protects designated allies and maintains reserves','well-tailored muted formal suit'),
('Close Combat Specialist','Nahkampfspezialist','damage','tank','physical impact','strength agility endurance','Direct abstract attack and defense bonuses','plain dark period training outfit'),
('Driver','Fahrerspezialist','support','damage','tactical impact','agility perception endurance','Vehicle and expedition affinity with supportive mobility','period leather jacket or tailored motoring coat'),
('Pilot','Pilot','support','controller','tactical technical','perception agility discipline','Transportation, bounded exploration and initiative support','original vintage flight jacket with fictional insignia'),
('Medical Officer','Sanitätsoffizier','healer','support','physical pressure','intelligence willpower dexterity','Restores health and removes temporary effects','period clinical coat and simple closed medical satchel'),
('Surveillance Specialist','Aufklärungsspezialist','controller','support','technical precision','perception intelligence discipline','Reveals game-defined data, without real monitoring methods','period raincoat and unmarked closed analog accessory'),
('Communications Officer','Kommunikationsoffizier','support','healer','technical social','intelligence charisma discipline','Transfers finite game resources and supports group coordination','1970s office attire and generic radio-office backdrop'),
('Master of Disguise','Meister der Deckidentität','controller','support','social disruptive','charisma agility perception','Changes authorized fictional cover bonuses and outfit variants','elegant understated vintage clothes, distinct natural features'),
('Saboteur','Störungsspezialist','controller','damage','disruptive technical','intelligence dexterity agility','Interrupts fictional status and gadget effects; no practical methods','unmarked retro work jacket, no technical instructions or tools'),
('Security Specialist','Sicherheitsspezialist','tank','support','impact tactical','endurance discipline perception','Defensive support and finite contingency bonuses','muted navy period uniform with invented emblem'),
('Double Agent','Doppelagent','controller','support','social disruptive','charisma intelligence perception','Tactical attention and narrative loyalty choices without forced loss','subtle retro formal wear with individual details'),
('Informant','Informant','support','controller','pressure social','charisma perception intelligence','Earns bounded Intel and provides information markers','classic period café attire'),
('Strategist','Stratege','support','controller','pressure tactical','intelligence discipline perception','Coordinates initiative and team readiness','tailored office suit with a simple unmarked folder'),
('Handler','Führungsoffizier','support','healer','social tactical','charisma willpower discipline','Manages team support, network assignments and reserves','formal period dark jacket, composed posture'),
('Forger','Identitätsspezialist','controller','support','social technical','dexterity intelligence perception','Uses fictional identity and abstract document bonuses only','vintage studio jacket, closed decorative portfolio'),
('Socialite','Salonfigur','support','controller','social pressure','charisma agility perception','Generates Influence in fictional social encounters','elegant evening attire inspired by vintage editorial fashion'),
('Art Specialist','Kunstspezialist','support','controller','pressure technical','intelligence perception charisma','Recognizes authored item markers and supports archival objectives','period gallery attire with tasteful accessories'),
('Quartermaster','Quartiermeister','tank','support','technical impact','discipline intelligence endurance','Protects equipment and distributes finite supplies','classic organized workshop coat and closed satchel')]
CIDS=[slug(c[0]) for c in C]
F=[
('meridian_bureau','The Meridian Bureau','Das Meridianbüro','An international intelligence service whose members dispute how transparent their work should be.','abstract brass compass and deep blue circle','status_accuracy'),
('directorate_ash','Directorate Ash','Direktorat Ash','A reserved organization pursuing long-term institutional plans, with members divided over openness.','smoky ash-gray diamond and restrained gold','resistance'),
('glass_embassy','The Glass Embassy','Die Glasbotschaft','Diplomats and mediators prioritizing communication while navigating conflicting obligations.','faceted glass arch and pale teal enamel','healing'),
('black_lotus_consortium','Black Lotus Consortium','Schwarzer-Lotus-Konsortium','An economic influence association negotiating research, patronage and trade agreements.','stylized original dark lotus and brass ring','accuracy'),
('division_twelve','Division Twelve','Division Zwölf','A network of field specialists debating the limits of exceptional assignments.','twelve radiating understated brass lines','attack'),
('grey_network','The Grey Network','Das Graue Netzwerk','Independent fictional information traders competing over access, trust and responsibility.','interlinked pewter loops and small blue dot','initiative'),
('helix_laboratories','Helix Laboratories','Helix-Labore','Scientists and inventors discussing the public consequences of experimental fictional technology.','original copper spiral and glass circle','status_resistance'),
('velvet_circle','The Velvet Circle','Der Samtkreis','An elite society whose members balance patronage, artistry and personal loyalties.','burgundy velvet oval with golden ribbon','evasion'),
('free_operators','The Free Operators','Die Freien Agenten','Self-directed investigators and agents sharing limited resources and collective support.','unclosed arrow-shaped compass and cream enamel','crit'),
('iron_secretariat','The Iron Secretariat','Das Eisensekretariat','A security association preserving institutional order and debating individual independence.','brushed iron shield and tiny gold line','defense'),
('white_cipher','The White Cipher','Die Weiße Chiffre','Analysts and fictional cipher scholars committed to information integrity, with differing ethics.','abstract white-and-teal geometric emblem','accuracy'),
('midnight_directorate','The Midnight Directorate','Das Mitternachtsdirektorat','A mysterious organization whose internal branches pursue differing visions of international cooperation.','midnight blue ring and slim silver crescent','status_accuracy')]
FIDS=[x[0] for x in F]
# All origins and appearances are independent of moral and gameplay aptitude.
# Class incompatibilities reflect professional institutional focus only.
denied={'helix_laboratories':{'socialite','driver'},'velvet_circle':{'scientist','security_specialist'},'white_cipher':{'driver','close_combat_specialist'},'iron_secretariat':{'socialite','art_specialist'}}
factions={};sets={};rules=[];synergies=[]
for i,(id,n,g,desc,motif,stat) in enumerate(F):
 tr(n,g);allowed=[c for c in CIDS if c not in denied.get(id,set())]
 factions[id]={'id':id,'name':n,'description':desc,'theme':motif,'color':palette[i],'bonus_stat':stat,'bonus_two':.018,'bonus_three':.025,'bonus_four':.034,'bonus_five':.042,'set_id':'organization_'+id,'set_name':n+' Issue','name_pool':'international','icon_prompt':'Centered fictional retro organizational emblem, '+motif+', medium gray, no text','relations':{FIDS[(i+3)%12]:'Maintains limited cooperative agreements.',FIDS[(i+7)%12]:'Disagrees on long-term institutional priorities.'}}
 sets['organization_'+id]={'name':n+' Issue','theme':motif,'bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.007}},'boss_only':True,'faction_only':True,'faction_id':id}
 if denied.get(id):rules.append({'target':'class','when':{'faction':[id]},'allow':allowed})
 synergies.append({'id':'midnight_org_'+id,'name':n+' Coordination','description':'Two members share a bounded organization bonus.','groups':[],'faction_groups':[[id]],'distinct_classes':0,'distinct_factions':0,'faction_min':2,'effects':[{'type':'stat','stat':stat,'power':.018}]})
for i,(a,b,stat) in enumerate([('diplomat','negotiator','healing'),('intel' if False else 'intelligence_analyst','cryptographer','accuracy'),('gadgeteer','engineer','defense'),('scientist','medical_officer','status_resistance'),('bodyguard','field_agent','defense'),('pilot','driver','initiative'),('investigator','art_specialist','status_accuracy'),('handler','informant','initiative'),('surveillance_specialist','counterintelligence_officer','accuracy'),('socialite','master_of_disguise','evasion'),('communications_officer','quartermaster','resistance'),('strategist','security_specialist','defense')]):
 synergies.append({'id':'midnight_pair_'+a+'_'+b,'name':title(a)+' & '+title(b),'description':'Complementary professionals share a small tactical advantage.','groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.023}]})
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s:1 for s in FIDS},label='Organization',label_plural='Organizations',group_label='Organization',tiers=[[0,'Unknown'],[15,'Contact'],[50,'Associate'],[120,'Trusted'],[250,'Recognized'],[450,'Directorate Legend']],shop_supplies={'id':'supplies','name':'Field Supply Case','tier':1,'cost':4,'kind':'materials','materials':{'ledger_pages':5,'brass_fittings':4,'precision_parts':2,'archive_seals':1}})
for k in ('reputation_dimension','reputation_factions'):fd.pop(k,None)
save('content/factions.json',fd);save('content/compatibility.json',{'version':1,'rules':rules});save('content/synergies.json',synergies)
DAMAGE=['tactical','precision','technical','pressure','impact','social','physical','disruptive']
for e,g,f,s,ii in [('tactical','Taktisch','Tactique','Táctico','Tattico'),('precision','Präzision','Précision','Precisión','Precisione'),('technical','Technisch','Technique','Técnico','Tecnico'),('pressure','Druck','Pression','Presión','Pressione'),('impact','Aufprall','Impact','Impacto','Impatto'),('social','Sozial','Social','Social','Sociale'),('physical','Physisch','Physique','Físico','Fisico'),('disruptive','Störung','Perturbation','Interrupción','Interruzione')]:tr(e,g,f,s,ii)
resources=[]
for id,n,g,col,max_,sta,regen in [('intel','Intel','Information','#8bb7bc',10,4,1),('influence','Influence','Einfluss','#c4a0b0',10,4,1),('focus','Focus','Fokus','#b9bec9',10,7,2),('resilience','Resilience','Widerstandskraft','#c5b88c',10,6,2)]:
 resources.append({'id':id,'name':tr(n,g),'color':col,'max':max_,'start':sta,'regen':regen,'action_gain':0,'regen_timing':'round','description':'Finite fictional RPG resource, not a practical espionage measure.','icon_prompt':'Single retro brass and enamel symbol for '+n+', centered on neutral medium gray, no diagrams or text'})
save('content/combat_resources.json',{'definitions':resources,'classes':{x:[r['id'] for r in resources] for x in CIDS},'groups':{'faction':{}},'default':[r['id'] for r in resources],'ap_mode':'both'})
classes=[]
for i,(n,g,role,second,types,attrs,description,vis) in enumerate(C):
 id=CIDS[i];typ,typ2=types.split();tr(n,g);stat='defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'
 resource='influence' if id in ('diplomat','negotiator','socialite','handler','master_of_disguise') else 'intel' if role in ('controller','support') else 'focus' if role=='damage' else 'resilience'
 classes.append(dict(id=id,name=n,role=role,secondary_role=second,role_label=role.title(),description=description+'. All game actions are abstract.',preferred=attrs.split(),tags=[typ,typ2,role,'espionage'],mastery=[n+' Expertise','taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role=='support' else 'damage',stat],icon='target',portrait_hint=vis,icon_prompt='Single centered original retro professional badge for '+n+'; abstract '+typ+' motif, medium neutral gray, no text',gear_recommendation='Compatible fictional analogue accessories and personal equipment.',resource=resource,allowed_factions=[f for f in FIDS if id not in denied.get(f,set())]))
save('content/classes.json',classes);save('content/mastery.json',{c['id']:c['mastery'] for c in classes});save('content/damage_types.json',DAMAGE)
for x in ('balancing','rarity','character_rules','chronicle'):save('content/'+x+'.json',orig('content/'+x+'.json'))
# Bounded fiction-only status effects; descriptors don't represent real-world techniques.
STATUS=[
('stunned','Disoriented Pause','Orientierungspause','negative','impact',{},0,0,{'stun':True}),
('weakened','Weakened','Geschwächt','negative','pressure',{'attack':-.12},0,0,{}),
('exposed','Exposed','Ungeschützt','negative','tactical',{'defense':-.12},0,0,{}),
('marked','Marked','Markiert','negative','precision',{'damage_taken':.09},0,0,{}),
('slowed','Slowed','Verlangsamt','negative','disruptive',{'initiative':-.14},0,0,{}),
('silenced','Interrupted','Unterbrochen','negative','disruptive',{},0,0,{'silence':True}),
('blinded','Unclear Assessment','Unklare Einschätzung','negative','pressure',{'accuracy':-.12},0,0,{}),
('feared','Under Pressure','Unter Druck','negative','social',{'attack':-.10,'accuracy':-.07},0,0,{}),
('guarded','Guarded','Geschützt','positive','physical',{'defense':.13},0,0,{}),
('inspired','Inspired','Inspiriert','positive','social',{'attack':.07,'accuracy':.04},0,0,{}),
('fortified','Fortified','Verstärkt','positive','impact',{'defense':.15},0,0,{}),
('warded','Prepared','Vorbereitet','positive','technical',{'status_resistance':.12},0,0,{}),
('regenerating','Recovering','Erholend','positive','physical',{},0,.026,{}),
('haste','Quickened','Beschleunigt','positive','tactical',{'initiative':.14},0,0,{}),
('cloaked','Discreet','Diskret','positive','tactical',{'evasion':.12},0,0,{}),
('temporary_immunity','Brief Immunity','Kurze Immunität','positive','social',{},0,0,{'immunity':True}),
('informed','Informed','Informiert','positive','technical',{'accuracy':.055,'status_accuracy':.07},0,0,{}),
('cover','Cover Identity','Deckidentität','positive','social',{'damage_taken':-.09,'status_resistance':.08},0,0,{}),
('compromised','Compromised','Kompromittiert','negative','pressure',{'accuracy':-.13,'initiative':-.05},0,0,{}),
('distraction','Distracted','Abgelenkt','negative','tactical',{'damage_taken':.05},.012,0,{}),
('redacted','Redacted','Geschwärzt','negative','technical',{'status_accuracy':-.10,'status_resistance':-.04},0,0,{}),
('contingency','Contingency','Reserveplan','positive','technical',{'status_resistance':.06,'defense':.09},0,0,{}),
('coordinated','Coordinated','Koordiniert','positive','social',{'initiative':.08,'evasion':.03},0,0,{}),
('diplomatic_poised','Diplomatic Poise','Diplomatische Haltung','positive','social',{'status_resistance':.09},0,.012,{}),
('technical_interference','Technical Interference','Technische Störung','negative','technical',{'defense':-.09,'evasion':-.05},0,0,{}),
('fatigue','Fatigue','Erschöpfung','negative','physical',{'initiative':-.06},.013,0,{}),
('focused','Focused','Fokussiert','positive','precision',{'accuracy':.09,'crit':.05},0,0,{}),
('counterattack','Reactive Guard','Reaktive Abwehr','positive','physical',{},0,0,{'counter':True}),
('reassured','Reassured','Beruhigt','positive','social',{'status_resistance':.08},0,.01,{}),
('disarmed','Unsettled','Verunsichert','negative','impact',{'attack':-.08},0,0,{'disarm':True}),
('rooted','Delayed','Verzögert','negative','tactical',{'initiative':-.12,'evasion':-.05},0,0,{}),
('shaken','Shaken','Erschüttert','negative','pressure',{'accuracy':-.05,'initiative':-.08},0,0,{}),
('burning','Equipment Strain','Gerätebelastung','negative','technical',{},.020,0,{}),
('bleeding','Exertion','Anstrengung','negative','physical',{},.016,0,{}),
('poisoned','Debilitated','Beeinträchtigt','negative','pressure',{},.018,0,{}),
('shielded','Sheltered','Geborgen','positive','impact',{'damage_taken':-.09},0,0,{}),
('empowered','Empowered','Gestärkt','positive','social',{'attack':.10},0,0,{}),
('restoring','Restoring','Erholend','positive','physical',{},0,.02,{}),
('blessed','Reinforced','Verstärkt','positive','technical',{'defense':.06,'status_resistance':.08},0,0,{}),
('charged','Intel Reserve','Informationsreserve','positive','technical',{'attack':.08},0,0,{'resource_condition':{'resource':'intel','min':2}}),
('shadowed','Discretion','Diskretion','positive','tactical',{'initiative':.07,'evasion':.06},0,0,{})]
stdefs=[];stn={};std={}
for id,n,g,kind,typ,mods,dot,hot,flags in STATUS:
 tr(n,g);stn[id]=n;std[id]=g
 description=n+': '+('; '.join([f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()]+([f'{dot*100:.1f}% health lost per turn'] if dot else [])+([f'{hot*100:.1f}% health recovered per turn'] if hot else [])) or 'A bounded temporary game effect.')
 tr(description,g+': Begrenzter vorübergehender Kampfzustand.')
 stdefs.append(dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=description,icon_prompt='A single bold centered original mid-century enamel symbol for '+n+', medium gray, no diagrams or text.',**flags))
save('content/status_effects.json',stdefs)
thresholds=[]
for id,n,g,at,desc,mods,opp in [
('unknown','Unknown','Unbekannt',0,'No penalties; every ordinary RPG tactic remains available.',{},0),
('observed','Observed','Beobachtet',20,'Opponent gains one team Intel; no defensive penalty.',{},1),
('suspected','Suspected','Verdächtigt',40,'Small evasion penalty and opponent gains one Intel.',{'evasion':-.025},1),
('identified','Identified','Identifiziert',60,'Defensive advantage reduced modestly; opponent gains two Intel.',{'defense':-.045,'evasion':-.035},2),
('compromised','Compromised','Kompromittiert',80,'Modest defense and status resistance penalty; opponent gains three Intel. Not automatic defeat.',{'defense':-.075,'evasion':-.045,'status_resistance':-.035},3)]:
 tr(n,g);thresholds.append(dict(id=id,name=n,at=at,description=desc,mods=mods,opponent_intel=opp))
covers=['diplomat','businessperson','journalist','art_collector','scientific_advisor','hotel_guest','event_guest','technical_specialist','private_detective','luxury_traveler','legal_advisor','security_employee']
forms=[{'id':k,'name':title(k),'mods':{['accuracy','evasion','status_accuracy','status_resistance','initiative','defense'][i%6]:.045},'abilities':[],'replace_abilities':False} for i,k in enumerate(covers)]
# Optional bounded temporary encounter phases, shared by operations and ordinary
# selected scenes. Exposure/Intel/Influence are authorized by server config.
combos=[]
for i,(status,typ,extra,n) in enumerate([('marked','precision','exposed','Shared Assessment'),('distraction','tactical','slowed','Temporary Opening'),('redacted','technical','technical_interference','Analytical Concord'),('compromised','pressure','shaken','Information Advantage'),('technical_interference','disruptive','redacted','Gadget Coordination'),('fatigue','impact','weakened','Team Momentum')]):
 combos.append({'id':'midnight_combo_'+str(i),'name':n,'required_statuses':[status],'damage_types':[typ],'require_partner':True,'bonus_damage':.08,'effects':[{'op':'status','status':extra,'duration':1,'chance':.6}],'consume_statuses':[status],'cooldown':2,'max_per_turn':1})
RULES=[
('formal_reception','Formal Reception',2,45,[],{'round':2},{'status_resistance':.04},{'classes':['diplomat','socialite','negotiator']}),
('time_pressure','Time Pressure',2,50,[],{'round':4},{'initiative':.05},{}),
('technical_screen','Technical Screen',2,55,['open_exchange'],{'round':3},{'defense':.06},{'classes':['engineer','scientist','gadgeteer']}),
('open_exchange','Open Exchange',2,55,['technical_screen'],{'round':5},{'healing':.05},{}),
('prepared_briefing','Prepared Briefing',2,35,[],{'round':2},{'accuracy':.05},{'resource_regen':{'intel':1}}),
('diplomatic_pause','Diplomatic Pause',2,65,[],{'phase':2},{'status_resistance':.06},{'clear_statuses':['stunned','silenced']}),
('tight_focus','Tight Focus',2,45,[],{'round':6},{'status_accuracy':.05},{}),
('resource_review','Resource Review',2,35,[],{'round':7},{},{'resource_regen':{'focus':1,'influence':1}})]
rulesdefs=[]
for id,n,d,p,conf,trigger,mods,extra in RULES:
 rulesdefs.append({'id':id,'name':n,'description':'Temporary, bounded fictional operation condition.','duration':d,'priority':p,'conflicts':conf,'trigger':trigger,'mods':mods,**extra})
save('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Basic Action','Basisaktion'),'disarm_types':['physical'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2,'forms':forms,'encounter':{'stability_name':'Operational Readiness','initial_stability':78,'round_delta':0,'individual_initial':70,'individual_round_delta':0,'max_active':2,'max_layers':6,'rules':rulesdefs},'operations':{'intel_resource':'intel','influence_resource':'influence','team_intel_max':20,'team_intel_start':0,'team_influence_max':20,'team_influence_start':0,'exposure_start':0,'exposure_thresholds':thresholds,'negotiation':{'enabled':True,'round_limit':10,'goal':14}}})
# Thirty distinct curricula, with thematic opening names and role-based advanced
# mechanics; all information is existing server-defined game data.
NAMES=[
['Tactical Briefing','Classified Information','Field Readiness','Calculated Risk','Measured Advance','Field Expertise'],
['Undercover Approach','Discreet Assistance','Quiet Presence','False Lead','Adaptable Reserve','Discretion'],
['Hidden Agenda','Countermeasure','Intercepted Message','Redacted File','Information Review','Assessment Expertise'],
['Classified Report','Shared Assessment','Evidence Ledger','Briefing Notes','Analytical Reserve','Pattern Expertise'],
['Abstract Cipher','Link the Files','Classified Ledger','Symbolic Review','Cipher Reserve','Code Expertise'],
['Diplomatic Immunity','Velvet Reception','Common Ground','Final Negotiation','Mutual Assurance','Diplomatic Expertise'],
['Constructive Dialogue','Considered Concession','Clarify Concerns','Negotiated Pause','Shared Understanding','Negotiation Expertise'],
['Mechanical Surprise','Gadget Reserve','Silverline Response','Protective Device','Analog Advantage','Gadget Expertise'],
['Repair the Reserve','Technical Screen','Equipment Review','Team Protection','Steady Workshop','Engineering Expertise'],
['Research Findings','Helix Hypothesis','Prepared Analysis','Protective Trial','Research Reserve','Scientific Expertise'],
['Evidence Mark','Follow the Record','Link the Dossier','Investigator’s Insight','Case Reserve','Inquiry Expertise'],
['Focused Assessment','Precision Marker','Measured Response','Accurate Support','Quiet Reserve','Precision Expertise'],
['Protect the Companion','Contingency Plan','Defensive Presence','Emergency Protection','Bodyguard Reserve','Protective Expertise'],
['Close Action','Measured Challenge','Reactive Guard','Team Cover','Controlled Strain','Physical Expertise'],
['Travel Readiness','Coordinated Departure','Reliable Support','Safe Passage','Travel Reserve','Driving Expertise'],
['Flight Briefing','Route Coordination','Transfer Readiness','Clear Horizon','Flight Reserve','Flight Expertise'],
['Emergency Extraction','Medical Support','Renewed Composure','Shared Recovery','Medical Reserve','Care Expertise'],
['Observation Report','Intent Assessment','Clear Record','Information Exchange','Observation Reserve','Observation Expertise'],
['Dead Drop','Silverline Communicator','Shared Message','Coordination Call','Communication Reserve','Communications Expertise'],
['The Second Identity','Social Adaptation','Identity Review','Prepared Persona','Cover Reserve','Identity Expertise'],
['Interrupt the Effect','Technical Countermeasure','Gadget Neutralization','Controlled Disruption','Technical Reserve','Interruption Expertise'],
['Secure the Team','Prepared Barrier','Readiness Screen','Defensive Support','Security Reserve','Security Expertise'],
['Controlled Ambiguity','Reassuring Disclosure','A New Perspective','Hidden Allegiance','Discretion Reserve','Ambiguity Expertise'],
['Contact Report','Contact Information Exchange','Quiet Support','Shared Connection','Contact Reserve','Informant Expertise'],
['Tactical Coordination','Common Initiative','Contingency Review','Shared Readiness','Strategy Reserve','Strategic Expertise'],
['Network Briefing','Professional Trust','Team Guidance','Prepared Response','Handler Reserve','Network Expertise'],
['Abstract Credentials','Identity Reassessment','Redacted Dossier','Credential Exchange','Dossier Reserve','Documentation Expertise'],
['Velvet Invitation','Mutual Introductions','Social Poise','Private Conversation','Salon Reserve','Social Expertise'],
['Gallery Record','Identify the Artifact','Catalog Connection','Shared Interpretation','Gallery Reserve','Art Expertise'],
['Allocate Reserves','Equipment Support','Protective Supplies','Shared Logistics','Quartermaster Reserve','Logistics Expertise']]
OPEN=[
['brief','intel','shield','risk'],['exposure','discreet','cover','retarget'],['reveal_passives','cleanse','reveal_intent','redact'],['intel','reveal_res','links','brief'],['technical','links','intel','redact'],['immunity','influence','persuade','negotiation_final'],['persuade','influence','reveal_intent','deescalate'],['technical','supply','dispel','shield'],['repair','teamshield','technical','shield'],['intel','technical','reveal_res','repair'],['mark','intel','links','reveal_passives'],['attack','mark','precision','brief'],['shield','survive_buff','cover','teamshield'],['attack','attack','counter','shield'],['brief','exposure','supply','cover'],['brief','supply','exposure','intel'],['cleanse','heal','deescalate','teamheal'],['intel','reveal_intent','reveal_res','gift'],['transfer','gift','intel','brief'],['switch_cover','influence','exposure','cover'],['dispel','technical','redact','drain'],['teamshield','shield','cover','repair'],['retarget','deescalate','switch_cover','reveal_passives'],['intel','links','discreet','gift'],['brief','brief','shield','intel'],['brief','influence','gift','repair'],['technical','switch_cover','redact','influence'],['influence','persuade','immunity','deescalate'],['links','item','technical','influence'],['gift','supply','repair','teamshield']]
MOTIFS=['Field','Discretion','Assessment','Analysis','Cipher','Diplomatic','Agreement','Gadget','Engineering','Research','Inquiry','Precision','Protection','Challenge','Travel','Flight','Care','Observation','Communication','Identity','Interruption','Security','Ambiguity','Network','Strategy','Guidance','Dossier','Salon','Gallery','Logistics']
PATHS={
'damage':['attack','area','mark','exposure','passive','precision','delay','cover','attack','burst','ultimate','area_ultimate'],
'controller':['redact','reveal_res','links','drain','passive','reveal_passives','area','technical','retarget','burst','ultimate','area_ultimate'],
'healer':['teamheal','heal','cover','gift','passive','cleanse','shield','repair','deescalate','sanctuary','ultimate_heal','ultimate_ward'],
'tank':['shield','teamshield','cover','counter','passive','cleanse','delay','repair','attack','sanctuary','ultimate_ward','ultimate'],
'support':['gift','teamheal','brief','intel','passive','influence','links','technical','persuade','sanctuary','ultimate_heal','ultimate_ward']}
skills=[]
def eff(op,power,**kw): return {'op':op,'power':power,**kw}
def hit(typ,power,**kw):return eff('damage',round(power,5),type=typ,**kw)
def st(s,d=2,ch=.72,**kw):return {'op':'status','status':s,'duration':d,'chance':ch,**kw}
def effect_text(e):
 op=e['op'];p=e.get('power',0)
 if op=='damage':return f"{title(e['type'])} damage ×{p:.3f}"
 if op=='status':return f"{stn[e['status']]} ({e['duration']} turns, {e['chance']:.0%})"
 if op in ('resource','drain_resource','transfer_resource'):return f"{title(op)} {p} {e['resource']}"
 if op in ('heal','shield','revive','survive','round_heal','opening_shield'):return f'{title(op)} {p:.1%} of max HP'
 if op=='passive_mod':return f'{title(e["stat"])} passive {p:+.1%}'
 return f'{title(op)} {p}'
def add(i,j,n,code,ger=None):
 c=classes[i];cid=c['id'];typ,typ2=C[i][4].split();resource=c['resource'];role=c['role'];p=.92+(i*18+j)/4500
 cat,target,ap,cd,cost='direct','enemy',2,1,1
 mod=None;effects=[]
 h=lambda x,**kw:hit(typ,x*p,**kw)
 neg=['marked','technical_interference','redacted','compromised','distraction','slowed','exposed','feared','fatigue'][i%9]
 buff=['informed','cover','contingency','coordinated','reassured','focused','warded','haste','cloaked'][i%9]
 sup=lambda x:round(x+(i*18+j)/20000,5)
 # Offensive actions exchange slightly higher exposure for action efficiency.
 if code=='attack':effects=[h(1.12,pierce=.06+i%4*.025),st(neg,1,.46)];mod={'exposure_delta':3}
 elif code=='precision':effects=[h(1.20,crit_bonus=.08),st('marked',1,.5)];mod={'exposure_delta':3}
 elif code=='area':cat,target,ap,cd,cost='area','all_enemies',3,2,2;effects=[h(.55),st(neg,2,.56)];mod={'exposure_delta':5}
 elif code=='mark':cat='debuff';effects=[h(.74),st('marked',2,.76),st(neg,1,.48)];mod={'team_intel_delta':1}
 elif code=='delay':cat='control';cd=2;effects=[h(.68),st('slowed',2,.78),eff('drain_ap',1)]
 elif code=='dispel':
  cat='control';cd=2;effects=[h(.68),eff('dispel',1),st(neg,1,.58)];mod={'team_intel_delta':1}
 elif code=='intel':
  cat,target,ap,cd,cost='support','self',1,2,0;effects=[eff('resource',2,resource='intel'),st('informed',2,1),eff('shield',sup(.025))];mod={'team_intel_delta':2+(i%2),'exposure_delta':-1}
 elif code=='brief':
  cat,target,ap,cd,cost='buff','all_allies',2,2,1;resource='intel';effects=[st('coordinated',2,1),st('haste',1,1),eff('shield',sup(.036))];mod={'team_intel_delta':1}
 elif code=='exposure':
  cat,target,ap,cd,cost='buff','self',2,2,1;resource='focus';effects=[st('cloaked',2,1),eff('shield',sup(.06))];mod={'exposure_delta':-8-(i%3)}
 elif code=='discreet':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('heal',sup(.12)),st('cover',2,1)];mod={'exposure_delta':-6,'team_intel_delta':1}
 elif code=='cover':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('shield',sup(.12)),st('cover',2,1)];mod={'exposure_delta':-4}
 elif code=='retarget':
  cat,target,ap,cd,cost='control','enemy',2,3,2;resource='intel';effects=[h(.58),st('distraction',2,.75)];mod={'retarget':True,'team_intel_delta':1}
 elif code in ('reveal_res','reveal_intent','reveal_passives'):
  cat,target,ap,cd,cost='debuff','enemy',2,2,2;resource='intel';effects=[h(.52),st('redacted',1,.66),st('informed',1,1,to='self')];mod={'reveal':{'reveal_res':'resistances','reveal_intent':'intent','reveal_passives':'passives'}[code],'team_intel_delta':1}
 elif code=='redact':
  cat,target,cd,cost='control','enemy',2,2;effects=[h(.66),eff('dispel',1),st('redacted',2,.68)];mod={'team_intel_delta':1}
 elif code=='links':
  cat,target,ap,cd,cost='support','self',2,2,1;resource='intel';effects=[eff('resource',1,resource='intel'),st('informed',1,1),eff('shield',sup(.04))];mod={'objective_progress':{'links':1+(i%2)},'team_intel_delta':1}
 elif code=='technical':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='intel';effects=[eff('shield',sup(.10)),st('contingency',2,1)];mod={'objective_progress':{'technical':1+(i%2)},'team_intel_delta':1}
 elif code=='item':
  cat,target,ap,cd,cost='support','self',2,2,1;resource='intel';effects=[st('informed',2,1),eff('shield',sup(.07))];mod={'objective_progress':{'item':1},'team_intel_delta':1}
 elif code=='influence':
  cat,target,ap,cd,cost='support','ally',2,2,0;resource='influence';effects=[eff('resource',2,resource='influence'),st('diplomatic_poised',2,1),eff('shield',sup(.035))];mod={'team_influence_delta':2+(i%2),'negotiation_power':1}
 elif code=='persuade':
  cat,target,ap,cd,cost='debuff','enemy',2,2,2;resource='influence';effects=[h(.68),st('compromised',2,.72)];mod={'team_influence_delta':1,'negotiation_power':2,'exposure_delta':-2}
 elif code=='deescalate':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='influence';effects=[eff('cleanse',1),eff('heal',sup(.13)),st('reassured',2,1)];mod={'team_influence_delta':1,'negotiation_power':1,'exposure_delta':-3}
 elif code=='negotiation_final':
  cat,target,ap,cd,cost='support','all_allies',3,3,3;resource='influence';effects=[st('diplomatic_poised',2,1),eff('heal',sup(.06)),eff('shield',sup(.06))];mod={'team_influence_cost':3,'team_influence_delta':1,'negotiation_power':3}
 elif code=='immunity':
  cat,target,ap,cd,cost='support','ally',2,3,2;resource='influence';effects=[st('temporary_immunity',1,1),eff('shield',sup(.09))];mod={'team_influence_delta':1}
 elif code=='repair':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('heal',sup(.11)),eff('shield',sup(.10)),st('contingency',1,1)]
 elif code=='supply':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('resource',2,resource='focus'),eff('resource',1,resource='resilience'),eff('shield',sup(.035))]
 elif code=='transfer':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='focus';effects=[eff('transfer_resource',2,resource='intel',direction='give'),st('coordinated',2,1),eff('shield',sup(.035))];mod={'team_intel_delta':1}
 elif code=='gift':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('resource',2,resource='intel'),st('inspired',2,1),eff('heal',sup(.036))];mod={'team_intel_delta':1}
 elif code=='heal':
  cat,target,ap,cd,cost='support','ally',2,1,1;effects=[eff('heal',sup(.19)),st(buff,2,1)]
 elif code=='teamheal':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('heal',sup(.08)),st('regenerating',2,1)]
 elif code=='cleanse':
  cat,target,cd,cost='support','ally',2,1;effects=[eff('cleanse',2),eff('heal',sup(.10)),st('warded',1,1)];mod={'exposure_delta':-2}
 elif code=='teamshield':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('shield',sup(.08)),st('guarded',2,1)]
 elif code=='shield':
  cat,target,cd='support','ally',2;effects=[eff('shield',sup(.16)),st(buff,2,1)]
 elif code=='counter':
  cat,target,cd='buff','self',2;effects=[st('contingency',2,1),st('counterattack',2,1),eff('shield',sup(.045))]
 elif code=='switch_cover':
  cat,target,ap,cd,cost='buff','self',2,3,2;resource='influence';effects=[st('cover',2,1),eff('shield',sup(.07))];mod={'switch_cover':True,'exposure_delta':-5}
 elif code=='drain':
  cat,cd='control',2;effects=[h(.66),eff('drain_resource',2,resource='intel'),st(neg,2,.58)]
 elif code=='risk':
  ap,cd,cost=3,3,2;effects=[h(1.40,pierce=.1),st('exposed',1,.9,to='self')];mod={'team_intel_delta':2,'exposure_delta':6}
 elif code=='survive_buff':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('survive',sup(.13)),eff('passive_mod',sup(.03),stat='defense')]
 elif code=='passive':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('passive_mod',sup(.032),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),eff('passive_type',sup(.06),type=typ)]
 elif code=='burst':
  ap,cd,cost=3,3,3;effects=[h(1.43,pierce=.14),st(neg,2,.68)];mod={'exposure_delta':5}
 elif code=='sanctuary':
  cat,target,ap,cd,cost='support','all_allies',3,3,3;effects=[eff('shield',sup(.08)),eff('heal',sup(.07)),st('warded',2,1)];mod={'team_intel_delta':1}
 elif code=='ultimate':
  ap,cd,cost=4,4,4;effects=[h(1.60,execute=.30,pierce=.13),st(neg,2,.7)];mod={'exposure_delta':5}
 elif code=='area_ultimate':
  cat,target,ap,cd,cost='area','all_enemies',4,4,4;effects=[h(.83),hit(typ2,.23*p),st(neg,2,.61)];mod={'exposure_delta':6}
 elif code=='ultimate_heal':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('heal',sup(.14)),eff('cleanse',1),st('reassured',2,1)];mod={'team_influence_delta':2,'negotiation_power':2}
 elif code=='ultimate_ward':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('shield',sup(.13)),st('contingency',2,1),eff('resource',1,resource='resilience')];mod={'team_intel_delta':2,'exposure_delta':-3}
 else:raise ValueError(code)
 rank,lv=([(1,1)]*4+[(1,6),(1,8),(1,11),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)])[j]
 desc=n+' — '+'; '.join(effect_text(e) for e in effects)
 if mod:desc+='; '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in mod.items())
 tr(n,ger or n);tr(desc,(ger or n)+' — '+('Begrenzte fiktionale Agentenmechanik; ' if mod else '')+'; '.join(effect_text(e) for e in effects))
 a={'id':'midnight_'+cid+'_'+slug(n),'name':n,'description':desc,'category':cat,'target':target,'rank':rank,'level':lv,'ap':ap,'cooldown':cd,'max_level':5,'accuracy':.94 if target in ('enemy','all_enemies') else 1.,'critical':target in ('enemy','all_enemies'),'effects':effects,'tags':[typ,typ2,cid],'weight':1.4 if j<4 else 1,'icon':cat,'animation':typ if target in ('enemy','all_enemies') else 'healing' if any(e['op']=='heal' for e in effects) else 'barrier','icon_prompt':'Centered original retro enamel dossier emblem for '+n+'; one fictional '+code.replace('_',' ')+' symbol, neutral medium gray, no text, technical diagram or actual instructions','classes':[cid]}
 if cat!='passive' and cost:a['resource_costs']={resource:cost}
 if j>=16:
  a['ability_type']='ultimate';a['cooldown']=max(cd,4);a['resource_costs']={resource:max(cost,4)}
 elif cat=='passive':a['ability_type']='reaction' if any(e['op']=='survive' for e in effects) else 'passive'
 else:
  a['ability_type']='active'
  if not mod and all(e['op'] in ('damage','status','heal','shield','cleanse','dispel') for e in effects):a['copyable']=True
 if mod:a['operation_effect']=mod
 if cid=='informant' and j==1:a['id']='midnight_informant_information_exchange'
 skills.append(a)
for i,c in enumerate(classes):
 a=NAMES[i];prefix=MOTIFS[i]
 extra=[prefix+' Advanced '+s for s in ['Review','Reserve','Coordination','Response','Discipline','Exchange','Readiness','Support','Assessment','Crescendo','Finale','Conclusion']]
 plan=list(OPEN[i])+['passive','intel']+PATHS[c['role']]
 for j,(n,code) in enumerate(zip([*a,*extra],plan)):add(i,j,n,code)
# Ensure all 540 mechanical signatures are distinct, including numeric curves.
sig=lambda a:(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True))
assert len(skills)==540 and len({sig(a) for a in skills})==540
save('content/abilities.json',skills)
# Fifteen actual equipment slots. No real device designs or technical diagrams.
SLOT_NAMES=[
('main_hand','Main Hand','Haupthand'),('off_hand','Off Hand','Nebenhand'),('headwear','Headwear','Kopfbedeckung'),('eyewear','Eyewear','Brille'),('suit','Suit','Anzug'),('outerwear','Outerwear','Oberbekleidung'),('footwear','Footwear','Schuhe'),('wristwear','Wristwear','Armschmuck'),('communications_device','Communications Device','Kommunikationsgerät'),('intelligence_tool','Intelligence Tool','Informationsgerät'),('utility_gadget','Utility Gadget','Nützliches Gadget'),('personal_accessory','Personal Accessory','Persönliches Accessoire'),('protective_equipment','Protective Equipment','Schutzausrüstung'),('credentials','Credentials','Ausweisdokumente'),('class_accessory','Class Accessory','Klassenzubehör')]
SLOTS=[x[0] for x in SLOT_NAMES]
MAT=[
('ledger_pages','Ledger Pages','Archivseiten','stack of sealed ivory game paperwork with no readable writing'),
('brass_fittings','Brass Fittings','Messingteile','small abstract ornamental brass shapes'),
('precision_parts','Precision Parts','Präzisionsteile','closed stylized machined metal components, no technical specification'),
('analog_modules','Analog Modules','Analogmodule','closed retro electronics-shaped objects, no circuitry visible'),
('protective_fabric','Protective Fabric','Schutzstoff','folded dark-textured wool and canvas layers'),
('archive_seals','Archive Seals','Archivsiegel','original fictional wax-like decorative seals without readable symbols'),
('glass_elements','Glass Elements','Glaselemente','colored opaque round glass tokens'),
('signal_capsules','Signal Capsules','Signalkapseln','sealed rounded fictional game modules with no controls'),
('technical_notes','Technical Notes','Technische Notizen','closed paper portfolio with abstract lines'),
('courier_marks','Courier Marks','Kuriermarken','small retro abstract brass tokens'),
('research_tokens','Research Tokens','Forschungsmarken','ornamental glass tokens with geometric silhouettes'),
('midnight_credentials','Midnight Credentials','Mitternachtsausweise','closed original black game folder, no actual credentials or text')]
MIDS=[a[0] for a in MAT]
BASES=[
['Sterling Portfolio','Meridian Field Folder','Velvet Presentation Case','Silverline Case','Continental Dispatch Case','Black Orchid Briefcase','Ivory Field Portfolio','Atlas Presentation Kit'],
['Compact Reserve Case','Midnight Carryall','Retro Accessory Pouch','Nocturne Document Case','Protected Notebook','Executive Folio','Travel Portfolio','Glass Archive Case'],
['Continental Fedora','Vesper Wool Cap','Silver Coast Sun Hat','Ivory Evening Hat','Classic Beret','Meridian Travel Cap','Midnight Brim','Helix Work Cap'],
['Panorama Spectacles','Silverline Frames','Vesper Sunglasses','Nocturne Reading Glasses','Atlas Tinted Frames','Ivory Club Glasses','Continental Eyewear','Glass Pavilion Frames'],
['Meridian Tailored Suit','Velvet Evening Ensemble','Ashford Wool Suit','Continental Three Piece','Port Azure Linen Suit','Silver Coast Formal Wear','Nocturne Dinner Suit','Midnight Formal Ensemble'],
['Classic Wool Coat','Vesper Alpine Jacket','Meridian Travel Coat','Silver Coast Light Jacket','Blackwater Formal Coat','Continental Raincoat','Ashford Overcoat','Ivory Lounge Jacket'],
['Continental Dress Shoes','Port Azure Loafers','Vesper Travel Boots','Midnight Formal Shoes','Meridian Walking Shoes','Silver Coast Espadrilles','Helix Work Shoes','Ashford Brogues'],
['Meridian 68 Wristwatch','Silverline Watch','Velvet Shield Cufflinks','Continental Timepiece','Ashford Wrist Chronometer','Ivory Bracelet','Blue Horizon Watch','Nocturne Wristwear'],
['Silverline Communicator','Meridian Signal Relay','Helix Signal Capsule','Atlas Message Module','Nocturne Communication Case','Vesper Message Token','Continental Relay Module','White Cipher Communication Kit'],
['Cipher Case','Atlas Pocket Analyzer','Archive Reference Folio','Midnight Record Album','Glass Pavilion Reference Kit','Ivory Catalog Folder','Helix Research Binder','Meridian Assessment Album'],
['Midnight Failsafe','Velvet Reserve Module','Atlas Utility Capsule','Continental Accessory Kit','Vesper Reserve Gadget','Blue Horizon Utility Case','Silverline Compact Module','Helix Support Capsule'],
['Black Orchid Pin','Velvet Pocket Square','Ivory Tie Clip','Nocturne Brooch','Silver Coast Scarf','Continental Pendant','Meridian Personal Notebook','Ashford Keepsake'],
['Protective Travel Lining','Helix Safety Coat','Vesper Weather Layer','Continental Resilience Kit','Ivory Comfort Insert','Nocturne Protective Case','Meridian Guard Lining','Blue Horizon Weather Layer'],
['Executive Credentials','Meridian Organization Card','Gallery Visitor Pass','Continental Travel Credentials','Vesper Guest Card','Helix Research Invitation','Glass Embassy Guest Card','Midnight Society Invitation'],
['Meridian Analyst Portfolio','Diplomatic Folio','Helix Research Token','Field Readiness Kit','Nocturne Professional Accessories','Contingency Notebook','Atlas Specialist Case','Velvet Appointment Portfolio']]
operations=['alpine_compound','silent_observatory','missing_archive','island_laboratory','midnight_auction','last_train','embassy_incident','glass_vault']
boss=['ashford','helix','silver','ferro','vermilion','sable','chronos','midnight']
boss_ids=['operation_'+s for s in operations]+['boss_'+s for s in boss]
raid_ids=['raid_'+s for s in boss]
all_sets=copy.deepcopy(sets)
for i,(id,n,g) in enumerate(SLOT_NAMES):
 all_sets['society_set_'+id]={'name':n+' Portfolio','theme':'Original retro pieces of '+n.lower()+' with a coordinated brass and chrome palette','bonuses':{'2':{['hp','attack','defense','initiative'][i%4]:2},'4':{'status_accuracy':.006,'status_resistance':.006}},'boss_only':False}
for i,id in enumerate(boss_ids+raid_ids+['black_file','society_bounty']):
 all_sets[id+'_set']={'name':title(id.replace('boss_','').replace('operation_','').replace('raid_',''))+' Issue','theme':'Original mid-century fictional emblem and coordinated equipment','bonuses':{'2':{'defense':1.5},'3':{'accuracy':.007},'4':{'attack':2.1,'status_resistance':.007}},'boss_only':True}
gear=orig('content/gear_rules.json')
gear.update(slots=SLOTS,slot_labels={id:tr(n,g) for id,n,g in SLOT_NAMES},sets=all_sets,bases={},affixes={},prefix=['Standard','Refined','Specialized','Classified','Legendary','Mythic'],boss_sets={id:id+'_set' for id in boss_ids},raid_sets={id:id+'_set' for id in raid_ids},tower_set='black_file_set',bounty_set='society_bounty_set',material_definitions=[],slot_metadata={},categories={},slot_requirements={},slot_exclusions={},workshop_materials={'components':'precision_parts','alloy':'brass_fittings','cores':'analog_modules'},workshop_extra={'salvage':{'ledger_pages':1},'upgrade':{'glass_elements':1},'reroll':{'archive_seals':1}})
for id,n,g,vis in MAT:gear['material_definitions'].append(dict(id=id,name=tr(n,g),description=n+': fictional resource from game encounters.',icon_prompt=f'Single centered original mid-century depiction of {vis}; medium gray background, full margins, no actual text or diagram'))
equipment=[]
specials={'Meridian 68 Wristwatch':{'op':'passive_mod','power':.022,'stat':'initiative'},'Silverline Communicator':{'op':'passive_mod','power':.018,'stat':'status_accuracy'},'Cipher Case':{'op':'passive_mod','power':.025,'stat':'accuracy','resource_condition':{'resource':'intel','min':2}},'Velvet Shield Cufflinks':{'op':'opening_shield','power':.045},'Atlas Pocket Analyzer':{'op':'passive_mod','power':.022,'stat':'status_accuracy','resource_condition':{'resource':'intel','min':3}},'Helix Signal Capsule':{'op':'passive_mod','power':.02,'stat':'healing'},'Panorama Spectacles':{'op':'passive_mod','power':.02,'stat':'accuracy'},'Midnight Failsafe':{'op':'opening_shield','power':.05},'Executive Credentials':{'op':'passive_mod','power':.021,'stat':'status_resistance','resource_condition':{'resource':'influence','min':3}},'Black Orchid Briefcase':{'op':'passive_mod','power':.023,'stat':'defense','resource_condition':{'resource':'resilience','min':3}}}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 stat=['attack','defense','hp','accuracy','defense','status_resistance','initiative','initiative','status_accuracy','accuracy','evasion','crit','resistance','status_resistance','attack'][i]
 gear['slot_metadata'][id]={'type':id,'optional':True}
 gear['categories'][id]={'id':id,'name':n,'description':'Original fictional mid-century game gear for '+n.lower()+'.','slots':[id],'icon':'package','icon_prompt':'One centered '+n.lower()+' object with classic retro style, neutral gray, no text or diagram','prompt':'One isolated original alternate-1960s or 1970s '+n.lower()+' object, medium-gray background, clear silhouette, no real device specifications or readable text','sets':list(all_sets)}
 gear['affixes'][id]=[[stat],list(dict.fromkeys([stat,'attack','accuracy','hp','defense','initiative','status_resistance','crit','evasion']))]
 bl=[]
 for j,b in enumerate(BASES[i]):
  bid=slug(b);vis=f'One vintage-style original {b.lower()} item isolated on medium neutral gray, brass or muted period materials; no recognizable franchise design or technical diagram'
  row=dict(id=bid,name=b,category=id,visual=vis)
  if b in specials:row['passive_effects']=[specials[b]]
  if j==6:row.update(requirements={'classes':[CIDS[(i+j)%30],CIDS[(i+j+7)%30]]},binding_chance=.35)
  bl.append(row)
  catalog=dict(id='catalog_'+id+'_'+bid,name=b,slot=id,category=id,bonuses={stat:2.1 if stat in ('hp','attack','defense','initiative') else .007},cost=16+j*4,rank=min(6,1+j))
  if b in specials:catalog['passive_effects']=[specials[b]]
  equipment.append(catalog)
 gear['bases'][id]=bl
save('content/gear_rules.json',gear);save('content/equipment.json',equipment)
# The standard random generator, crafting recipes, sockets and enchantments are
# shared engine systems with purely fictional gadget effects and costs.
def art(n):return 'Single centered original retro enamel and brass emblem of '+n+', medium gray, no text, realistic device specifications or technical diagram'
craft=orig('content/crafting.json')
craft.update(stations={},categories={},recipes={},components={},enchantments={},combat_materials=[])
for id,n,g in [('gadget_laboratory','Gadget Laboratory','Gadgetlabor'),('field_exchange','Field Equipment Exchange','Ausrüstungstausch'),('archive_workshop','Archive Workshop','Archivwerkstatt')]:
 craft['stations'][id]={'id':id,'name':tr(n,g),'description':'A fictional game location for managing equipment.','icon_prompt':art(n),'background_prompt':'Wide alternate mid-century workshop with closed cases and softly lit shelves, no real technical detail, no readable text.'}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 craft['categories'][id]={'id':id,'name':n+' Exchange','description':'Acquire new compatible game items using abstract materials.','icon_prompt':art(n)}
 for j in range(3):
  rid='society_recipe_'+id+'_'+str(j);name=['Standard','Refined','Classified'][j]+' '+n+' Exchange'
  craft['recipes'][rid]={'id':rid,'name':name,'description':'Acquire one fictional item using compatible game materials.','icon_prompt':art(name),'station':['gadget_laboratory','field_exchange','archive_workshop'][i%3],'category':id,'cost':{'training':8+j*9,'promotion':j*5,'materials':{MIDS[(i+j)%12]:3+j,MIDS[(i+j+2)%12]:2}},'duration':j*20,'unlocks':{'min_level':1+j*20},'result':{'kind':'gear','base_ids':[id+':'+x['id'] for x in gear['bases'][id][:6]],'rarity_weights':{str(j+1):4,str(j+2):2},'level':1+j*18,'amount':1}}
for i,(id,n,g,vis) in enumerate(MAT):
 if i<9:
  stat=['accuracy','evasion','status_accuracy','status_resistance','defense','attack'][i%6]
  craft['components'][id]={'id':id,'name':n,'description':'A small optional fictional RPG augmentation.','icon_prompt':art(n),'type':['focus','balance','reserve'][i%3],'material_id':id,'rarity':2+i%4,'bonuses':{stat:.006 if i%6<4 else 1.5}}
for i,(id,n,stat,value) in enumerate([('cipher_reserve','Cipher Reserve','resource_regen:intel',1),('diplomatic_reserve','Diplomatic Reserve','resource_start:influence',1),('steadfast_focus','Steadfast Focus','resource_start:focus',1),('quiet_readiness','Quiet Readiness','evasion',.007),('classified_assessment','Classified Assessment','status_accuracy',.007),('precision_support','Precision Support','accuracy',.007)]):
 craft['enchantments'][id]={'id':id,'name':n,'description':'A bounded abstract game enhancement.','icon_prompt':art(n),'rarity':3,'max_level':1 if stat.startswith('resource_') else 2,'bonuses':{stat:value},'cost':{'training':8,'promotion':0,'materials':{'precision_parts':2,'ledger_pages':1}},'remove_cost':{'training':2,'promotion':0,'materials':{}},'removable':True,'remove_refund':0}
for tid,defn in craft['socket_types'].items():defn.update(name=title(tid)+' Accessory Socket',description='A bounded fictional augmentation receptacle.',icon_prompt=art(tid+' accessory socket'))
for i in [1,3,5]:craft['combat_materials'].append({'min_rank':i,'rolls':2+i//2,'chance':.92,'amount':[1,i//2+2],'weights':{id:4 if j<4 else 2 if j<8 else 1 for j,id in enumerate(MIDS)}})
save('content/crafting.json',craft)
market=orig('content/market.json');market['supplies'].update(name='Field Reserve',description='Original fictional equipment materials.',materials={'ledger_pages':5,'precision_parts':4,'brass_fittings':3,'protective_fabric':2,'archive_seals':2});save('content/market.json',market)
progression=orig('content/progression.json');progression['tier_names']=['New Associate','Field Associate','Accredited Agent','Senior Agent','Operations Specialist','Society Legend']
for entry,n in zip(progression['token_definitions'],['Standard Dossier','Uncommon Dossier','Rare Dossier','Epic Dossier','Legendary Dossier','Mythic Dossier']):entry['name']=n
save('content/progression.json',progression)
# Four class talent branches and 12 universal professional specializations.
def talent_effect(stat,amount):
 return {'stat':stat,'label':title(stat),'mode':'relative' if stat in ('hp','attack','defense','initiative','healing_power','shield_power') else 'add','amount':amount}
trees=[]
for i,(cid,c) in enumerate(zip(CIDS,classes)):
 tid='midnight_tree_'+cid;n=c['name']+' Specialization';root=tid+'_root'
 nodes=[dict(id=root,name=c['name']+' Foundation',description='Unlock four bounded professional paths.',position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt=art(n))]
 stats=['status_accuracy','defense','status_resistance','initiative']
 for j,path in enumerate([MOTIFS[i]+' Expertise','Operational Resilience','Discretion','Information Analysis']):
  pid=tid+'_path'+str(j);x=110+j*245;stat=stats[j]
  nodes.append(dict(id=pid,name=path,description='A bounded professional specialization.',position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root,'ranks':1}],effects=[talent_effect(stat,.015)],icon_prompt=art(path)))
  extra=talent_effect('resource_regen:'+c['resource'],1) if j==3 else talent_effect('damage_resistance:'+C[i][4].split()[0],.025) if j==2 else talent_effect('opening_shield',.035) if j==1 else talent_effect('damage_bonus:'+C[i][4].split()[0],.035)
  nodes.append(dict(id=pid+'_mastery',name=path+' Mastery',description='Choose one advanced specialization.',position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.023),extra],exclusive_group=tid+'_exclusive',icon_prompt=art(path)))
 trees.append(dict(id=tid,name=n,description='Choose one of four advanced paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=art(n),background_prompt='Dark navy dossier paper, subtle decorative brass edges and abstract ivory lines, no readable text'))
for i,(n,stat,resource) in enumerate([('Field Expertise','attack','focus'),('Covert Operations','evasion','focus'),('Information Analysis','status_accuracy','intel'),('Diplomatic Influence','status_resistance','influence'),('Tactical Coordination','initiative','intel'),('Gadget Engineering','defense','resilience'),('Counterintelligence','accuracy','intel'),('Social Adaptability','status_resistance','influence'),('Operational Resilience','hp','resilience'),('Medical Assistance','healing_power','focus'),('Network Management','initiative','intel'),('Discretion','evasion','influence')]):
 tid='midnight_special_'+slug(n);root=tid+'_root'
 nodes=[dict(id=root,name=n+' Foundation',description='A small optional profession specialization.',position={'x':320,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect(stat,.009)],icon_prompt=art(n)),
 dict(id=tid+'_reserve',name=n+' Reserve',description='Advanced bounded pool development.',position={'x':320,'y':240},cap=1,cost=2,level=20,rank=2,requires=[{'id':root,'ranks':2}],effects=[talent_effect('resource_max:'+resource,1)],icon_prompt=art(n))]
 trees.append(dict(id=tid,name=n,description='A universal agent discipline.',classes=[],groups=[],cap=3,nodes=nodes,icon_prompt=art(n),background_prompt='Subtle charcoal vintage paper and brass line texture, no readable text'))
save('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':trees})
TRAITS=[
('Charming','Charmant','positive',{'team_support':.026,'status_accuracy':.015}),('Stoic','Stoisch','positive',{'status_resistance':.025,'defense':.016}),
('Calculating','Berechnend','positive',{'accuracy':.023,'status_accuracy':.017}),('Analytical','Analytisch','positive',{'status_accuracy':.027,'xp':.015}),
('Discreet','Diskret','positive',{'evasion':.025,'status_resistance':.014}),('Honorable','Ehrenhaft','positive',{'team_support':.022,'defense':.018}),
('Ambitious','Ehrgeizig','mixed',{'attack':.025,'team_support':-.012}),('Eccentric','Exzentrisch','mixed',{'status_accuracy':.026,'accuracy':-.014}),
('Distrustful','Misstrauisch','mixed',{'evasion':.025,'team_support':-.014}),('Diplomatic','Diplomatisch','positive',{'team_support':.028,'status_resistance':.017}),
('Resourceful','Improvisationstalent','positive',{'accuracy':.024,'expedition_reward':.018}),('Loyal','Loyal','positive',{'team_support':.022,'defense':.018}),
('Independent','Unabhängig','mixed',{'initiative':.025,'team_support':-.014}),('Risk Taker','Risikofreudig','mixed',{'attack':.03,'defense':-.018}),
('Patient','Geduldig','positive',{'status_resistance':.026,'accuracy':.014}),('Organized','Organisiert','positive',{'expedition_reward':.021,'defense':.015}),
('Observant','Beobachtungsstark','positive',{'accuracy':.025,'status_accuracy':.015}),('Curious','Neugierig','positive',{'status_accuracy':.025,'xp':.018}),
('Cultured','Kultiviert','positive',{'team_support':.023,'xp':.015}),('Humorous','Humorvoll','positive',{'team_support':.026,'status_resistance':.015}),
('Stubborn','Stur','mixed',{'defense':.029,'initiative':-.015}),('Calm','Gelassen','positive',{'status_resistance':.028,'evasion':.011}),
('Competitive','Konkurrenzorientiert','mixed',{'attack':.028,'team_support':-.012}),('Skeptical','Skeptisch','mixed',{'accuracy':.026,'status_resistance':-.012})]
traits=[]
for n,g,kind,mods in TRAITS:
 desc=n+' — fictional character personality characteristic; not determined by origin or appearance.'
 traits.append(dict(id='midnight_trait_'+slug(n),name=tr(n,g),name_de=g,description=desc,description_de=g+' — fiktionales Charaktermerkmal.',kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=[],groups={},effects=mods))
save('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
# All mechanics are optional and declarative. The Archive is a generic scenario
# collection rather than the species-only ecological compendium.
theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='themed',background='#161d25',text='#f2e9db',accent='#c7aa75',secondary='#8eb1b0',panel='#222c36',border='#5c5b63',sidebar='#192128',header='#28343d',buttonStart='#c8ad79',buttonEnd='#aa905e',buttonText='#20272a',muted='#c5b9ab',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',rarityColors=['#babfc5','#9dba95','#80afcb','#b4a1c4','#d9ba78','#be7c86'],vfxPalette={k:[motion,col] for k,motion,col in [('tactical','sparks','#c7bca6'),('precision','arrow','#dac69c'),('technical','arcane','#90b7bb'),('pressure','rays','#b4959f'),('impact','sparks','#c9ccd3'),('social','rays','#d2ad97'),('physical','slash','#bfc4cc'),('disruptive','vortex','#899eab'),('healing','heal','#a9c7aa'),('barrier','guard','#9db8d3')]})
arttheme=OUT/'.art-theme.json'
if arttheme.exists():theme.update(json.loads(arttheme.read_text()))
terms=[
('WORLD','MIDNIGHT SOCIETY','MIDNIGHT SOCIETY','MIDNIGHT SOCIETY','MIDNIGHT SOCIETY','MIDNIGHT SOCIETY'),
('Headquarters','Operations Center','Einsatzzentrale','Centre des opérations','Centro de operaciones','Centro operativo'),
('Recruit','Agent Recruitment','Agentenrekrutierung','Recrutement d’agents','Reclutamiento de agentes','Reclutamento agenti'),
('Recruitment','Agent Recruitment','Agentenrekrutierung','Recrutement d’agents','Reclutamiento de agentes','Reclutamento agenti'),
('Roster','Agent Dossiers','Agentendossiers','Dossiers des agents','Expedientes de agentes','Dossier degli agenti'),
('Factions','Organizations','Organisationen','Organisations','Organizaciones','Organizzazioni'),
('Faction','Organization','Organisation','Organisation','Organización','Organizzazione'),
('Campaign','Classified Operations','Geheime Operationen','Opérations classifiées','Operaciones clasificadas','Operazioni riservate'),
('Arena','Tactical Assessment','Taktische Beurteilung','Évaluation tactique','Evaluación táctica','Valutazione tattica'),
('Workshop','Gadget Laboratory','Gadgetlabor','Laboratoire de gadgets','Laboratorio de artilugios','Laboratorio gadget'),
('Inventory','Equipment Locker','Ausrüstungsschrank','Casier d’équipement','Armario de equipo','Armadio equipaggiamento'),
('Training','Agent Development','Agentenentwicklung','Développement des agents','Desarrollo de agentes','Sviluppo agenti'),
('Dungeons','Special Operations','Sonderoperationen','Opérations spéciales','Operaciones especiales','Operazioni speciali'),
('Raids','Critical Operations','Kritische Operationen','Opérations critiques','Operaciones críticas','Operazioni critiche'),
('Tower','The Black File','Die schwarze Akte','Le dossier noir','El archivo negro','Il fascicolo nero'),
('Endgame Tower','The Black File','Die schwarze Akte','Le dossier noir','El archivo negro','Il fascicolo nero'),
('Expeditions','Field Assignments','Außeneinsätze','Missions de terrain','Misiones de campo','Incarichi sul campo'),
('Contracts','Mission Briefings','Einsatzbesprechungen','Briefings de mission','Informes de misión','Briefing di missione'),
('Relationships','Professional Connections','Berufliche Kontakte','Relations professionnelles','Conexiones profesionales','Relazioni professionali'),
('Collection','Equipment Collection','Ausrüstungssammlung','Collection d’équipement','Colección de equipo','Collezione equipaggiamento'),
('Achievements','Distinguished Service','Besondere Verdienste','Service distingué','Servicio distinguido','Servizio distinto'),
('Mastery','Field Expertise','Feldexpertise','Expertise de terrain','Experiencia de campo','Competenza sul campo'),
('Classified Archive','Classified Archive','Geheimarchiv','Archives classifiées','Archivo clasificado','Archivio riservato')]
terminology={lang:{row[0]:row[i] for row in terms} for lang,i in [('en',1),('de',2),('fr',3),('es',4),('it',5)]}
for k,n,g,f,s,ii in terms:tr(n,g,f,s,ii)
save('config/theme.json',{'theme':theme,'terminology':terminology})
manifest=orig('manifest.json');manifest.update(id='midnight-society',name='Midnight Society',version='1.0.0',engine_versions=['1.12.x'],description='An original alternative mid-century espionage RPG of abstract information, preparation and alliances.',long_description='30 professions, 540 skills, 12 original organizations, 15 equipment slots, fictional Intel and Influence, bounded Exposure and noncombat operations.',genre='Retro Espionage / Cold War Thriller')
for k in ('species','frontier_systems','compendium','summons'):manifest['content'].pop(k,None)
manifest['content'].update(agent_identity='content/agent_identity.json',operations='content/operations.json',agent_network='content/agent_network.json',encounter_layers='content/encounter_layers.json')
if (OUT/'content/identity_rules.json').exists():manifest['content']['identity_rules']='content/identity_rules.json'
manifest['mechanics']=list(dict.fromkeys([x for x in manifest['mechanics'] if x not in ('frontier_systems','pacts','compendium','summoning')]+['agent_identity','operations','agent_network','encounter_layers']))
save('manifest.json',manifest)
locs={'de':de,'fr':fr,'es':es,'it':it}
for lang,d in locs.items():
 p=OUT/'locales'/f'{lang}.json';existing=json.loads(p.read_text()) if p.exists() else {}
 existing.update(d)
 for loc in (OUT/'.world-locales.json',OUT/'.identity-locales.json',OUT/'locales/.identity-locales.json'):
  if loc.exists():existing.update(json.loads(loc.read_text()).get(lang,{}))
 save('locales/'+lang+'.json',existing)
english={k:k for d in locs.values() for k in d};p=OUT/'locales/en.json'
if p.exists():english={**json.loads(p.read_text()),**english}
for loc in (OUT/'.world-locales.json',OUT/'.identity-locales.json',OUT/'locales/.identity-locales.json'):
 if loc.exists():english.update(json.loads(loc.read_text()).get('en',{}))
save('locales/en.json',english)
(OUT/'README.md').write_text('# Midnight Society · 1.0.0\n\nOriginal alternate 1960s–1970s fictional thriller RPG for Worldbound v1.12.x. All intelligence, attention, identity, gadget and information mechanics use abstract RPG values. Nothing is an instruction for actual surveillance, trespass, sabotage, fraud, espionage or weapons.\n\n30 professions, 540 abilities, 12 organizations, 15 equipment slots, 120 original game items, and 42 talent trees.\n')
print(f'Midnight Society: {len(classes)} classes, {len(skills)} skills, {len(equipment)} items, {len(trees)} talent trees.')
if __name__=='__main__':
 import runpy
 runpy.run_path(str(ROOT/'scripts/localize_midnight_core.py'))
