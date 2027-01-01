#!/usr/bin/env python3
"""Authored abstract RPG content for Embers of Resistance. No real tactics,
historical weapon models, clandestine procedures, or harm-based rewards."""
import json,re,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/embers_of_resistance'; OLD=ROOT/'modules/midnight-society'
def orig(k): return json.loads((OLD/k).read_text())
def save(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def title(s):return s.replace('_',' ').title()
loc={k:{} for k in ['en','de','fr','es','it']}
def tr(e,g=None,f=None,s=None,i=None):
 for l,v in zip(loc,[e,g,f,s,i]):loc[l][e]=v or e
 return e
# Explicit roles, all origins equally eligible. No demographic modifiers.
C=[
('Resistance Fighter','Widerstandskämpfer','Combattant de la résistance','Combatiente de resistencia','Combattente della resistenza','damage','support','physical','strength agility willpower'),
('Rifleman','Schütze','Fusilier','Fusilero','Fuciliere','damage','controller','ballistic','dexterity perception endurance'),
('Marksman','Präzisionsschütze','Tireur de précision','Tirador de precisión','Tiratore scelto','damage','controller','ballistic','perception dexterity discipline'),
('Scout','Späher','Éclaireur','Explorador','Esploratore','controller','support','physical','agility perception intelligence'),
('Guardian','Beschützer','Gardien','Guardián','Guardiano','tank','support','physical','vitality endurance willpower'),
('Veteran','Veteran','Vétéran','Veterano','Veterano','tank','damage','physical','endurance strength discipline'),
('Field Officer','Feldeinsatzleiter','Officier de terrain','Oficial de campo','Ufficiale sul campo','support','tank','physical','charisma willpower discipline'),
('Partisan','Partisan','Partisan','Partisano','Partigiano','damage','controller','environmental','strength endurance agility'),
('Field Medic','Sanitäter','Secouriste','Sanitario de campo','Soccorritore','healer','support','physical','intelligence dexterity willpower'),
('Doctor','Arzt','Médecin','Médico','Medico','healer','support','physical','intelligence discipline perception'),
('Nurse','Pflegekraft','Personnel infirmier','Personal de enfermería','Infermiere','healer','support','physical','willpower intelligence endurance'),
('Logistician','Logistiker','Logisticien','Logista','Logistico','support','healer','environmental','intelligence discipline endurance'),
('Quartermaster','Quartiermeister','Intendant','Intendente','Intendente','tank','support','physical','discipline intelligence endurance'),
('Mechanic','Mechaniker','Mécanicien','Mecánico','Meccanico','support','tank','environmental','dexterity intelligence discipline'),
('Radio Operator','Funker','Opérateur radio','Radiooperador','Operatore radio','support','controller','psychological','intelligence perception discipline'),
('Intelligence Analyst','Nachrichtenanalyst','Analyste du renseignement','Analista de inteligencia','Analista di intelligence','controller','support','psychological','intelligence perception willpower'),
('Code Specialist','Codespezialist','Spécialiste des codes','Especialista en códigos','Specialista dei codici','controller','support','psychological','intelligence discipline perception'),
('Courier','Kurier','Courrier','Mensajero','Corriere','support','tank','environmental','agility endurance willpower'),
('Observer','Beobachter','Observateur','Observador','Osservatore','controller','support','psychological','perception intelligence discipline'),
('Counterintelligence Specialist','Gegenaufklärungsspezialist','Spécialiste du contre-renseignement','Especialista en contrainteligencia','Specialista del controspionaggio','controller','support','psychological','intelligence perception discipline'),
('Civilian Organizer','Ziviler Organisator','Organisateur civil','Organizador civil','Organizzatore civile','support','healer','psychological','charisma intelligence willpower'),
('Journalist','Journalist','Journaliste','Periodista','Giornalista','controller','support','psychological','perception intelligence charisma'),
('Diplomat','Diplomat','Diplomate','Diplomático','Diplomatico','support','healer','psychological','charisma willpower discipline'),
('Teacher','Lehrer','Enseignant','Docente','Insegnante','support','healer','psychological','intelligence charisma willpower'),
('Underground Publisher','Untergrundverleger','Éditeur clandestin','Editor clandestino','Editore clandestino','support','controller','psychological','intelligence dexterity charisma'),
('Rescue Coordinator','Rettungskoordinator','Coordinateur des secours','Coordinador de rescate','Coordinatore dei soccorsi','healer','tank','physical','willpower charisma endurance'),
('Humanitarian','Humanitäre Hilfskraft','Humanitaire','Cooperante humanitario','Operatore umanitario','healer','support','physical','willpower endurance charisma'),
('Engineer','Ingenieur','Ingénieur','Ingeniero','Ingegnere','tank','support','environmental','intelligence discipline endurance'),
('Network Coordinator','Netzwerkkoordinator','Coordinateur de réseau','Coordinador de red','Coordinatore di rete','support','controller','psychological','intelligence charisma discipline'),
('Team Leader','Teamleiter','Chef d’équipe','Jefe de equipo','Caposquadra','support','tank','physical','charisma willpower perception')]
CIDS=[slug(c[0]) for c in C]
F=[
('French Resistance','Französischer Widerstand','Résistance française','Resistencia francesa','Resistenza francese','coordination and support','interlocking hands and brass circle','healing'),
('Polish Underground','Polnischer Untergrund','Résistance clandestine polonaise','Resistencia clandestina polaca','Resistenza clandestina polacca','resolve and solidarity','woven thread and ivory diamond','status_resistance'),
('Dutch Resistance','Niederländischer Widerstand','Résistance néerlandaise','Resistencia neerlandesa','Resistenza olandese','relief and civilian assistance','open doorway and olive leaves','healing'),
('Belgian Resistance','Belgischer Widerstand','Résistance belge','Resistencia belga','Resistenza belga','shared information','closed notebook and brass dot','accuracy'),
('Norwegian Resistance','Norwegischer Widerstand','Résistance norvégienne','Resistencia noruega','Resistenza norvegese','endurance and difficult terrain','mountain silhouette and brown ring','resistance'),
('Danish Resistance','Dänischer Widerstand','Résistance danoise','Resistencia danesa','Resistenza danese','civilian protection and relief','sheltering roof and blue line','defense'),
('Czechoslovak Underground','Tschechoslowakischer Untergrund','Résistance clandestine tchécoslovaque','Resistencia clandestina checoslovaca','Resistenza clandestina cecoslovacca','organization and communication','two abstract linked circles','initiative'),
('Yugoslav Resistance','Jugoslawischer Widerstand','Résistance yougoslave','Resistencia yugoslava','Resistenza jugoslava','persistence and teamwork','braided rope circle','status_resistance'),
('Greek Resistance','Griechischer Widerstand','Résistance grecque','Resistencia griega','Resistenza greca','adaptation and supplies','olive branch and stepping stones','resistance'),
('Italian Resistance','Italienischer Widerstand','Résistance italienne','Resistencia italiana','Resistenza italiana','flexibility and regional links','small arch and three lines','evasion'),
('German Anti-Fascist Network','Deutsches antifaschistisches Netzwerk','Réseau antifasciste allemand','Red antifascista alemana','Rete antifascista tedesca','civilian resistance and information','open book and single candle','status_accuracy'),
('International Volunteers','Internationale Freiwillige','Volontaires internationaux','Voluntarios internacionales','Volontari internazionali','cross-network cooperation','twelve linked abstract dots','healing')]
FIDS=[slug(f[0]) for f in F]
palette=['#9c9b7a','#b5a68d','#8aa19b','#b6a36e','#849197','#a1b5b4','#a6a391','#a38d80','#9ba480','#c6ab88','#a79c93','#b7b28a']
factions={};sets={};synergies=[]
for i,(n,g,f,s,ii,special,motif,stat) in enumerate(F):
 id=FIDS[i];tr(n,g,f,s,ii);desc='A fictional regional network inspired by resistance history, specializing in '+special+'. The organizational bonus reflects game training and cooperation, never nationality or origin.'
 factions[id]={'id':id,'name':n,'description':desc,'theme':motif,'color':palette[i],'bonus_stat':stat,'bonus_two':.024,'bonus_three':.032,'bonus_four':.04,'bonus_five':.048,'set_id':'network_'+id,'set_name':n+' Kit','name_pool':'international','icon_prompt':'Centered invented non-political relief emblem: '+motif+', aged brass and enamel, medium gray, no text or real historical insignia','relations':{FIDS[(i+3)%12]:'Shares support and training opportunities.',FIDS[(i+7)%12]:'Maintains independent organizational priorities.'}}
 sets['network_'+id]={'name':n+' Kit','theme':motif,'bonuses':{'2':{'initiative':2},'4':{'defense':2,'status_resistance':.007}},'boss_only':True,'faction_only':True,'faction_id':id}
 synergies.append({'id':'embers_network_'+id,'name':n+' Solidarity','description':'Two members share a bounded organization bonus.','groups':[],'faction_groups':[[id]],'distinct_classes':0,'distinct_factions':0,'faction_min':2,'effects':[{'type':'stat','stat':stat,'power':.024}]})
for a,b,stat in [('field_medic','guardian','healing'),('doctor','nurse','status_resistance'),('radio_operator','network_coordinator','initiative'),('logistician','quartermaster','defense'),('teacher','journalist','accuracy'),('humanitarian','rescue_coordinator','healing'),('engineer','mechanic','defense'),('diplomat','civilian_organizer','status_resistance'),('team_leader','field_officer','initiative'),('observer','intelligence_analyst','status_accuracy'),('courier','underground_publisher','evasion'),('veteran','resistance_fighter','defense')]:
 synergies.append({'id':'embers_pair_'+a+'_'+b,'name':title(a)+' & '+title(b),'description':'Complementary professionals share a small advantage.','groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.026}]})
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s:1 for s in FIDS},label='Network',label_plural='Networks',group_label='Network',tiers=[[0,'New Contact'],[15,'Volunteer'],[50,'Colleague'],[120,'Trusted'],[250,'Recognized'],[450,'Distinguished Service']],shop_supplies={'id':'supplies','name':'Community Supply Case','tier':1,'cost':4,'kind':'materials','materials':{'cloth':5,'leather':4,'medical_fabric':2,'paper':1}})
save('content/factions.json',fd);save('content/compatibility.json',{'version':1,'rules':[]});save('content/synergies.json',synergies)
DAMAGE=['physical','ballistic','blast','environmental','psychological']
for row in [('physical','Physisch','Physique','Físico','Fisico'),('ballistic','Ballistisch','Balistique','Balístico','Balistico'),('blast','Druckwirkung','Souffle','Onda','Onda'),('environmental','Umwelt','Environnement','Entorno','Ambiente'),('psychological','Psychologisch','Psychologique','Psicológico','Psicologico')]:tr(*row)
resources=[]
for id,n,g,f,s,ii,col,ma,sta,rg in [('focus','Focus','Fokus','Concentration','Concentración','Concentrazione','#bcb58e',10,7,2),('stamina','Stamina','Ausdauer','Endurance','Resistencia','Resistenza','#97a479',10,7,2),('resolve','Resolve','Entschlossenheit','Détermination','Determinación','Determinazione','#c0a394',10,6,1),('morale','Morale','Moral','Moral','Moral','Morale','#c8ae7a',10,6,0)]:
 resources.append({'id':id,'name':tr(n,g,f,s,ii),'color':col,'max':ma,'start':sta,'regen':rg,'action_gain':0,'regen_timing':'round','description':'Bounded individual RPG resource.','icon_prompt':'Single centered original relief-themed emblem for '+n+', aged brass and paper, neutral gray, no writing'})
save('content/combat_resources.json',{'definitions':resources,'classes':{x:[r['id'] for r in resources] for x in CIDS},'groups':{'faction':{}},'default':[r['id'] for r in resources],'ap_mode':'both'})
classes=[]
for i,(n,g,f,s,ii,role,second,typ,attrs) in enumerate(C):
 cid=CIDS[i];tr(n,g,f,s,ii)
 resource='focus' if role=='controller' else 'stamina' if role in ('damage','tank') else 'resolve'
 stat='defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'initiative' if role=='support' else 'attack'
 classes.append(dict(id=cid,name=n,role=role,secondary_role=second,role_label=role.title(),description=n+' contributes equally to survival, community service, and team objectives through abstract RPG actions.',preferred=attrs.split(),tags=[typ,role,'resistance'],mastery=[n+' Expertise','taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role=='support' else 'damage',stat],icon='target',portrait_hint='Adult fictional 1940s European '+n.lower()+' in practical period-appropriate clothes, understated documentary portrait, no insignia or weapons',icon_prompt='Single centered fictional badge representing '+n+', aged brass enamel and paper, gray background, no text, weapon or real insignia',gear_recommendation='Compatible period-inspired protective, medical, communication and personal items.',resource=resource,allowed_factions=FIDS))
save('content/classes.json',classes);save('content/mastery.json',{c['id']:c['mastery'] for c in classes});save('content/damage_types.json',DAMAGE)
for x in ('balancing','rarity','character_rules','chronicle'):save('content/'+x+'.json',orig('content/'+x+'.json'))
ch=orig('content/chronicle.json');ch['events']+=['first_mission','humanitarian_service','support_assignment','international_cooperation','campaign_completed','personal_milestone'];save('content/chronicle.json',ch)
STATUS=[
('stunned','Disoriented','Desorientiert','Désorienté','Desorientado','Disorientato','negative','psychological',{},0,0,{'stun':True}),
('weakened','Weakened','Geschwächt','Affaibli','Debilitado','Indebolito','negative','physical',{'attack':-.12},0,0,{}),
('exposed','Exposed','Ungeschützt','Exposé','Expuesto','Esposto','negative','physical',{'defense':-.12},0,0,{}),
('marked','Observed','Beobachtet','Observé','Observado','Osservato','negative','psychological',{'damage_taken':.09},0,0,{}),
('slowed','Slowed','Verlangsamt','Ralenti','Ralentizado','Rallentato','negative','environmental',{'initiative':-.12},0,0,{}),
('silenced','Interrupted','Unterbrochen','Interrompu','Interrumpido','Interrotto','negative','psychological',{},0,0,{'silence':True}),
('blinded','Uncertain','Unsicher','Incertain','Incierto','Incerto','negative','psychological',{'accuracy':-.10},0,0,{}),
('feared','Distressed','Belastet','Affligé','Angustiado','Angosciato','negative','psychological',{'status_accuracy':-.06,'initiative':-.06},0,0,{}),
('guarded','Guarded','Geschützt','Gardé','Protegido','Protetto','positive','physical',{'defense':.13},0,0,{}),
('inspired','Inspired','Inspiriert','Inspiré','Inspirado','Ispirato','positive','psychological',{'accuracy':.04,'status_resistance':.07},0,0,{}),
('fortified','Fortified','Verstärkt','Renforcé','Reforzado','Rinforzato','positive','physical',{'defense':.14},0,0,{}),
('warded','Prepared','Vorbereitet','Préparé','Preparado','Preparato','positive','psychological',{'status_resistance':.12},0,0,{}),
('regenerating','Recovery Period','Erholungsphase','Période de rétablissement','Período de recuperación','Periodo di recupero','positive','physical',{},0,.026,{}),
('haste','Ready','Bereit','Prêt','Listo','Pronto','positive','psychological',{'initiative':.12},0,0,{}),
('cloaked','Concealed','Geschützt verborgen','Dissimulé','Oculto','Nascosto','positive','physical',{'evasion':.11},0,0,{}),
('temporary_immunity','Brief Immunity','Kurze Immunität','Immunité brève','Inmunidad breve','Immunità breve','positive','psychological',{},0,0,{'immunity':True}),
('suppressed','Suppressed','Unter Druck','Sous pression','Bajo presión','Sotto pressione','negative','psychological',{'accuracy':-.13},0,0,{}),
('disoriented','Disoriented Focus','Orientierungslos','Désorientation','Desorientación','Disorientamento','negative','psychological',{'status_accuracy':-.10},0,0,{}),
('exhausted','Exhausted','Erschöpft','Épuisé','Agotado','Esausto','negative','environmental',{'initiative':-.08,'evasion':-.04},.008,0,{}),
('shaken','Shaken','Erschüttert','Ébranlé','Conmocionado','Scosso','negative','psychological',{'accuracy':-.06,'initiative':-.06},0,0,{}),
('protected','Protected','Abgesichert','À l’abri','A resguardo','Al riparo','positive','physical',{'damage_taken':-.10},0,0,{}),
('stabilized','Stabilized','Stabilisiert','Stabilisé','Estabilizado','Stabilizzato','positive','physical',{'status_resistance':.1},0,.012,{}),
('focused','Focused','Fokussiert','Concentré','Concentrado','Concentrato','positive','psychological',{'accuracy':.09,'crit':.04},0,0,{}),
('entrenched','Secure Position','Gesicherte Lage','Position sûre','Posición segura','Posizione sicura','positive','physical',{'defense':.1,'damage_taken':-.05},0,0,{}),
('demoralized','Demoralized','Demoralisiert','Démoralisé','Desmoralizado','Demoralizzato','negative','psychological',{'status_resistance':-.08,'initiative':-.05},0,0,{}),
('coordinated','Coordinated','Koordiniert','Coordonné','Coordinado','Coordinato','positive','psychological',{'initiative':.08,'evasion':.03},0,0,{}),
('concealed','Sheltered','Geborgen','Abrité','Resguardado','Riparato','positive','physical',{'evasion':.07,'damage_taken':-.05},0,0,{}),
('recovering','Recovering','Sich erholend','En rétablissement','Recuperándose','In ripresa','positive','physical',{},0,.023,{}),
('determined','Determined','Entschlossen','Déterminé','Decidido','Determinato','positive','psychological',{'status_resistance':.1,'initiative':.04},0,0,{}),
('counterattack','Reactive Guard','Reaktive Abwehr','Garde réactive','Guardia reactiva','Guardia reattiva','positive','physical',{},0,0,{'counter':True}),
('bleeding','Injured','Verletzt','Blessé','Herido','Ferito','negative','physical',{},.016,0,{}),
('rooted','Delayed','Verzögert','Retardé','Retrasado','Ritardato','negative','environmental',{'initiative':-.12},0,0,{}),
('burning','Environmental Strain','Umweltbelastung','Contrainte environnementale','Esfuerzo ambiental','Stress ambientale','negative','environmental',{},.018,0,{}),
('poisoned','Debilitated','Beeinträchtigt','Affaibli temporairement','Afectado','Debilitato','negative','physical',{},.012,0,{})]
stdefs=[];stn={}
for id,n,g,f,s,ii,kind,typ,mods,dot,hot,flags in STATUS:
 tr(n,g,f,s,ii);stn[id]=n
 desc=n+': '+('; '.join([f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()]+([f'{dot*100:.1f}% health lost per turn'] if dot else [])+([f'{hot*100:.1f}% health recovered per turn'] if hot else [])) or 'A bounded temporary game effect.')
 stdefs.append(dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=desc,icon_prompt='Single centered original brass and enamel emblem for '+n+', medium gray, no writing or historical insignia',**flags))
save('content/status_effects.json',stdefs)
thresholds=[{'id':k,'name':title(k),'at':i*20,'description':'Bounded information state for fictional dialogue.','mods':{},'opponent_intel':0} for i,k in enumerate(['unknown','observed','suspected','identified','compromised'])]
RULES=[
('winter_strain','Winter Strain',2,45,[],{'round':2},{'initiative':-.04},{'resource_regen':{'stamina':-1}}),
('community_support','Community Support',2,50,[],{'round':3},{'healing':.05},{}),
('quiet_interval','Quiet Interval',2,55,[],{'round':4},{'status_resistance':.05},{'clear_statuses':['shaken']}),
('shared_readiness','Shared Readiness',2,55,[],{'round':5},{'initiative':.05},{}),
('recovery_period','Recovery Period',2,45,[],{'round':3},{'healing':.07},{'resource_regen':{'resolve':1}}),
('limited_resources','Limited Resources',2,50,[],{'round':6},{'accuracy':-.035},{}),
('harmonious_network','Harmonious Network',2,60,[],{'phase':2},{'status_resistance':.06},{'resource_regen':{'focus':1}}),
('protected_space','Protected Space',2,65,[],{'round':7},{'damage_taken':-.045},{})]
rulesdefs=[{'id':id,'name':n,'description':'Temporary, bounded fictional scenario condition.','duration':d,'priority':p,'conflicts':conf,'trigger':trigger,'mods':mods,**extra} for id,n,d,p,conf,trigger,mods,extra in RULES]
combos=[]
for i,(status,typ,extra,n) in enumerate([('marked','physical','exposed','Shared Assessment'),('suppressed','ballistic','slowed','Combined Effort'),('exhausted','environmental','weakened','Endurance Challenge')]):
 combos.append({'id':'embers_combo_'+str(i),'name':n,'required_statuses':[status],'damage_types':[typ],'require_partner':True,'bonus_damage':.07,'effects':[{'op':'status','status':extra,'duration':1,'chance':.6}],'consume_statuses':[status],'cooldown':2,'max_per_turn':1})
morale=[]
for id,n,at,ini,res,sup,rg in [('strained','Strained',0,-.06,-.04,0,-1),('low','Low',25,-.025,-.02,0,0),('steady','Steady',45,0,0,0,0),('hopeful','Hopeful',65,.025,.025,.04,0),('strong','Strong',85,.05,.05,.07,1)]:
 morale.append({'id':id,'name':n,'description':'Temporary support and confidence state, never a judgment of courage.','at':at,'initiative':ini,'status_resistance':res,'team_support':sup,'focus_regen_delta':rg})
save('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Basic Action','Basisaktion','Action de base','Acción básica','Azione base'),'disarm_types':['physical','ballistic'],'revive_cap':0,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2,'encounter':{'stability_name':'Network Readiness','initial_stability':78,'round_delta':0,'individual_initial':70,'individual_round_delta':0,'max_active':2,'max_layers':6,'rules':rulesdefs},'operations':{'intel_resource':'focus','influence_resource':'resolve','team_intel_max':20,'team_intel_start':0,'team_influence_max':20,'team_influence_start':0,'exposure_start':0,'exposure_thresholds':thresholds,'negotiation':{'enabled':True,'round_limit':10,'goal':14}},'team_support':{'morale_resource':'morale','resolve_resource':'resolve','focus_resource':'focus','coordination_max':20,'coordination_start':2,'supplies_max':20,'supplies_start':8,'psychological_types':['psychological'],'morale_tiers':morale,'diversity':[{'networks':2,'coordination_start':1,'initiative':0,'status_resistance':0,'team_support':0},{'networks':3,'coordination_start':1,'initiative':.018,'status_resistance':0,'team_support':0},{'networks':4,'coordination_start':2,'initiative':.018,'status_resistance':.027,'team_support':0},{'networks':5,'coordination_start':2,'initiative':.018,'status_resistance':.027,'team_support':.035}]}})
# 30 curricula, 18 distinct abilities per career. Titles are locally composed
# from professionally appropriate class nouns and translated effect archetypes.
# Actual mechanics vary by role, operation type, resource, timing, target,
# status, shared coordination/supply cost and objective progress.
LEX={
'attack':('Measured Action','Besonnene Aktion','Action mesurée','Acción mesurada','Azione misurata'),
'pressure':('Steady Pressure','Beständiger Druck','Pression constante','Presión constante','Pressione costante'),
'area':('Collective Response','Gemeinsame Reaktion','Réponse collective','Respuesta colectiva','Risposta collettiva'),
'precision':('Focused Response','Fokussierte Reaktion','Réponse ciblée','Respuesta enfocada','Risposta mirata'),
'delay':('Brief Interruption','Kurze Unterbrechung','Brève interruption','Interrupción breve','Breve interruzione'),
'dispel':('Remove Advantage','Vorteil aufheben','Retirer l’avantage','Eliminar ventaja','Rimuovere vantaggio'),
'defend':('Steady Protection','Beständiger Schutz','Protection constante','Protección constante','Protezione costante'),
'protect':('Protect Companion','Gefährten schützen','Protéger un compagnon','Proteger compañero','Proteggere compagno'),
'teamshield':('Common Shelter','Gemeinsamer Schutz','Abri commun','Refugio común','Riparo comune'),
'counter':('Reactive Protection','Reaktiver Schutz','Protection réactive','Protección reactiva','Protezione reattiva'),
'heal':('First Aid','Erste Hilfe','Premiers secours','Primeros auxilios','Primo soccorso'),
'teamheal':('Shared Recovery','Gemeinsame Erholung','Rétablissement collectif','Recuperación colectiva','Recupero collettivo'),
'cleanse':('Reassure','Beruhigen','Rassurer','Tranquilizar','Rassicurare'),
'stabilize':('Stabilize','Stabilisieren','Stabiliser','Estabilizar','Stabilizzare'),
'supply':('Emergency Supplies','Notvorräte','Réserves d’urgence','Suministros de emergencia','Scorte di emergenza'),
'gift':('Resource Sharing','Ressourcen teilen','Partage de ressources','Compartir recursos','Condivisione risorse'),
'brief':('Field Coordination','Einsatzkoordination','Coordination de terrain','Coordinación de campo','Coordinamento sul campo'),
'hope':('Words of Hope','Worte der Hoffnung','Paroles d’espoir','Palabras de esperanza','Parole di speranza'),
'rally':('Rally the Resistance','Widerstand vereinen','Rassembler la résistance','Reunir la resistencia','Riunire la resistenza'),
'evacuate':('Emergency Evacuation','Notfallevakuierung','Évacuation d’urgence','Evacuación de emergencia','Evacuazione d’emergenza'),
'withdraw':('Orderly Withdrawal','Geordneter Rückzug','Retrait ordonné','Retirada ordenada','Ritiro ordinato'),
'intel':('Watchful Eye','Wachsames Auge','Œil vigilant','Mirada atenta','Occhio vigile'),
'links':('Connect the Records','Berichte verbinden','Relier les dossiers','Vincular registros','Collegare documenti'),
'technical':('Restore Readiness','Bereitschaft erneuern','Rétablir la préparation','Restaurar preparación','Ripristinare preparazione'),
'dialogue':('Constructive Dialogue','Konstruktiver Dialog','Dialogue constructif','Diálogo constructivo','Dialogo costruttivo'),
'reveal':('Shared Assessment','Gemeinsame Einschätzung','Évaluation collective','Evaluación colectiva','Valutazione collettiva'),
'reserve':('Prepared Reserve','Vorbereitete Reserve','Réserve préparée','Reserva preparada','Riserva preparata'),
'passive':('Steady Hands','Ruhige Hände','Mains sûres','Manos firmes','Mani salde'),
'survival':('Last Stand','Letzte Reserve','Dernière réserve','Última reserva','Ultima riserva'),
'courage':('Shared Courage','Gemeinsamer Mut','Courage partagé','Valor compartido','Coraggio condiviso'),
'burst':('Decisive Effort','Entscheidende Anstrengung','Effort décisif','Esfuerzo decisivo','Sforzo decisivo'),
'ultimate':('Resolute Effort','Entschlossene Anstrengung','Effort résolu','Esfuerzo decidido','Sforzo risoluto'),
'area_ultimate':('United Response','Vereinte Reaktion','Réponse unie','Respuesta unida','Risposta unita'),
'ultimate_heal':('Emergency Relief','Nothilfe','Secours d’urgence','Auxilio de emergencia','Soccorso d’emergenza'),
'ultimate_ward':('Safe Together','Gemeinsam sicher','Ensemble en sécurité','Juntos a salvo','Insieme al sicuro'),
'ultimate_network':('United Network','Vereintes Netzwerk','Réseau uni','Red unida','Rete unita'),
'transfer':('Aid Exchange','Hilfsaustausch','Échange d’aide','Intercambio de ayuda','Scambio di aiuti'),
'immunity':('Steady Resolve','Ruhige Entschlossenheit','Détermination calme','Determinación serena','Determinazione calma'),
'deescalate':('Calm the Situation','Situation beruhigen','Apaiser la situation','Calmar la situación','Calmare la situazione'),
'hold':('Hold the Line','Position halten','Tenir bon','Mantener la posición','Tenere la posizione'),
'suppress':('Suppressive Fire','Unterdrückungsfeuer','Tir de suppression','Fuego de supresión','Fuoco di soppressione'),
'care':('Preventive Care','Vorsorge','Soins préventifs','Atención preventiva','Cura preventiva')
}
OPEN=[
['attack','hold','hope','protect'],['suppress','attack','defend','brief'],['precision','intel','attack','protect'],['intel','reveal','evacuate','links'],['hold','protect','teamshield','counter'],['defend','counter','attack','hope'],['brief','rally','hold','dialogue'],['attack','area','withdraw','reserve'],
['heal','stabilize','evacuate','supply'],['heal','care','teamheal','cleanse'],['heal','cleanse','hope','stabilize'],['supply','gift','technical','evacuate'],['reserve','teamshield','supply','protect'],['technical','gift','defend','supply'],
['brief','intel','links','transfer'],['intel','reveal','links','delay'],['links','technical','intel','brief'],['evacuate','withdraw','transfer','gift'],['intel','reveal','brief','protect'],['reveal','dispel','delay','links'],
['dialogue','rally','evacuate','hope'],['links','intel','dialogue','hope'],['dialogue','deescalate','hope','immunity'],['hope','brief','dialogue','cleanse'],['links','dialogue','technical','rally'],['evacuate','protect','heal','withdraw'],['heal','supply','hope','evacuate'],['technical','teamshield','defend','supply'],['brief','links','rally','transfer'],['rally','hold','brief','courage']]
PATHS={
'damage':['attack','area','supply','delay','passive','precision','counter','withdraw','protect','burst','ultimate','area_ultimate'],
'controller':['pressure','reveal','links','delay','passive','dispel','brief','technical','protect','deescalate','ultimate_network','ultimate_ward'],
'healer':['teamheal','heal','care','gift','passive','cleanse','protect','stabilize','evacuate','teamshield','ultimate_heal','ultimate_ward'],
'tank':['defend','teamshield','protect','counter','passive','cleanse','hold','technical','attack','care','ultimate_ward','ultimate'],
'support':['gift','hope','brief','intel','passive','dialogue','links','technical','evacuate','rally','ultimate_heal','ultimate_network']}
# exact requested display labels only used once (one designated canonical skill).
CANONICAL={'hold':(4,0),'heal':(8,0),'rally':(6,1),'suppress':(1,0),'intel':(3,0),'survival':(5,4),'evacuate':(25,0),'brief':(14,0),'passive':(8,4),'hope':(23,0),'courage':(29,3),'supply':(11,0)}
skills=[]
def eff(op,power,**kw): return {'op':op,'power':power,**kw}
def hit(typ,power,**kw):return eff('damage',round(power,5),type=typ,**kw)
def st(s,d=2,ch=.72,**kw):return {'op':'status','status':s,'duration':d,'chance':ch,**kw}
def add(i,j,code):
 c=classes[i];cid=c['id'];role=c['role'];typ=C[i][7];resource=c['resource'];p=.92+(i*18+j)/4500
 label=LEX[code];class_names=C[i][:5]
 # Titles explicitly distinguish mechanic and specialization; repeat effect
 # archetypes in different roles have differing resources, statuses and values.
 n=label[0] if CANONICAL.get(code)==(i,j) else f'{class_names[0]} · {label[0]} {["","II","III"][sum(a["name"].startswith(class_names[0]+" · "+label[0]) for a in skills)%3]}'.strip()
 nn=[n]+[label[k] if CANONICAL.get(code)==(i,j) else n.replace(class_names[0],class_names[k],1).replace(label[0],label[k],1) for k in range(1,5)]
 tr(*nn)
 cat,target,ap,cd,cost='direct','enemy',2,1,1
 mod=None;oper=None;effects=[]
 # Numerical variation underlies distinct per-class progression; no descriptions
 # of actual combat, covert activities, weapons, or medical procedures.
 h=lambda x,**kw:hit(typ,x*p,**kw)
 neg=['suppressed','disoriented','shaken','exposed','exhausted','slowed','demoralized','marked'][i%8]
 buff=['determined','protected','stabilized','focused','entrenched','coordinated','concealed','recovering','inspired'][i%9]
 sup=lambda x:round(x+(i*18+j)/20000,5)
 # Effects never include supernatural revival.
 if code=='attack':
  effects=[h(1.13),st(neg,1,.48)];mod={'coordination_delta':1}
 elif code=='precision':
  effects=[h(1.22,crit_bonus=.08),st('marked',1,.5)];mod={'coordination_delta':1};resource='focus'
 elif code=='suppress':
  effects=[h(.91),st('suppressed',2,.76)];mod={'target_morale_delta':-1}
 elif code=='pressure':
  cat='control';effects=[hit('psychological',.85*p),st('shaken',2,.58)];mod={'coordination_delta':1};resource='focus'
 elif code=='area':
  cat,target,ap,cd,cost='area','all_enemies',3,2,2;effects=[h(.56),st(neg,1,.52)];mod={'coordination_delta':1}
 elif code=='delay':
  cat='control';cd=2;effects=[h(.58),st('slowed',2,.74),eff('drain_ap',1)]
 elif code=='dispel':
  cat='control';cd=2;effects=[h(.63),eff('dispel',1),st(neg,1,.56)]
 elif code=='defend':
  cat,target,ap,cd,cost='buff','self',2,2,1;effects=[eff('shield',sup(.19)),st('entrenched',2,1)];mod={'morale_delta':1}
 elif code=='hold':
  cat,target,ap,cd,cost='buff','all_allies',3,3,2;effects=[eff('shield',sup(.075)),st('guarded',2,1)];mod={'coordination_delta':1,'progress':{'protection':1}}
 elif code=='protect':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('shield',sup(.18)),st('protected',2,1)];mod={'target_morale_delta':1,'progress':{'protection':2}}
 elif code=='teamshield':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('shield',sup(.09)),st('protected',2,1)];mod={'coordination_cost':1,'progress':{'protection':2}}
 elif code=='counter':
  cat,target,cd='buff','self',2;effects=[st('entrenched',2,1),st('counterattack',2,1),eff('shield',sup(.047))]
 elif code=='heal':
  cat,target,ap,cd,cost='support','ally',2,1,1;effects=[eff('heal',sup(.22)),st('stabilized',1,1)];mod={'supplies_cost':1,'progress':{'aid':2},'target_morale_delta':1}
 elif code=='teamheal':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('heal',sup(.095)),st('recovering',2,1)];mod={'supplies_cost':2,'progress':{'aid':3}}
 elif code=='cleanse':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',2),eff('heal',sup(.075)),st('determined',1,1)];mod={'target_morale_delta':1}
 elif code=='stabilize':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('heal',sup(.15)),eff('shield',sup(.065)),st('stabilized',2,1)];mod={'supplies_cost':1,'progress':{'aid':2}}
 elif code=='care':
  cat,target,ap,cd,cost='support','all_allies',2,3,2;effects=[eff('shield',sup(.052)),st('recovering',2,1)];mod={'supplies_cost':1,'progress':{'aid':1}}
 elif code=='supply':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('resource',2,resource='stamina'),eff('resource',1,resource='resolve'),eff('shield',sup(.04))];mod={'supplies_delta':2,'coordination_delta':1}
 elif code=='gift':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('resource',2,resource='focus'),st('inspired',1,1),eff('heal',sup(.045))];mod={'coordination_delta':1}
 elif code=='transfer':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='focus';effects=[eff('transfer_resource',2,resource='resolve',direction='give'),st('coordinated',2,1),eff('shield',sup(.04))];mod={'supplies_delta':1,'coordination_delta':2}
 elif code=='brief':
  cat,target,ap,cd,cost='buff','all_allies',2,2,1;resource='focus';effects=[st('coordinated',2,1),st('haste',1,1),eff('shield',sup(.035))];mod={'coordination_delta':2,'progress':{'relay':1}}
 elif code=='hope':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',1),eff('heal',sup(.075)),st('determined',2,1)];mod={'target_morale_delta':2,'coordination_delta':1}
 elif code=='rally':
  cat,target,ap,cd,cost='buff','all_allies',2,3,2;effects=[st('inspired',2,1),eff('resource',1,resource='morale'),eff('shield',sup(.03))];mod={'coordination_delta':2}
 elif code=='evacuate':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('shield',sup(.12)),st('concealed',2,1),eff('heal',sup(.05))];mod={'target_morale_delta':1,'progress':{'evacuation':2}}
 elif code=='withdraw':
  cat,target,ap,cd,cost='support','all_allies',2,3,2;effects=[st('concealed',2,1),eff('shield',sup(.06)),eff('resource',1,resource='stamina')];mod={'coordination_cost':1,'progress':{'withdrawal':2}}
 elif code=='intel':
  cat,target,ap,cd,cost='support','self',1,2,0;resource='focus';effects=[eff('resource',2,resource='focus'),st('focused',2,1),eff('shield',sup(.025))];mod={'coordination_delta':1,'progress':{'relay':1}};oper={'team_intel_delta':2}
 elif code=='links':
  cat,target,ap,cd,cost='support','self',2,2,1;resource='focus';effects=[eff('resource',1,resource='focus'),st('focused',1,1),eff('shield',sup(.04))];mod={'progress':{'relay':2}};oper={'objective_progress':{'links':1+(i%2)},'team_intel_delta':1}
 elif code=='technical':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='focus';effects=[eff('shield',sup(.10)),st('coordinated',2,1)];mod={'supplies_delta':1};oper={'objective_progress':{'technical':1+(i%2)},'team_intel_delta':1}
 elif code=='dialogue':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='resolve';effects=[eff('heal',sup(.065)),st('inspired',2,1),eff('resource',1,resource='resolve')];mod={'target_morale_delta':1};oper={'team_influence_delta':2,'negotiation_power':2}
 elif code=='reveal':
  cat,target,ap,cd,cost='debuff','enemy',2,2,2;resource='focus';effects=[hit('psychological',.45*p),st(neg,1,.62),st('focused',1,1,to='self')];mod={'progress':{'relay':1}};oper={'reveal':['resistances','intent','passives'][i%3],'team_intel_delta':1,'team_intel_cost':1}
 elif code=='reserve':
  cat,target,ap,cd,cost='support','self',1,3,1;effects=[eff('resource',2,resource='stamina'),st('determined',2,1),eff('shield',sup(.07))];mod={'supplies_delta':1}
 elif code=='passive':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('passive_mod',sup(.032),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),eff('passive_type',sup(.055),type=typ)]
 elif code=='survival':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('survive',sup(.13)),eff('passive_mod',sup(.025),stat='defense')]
 elif code=='courage':
  cat,target,ap,cd,cost='support','all_allies',2,3,2;effects=[st('determined',2,1),eff('resource',1,resource='morale'),eff('heal',sup(.04))];mod={'coordination_cost':2,'coordination_delta':1}
 elif code=='burst':
  ap,cd,cost=3,3,3;effects=[h(1.42),st(neg,2,.65)];mod={'coordination_cost':1}
 elif code=='ultimate':
  ap,cd,cost=4,4,4;effects=[h(1.60),st(neg,2,.7)];mod={'coordination_cost':2}
 elif code=='area_ultimate':
  cat,target,ap,cd,cost='area','all_enemies',4,4,4;effects=[h(.81),hit('physical',.22*p),st(neg,2,.58)];mod={'coordination_cost':2}
 elif code=='ultimate_heal':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('heal',sup(.16)),eff('cleanse',1),st('recovering',2,1)];mod={'supplies_cost':2,'progress':{'aid':3}}
 elif code=='ultimate_ward':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('shield',sup(.145)),st('entrenched',2,1),eff('resource',1,resource='resolve')];mod={'coordination_cost':2,'progress':{'protection':3}}
 elif code=='ultimate_network':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('shield',sup(.10)),eff('heal',sup(.08)),st('coordinated',2,1),eff('resource',1,resource='morale')];mod={'coordination_cost':2,'progress':{'relay':3},'supplies_delta':1};oper={'team_influence_delta':2,'negotiation_power':3}
 elif code=='immunity':
  cat,target,ap,cd,cost='support','ally',2,3,2;effects=[st('temporary_immunity',1,1),eff('shield',sup(.09))];mod={'target_morale_delta':1}
 elif code=='deescalate':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',1),eff('heal',sup(.13)),st('determined',1,1)];mod={'target_morale_delta':1};oper={'team_influence_delta':1,'negotiation_power':1}
 else:raise ValueError(code)
 if code=='brief' and CANONICAL.get(code)==(i,j):mod.update(coordination_cost=1,cooldown_relief=1)
 if code=='courage':mod['affinity_morale']=1
 if j>=16 and mod:mod['morale_min']=40 if i%2 else 35
 rank,lv=([(1,1)]*4+[(1,6),(1,8),(1,11),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)])[j]
 if cat=='passive':cost=0
 # Localized complete numeric descriptions; terms are abstract game effects.
 verb={
 'damage':('Impact','Wirkung','Impact','Impacto','Impatto'),
 'status':('Status','Status','État','Estado','Stato'),
 'heal':('Recovery','Erholung','Rétablissement','Recuperación','Recupero'),
 'shield':('Protection','Schutz','Protection','Protección','Protezione'),
 'resource':('Resource','Ressource','Ressource','Recurso','Risorsa'),
 'passive_mod':('Passive bonus','Passiver Bonus','Bonus passif','Bono pasivo','Bonus passivo'),
 'passive_type':('Type bonus','Typbonus','Bonus de type','Bono de tipo','Bonus di tipo'),
 'cleanse':('Remove conditions','Zustände entfernen','Retirer les états','Eliminar estados','Rimuovere stati'),
 'dispel':('Remove advantages','Vorteile entfernen','Retirer les avantages','Eliminar ventajas','Rimuovere vantaggi'),
 'drain_ap':('Action points','Aktionspunkte','Points d’action','Puntos de acción','Punti azione'),
 'survive':('Emergency reserve','Notreserve','Réserve d’urgence','Reserva de emergencia','Riserva di emergenza'),
 'transfer_resource':('Share resource','Ressource teilen','Partager ressource','Compartir recurso','Condividere risorsa')}
 def desc(l,li):
  segments=[]
  for e in effects:
   op=e['op'];pr=e.get('power',0);lbl=verb[op][li]
   if op=='status':segments.append(f"{lbl}: {loc[l].get(stn[e['status']],stn[e['status']])} ({e['duration']}; {e['chance']:.0%})")
   elif op=='damage':segments.append(f"{lbl} {loc[l].get(e['type'],e['type'])} ×{pr:.3f}")
   elif op in ('heal','shield','survive','passive_type','passive_mod'):segments.append(f'{lbl} {pr:.1%} '+(e.get('stat') or loc[l].get(e.get('type',''),'') or 'HP'))
   else:segments.append(f"{lbl} {pr} "+loc[l].get(title(e.get('resource','')),title(e.get('resource',''))))
  for dct in (mod,oper):
   if dct:
    for k,v in dct.items():segments.append(f"{loc[l].get(title(k),title(k))}: {v}")
  return nn[li]+' — '+'; '.join(segments)
 descriptions=[desc(l,k) for k,l in enumerate(loc)]
 tr(*descriptions)
 a={'id':'embers_'+cid+'_'+str(j+1),'name':n,'description':descriptions[0],'category':cat,'target':target,'rank':rank,'level':lv,'ap':ap,'cooldown':cd,'max_level':5,'accuracy':.94 if target in ('enemy','all_enemies') else 1.,'critical':target in ('enemy','all_enemies'),'effects':effects,'tags':[typ,cid],'weight':1.4 if j<4 else 1,'icon':cat,'animation':typ if target in ('enemy','all_enemies') else 'healing' if any(e['op']=='heal' for e in effects) else 'barrier','icon_prompt':'Centered invented brass-and-paper emblem for '+label[0]+'; abstract '+cat+' motif, neutral medium gray, no text or actual insignia, no weapon or diagram','classes':[cid]}
 if cat!='passive' and cost:a['resource_costs']={resource:cost}
 if j>=16:a['ability_type']='ultimate';a['cooldown']=max(cd,4);a['resource_costs']={resource:max(cost,4)}
 elif cat=='passive':a['ability_type']='reaction' if code=='survival' else 'passive'
 else:a['ability_type']='active'
 if mod:a['support_effect']=mod
 if oper:a['operation_effect']=oper
 skills.append(a)
for i,c in enumerate(classes):
 plan=OPEN[i]+['survival' if i==5 else 'passive','reserve']+PATHS[c['role']]
 for j,code in enumerate(plan):add(i,j,code)
sig=lambda a:(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('support_effect',{}),sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True))
assert len(skills)==540 and len({sig(a) for a in skills})==540
assert len({a['name'] for a in skills})==540
save('content/abilities.json',skills)
# 14 slots, civilian and organizational items at all six rarity tiers.
SLOT_NAMES=[
('primary_equipment','Primary Equipment','Hauptausrüstung','Équipement principal','Equipo principal','Equipaggiamento principale'),
('secondary_equipment','Secondary Equipment','Nebenausrüstung','Équipement secondaire','Equipo secundario','Equipaggiamento secondario'),
('headwear','Headwear','Kopfbedeckung','Couvre-chef','Sombrero','Copricapo'),
('outerwear','Outerwear','Oberbekleidung','Vêtement extérieur','Ropa exterior','Capospalla'),
('clothing','Clothing','Kleidung','Vêtements','Ropa','Abbigliamento'),
('footwear','Footwear','Schuhe','Chaussures','Calzado','Calzature'),
('gloves','Gloves','Handschuhe','Gants','Guantes','Guanti'),
('utility_belt','Utility Belt','Gebrauchsgürtel','Ceinture utilitaire','Cinturón utilitario','Cintura multiuso'),
('backpack','Backpack','Rucksack','Sac à dos','Mochila','Zaino'),
('class_equipment','Class Equipment','Klassenausrüstung','Équipement de classe','Equipo de clase','Equipaggiamento di classe'),
('personal_keepsake','Personal Keepsake','Persönliches Erinnerungsstück','Souvenir personnel','Recuerdo personal','Ricordo personale'),
('communication_equipment','Communication Equipment','Kommunikationsausrüstung','Équipement de communication','Equipo de comunicación','Equipaggiamento di comunicazione'),
('protective_equipment','Protective Equipment','Schutzausrüstung','Équipement de protection','Equipo de protección','Equipaggiamento protettivo'),
('field_accessory','Field Accessory','Feldzubehör','Accessoire de terrain','Accesorio de campo','Accessorio da campo')]
SLOTS=[x[0] for x in SLOT_NAMES]
MAT=[
('cloth','Cloth','Stoff','Tissu','Tela','Tessuto'),('leather','Leather','Leder','Cuir','Cuero','Cuoio'),('steel','Steel','Stahl','Acier','Acero','Acciaio'),
('glass','Glass','Glas','Verre','Vidrio','Vetro'),('paper','Paper','Papier','Papier','Papel','Carta'),('wood','Wood','Holz','Bois','Madera','Legno'),
('medical_fabric','Medical Fabric','Medizinischer Stoff','Tissu médical','Tela médica','Tessuto medico'),('mechanical_parts','Mechanical Parts','Mechanische Teile','Pièces mécaniques','Piezas mecánicas','Parti meccaniche'),
('radio_parts','Radio Parts','Funkteile','Pièces radio','Piezas de radio','Parti radio'),('archival_paper','Archival Paper','Archivpapier','Papier d’archive','Papel de archivo','Carta d’archivio'),
('brass','Brass','Messing','Laiton','Latón','Ottone'),('rubber','Rubber','Gummi','Caoutchouc','Caucho','Gomma')]
MIDS=[a[0] for a in MAT]
# Per-slot translation matrix contains 8 distinct authentic period object
# descriptions. No gun names, construction methods, diagrams or instructions.
BASES=[
[['Field Medical Bag','Feldsanitätstasche','Sac médical de terrain','Bolsa médica de campo','Borsa medica da campo'],['Canvas Document Case','Leinenaktenmappe','Porte-documents en toile','Cartera de lona','Portadocumenti in tela'],['Travel Tool Bag','Reisewerkzeugtasche','Sac à outils de voyage','Bolsa de herramientas de viaje','Borsa degli attrezzi da viaggio'],['Leather Portfolio','Ledermappe','Porte-documents en cuir','Cartera de cuero','Portadocumenti in cuoio'],['Field Observation Case','Beobachtungstasche','Mallette d’observation','Maletín de observación','Valigetta di osservazione'],['Medical Supply Case','Sanitätskoffer','Mallette de fournitures médicales','Maletín médico','Valigetta di forniture mediche'],['Reinforced Field Case','Verstärkter Feldkoffer','Mallette de terrain renforcée','Maletín reforzado','Valigetta rinforzata'],['Community Relief Case','Hilfsgüterkoffer','Mallette de secours','Maletín de socorro','Valigetta di soccorso']],
[['Pocket Notebook','Taschennotizbuch','Carnet de poche','Cuaderno de bolsillo','Taccuino tascabile'],['Small Satchel','Kleine Umhängetasche','Petite sacoche','Bolsa pequeña','Borsetta'],['Leather Wallet','Lederbörse','Portefeuille en cuir','Cartera de cuero','Portafoglio in cuoio'],['Canvas Pouch','Leinenbeutel','Pochette en toile','Bolsa de lona','Custodia in tela'],['Field Glasses Case','Fernglasetui','Étui de jumelles','Estuche de prismáticos','Custodia per binocolo'],['Wooden Pencil Box','Holzstiftetui','Plumier en bois','Estuche de madera','Astuccio in legno'],['Folding Map Case','Faltkartenetui','Étui de carte pliable','Estuche plegable de mapas','Custodia pieghevole per mappe'],['Letter Folder','Briefmappe','Chemise à lettres','Carpeta de cartas','Cartella per lettere']],
[['Wool Beret','Wollbarett','Béret de laine','Boina de lana','Basco di lana'],['Felt Hat','Filzhut','Chapeau de feutre','Sombrero de fieltro','Cappello di feltro'],['Knitted Cap','Strickmütze','Bonnet tricoté','Gorro tejido','Berretto a maglia'],['Flat Cap','Schiebermütze','Casquette plate','Gorra plana','Coppola'],['Cotton Headscarf','Baumwollkopftuch','Foulard en coton','Pañuelo de algodón','Foulard di cotone'],['Winter Hood','Winterkapuze','Capuche d’hiver','Capucha de invierno','Cappuccio invernale'],['Work Cap','Arbeitsmütze','Casquette de travail','Gorra de trabajo','Berretto da lavoro'],['Travel Hat','Reisehut','Chapeau de voyage','Sombrero de viaje','Cappello da viaggio']],
[['Wool Greatcoat','Wollmantel','Grand manteau de laine','Abrigo de lana','Cappotto di lana'],['Canvas Field Jacket','Leinenfeldjacke','Veste de toile','Chaqueta de lona','Giacca di tela'],['Leather Work Jacket','Lederarbeitsjacke','Veste de travail en cuir','Chaqueta de trabajo de cuero','Giacca da lavoro in cuoio'],['Raincoat','Regenmantel','Imperméable','Impermeable','Impermeabile'],['Heavy Winter Coat','Schwerer Wintermantel','Manteau lourd d’hiver','Abrigo grueso','Cappotto pesante'],['Wool Cardigan','Wollstrickjacke','Cardigan de laine','Cárdigan de lana','Cardigan di lana'],['Quilted Jacket','Steppjacke','Veste matelassée','Chaqueta acolchada','Giacca trapuntata'],['Travel Overcoat','Reisemantel','Manteau de voyage','Abrigo de viaje','Cappotto da viaggio']],
[['Cotton Shirt','Baumwollhemd','Chemise de coton','Camisa de algodón','Camicia di cotone'],['Wool Trousers','Wollhose','Pantalon de laine','Pantalón de lana','Pantaloni di lana'],['Plain Work Dress','Einfaches Arbeitskleid','Robe de travail simple','Vestido sencillo de trabajo','Abito da lavoro semplice'],['Linen Blouse','Leinenbluse','Blouse de lin','Blusa de lino','Camicetta di lino'],['Knitted Pullover','Strickpullover','Pull tricoté','Jersey tejido','Maglione a maglia'],['Work Overalls','Arbeitsanzug','Salopette de travail','Mono de trabajo','Tuta da lavoro'],['Wool Waistcoat','Wollweste','Gilet de laine','Chaleco de lana','Gilet di lana'],['Traveller’s Ensemble','Reisegarnitur','Ensemble de voyage','Conjunto de viaje','Completo da viaggio']],
[['Leather Boots','Lederstiefel','Bottes de cuir','Botas de cuero','Stivali di cuoio'],['Lace-up Shoes','Schnürschuhe','Chaussures lacées','Zapatos de cordones','Scarpe stringate'],['Work Boots','Arbeitsstiefel','Bottes de travail','Botas de trabajo','Stivali da lavoro'],['Walking Shoes','Wanderschuhe','Chaussures de marche','Zapatos de paseo','Scarpe da passeggio'],['Wool-lined Boots','Wollgefütterte Stiefel','Bottes doublées de laine','Botas forradas de lana','Stivali foderati di lana'],['Canvas Shoes','Leinenschuhe','Chaussures de toile','Zapatos de lona','Scarpe di tela'],['Sturdy Clogs','Robuste Holzschuhe','Sabots robustes','Zuecos resistentes','Zoccoli robusti'],['Travel Boots','Reisestiefel','Bottes de voyage','Botas de viaje','Stivali da viaggio']],
[['Leather Gloves','Lederhandschuhe','Gants de cuir','Guantes de cuero','Guanti di cuoio'],['Wool Mittens','Wollfäustlinge','Moufles de laine','Manoplas de lana','Moffole di lana'],['Canvas Work Gloves','Leinenarbeitshandschuhe','Gants de travail en toile','Guantes de lona','Guanti da lavoro in tela'],['Lined Winter Gloves','Gefütterte Winterhandschuhe','Gants d’hiver doublés','Guantes de invierno forrados','Guanti invernali foderati'],['Soft Cotton Gloves','Weiche Baumwollhandschuhe','Gants de coton doux','Guantes suaves de algodón','Guanti morbidi di cotone'],['Handmade Mittens','Handgefertigte Fäustlinge','Moufles artisanales','Manoplas artesanales','Moffole artigianali'],['Reinforced Work Gloves','Verstärkte Arbeitshandschuhe','Gants renforcés','Guantes reforzados','Guanti rinforzati'],['Traveller’s Gloves','Reisehandschuhe','Gants de voyage','Guantes de viaje','Guanti da viaggio']],
[['Canvas Belt','Leinengürtel','Ceinture de toile','Cinturón de lona','Cintura di tela'],['Leather Belt','Ledergürtel','Ceinture de cuir','Cinturón de cuero','Cintura di cuoio'],['Workshop Belt','Werkstattgürtel','Ceinture d’atelier','Cinturón de taller','Cintura da officina'],['Travel Belt','Reisegürtel','Ceinture de voyage','Cinturón de viaje','Cintura da viaggio'],['Supply Belt','Vorratsgürtel','Ceinture de fournitures','Cinturón de suministros','Cintura per scorte'],['Cloth Sash','Stoffschärpe','Écharpe de tissu','Fajín de tela','Fascia di tessuto'],['Reinforced Belt','Verstärkter Gürtel','Ceinture renforcée','Cinturón reforzado','Cintura rinforzata'],['Practical Utility Belt','Praktischer Gebrauchsgürtel','Ceinture utilitaire pratique','Cinturón práctico','Cintura multiuso pratica']],
[['Canvas Rucksack','Leinenrucksack','Sac à dos en toile','Mochila de lona','Zaino di tela'],['Leather Knapsack','Lederranzen','Sacoche de cuir','Mochila de cuero','Zaino in cuoio'],['Relief Backpack','Hilfsrucksack','Sac de secours','Mochila de socorro','Zaino da soccorso'],['Travel Rucksack','Reiserucksack','Sac de voyage','Mochila de viaje','Zaino da viaggio'],['Wool-lined Pack','Wollgefütterter Rucksack','Sac doublé de laine','Mochila forrada de lana','Zaino foderato di lana'],['Field Supply Pack','Feldvorratsrucksack','Sac de fournitures de terrain','Mochila de suministros','Zaino per scorte'],['Reinforced Pack','Verstärkter Rucksack','Sac renforcé','Mochila reforzada','Zaino rinforzato'],['Community Aid Pack','Gemeinschaftshilfsrucksack','Sac d’aide communautaire','Mochila de ayuda comunitaria','Zaino di aiuto comunitario']],
[['Doctor’s Case','Arztkoffer','Mallette de médecin','Maletín de médico','Valigetta da medico'],['Teacher’s Notebook','Lehrernotizbuch','Carnet d’enseignant','Cuaderno docente','Taccuino dell’insegnante'],['Reporter’s Camera','Reporterkamera','Appareil photo de reporter','Cámara de reportero','Fotocamera del cronista'],['Mechanic’s Tool Roll','Mechanikerwerkzeugrolle','Trousse de mécanicien','Estuche de mecánico','Rotolo degli attrezzi'],['Clerk’s Ledger','Schreiberbuch','Registre de commis','Libro de registro','Registro dell’impiegato'],['Diplomat’s Folder','Diplomatenmappe','Dossier de diplomate','Carpeta diplomática','Cartella diplomatica'],['Radio Operator’s Case','Funkertasche','Mallette de radio','Maletín de radio','Valigetta del radiotelegrafista'],['Relief Coordinator’s Kit','Rettungskoordinationsset','Trousse de secours','Equipo de coordinación de socorro','Kit di coordinamento soccorsi']],
[['Family Photograph','Familienfotografie','Photo de famille','Fotografía familiar','Fotografia di famiglia'],['Old Letter','Alter Brief','Vieille lettre','Carta antigua','Vecchia lettera'],['Pocket Watch','Taschenuhr','Montre de poche','Reloj de bolsillo','Orologio da tasca'],['Wedding Ring','Ehering','Alliance','Alianza matrimonial','Fede nuziale'],['Childhood Memento','Kindheitserinnerung','Souvenir d’enfance','Recuerdo de infancia','Ricordo d’infanzia'],['Personal Diary','Persönliches Tagebuch','Journal intime','Diario personal','Diario personale'],['Poetry Volume','Gedichtband','Recueil de poésie','Poemario','Raccolta di poesie'],['Friendship Locket','Freundschaftsmedaillon','Médaillon d’amitié','Medallón de amistad','Medaglione dell’amicizia']],
[['Period Radio Case','Zeitgenössisches Funkgerät','Boîtier radio d’époque','Caja de radio de época','Custodia radio d’epoca'],['Message Notebook','Nachrichtennotizbuch','Carnet de messages','Cuaderno de mensajes','Taccuino dei messaggi'],['Headphone Case','Kopfhöreretui','Étui de casque','Estuche de auriculares','Custodia per cuffie'],['Closed Receiver Case','Geschlossenes Empfängergehäuse','Boîtier récepteur fermé','Caja receptora cerrada','Custodia ricevitore chiusa'],['Paper Dispatch Folder','Papiernachrichtenmappe','Porte-messages en papier','Carpeta de mensajes','Cartella dei dispacci'],['Desk Telephone','Tischtelefon','Téléphone de table','Teléfono de mesa','Telefono da tavolo'],['Radio Travel Case','Funkreisetruhe','Mallette radio de voyage','Maletín de radio de viaje','Valigetta radio da viaggio'],['Communications Portfolio','Kommunikationsmappe','Dossier de communication','Carpeta de comunicación','Cartella comunicazioni']],
[['Protective Work Apron','Schutzarbeitsschürze','Tablier protecteur','Delantal protector','Grembiule protettivo'],['Heavy Wool Blanket','Schwere Wolldecke','Couverture lourde de laine','Manta gruesa de lana','Coperta pesante di lana'],['Weather Lining','Wetterschutzfutter','Doublure intempéries','Forro protector','Fodera protettiva'],['Padded Shoulder Wrap','Gepolsterter Schulterumhang','Châle matelassé','Chal acolchado','Scialle imbottito'],['Canvas Cover','Leinenschutz','Housse de toile','Funda de lona','Copertura in tela'],['Warm Scarf','Warmer Schal','Écharpe chaude','Bufanda cálida','Sciarpa calda'],['Reinforced Outer Lining','Verstärktes Außenfutter','Doublure renforcée','Forro reforzado','Fodera rinforzata'],['Winter Comfort Kit','Winterkomfortset','Trousse de confort hivernal','Kit de abrigo invernal','Kit di conforto invernale']],
[['Period Binoculars','Zeitgenössisches Fernglas','Jumelles d’époque','Prismáticos de época','Binocolo d’epoca'],['Hand Torch','Taschenlampe','Lampe de poche','Linterna','Torcia'],['Mechanical Wristwatch','Mechanische Armbanduhr','Montre mécanique','Reloj mecánico','Orologio meccanico'],['Folded Map','Gefaltete Karte','Carte pliée','Mapa plegado','Mappa piegata'],['Enamel Canteen','Emailleflasche','Gourde émaillée','Cantimplora esmaltada','Borraccia smaltata'],['Reading Spectacles','Lesebrille','Lunettes de lecture','Gafas de lectura','Occhiali da lettura'],['Travel Pencil Set','Reisestiftset','Set de crayons de voyage','Juego de lápices de viaje','Set di matite da viaggio'],['Personal Field Journal','Persönliches Feldtagebuch','Journal de terrain personnel','Diario personal de campo','Diario personale di campo']]]
boss_ids=['boss_'+x for x in ['winter_relief','community_assembly','archive_of_letters','medicine_convoy','united_dispatch','quiet_return','supply_conference','renewal_council','northern_recovery','western_rebuilding','shared_records','regional_recovery','community_charter','regional_dialogue','spring_council','open_horizon']]
raid_ids=['raid_'+x.removeprefix('boss_') for x in boss_ids[8:]]
all_sets=copy.deepcopy(sets)
for i,(id,n,*langs) in enumerate(SLOT_NAMES):
 all_sets['embers_set_'+id]={'name':n+' Collection','theme':'Coordinated practical 1940s-inspired civilian gear in wool, paper and brass','bonuses':{'2':{['hp','attack','defense','initiative'][i%4]:2},'4':{'status_accuracy':.006,'status_resistance':.006}},'boss_only':False}
for id in boss_ids+raid_ids+['endurance_trials','resistance_exercise']:
 all_sets[id+'_set']={'name':title(id.replace('boss_','').replace('raid_',''))+' Collection','theme':'Original relief and reunion motif in muted brass and canvas','bonuses':{'2':{'defense':1.5},'3':{'accuracy':.007},'4':{'attack':2.1,'status_resistance':.007}},'boss_only':True}
gear=orig('content/gear_rules.json')
gear.update(slots=SLOTS,slot_labels={row[0]:tr(*row[1:]) for row in SLOT_NAMES},sets=all_sets,bases={},affixes={},prefix=['Common','Uncommon','Refined','Distinguished','Legendary','Mythic'],boss_sets={id:id+'_set' for id in boss_ids},raid_sets={id:id+'_set' for id in raid_ids},tower_set='endurance_trials_set',bounty_set='resistance_exercise_set',material_definitions=[],slot_metadata={},categories={},slot_requirements={},slot_exclusions={},workshop_materials={'components':'mechanical_parts','alloy':'steel','cores':'radio_parts'},workshop_extra={'salvage':{'cloth':1},'upgrade':{'glass':1},'reroll':{'brass':1}})
for id,n,*langs in MAT:gear['material_definitions'].append(dict(id=id,name=tr(n,*langs),description=n+': abstract period-inspired crafting material.',icon_prompt=f'Single centered depiction of {n.lower()}; medium gray background, full margins, no actual writing or diagram'))
equipment=[]
for i,(id,n,*langs) in enumerate(SLOT_NAMES):
 stat=['attack','defense','hp','defense','hp','initiative','accuracy','defense','resistance','status_accuracy','status_resistance','status_accuracy','resistance','initiative'][i]
 gear['slot_metadata'][id]={'type':id,'optional':True}
 gear['categories'][id]={'id':id,'name':n,'description':'Original fictional period-inspired game gear for '+n.lower()+'.','slots':[id],'icon':'package','icon_prompt':'One centered '+n.lower()+' object with period 1940s design, medium gray, no text or emblem','prompt':'One isolated period-inspired '+n.lower()+' object, medium-gray background, clear silhouette, no real insignia, weapon, specification or readable text','sets':list(all_sets)}
 gear['affixes'][id]=[[stat],list(dict.fromkeys([stat,'attack','accuracy','hp','defense','initiative','status_resistance','crit','evasion']))]
 bl=[]
 for j,row_names in enumerate(BASES[i]):
  b=tr(*row_names);bid=slug(b);vis=f'One original period 1939–1945 European civilian {b.lower()} isolated on medium neutral gray, muted authentic period materials; no recognizable insignia, weapon or readable writing'
  row=dict(id=bid,name=b,category=id,visual=vis)
  if id=='personal_keepsake':row['passive_effects']=[{'op':'passive_mod','power':.018+j*.001,'stat':['status_resistance','initiative','defense','healing'][j%4],'resource_condition':{'resource':'morale','min':0}}]
  elif i in (0,9,11,12) and j in (4,5):row['passive_effects']=[{'op':'passive_mod','power':.021,'stat':'healing' if i in (0,9) else 'status_accuracy' if i==11 else 'defense'}]
  if j==6:
   allowed=[CIDS[(i+j)%30],CIDS[(i+j+7)%30]]
   if id=='class_equipment':allowed=['radio_operator','network_coordinator','intelligence_analyst']
   row.update(requirements={'classes':allowed},binding_chance=.35)
  bl.append(row)
  catalog=dict(id='catalog_'+id+'_'+bid,name=b,slot=id,category=id,bonuses={stat:2.1 if stat in ('hp','attack','defense','initiative') else .007},cost=16+j*4,rank=min(6,1+j))
  if 'passive_effects' in row:catalog['passive_effects']=row['passive_effects']
  equipment.append(catalog)
 gear['bases'][id]=bl
save('content/gear_rules.json',gear);save('content/equipment.json',equipment)
def art(n):return 'Single centered invented period 1940s brass-and-paper emblem of '+n+', medium gray, no text, weapon, insignia or technical diagram'
craft=orig('content/crafting.json');craft.update(stations={},categories={},recipes={},components={},enchantments={},combat_materials=[])
for id,n,g,f,s,ii in [('workshop','Workshop','Werkstatt','Atelier','Taller','Officina'),('relief_exchange','Relief Exchange','Hilfsgütertausch','Échange de secours','Intercambio de ayuda','Scambio di soccorso'),('archive_workroom','Archive Workroom','Archivarbeitsraum','Atelier des archives','Taller de archivos','Laboratorio archivio')]:
 craft['stations'][id]={'id':id,'name':tr(n,g,f,s,ii),'description':'A fictional game location for managing equipment.','icon_prompt':art(n),'background_prompt':'Wide period 1940s workshop interior with closed cases and softly lit shelves, no actual technical detail or readable text.'}
for i,(id,n,*langs) in enumerate(SLOT_NAMES):
 craft['categories'][id]={'id':id,'name':n+' Exchange','description':'Acquire new compatible game items using abstract materials.','icon_prompt':art(n)}
 for j in range(3):
  rid='embers_recipe_'+id+'_'+str(j);name=['Standard','Refined','Distinguished'][j]+' '+n+' Exchange'
  craft['recipes'][rid]={'id':rid,'name':name,'description':'Acquire one fictional item using compatible game materials.','icon_prompt':art(name),'station':['workshop','relief_exchange','archive_workroom'][i%3],'category':id,'cost':{'training':8+j*9,'promotion':j*5,'materials':{MIDS[(i+j)%12]:3+j,MIDS[(i+j+2)%12]:2}},'duration':j*20,'unlocks':{'min_level':1+j*20},'result':{'kind':'gear','base_ids':[id+':'+x['id'] for x in gear['bases'][id][:6]],'rarity_weights':{str(j+1):4,str(j+2):2},'level':1+j*18,'amount':1}}
for i,(id,n,*langs) in enumerate(MAT):
 if i<9:
  stat=['accuracy','evasion','status_accuracy','status_resistance','defense','attack'][i%6]
  craft['components'][id]={'id':id,'name':n,'description':'A small optional abstract game enhancement.','icon_prompt':art(n),'type':['focus','balance','reserve'][i%3],'material_id':id,'rarity':2+i%4,'bonuses':{stat:.006 if i%6<4 else 1.5}}
for id,n,stat,value in [('resolve_reserve','Resolve Reserve','resource_regen:resolve',1),('focus_reserve','Focus Reserve','resource_start:focus',1),('stamina_reserve','Stamina Reserve','resource_start:stamina',1),('steady_readiness','Steady Readiness','evasion',.007),('shared_expertise','Shared Expertise','status_accuracy',.007),('personal_support','Personal Support','accuracy',.007)]:
 craft['enchantments'][id]={'id':id,'name':n,'description':'A bounded abstract game enhancement, not supernatural.','icon_prompt':art(n),'rarity':3,'max_level':1 if stat.startswith('resource_') else 2,'bonuses':{stat:value},'cost':{'training':8,'promotion':0,'materials':{'mechanical_parts':2,'cloth':1}},'remove_cost':{'training':2,'promotion':0,'materials':{}},'removable':True,'remove_refund':0}
for tid,defn in craft['socket_types'].items():defn.update(name=title(tid)+' Adjustment',description='A bounded fictional augmentation receptacle.',icon_prompt=art(tid+' adjustment'))
for i in [1,3,5]:craft['combat_materials'].append({'min_rank':i,'rolls':2+i//2,'chance':.92,'amount':[1,i//2+2],'weights':{id:4 if j<4 else 2 if j<8 else 1 for j,id in enumerate(MIDS)}})
save('content/crafting.json',craft)
market=orig('content/market.json');market['supplies'].update(name='Community Reserve',description='Original fictional period-inspired equipment materials.',materials={'cloth':5,'mechanical_parts':4,'steel':3,'medical_fabric':2,'paper':2});save('content/market.json',market)
progression=orig('content/progression.json');progression['tier_names']=['New Volunteer','Active Volunteer','Trusted Member','Experienced Member','Network Specialist','Distinguished Service']
for entry,n,g,f,s,ii in zip(progression['token_definitions'],['Common Contact','Uncommon Contact','Rare Contact','Epic Contact','Legendary Contact','Mythic Contact'],['Gewöhnlicher Kontakt','Ungewöhnlicher Kontakt','Seltener Kontakt','Epischer Kontakt','Legendärer Kontakt','Mythischer Kontakt'],['Contact commun','Contact inhabituel','Contact rare','Contact épique','Contact légendaire','Contact mythique'],['Contacto común','Contacto poco común','Contacto raro','Contacto épico','Contacto legendario','Contacto mítico'],['Contatto comune','Contatto non comune','Contatto raro','Contatto epico','Contatto leggendario','Contatto mitico']):entry['name']=tr(n,g,f,s,ii)
save('content/progression.json',progression)
# 30 career trees with class-specific priorities, and 12 universal disciplines.
def talent_effect(stat,amount):
 return {'stat':stat,'label':title(stat),'mode':'relative' if stat in ('hp','attack','defense','initiative','healing_power','shield_power') else 'add','amount':amount}
trees=[]
for i,(cid,c) in enumerate(zip(CIDS,classes)):
 tid='embers_tree_'+cid;n=c['name']+' Specialization';root=tid+'_root'
 nodes=[dict(id=root,name=c['name']+' Foundation',description='Unlock four bounded professional paths.',position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt=art(n))]
 role=c['role']
 paths={'healer':[('Emergency Medicine','healing_power'),('Preventive Care','status_resistance'),('Field Support','shield_power'),('Supply Stewardship','resource_max:'+c['resource'])], 'damage':[('Measured Effort','attack'),('Protective Support','defense'),('Steady Focus','accuracy'),('Endurance','resource_max:'+c['resource'])], 'controller':[('Clear Assessment','status_accuracy'),('Shared Records','accuracy'),('Community Support','status_resistance'),('Patient Observation','resource_max:'+c['resource'])], 'tank':[('Emergency Protection','shield_power'),('Steady Resolve','defense'),('Mutual Support','status_resistance'),('Endurance','resource_max:'+c['resource'])], 'support':[('Community Support','healing_power'),('Team Coordination','initiative'),('Shared Resolve','status_resistance'),('Reserve Management','resource_max:'+c['resource'])]}[role]
 for j,(path,stat) in enumerate(paths):
  pid=tid+'_path'+str(j);x=110+j*245;initial='initiative' if j==3 else stat
  nodes.append(dict(id=pid,name=path,description='A bounded professional specialization.',position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root,'ranks':1}],effects=[talent_effect(initial,.015)],icon_prompt=art(path)))
  extra=talent_effect(stat,1) if j==3 else talent_effect('damage_resistance:'+C[i][7],.025) if j==2 else talent_effect('opening_shield',.035) if j==1 else talent_effect('support_healing' if False else 'healing_power',.035) if role in ('healer','support') else talent_effect('damage_bonus:'+C[i][7],.035)
  nodes.append(dict(id=pid+'_mastery',name=path+' Mastery',description='Choose one advanced specialization.',position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(initial,.023),extra],exclusive_group=tid+'_exclusive',icon_prompt=art(path)))
 trees.append(dict(id=tid,name=n,description='Choose one of four advanced paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=art(n),background_prompt='Muted archive paper, subtle decorative brass edges and abstract lines, no readable text'))
for n,stat,resource in [('Protection','defense','stamina'),('Moral Support','status_resistance','resolve'),('Information Review','status_accuracy','focus'),('Community Dialogue','status_resistance','resolve'),('Team Coordination','initiative','focus'),('Workshop Expertise','defense','stamina'),('Clear Observation','accuracy','focus'),('Mutual Aid','shield_power','resolve'),('Endurance','hp','stamina'),('Relief and Recovery','healing_power','resolve'),('Network Management','initiative','focus'),('Calm Under Pressure','evasion','resolve')]:
 tid='embers_special_'+slug(n);root=tid+'_root'
 nodes=[dict(id=root,name=n+' Foundation',description='A small optional profession specialization.',position={'x':320,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect(stat,.009)],icon_prompt=art(n)),
 dict(id=tid+'_reserve',name=n+' Reserve',description='Advanced bounded pool development.',position={'x':320,'y':240},cap=1,cost=2,level=20,rank=2,requires=[{'id':root,'ranks':2}],effects=[talent_effect('resource_max:'+resource,1)],icon_prompt=art(n))]
 trees.append(dict(id=tid,name=n,description='A universal professional discipline.',classes=[],groups=[],cap=3,nodes=nodes,icon_prompt=art(n),background_prompt='Subtle charcoal vintage paper and brass line texture, no readable text'))
save('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':trees})
# 84 independently authored strengths, limitations and mixed tendencies.
# Neutral tendencies are mechanically mixed (positive+negative), as supported
# by the existing engine. None are assigned by nationality or gender.
TRAITS=[
('Unbreakable Spirit','Unbeugsamer Geist','Esprit indomptable','Espíritu inquebrantable','Spirito indomito','positive','status_resistance',.035,'attribute:willpower',.015),
('Natural Leader','Geborene Führungskraft','Guide naturel','Líder natural','Guida naturale','positive','team_support',.028,'initiative',.012),
('Compassionate','Mitfühlend','Compatissant','Compasivo','Compassionevole','positive','support_healing',.045,'team_support',.018),
('Resourceful','Einfallsreich','Ingénieux','Ingenioso','Ingegnoso','positive','resource_regen',.08,'expedition_reward',.025),
('Quick Thinker','Schnelldenker','Esprit vif','Pensamiento rápido','Pensiero rapido','positive','initiative',.035,'accuracy',.012),
('Loyal Companion','Treuer Gefährte','Compagnon fidèle','Compañero leal','Compagno fedele','positive','team_synergy',.028,'team_support',.015),
('Veteran Experience','Veteranenerfahrung','Expérience de vétéran','Experiencia veterana','Esperienza veterana','positive','defense',.025,'status_resistance',.018),
('Calm Under Pressure','Ruhig unter Druck','Calme sous pression','Calma bajo presión','Calma sotto pressione','positive','status_resistance',.03,'evasion',.012),
('Idealist','Idealistisch','Idéaliste','Idealista','Idealista','positive','support_healing',.03,'team_support',.021),
('Cautious','Vorsichtig','Prudent','Cauteloso','Cauto','positive','defense',.028,'evasion',.018),
('Reckless','Leichtsinnig','Téméraire','Temerario','Spericolato','mixed','attack',.035,'defense',-.025),
('Distrustful','Misstrauisch','Méfiant','Desconfiado','Diffidente','mixed','status_resistance',.021,'team_synergy',-.02),
('Stubborn','Stur','Entêté','Terco','Testardo','mixed','attribute:willpower',.035,'initiative',-.018),
('Homesick','Heimweh','Nostalgique du foyer','Añoranza del hogar','Nostalgia di casa','mixed','team_support',.015,'status_resistance',-.021),
('Protective','Beschützend','Protecteur','Protector','Protettivo','positive','defense',.028,'team_support',.018),
('Patient Listener','Geduldiger Zuhörer','Écoute patiente','Escucha paciente','Ascolto paziente','positive','team_support',.021,'support_healing',.031),
('Reliable','Verlässlich','Fiable','Fiable','Affidabile','positive','team_synergy',.026,'xp',.025),
('Precise','Sorgfältig','Précis','Preciso','Preciso','positive','accuracy',.025,'attribute:dexterity',.018),
('Empathetic','Einfühlsam','Empathique','Empático','Empatico','positive','support_healing',.042,'status_resistance',.012),
('Tireless','Unermüdlich','Infatigable','Incansable','Instancabile','positive','hp',.033,'resource_regen',.055),
('Methodical','Methodisch','Méthodique','Metódico','Metodico','positive','status_accuracy',.022,'xp',.026),
('Observant','Aufmerksam','Observateur','Observador','Osservatore','positive','accuracy',.022,'status_accuracy',.018),
('Adaptable','Anpassungsfähig','Adaptable','Adaptable','Adattabile','positive','evasion',.018,'initiative',.023),
('Generous','Großzügig','Généreux','Generoso','Generoso','positive','support_healing',.035,'team_support',.022),
('Encouraging','Ermutigend','Encourageant','Alentador','Incoraggiante','positive','team_support',.027,'status_resistance',.019),
('Disciplined','Diszipliniert','Discipliné','Disciplinado','Disciplinato','positive','attribute:discipline',.025,'status_accuracy',.014),
('Optimistic','Optimistisch','Optimiste','Optimista','Ottimista','positive','status_resistance',.023,'team_synergy',.018),
('Practical','Praktisch','Pragmatique','Práctico','Pratico','positive','expedition_reward',.033,'resource_regen',.06),
('Resilient','Widerstandsfähig','Résilient','Resiliente','Resiliente','positive','hp',.03,'resistance',.015),
('Dependable Organizer','Verlässlicher Organisator','Organisateur fiable','Organizador fiable','Organizzatore affidabile','positive','team_synergy',.023,'initiative',.021),
('Considerate','Rücksichtsvoll','Prévenant','Considerado','Premuroso','positive','support_healing',.033,'team_support',.016),
('Curious','Neugierig','Curieux','Curioso','Curioso','positive','xp',.04,'attribute:intelligence',.02),
('Humble','Bescheiden','Humble','Humilde','Umile','positive','team_synergy',.022,'status_resistance',.016),
('Ingenuous','Unbefangen','Ingénu','Ingenuo','Ingenuo','mixed','team_support',.018,'status_accuracy',-.012),
('Independent','Unabhängig','Indépendant','Independiente','Indipendente','mixed','initiative',.028,'team_synergy',-.015),
('Reserved','Zurückhaltend','Réservé','Reservado','Riservato','mixed','status_resistance',.022,'team_support',-.012),
('Talkative','Gesprächig','Bavard','Hablador','Loquace','mixed','team_support',.022,'status_accuracy',-.013),
('Perfectionist','Perfektionistisch','Perfectionniste','Perfeccionista','Perfezionista','mixed','accuracy',.028,'initiative',-.016),
('Skeptical','Skeptisch','Sceptique','Escéptico','Scettico','mixed','status_accuracy',.027,'team_support',-.013),
('Restless','Rastlos','Agité','Inquieto','Irrequieto','mixed','initiative',.029,'status_resistance',-.015),
('Sentimental','Sentimental','Sentimental','Sentimental','Sentimentale','mixed','team_synergy',.025,'status_resistance',-.017),
('Formal','Förmlich','Formel','Formal','Formale','mixed','status_accuracy',.023,'team_support',-.013),
('Spontaneous','Spontan','Spontané','Espontáneo','Spontaneo','mixed','initiative',.026,'accuracy',-.014),
('Protective to a Fault','Überfürsorglich','Trop protecteur','Sobreprotector','Iperprotettivo','mixed','support_healing',.04,'attack',-.018),
('Solitary','Einzelgänger','Solitaire','Solitario','Solitario','mixed','evasion',.023,'team_synergy',-.021),
('Overcautious','Übervorsichtig','Trop prudent','Excesivamente cauto','Troppo cauto','mixed','defense',.03,'initiative',-.022),
('Determined','Entschlossen','Déterminé','Decidido','Determinato','positive','attribute:willpower',.03,'status_resistance',.02),
('Analytical','Analytisch','Analytique','Analítico','Analitico','positive','status_accuracy',.028,'attribute:intelligence',.015),
('Steady Routine','Beständige Routine','Routine stable','Rutina estable','Routine stabile','mixed','resource_regen',.07,'evasion',-.011),
('Strained','Belastet','Sous tension','Tenso','Sotto tensione','negative','status_resistance',-.022,'initiative',-.01),
('Absent-minded','Zerstreut','Distrait','Distraído','Distratto','negative','accuracy',-.023,'status_accuracy',-.011),
('Easily Tired','Schnell ermüdet','Vite fatigué','Fatiga fácil','Facilmente stanco','negative','hp',-.027,'resource_regen',-.045),
('Hesitant','Zögerlich','Hésitant','Vacilante','Esitante','negative','initiative',-.024,'accuracy',-.012),
('Forgetful','Vergesslich','Oublieux','Olvidadizo','Dimentico','negative','status_accuracy',-.02,'expedition_reward',-.018),
('Impatient','Ungeduldig','Impatient','Impaciente','Impaziente','mixed','initiative',.024,'status_resistance',-.016),
('Uncertain','Unsicher','Incertain','Incierto','Incerto','negative','status_accuracy',-.024,'team_support',-.011),
('Burned Out','Ausgelaugt','Épuisé','Agotado','Esausto','negative','resource_regen',-.05,'initiative',-.018),
('Withdrawn','In sich gekehrt','Renfermé','Retraído','Chiuso','negative','team_support',-.017,'team_synergy',-.017),
('Rigid','Unflexibel','Rigide','Rígido','Rigido','mixed','defense',.022,'evasion',-.017),
('Anxious','Besorgt','Anxieux','Ansioso','Ansioso','negative','status_resistance',-.02,'accuracy',-.012),
('Disorganized','Unorganisiert','Désorganisé','Desorganizado','Disorganizzato','negative','expedition_reward',-.025,'status_accuracy',-.016),
('Sensitive','Sensibel','Sensible','Sensible','Sensibile','mixed','support_healing',.026,'status_resistance',-.013),
('Self-Doubting','Selbstzweifelnd','Doute de soi','Duda de sí','Dubbioso di sé','negative','initiative',-.019,'team_synergy',-.016),
('Distracted','Abgelenkt','Distrait temporaire','Distraído temporal','Distratto temporaneo','negative','accuracy',-.02,'initiative',-.01),
('Slow to Trust','Vertraut langsam','Confiance lente','Confía despacio','Fiducia lenta','negative','team_synergy',-.023,'team_support',-.009),
('Stoic','Stoisch','Stoïque','Estoico','Stoico','mixed','status_resistance',.027,'support_healing',-.015),
('Friendly','Freundlich','Amical','Amistoso','Amichevole','positive','team_synergy',.023,'support_healing',.022),
('Medical Experience','Medizinische Erfahrung','Expérience médicale','Experiencia médica','Esperienza medica','positive','support_healing',.051,'attribute:intelligence',.013),
('Classroom Experience','Unterrichtserfahrung','Expérience pédagogique','Experiencia docente','Esperienza didattica','positive','team_support',.023,'xp',.027),
('Workshop Experience','Werkstatterfahrung','Expérience d’atelier','Experiencia de taller','Esperienza in officina','positive','resource_regen',.075,'attribute:dexterity',.016),
('Careful Archivist','Sorgfältiger Archivar','Archiviste attentif','Archivero cuidadoso','Archivista attento','positive','status_accuracy',.024,'xp',.026),
('Farm Routine','Landwirtschaftsroutine','Routine agricole','Rutina agrícola','Routine agricola','positive','hp',.027,'expedition_reward',.025),
('Railway Routine','Bahnroutine','Routine ferroviaire','Rutina ferroviaria','Routine ferroviaria','positive','initiative',.018,'expedition_reward',.035),
('Trade Experience','Handelserfahrung','Expérience commerciale','Experiencia comercial','Esperienza commerciale','positive','expedition_reward',.04,'team_support',.015),
('Written Expression','Schriftlicher Ausdruck','Expression écrite','Expresión escrita','Espressione scritta','positive','status_accuracy',.02,'team_synergy',.022),
('Scientific Curiosity','Wissenschaftliche Neugier','Curiosité scientifique','Curiosidad científica','Curiosità scientifica','positive','xp',.045,'status_accuracy',.02),
('Legal Reasoning','Juristisches Denken','Raisonnement juridique','Razonamiento jurídico','Ragionamento giuridico','positive','status_accuracy',.025,'team_synergy',.018),
('Manual Precision','Handwerkliche Präzision','Précision manuelle','Precisión manual','Precisione manuale','positive','accuracy',.025,'attribute:dexterity',.022),
('Music and Memory','Musik und Erinnerung','Musique et mémoire','Música y memoria','Musica e memoria','positive','team_support',.02,'status_resistance',.024),
('Patient Reader','Geduldiger Leser','Lecteur patient','Lector paciente','Lettore paziente','positive','xp',.037,'status_resistance',.015),
('Documentary Eye','Dokumentarischer Blick','Regard documentaire','Mirada documental','Sguardo documentario','positive','accuracy',.023,'status_accuracy',.02),
('Community Roots','Gemeinschaftswurzeln','Racines communautaires','Raíces comunitarias','Radici comunitarie','positive','team_synergy',.026,'expedition_reward',.02),
('Long Shift Experience','Schichterfahrung','Expérience de poste','Experiencia de turno','Esperienza di turno','positive','hp',.028,'resource_regen',.03),
('Careful Correspondence','Sorgfältige Korrespondenz','Correspondance soignée','Correspondencia cuidadosa','Corrispondenza accurata','positive','status_accuracy',.024,'team_support',.018)]
GATES={'Veteran Experience':['former_soldier'],'Medical Experience':['doctor','nurse'],'Classroom Experience':['teacher'],'Workshop Experience':['mechanic','engineer','factory_worker'],'Careful Archivist':['librarian','bookkeeper'],'Farm Routine':['farmer'],'Railway Routine':['rail_worker'],'Trade Experience':['merchant','shopkeeper'],'Written Expression':['writer','journalist'],'Scientific Curiosity':['scientist','student'],'Legal Reasoning':['lawyer'],'Manual Precision':['tailor','carpenter','mechanic'],'Music and Memory':['musician'],'Patient Reader':['student','librarian'],'Documentary Eye':['photographer','journalist'],'Community Roots':['farmer','baker','shopkeeper'],'Long Shift Experience':['factory_worker','miner','nurse'],'Careful Correspondence':['postal_worker','writer','bookkeeper']}
EXCLUDES={'Unbreakable Spirit':['Strained','Burned Out'],'Calm Under Pressure':['Anxious'],'Resourceful':['Disorganized'],'Reckless':['Overcautious','Cautious'],'Loyal Companion':['Distrustful','Slow to Trust'],'Tireless':['Easily Tired'],'Patient Listener':['Impatient'],'Confident':['Self-Doubting']}
traits=[]
for n,g,f,s,ii,kind,a,x,b,y in TRAITS:
 tr(n,g,f,s,ii);desc=n+' — a personal tendency, never an innate national characteristic.'
 tr(desc,g+' — persönliche Eigenschaft, unabhängig von Herkunft.',f+' — tendance personnelle, indépendante de l’origine.',s+' — tendencia personal, independiente del origen.',ii+' — tendenza personale, indipendente dall’origine.')
 traits.append(dict(id='embers_trait_'+slug(n),name=n,name_de=g,description=desc,description_de=loc['de'][desc],kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=['embers_trait_'+slug(v) for v in EXCLUDES.get(n,[])],groups={'prewar_profession':GATES[n]} if n in GATES else {},effects={a:x,b:y}))
assert len(traits)>=80
save('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
# Theme, UI terms and manifest. Independent world, identity, art and scenario
# author files are referenced but never overwritten by this generator.
theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='archive',background='#252820',text='#e8dfca',accent='#ba9f60',secondary='#9b9d79',panel='#36372d',border='#6e6850',sidebar='#292b23',header='#393a2d',buttonStart='#c0aa76',buttonEnd='#aa905c',buttonText='#25281f',muted='#c0b59b',font='Inter, system-ui, sans-serif',headingFont='Courier New, ui-monospace, monospace',rarityColors=['#babcb2','#a5b88c','#87a6b0','#b6a2b9','#d3bf7e','#c38279'],vfxPalette={k:[motion,col] for k,motion,col in [('physical','sparks','#c9c8b3'),('ballistic','sparks','#c3bd96'),('blast','sparks','#bba58c'),('environmental','vortex','#899e8a'),('psychological','rays','#b4959f'),('healing','heal','#a9c7aa'),('barrier','guard','#9db8a8')]})
if (OUT/'.art-theme.json').exists():theme.update(json.loads((OUT/'.art-theme.json').read_text()))
elif (OUT/'config/theme.json').exists():
 old=json.loads((OUT/'config/theme.json').read_text())['theme'];theme.update({k:old[k] for k in ['scenes','sceneImages','defaultScene','heroImage'] if k in old})
theme['heroImage']='/api/modules/embers_of_resistance/assets/preview.svg'
terms=[
('WORLD','EMBERS OF RESISTANCE','EMBERS OF RESISTANCE','EMBERS OF RESISTANCE','EMBERS OF RESISTANCE','EMBERS OF RESISTANCE'),
('Headquarters','Network Overview','Netzwerkübersicht','Aperçu du réseau','Vista general de la red','Panoramica della rete'),
('Settlement','Resistance Headquarters','Widerstandshauptquartier','Quartier général de la résistance','Cuartel general de la resistencia','Quartier generale della resistenza'),
('Recruit','Recruitment Network','Rekrutierungsnetzwerk','Réseau de recrutement','Red de reclutamiento','Rete di reclutamento'),
('Recruitment','Recruitment Network','Rekrutierungsnetzwerk','Réseau de recrutement','Red de reclutamiento','Rete di reclutamento'),
('Roster','Personnel Archive','Personalarchiv','Archives du personnel','Archivo de personal','Archivio del personale'),
('Factions','Resistance Networks','Widerstandsnetzwerke','Réseaux de résistance','Redes de resistencia','Reti di resistenza'),
('Faction','Resistance Network','Widerstandsnetzwerk','Réseau de résistance','Red de resistencia','Rete di resistenza'),
('Campaign','Liberation Campaign','Befreiungskampagne','Campagne de libération','Campaña de liberación','Campagna di liberazione'),
('Regional Campaign','Regional Liberation Campaign','Regionale Befreiungskampagne','Campagne de libération régionale','Campaña de liberación regional','Campagna di liberazione regionale'),
('Arena','Tactical Exercises','Taktische Übungen','Exercices tactiques','Ejercicios tácticos','Esercitazioni tattiche'),
('Workshop','Workshop','Werkstatt','Atelier','Taller','Officina'),
('Inventory','Equipment Archive','Ausrüstungsarchiv','Archives de l’équipement','Archivo de equipo','Archivio equipaggiamento'),
('Training','Field Training','Feldtraining','Formation de terrain','Formación de campo','Addestramento sul campo'),
('Dungeons','Special Operations','Sonderoperationen','Opérations spéciales','Operaciones especiales','Operazioni speciali'),
('Raids','Joint Operations','Gemeinsame Operationen','Opérations conjointes','Operaciones conjuntas','Operazioni congiunte'),
('Tower','Trials of Endurance','Ausdauerprüfungen','Épreuves d’endurance','Pruebas de resistencia','Prove di resistenza'),
('Endgame Tower','Trials of Endurance','Ausdauerprüfungen','Épreuves d’endurance','Pruebas de resistencia','Prove di resistenza'),
('Expeditions','Network Assignments','Netzwerkaufträge','Missions du réseau','Encargos de red','Incarichi di rete'),
('Contracts','Resistance Assignments','Widerstandsaufträge','Missions de résistance','Encargos de resistencia','Incarichi della resistenza'),
('Relationships','Shared Histories','Gemeinsame Geschichte','Histoires partagées','Historias compartidas','Storie condivise'),
('Collection','Equipment Collection','Ausrüstungssammlung','Collection d’équipement','Colección de equipo','Collezione equipaggiamento'),
('Achievements','Legacy of Resistance','Vermächtnis des Widerstands','Héritage de la résistance','Legado de la resistencia','Eredità della resistenza'),
('Mastery','Professional Expertise','Berufliche Erfahrung','Expertise professionnelle','Experiencia profesional','Competenza professionale'),
('Tokens','Resistance Contacts','Widerstandskontakte','Contacts de résistance','Contactos de resistencia','Contatti della resistenza'),
('Gold','Supply Credits','Versorgungsguthaben','Crédits de fournitures','Créditos de suministros','Crediti per scorte'),
('Promotion Points','Resistance Marks','Widerstandsmarken','Marques de résistance','Marcas de resistencia','Contrassegni della resistenza'),
('Points','Network Points','Netzwerkpunkte','Points de réseau','Puntos de red','Punti di rete'),
('Training Points','Training Points','Trainingspunkte','Points de formation','Puntos de formación','Punti di addestramento'),
('Materials','Workshop Materials','Werkstattmaterialien','Matériaux d’atelier','Materiales de taller','Materiali da officina'),
('Team Intel','Communication Resources','Kommunikationsressourcen','Ressources de communication','Recursos de comunicación','Risorse di comunicazione'),
('Team Influence','Dialogue Readiness','Gesprächsbereitschaft','Préparation au dialogue','Preparación para diálogo','Preparazione al dialogo'),
('Exposure','Attention','Aufmerksamkeit','Attention','Atención','Attenzione'),
('Network Readiness','Network Readiness','Netzwerkbereitschaft','Préparation du réseau','Preparación de red','Preparazione della rete'),
('Coordination','Coordination','Koordination','Coordination','Coordinación','Coordinamento'),
('Supplies','Medical Supplies','Medizinische Vorräte','Fournitures médicales','Suministros médicos','Forniture mediche')]
terminology={lang:{row[0]:row[i] for row in terms} for lang,i in [('en',1),('de',2),('fr',3),('es',4),('it',5)]}
for k,n,g,f,s,ii in terms:tr(n,g,f,s,ii)
save('config/theme.json',{'theme':theme,'terminology':terminology})
manifest=orig('manifest.json');manifest.update(id='embers_of_resistance',name='Embers of Resistance',version='1.0.0',engine_versions=['1.15.x'],description='A respectful fictional RPG inspired by resistance against Nazi occupation in Europe, 1939–1945.',long_description='30 professions, 540 skills, 12 fictional networks, 14 equipment slots, morale and shared support resources, humanitarian and diplomatic missions. Historical inspiration, not a reconstruction; no real-world operational guidance.',genre='Historical Fiction / International Resistance')
for k in ('agent_identity','agent_network','identity_rules','operations','summons','species','frontier_systems','compendium'):manifest['content'].pop(k,None)
manifest['content'].update(personal_background='content/personal_background.json',regional_campaign='content/regional_campaign.json',settlement='content/settlement.json')
manifest['mechanics']=list(dict.fromkeys([x for x in manifest['mechanics'] if x not in ('agent_identity','agent_network','operations','expedition_vehicles')]+['personal_background','regional_campaign','settlement']))
save('manifest.json',manifest)
for lang,d in loc.items():
 p=OUT/'locales'/f'{lang}.json';existing=json.loads(p.read_text()) if p.exists() else {}
 existing.update(d)
 for overlay in (OUT/'.world-locales.json',OUT/'.identity-locales.json',Path('/tmp/regional-locales.json')):
  if overlay.exists():existing.update(json.loads(overlay.read_text()).get(lang,{}))
 save('locales/'+lang+'.json',existing)
(OUT/'README.md').write_text('# Embers of Resistance · 1.0.0\n\nA fictional, respectfully historical RPG inspired by resistance against the Nazi regime and its occupation of Europe, 1939–1945. No group identity determines allegiance or competence. Civilian protection, mutual aid and dialogue are meaningful parallel ways of progressing. Historical atrocities are not collectible or farming mechanics. All actions are numerical game abstractions, not instructions for real violence, covert operations or medical procedures.\n\n30 professions, 540 abilities, 12 networks, 14 equipment slots, 112 item catalog entries, 42 talent trees and '+str(len(traits))+' authored traits. Nonlethal humanitarian objectives are distinct from fictional training encounters.\n')
print(f'Embers of Resistance: {len(classes)} classes, {len(skills)} skills, {len(equipment)} items, {len(trees)} talent trees, {len(traits)} traits.')
if __name__=='__main__':
 import runpy
 runpy.run_path(str(ROOT/'scripts/localize_embers_core.py'))
