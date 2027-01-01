"""Authored bounded Last Broadcast combat content; no executable module data."""
import json,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/last_broadcast/content'
OUT.mkdir(parents=True,exist_ok=True)
LANGS=('de','fr','es','it')
L={l:{} for l in LANGS}
def tr(en,*translations):
    for l,v in zip(LANGS,translations):L[l][en]=v
    return en
def save(k,v): (OUT/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def icon(name): return f"A single centered original 1980s television control-panel pictogram symbolizing {name}. Render it in clean cyan and orange enamel on a medium neutral gray background. Use a simple bold silhouette without lettering or logos."
# ID, role, damage, specialty resource, distinctive on-air hook and translations.
C=[
('news_anchor','support','dramatic','focus','Anchor Desk','Nachrichtentisch','Bureau du présentateur','Mesa de noticias','Scrivania notiziario'),
('field_reporter','controller','signal','focus','Live Report','Livebericht','Reportage en direct','Reportaje en vivo','Diretta'),
('weather_presenter','controller','electrical','broadcast_energy','Forecast','Wetterprognose','Prévisions','Pronóstico','Previsioni'),
('talk_show_host','healer','dramatic','dramatic_momentum','Guest Interview','Gastinterview','Entretien invité','Entrevista','Intervista'),
('investigative_journalist','controller','psychological','focus','Exclusive Scoop','Exklusivmeldung','Scoop exclusif','Primicia','Scoop esclusivo'),
('cartoon_hero','damage','cartoon','dramatic_momentum','Animated Adventure','Zeichentrickabenteuer','Aventure animée','Aventura animada','Avventura animata'),
('cartoon_villain','controller','cartoon','broadcast_energy','Villainous Scheme','Schurkenplan','Complot animé','Plan villano','Piano del cattivo'),
('animated_trickster','damage','cartoon','dramatic_momentum','Rubber-Hose Gag','Gummischlauch-Gag','Gag élastique','Broma elástica','Gag elastico'),
('cartoon_inventor','summoner','cartoon','broadcast_energy','Cel Workshop','Zeichentrickwerkstatt','Atelier sur cellulo','Taller animado','Officina animata'),
('cartoon_sidekick','healer','cartoon','dramatic_momentum','Helpful Sidekick','Hilfsbereiter Gefährte','Compagnon serviable','Compañero servicial','Spalla altruista'),
('creature_performer','tank','kinetic','dramatic_momentum','Creature Costume','Kreaturenkostüm','Costume de créature','Disfraz de criatura','Costume creatura'),
('horror_protagonist','damage','physical','focus','Survivor Scene','Überlebendenszene','Scène de survie','Escena de supervivencia','Scena di sopravvivenza'),
('midnight_monster','damage','spectral','broadcast_energy','Midnight Menace','Mitternachtsbedrohung','Menace de minuit','Amenaza nocturna','Minaccia notturna'),
('spectral_performer','summoner','spectral','broadcast_energy','Ghostly Performance','Geisterauftritt','Spectacle fantomatique','Actuación fantasmal','Esibizione spettrale'),
('practical_effects_specialist','healer','physical','focus','Effects Bench','Effektwerkbank','Atelier effets','Mesa de efectos','Banco effetti'),
('commercial_presenter','support','dramatic','focus','Product Pitch','Produktvorstellung','Présentation produit','Promoción','Presentazione prodotto'),
('product_mascot','tank','cartoon','dramatic_momentum','Mascot Routine','Maskottchenauftritt','Numéro de mascotte','Actuación de mascota','Numero mascotte'),
('infomercial_host','healer','dramatic','focus','Studio Demonstration','Studiovorführung','Démonstration studio','Demostración','Dimostrazione'),
('game_show_host','controller','psychological','dramatic_momentum','Quiz Round','Quizrunde','Manche de jeu','Ronda de concurso','Turno quiz'),
('comedy_performer','support','dramatic','dramatic_momentum','Comedy Sketch','Comedy-Sketch','Sketch comique','Sketch cómico','Sketch comico'),
('action_hero','damage','kinetic','dramatic_momentum','Action Sequence','Actionsequenz','Séquence d’action','Secuencia de acción','Sequenza d’azione'),
('stunt_performer','tank','kinetic','focus','Stunt Rehearsal','Stuntprobe','Répétition cascade','Ensayo de acrobacia','Prova acrobatica'),
('sports_champion','damage','physical','dramatic_momentum','Championship Play','Meisterschaftszug','Action de championnat','Jugada de campeonato','Azione da campionato'),
('fitness_instructor','healer','physical','dramatic_momentum','Aerobics Routine','Aerobicprogramm','Routine aérobic','Rutina aeróbica','Routine aerobica'),
('music_performer','support','dramatic','dramatic_momentum','Concert Special','Konzertspecial','Concert spécial','Especial musical','Speciale musicale'),
('television_scientist','controller','electrical','broadcast_energy','Science Demonstration','Wissenschaftsvorführung','Démonstration scientifique','Demostración científica','Dimostrazione scientifica'),
('documentary_presenter','support','psychological','focus','Documentary Segment','Dokumentarsegment','Segment documentaire','Segmento documental','Segmento documentario'),
('broadcast_technician','healer','signal','broadcast_energy','Control Room','Regieraum','Régie','Sala de control','Regia'),
('signal_manipulator','summoner','signal','broadcast_energy','Crossed Frequency','Gekreuzte Frequenz','Fréquence croisée','Frecuencia cruzada','Frequenza incrociata'),
('static_weaver','damage','interference','broadcast_energy','Static Weave','Rauschgewebe','Tissage statique','Trama estática','Trama statica')]
CL=[r[0] for r in C]
types=['physical','cartoon','spectral','signal','interference','psychological','dramatic','kinetic','electrical']
save('damage_types',types)
for n,g,f,s,it in [('physical','Physisch','Physique','Físico','Fisico'),('cartoon','Zeichentrick','Dessin animé','Dibujos animados','Cartone'),('spectral','Spektral','Spectral','Espectral','Spettrale'),('signal','Signal','Signal','Señal','Segnale'),('interference','Interferenz','Interférence','Interferencia','Interferenza'),('psychological','Psychologisch','Psychologique','Psicológico','Psicologico'),('dramatic','Dramatisch','Dramatique','Dramático','Drammatico'),('kinetic','Kinetisch','Cinétique','Cinético','Cinetico'),('electrical','Elektrisch','Électrique','Eléctrico','Elettrico')]:tr(n,g,f,s,it)
resources=[
('signal_strength','Signal Strength','#50ced9',12,9,1,0,'Signalstärke','Force du signal','Fuerza de señal','Intensità segnale'),
('focus','Focus','#a4da83',12,8,2,0,'Fokus','Concentration','Concentración','Concentrazione'),
('audience_rating','Audience Rating','#ea8fc9',12,3,0,0,'Zuschauerquote','Audience','Índice de audiencia','Indice di ascolto'),
('dramatic_momentum','Dramatic Momentum','#ffc778',12,5,0,1,'Dramatische Dynamik','Élan dramatique','Impulso dramático','Slancio drammatico'),
('broadcast_energy','Broadcast Energy','#a2a3ed',12,6,2,0,'Sendeenergie','Énergie de diffusion','Energía de emisión','Energia trasmissione'),
('interference','Interference','#ef9d86',10,1,0,0,'Interferenz','Interférences','Interferencia','Interferenza')]
R={id:tr(n,g,f,e,i) for id,n,c,m,st,r,a,g,f,e,i in resources}
Rdesc={'signal_strength':'Spend signal strength on complex actions; damaged signals recover slowly.','focus':'A precision pool refilled at each programme round.','audience_rating':'Increase this through varied performances favored by the current audience; repetition loses impact.','dramatic_momentum':'Build momentum by acting; spend it on high-impact dramatic actions.','broadcast_energy':'Regenerating technical energy for effects and complex transmissions.','interference':'An undesirable disruption pool that Static specialists can deliberately spend.'}
all_pools=['signal_strength','focus','audience_rating','interference']
pool_by_cl={cid:list(dict.fromkeys(all_pools+[res])) for cid,role,typ,res,*_ in C}
save('combat_resources',{'definitions':[dict(id=id,name=n,color=c,max=m,start=st,regen=r,action_gain=a,regen_timing='round',description=Rdesc[id],icon_prompt=icon(n),**({'polarity':'negative'} if id=='interference' else {})) for id,n,c,m,st,r,a,*_ in resources],'classes':pool_by_cl,'default':all_pools,'ap_mode':'both'})
# Canonical engine behavior preserved for stun, counter and silence. Display names television-specific.
def S(id,labels,kind,typ,mods=None,dot=0,hot=0,**flags):
    n=tr(*labels); mods=mods or {}
    desc=n+': '+('; '.join(f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()) or ('The effect is temporary and uses bounded engine rules.'))
    return dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=desc,icon_prompt=icon(n),**flags)
status=[
S('stunned',('Frozen Frame','Standbild','Image figée','Fotograma congelado','Fermo immagine'),'negative','cartoon',stun=True),
S('silenced',('Muted','Stummgeschaltet','Muet','Silenciado','Silenziato'),'negative','signal',silence=True),
S('weakened',('Weakened','Geschwächt','Affaibli','Debilitado','Indebolito'),'negative','physical',{'attack':-.12}),
S('exposed',('Exposed','Entblößt','Exposé','Expuesto','Esposto'),'negative','dramatic',{'defense':-.12}),
S('marked',('Camera Mark','Kameramarke','Marque caméra','Marca de cámara','Segno camera'),'negative','signal',{'damage_taken':.09}),
S('slowed',('Slow Motion','Zeitlupe','Ralenti','Cámara lenta','Rallentatore'),'negative','kinetic',{'initiative':-.12}),
S('guarded',('Guarded','Geschützt','Gardé','Protegido','Guardato'),'positive','physical',{'defense':.13}),
S('inspired',('Inspired','Inspiriert','Inspiré','Inspirado','Ispirato'),'positive','dramatic',{'accuracy':.04,'status_resistance':.07}),
S('protected',('Protected','Abgeschirmt','Protégé','Protegido','Protetto'),'positive','signal',{'damage_taken':-.10}),
S('focused',('Focused','Fokussiert','Concentré','Concentrado','Concentrato'),'positive','signal',{'accuracy':.09,'crit':.04}),
S('haste',('Fast Forward','Vorspulen','Avance rapide','Avance rápido','Avanzamento rapido'),'positive','kinetic',{'initiative':.12}),
S('counterattack',('Reaction Shot','Reaktionseinstellung','Plan de réaction','Plano de reacción','Inquadratura di reazione'),'positive','physical',counter=True),
S('temporary_immunity',('Continuity Shield','Kontinuitätsschutz','Bouclier de continuité','Escudo de continuidad','Scudo continuità'),'positive','signal',immunity=True),
S('signal_loss',('Signal Loss','Signalverlust','Perte du signal','Pérdida de señal','Perdita segnale'),'negative','signal',{'status_resistance':-.12},.008),
S('static_interference',('Static Interference','Bildrauschen','Interférence statique','Interferencia estática','Interferenza statica'),'negative','interference',{'accuracy':-.10},.012),
S('out_of_sync',('Out of Sync','Asynchron','Désynchronisé','Desincronizado','Fuori sincronia'),'negative','signal',{'initiative':-.10,'evasion':-.04}),
S('glitched',('Glitched','Bildfehler','Déréglé','Distorsionado','Distorto'),'negative','interference',{'status_accuracy':-.10},.014),
S('off_air',('Off Air','Sendepause','Hors antenne','Fuera del aire','Fuori onda'),'negative','signal',{'attack':-.08,'accuracy':-.05},suppress_tags=['broadcast_complex']),
S('overexposed',('Overexposed','Überbelichtet','Surexposé','Sobreexpuesto','Sovraesposto'),'negative','dramatic',{'damage_taken':.10}),
S('dramatically_enhanced',('Dramatically Enhanced','Dramatisch verstärkt','Dramatiquement amplifié','Dramáticamente mejorado','Drammaticamente potenziato'),'positive','dramatic',{'attack':.11,'crit':.035}),
S('commercial_boost',('Commercial Boost','Werbeschub','Bonus publicitaire','Impulso publicitario','Bonus pubblicitario'),'positive','dramatic',{'defense':.07},hot=.018),
S('audience_fatigue',('Audience Fatigue','Publikumsermüdung','Fatigue du public','Fatiga del público','Stanchezza del pubblico'),'negative','psychological',{'attack':-.06,'healing':-.08}),
S('rewinding',('Rewinding','Zurückspulen','Rembobinage','Rebobinado','Riavvolgimento'),'positive','signal',{'evasion':.055},hot=.025),
S('distorted',('Distorted','Verzerrt','Déformé','Distorsionado','Deformato'),'negative','interference',{'status_resistance':-.08,'defense':-.055}),
S('plot_protected',('Plot Protected','Handlungsschutz','Protégé par le récit','Protegido por el guion','Protetto dalla trama'),'positive','dramatic',{'damage_taken':-.10,'defense':.045}),
S('interrupted',('Interrupted','Unterbrochen','Interrompu','Interrumpido','Interrotto'),'negative','signal',{'accuracy':-.055,'status_accuracy':-.055}),
S('genre_shifted',('Genre Shifted','Genre gewechselt','Genre modifié','Género cambiado','Genere cambiato'),'negative','signal',{'evasion':-.08,'status_resistance':-.05}),
S('laugh_track',('Laugh Track','Lachspur','Rires enregistrés','Risas grabadas','Risate registrate'),'negative','psychological',{'accuracy':-.07,'attack':-.04}),
S('applause',('Applause','Applaus','Applaudissements','Aplausos','Applausi'),'positive','dramatic',{'initiative':.07,'accuracy':.035}),
S('regenerating',('Recovery Reel','Erholungsband','Bobine de récupération','Bobina de recuperación','Bobina recupero'),'positive','signal',{},hot=.026),
S('cloaked',('Off Camera','Abseits der Kamera','Hors caméra','Fuera de cámara','Fuori camera'),'positive','spectral',{'evasion':.11}),
S('burning',('Hot Spotlight','Heißer Scheinwerfer','Projecteur brûlant','Foco caliente','Riflettore caldo'),'negative','electrical',{},dot=.018),
S('bleeding',('Continuity Tear','Kontinuitätsriss','Déchirure de continuité','Rotura de continuidad','Strappo di continuità'),'negative','physical',{},dot=.013),
S('poisoned',('Color Bleed','Farbausblutung','Bavure couleur','Sangrado de color','Sbavatura colore'),'negative','interference',{},dot=.017),
S('frozen',('Paused Image','Pausenbild','Image en pause','Imagen pausada','Immagine in pausa'),'negative','signal',{'initiative':-.1},dot=.008),
S('disarmed',('Prop Misplaced','Requisite verlegt','Accessoire égaré','Accesorio perdido','Oggetto smarrito'),'negative','physical',disarm=True),
S('warded',('Signal Ward','Signalschild','Garde signal','Guardia señal','Difesa segnale'),'positive','signal',{'status_resistance':.12}),
S('fortified',('Stage Fortified','Bühne verstärkt','Scène fortifiée','Escenario reforzado','Palco rinforzato'),'positive','physical',{'defense':.14}),
S('coordinated',('Cue Synced','Einsätze synchron','Repères synchronisés','Señales sincronizadas','Segnali sincronizzati'),'positive','signal',{'initiative':.08,'evasion':.03}),
S('low_signal',('Weak Signal','Schwaches Signal','Signal faible','Señal débil','Segnale debole'),'negative','signal',{'status_accuracy':-.09},resource_condition={'resource':'signal_strength','min':0,'max':3}),
S('high_signal',('Clean Signal','Sauberes Signal','Signal propre','Señal limpia','Segnale pulito'),'positive','signal',{'status_resistance':.08},resource_condition={'resource':'signal_strength','min':8}),
S('interference_echo',('Interference Echo','Interferenzecho','Écho d’interférence','Eco de interferencia','Eco interferenza'),'negative','interference',{'attack':-.07},resource_condition={'resource':'interference','min':6}),
]
save('status_effects',status)
# Eight distinct audience preferences, fixed values and no LLM authorship.
profiles=[
('action_fans','Action Fans',['damage','extra_action'],['action_hero','stunt_performer','cartoon_hero'],'Actionfans','Amateurs d’action','Fans de acción','Appassionati d’azione'),
('horror_enthusiasts','Horror Enthusiasts',['status','summon'],['midnight_monster','spectral_performer','creature_performer'],'Horrorfans','Amateurs d’horreur','Aficionados al terror','Appassionati horror'),
('cartoon_fans','Cartoon Fans',['shapeshift','mimic','summon'],CL[5:10],'Zeichentrickfans','Fans de dessin animé','Fans de animación','Fan dei cartoni'),
('documentary_viewers','Documentary Viewers',['cleanse','resource','drain_resource'],['documentary_presenter','television_scientist','field_reporter','investigative_journalist'],'Dokumentarfilm-Publikum','Public documentaire','Público documental','Pubblico documentari'),
('sports_audience','Sports Audience',['damage','shield'],['sports_champion','fitness_instructor','stunt_performer'],'Sportpublikum','Public sportif','Público deportivo','Pubblico sportivo'),
('comedy_audience','Comedy Audience',['heal','mimic','status'],['comedy_performer','talk_show_host','animated_trickster'],'Comedypublikum','Public comique','Público de comedia','Pubblico comico'),
('late_night_viewers','Late-Night Viewers',['dispel','status','summon'],['talk_show_host','music_performer','spectral_performer','signal_manipulator','static_weaver'],'Nachtpublikum','Téléspectateurs de nuit','Espectadores nocturnos','Pubblico notturno'),
('commercial_enthusiasts','Commercial Enthusiasts',['heal','resource','shield'],CL[15:19],'Werbefans','Amateurs de publicité','Fans de publicidad','Appassionati pubblicità')]
profile_defs=[dict(id=id,name=tr(n,g,f,s,it),ops=ops,classes=classes) for id,n,ops,classes,g,f,s,it in profiles]
genres=[
('morning_news','Morning News','Morgennachrichten','Journal du matin','Noticias matinales','Notiziario mattutino','Analytical coordination improves accuracy during the morning segment.',{'accuracy':.045,'status_accuracy':.04},'documentary_viewers',['news_anchor','field_reporter','weather_presenter','investigative_journalist']),
('saturday_morning_cartoons','Saturday Morning Cartoons','Samstagmorgen-Cartoons','Dessins animés du samedi','Dibujos del sábado','Cartoni del sabato','Drawn sequences benefit from a small agility advantage.',{'evasion':.055,'initiative':.04},'cartoon_fans',CL[5:10]),
('commercial_block','Commercial Block','Werbeblock','Bloc publicitaire','Bloque publicitario','Blocco pubblicitario','Fake commercial interlude: recovery and defensive actions improve; muted effects are suspended.',{'healing':.12,'defense':.065},'commercial_enthusiasts',CL[15:19]),
('action_movie','Action Movie','Actionfilm','Film d’action','Película de acción','Film d’azione','The action-film format increases offensive performance.',{'attack':.095},'action_fans',['cartoon_hero','action_hero','stunt_performer','sports_champion','horror_protagonist']),
('late_night_horror','Late-Night Horror','Mitternachtshorror','Horreur nocturne','Terror nocturno','Horror notturno','Dark fictional sequences favor disruptive status effects.',{'status_accuracy':.075},'horror_enthusiasts',CL[10:15]),
('sports_broadcast','Sports Broadcast','Sportübertragung','Émission sportive','Emisión deportiva','Trasmissione sportiva','Fast-paced fictional sports coverage increases tempo.',{'initiative':.085},'sports_audience',['sports_champion','fitness_instructor','stunt_performer']),
('science_documentary','Science Documentary','Wissenschaftsdoku','Documentaire scientifique','Documental científico','Documentario scientifico','Technical demonstrations make controlled actions more precise.',{'accuracy':.075,'status_resistance':.045},'documentary_viewers',CL[25:28]),
('daytime_drama','Daytime Drama','Nachmittagsdrama','Drame de journée','Drama diurno','Dramma diurno','Dramatic pacing supports team coordination and recovery.',{'healing':.07,'status_accuracy':.04},'comedy_audience',['talk_show_host','comedy_performer','commercial_presenter','game_show_host']),
('music_special','Music Special','Musikspecial','Spéciale musicale','Especial musical','Speciale musicale','The shared performance cue improves reaction speed.',{'initiative':.05,'evasion':.025},'late_night_viewers',['music_performer','comedy_performer','talk_show_host','cartoon_sidekick']),
('emergency_broadcast','Emergency Broadcast','Notsendung','Émission d’urgence','Emisión de emergencia','Trasmissione di emergenza','A brief stable transmission recovers signal strength.',{'status_resistance':.07},'documentary_viewers',CL[25:29]+CL[:3]),
('technical_interruption','Technical Interruption','Technische Unterbrechung','Interruption technique','Interrupción técnica','Interruzione tecnica','The signal becomes irregular and interference increases.',{'accuracy':-.045},'late_night_viewers',CL[27:30]),
('test_pattern','Test Pattern','Testbild','Mire','Carta de ajuste','Monoscopio','The pattern favors consistent actions, and the next programme starts after a known interval.',{'defense':.045,'status_accuracy':.025},'cartoon_fans',['static_weaver','signal_manipulator','broadcast_technician','cartoon_inventor'])]
G={r[0]:r for r in genres}
scene_programs={'broadcast_station':'morning_news','channel_one':'morning_news','cartoon_dimension':'saturday_morning_cartoons','commercial_city':'commercial_block','midnight_frequency':'late_night_horror','action_boulevard':'action_movie','sports_arena':'sports_broadcast','melodrama_county':'daytime_drama','science_laboratory':'science_documentary','sunset_frontier':'action_movie','music_district':'music_special','lost_channel':'technical_interruption','static_void':'test_pattern','news_studio':'morning_news','cartoon_animation_studio':'saturday_morning_cartoons','commercial_studio':'commercial_block','action_film_set':'action_movie','horror_film_studio':'late_night_horror','sports_studio':'sports_broadcast','music_studio':'music_special','editing_room':'technical_interruption','vhs_archive':'science_documentary','costume_department':'daytime_drama','practical_effects_workshop':'late_night_horror','signal_control_room':'emergency_broadcast','broadcasting_tower':'technical_interruption','research_department':'science_documentary','production_office':'daytime_drama'}
rules=[]
for id,n,g,f,e,i,desc,mods,audience,classes in genres:
    tr(n,g,f,e,i)
    # Base format affects both sides. A separate compatible class bonus is limited to .04.
    extra={}
    if id=='commercial_block':extra=dict(resource_regen={'focus':1,'signal_strength':1,'broadcast_energy':1},clear_statuses=['audience_fatigue'],blocked_statuses=['silenced','off_air'])
    elif id=='emergency_broadcast':extra=dict(resource_regen={'signal_strength':2,'interference':-1},clear_statuses=['low_signal'])
    elif id=='technical_interruption':extra=dict(resource_regen={'signal_strength':-1,'interference':1})
    rules.append(dict(id=id,name=n,description=desc,duration=2 if id=='commercial_block' else 4,priority=80 if id=='commercial_block' else 75 if id=='emergency_broadcast' else 60,conflicts=[x[0] for x in genres if x[0]!=id]+[x[0]+'_specialty' for x in genres if x[0]!=id],mods=mods,**extra))
    specialty=n+' · '+tr('Genre Expertise','Genrekompetenz','Expertise de genre','Experiencia de género','Competenza di genere')
    rules.append(dict(id=id+'_specialty',name=specialty,description='Characters trained for this format receive a small additional bonus.',duration=2 if id=='commercial_block' else 4,priority=50,classes=classes,conflicts=[x[0]+'_specialty' for x in genres if x[0]!=id],mods={'status_resistance':.045} if id in ('commercial_block','technical_interruption','test_pattern') else {'attack':.04} if id in ('action_movie','late_night_horror','saturday_morning_cartoons','sports_broadcast') else {'accuracy':.04}))
layers={}
keys=list(G)
# Six monotone phases. No cyclical state; commercials have exactly two rounds.
for j,(scene,initial) in enumerate(scene_programs.items()):
    nexts=[initial,'commercial_block' if initial!='commercial_block' else 'test_pattern',keys[(j+3)%12],'technical_interruption','emergency_broadcast',keys[(j+7)%12]]
    for k in range(1,len(nexts)):
        if nexts[k]==nexts[k-1]:nexts[k]=keys[(keys.index(nexts[k])+1)%12]
    rows=[]
    for i,(id,rnd) in enumerate(zip(nexts,(1,4,6,10,14,18))):
        row=dict(id=f'programme_{i+1}',name=G[id][1],description=G[id][6],background=scene,rules=[id,id+'_specialty'])
        if i:row['trigger_round']=rnd
        if id=='commercial_block':row['resource_delta']={'focus':1,'signal_strength':1}
        if id=='technical_interruption':row['resource_delta']={'interference':2,'signal_strength':-1}
        if id=='emergency_broadcast':row['resource_delta']={'interference':-2,'signal_strength':2}
        rows.append(row)
    layers[scene]=rows
save('encounter_layers',layers)
# Optional ambient pressures are separate from programme changes and only
# active at themed scene locations. They remain symmetric and bounded.
hazard_rows=[
('studio_feedback','Studio Feedback','An original imaginary feedback burst briefly disrupts precise actions.','static_interference','interference',['broadcast_technician','signal_manipulator'],['static_entity','retro_mechanical_being'],'signal',['signal_control_room','broadcasting_tower']),
('cel_shear','Cel Shear','An unstable frame alignment briefly shifts the outline of each participant.','out_of_sync','cartoon',['cartoon_inventor','animated_trickster'],['cel_animated_human','cartoon_creature'],'cartoon',['cartoon_dimension','cartoon_animation_studio']),
('lighting_bleed','Lighting Bleed','The stage-light colors produce a temporary overexposure modifier.','overexposed','dramatic',['practical_effects_specialist','music_performer'],['costume_mascot','animated_object'],'dramatic',['music_district','music_studio']),
('midnight_echo','Midnight Echo','A fictional shadow in the recorded footage distorts the scene.','distorted','spectral',['midnight_monster','spectral_performer'],['spectral_broadcast','practical_effect_monster'],'spectral',['midnight_frequency','horror_film_studio']),
('continuity_jump','Continuity Jump','A tape splice puts the visible frame out of synchronization.','genre_shifted','signal',['broadcast_technician','documentary_presenter'],['signal_fragment','test_pattern_entity'],'signal',['lost_channel','vhs_archive','editing_room']),
('static_ripple','Static Ripple','A wave of fictional analogue picture noise introduces a momentary glitch.','glitched','interference',['static_weaver','signal_manipulator'],['static_entity','signal_fragment'],'interference',['static_void'])]
hazards={'definitions':{},'scenes':{}}
for id,n,desc,status_id,typ,cls,species,boost,scenes_ in hazard_rows:
    hazards['definitions'][id]=dict(name=n,description=desc,countermeasures='Fictional genre specialists and compatible signal resistance reduce transient exposure. Both sides follow the same rules.',status=status_id,duration=1,interval=6,resistance_type=typ,class_protection={c:.22 for c in cls},species_protection={x:.22 for x in species},resource_penalty=0,damage_modifiers={boost:.05})
    hazards['scenes'].update({x:id for x in scenes_})
save('hazards',hazards)

forms=[
('cel_switch','Cel Animation Switch',{'evasion':.085,'attack':.025}),
('drama_switch','Daytime Drama Switch',{'status_accuracy':.075,'defense':.025}),
('cartoon_monster_switch','Cartoon Monster Switch',{'initiative':.065,'evasion':.045}),
('static_switch','Interference Switch',{'status_resistance':.09,'initiative':.045,'defense':-.025}),
('stop_motion_switch','Stop-Motion Switch',{'defense':.10,'initiative':-.045}),
('live_action_switch','Live Action Switch',{'accuracy':.075,'defense':.035}),
('puppet_switch','Puppet Show Switch',{'healing':.08,'evasion':.045}),('ordinary_form','Original Format',{'defense':.035}),('guest_form','Guest Format',{'status_resistance':.065,'evasion':.035})]
FORMIDS=[x[0] for x in forms]
for id,n,mods in forms:tr(n,{'cel_switch':'Cel-Animationswechsel','drama_switch':'Dramaserienwechsel','cartoon_monster_switch':'Cartoonmonsterwechsel','static_switch':'Störbildwechsel','stop_motion_switch':'Stop-Motion-Wechsel','live_action_switch':'Realfilmwechsel','puppet_switch':'Puppentheaterwechsel','ordinary_form':'Originalformat','guest_form':'Gastformat'}[id],n,n,n)
combo_rows=[('static_interference','signal','out_of_sync','Signal Alignment'),('marked','dramatic','overexposed','Camera Cue'),('overexposed','cartoon','distorted','Cel Crossover'),('slowed','kinetic','exposed','Momentum Cut'),('genre_shifted','spectral','glitched','Midnight Crossover'),('signal_loss','electrical','interrupted','Relay Restoration')]
combos=[dict(id='broadcast_combo_'+str(i),name=n,required_statuses=[sid],damage_types=[typ],require_partner=True,bonus_damage=.07,effects=[dict(op='status',status=ex,duration=1,chance=.65)],consume_statuses=[sid],cooldown=2,max_per_turn=1) for i,(sid,typ,ex,n) in enumerate(combo_rows)]
thresholds=[dict(id=k,name=n,at=at,description='A temporary exposure level for the fictional programme.',mods=mods,opponent_intel=0) for k,n,at,mods in [('off_camera','Off Camera',0,{}),('observed','Being Watched',35,{}),('overexposed','Overexposed',70,{'evasion':-.025})]]
save('combat_rules',dict(basic_type='physical',basic_name='Stand-in Action',disarm_types=['physical','kinetic'],revive_cap=1,enforce_ability_classes=True,effect_aware_ai=True,attrition=dict(start=9,damage_per_round=.05,damage_cap=.85,recovery_per_round=.08,recovery_cap=.8),max_combo_chain=2,status_combos=combos,forms=[dict(id=id,name=n,mods=mods,abilities=[],replace_abilities=False) for id,n,mods in forms],encounter=dict(stability_name='Signal Stability',initial_stability=80,individual_initial=75,individual_initial_by_class={'static_weaver':42,'signal_manipulator':55},round_delta=-1,individual_round_delta=-1,stability_affinity={cl:('unstable' if cl in CL[-2:] else 'stable') for cl in CL},group_stability_affinity={'network':{'static_entities':'unstable'}},max_active=2,max_layers=6,rules=rules,replace_active_on_layer=True,default_scene='broadcast_station',signal_resource='signal_strength',audience=dict(resource='audience_rating',profiles=profile_defs,rule_profiles={r[0]:r[8] for r in genres},default_profile='documentary_viewers')),operations=dict(opt_in=True,intel_resource='focus',influence_resource='audience_rating',rating_resource='audience_rating',team_intel_max=20,team_intel_start=0,team_influence_max=20,team_influence_start=0,exposure_start=0,exposure_thresholds=thresholds,negotiation=dict(enabled=True,round_limit=12,goal=14))))
summon_rows=[
('broadcast_camera_bot','Camera Bot','A rolling miniature studio camera with mechanical feet.','broadcast_technician','signal','shield'),
('broadcast_cartoon_guest','Cartoon Guest','A hand-drawn original tiny elastic creature with ink outlines.','cartoon_inventor','cartoon','damage'),
('broadcast_puppet_guest','Puppet Guest','A living fabric puppet with stitched face and felt clothing.','spectral_performer','dramatic','heal'),
('broadcast_static_sprite','Static Sprite','A floating cluster of monochrome television noise with a distinct outline.','signal_manipulator','interference','damage'),
('broadcast_spotlight_sprite','Spotlight Sprite','A bright animated theater spotlight on tiny stylized legs.','music_performer','electrical','heal'),
('broadcast_mascot_guest','Mascot Guest','A small handmade costume mascot with oversized fabric features.','product_mascot','cartoon','shield')]
summons=[]
for id,n,desc,cl,typ,op in summon_rows:
    power=.45 if op=='damage' else .08
    effects=[dict(op=op,power=power,**({'type':typ} if op=='damage' else {}))]
    summons.append(dict(id=id,name=n,description=desc,portrait_hint=desc,animation=typ,archetype=cl,duration=2,owner_death='remove',order='after_owner',target_priority='normal',resources=[],stats=dict(hp=.25,attack=.30,defense=.52,initiative=.84),damage_type=typ,basic_action=op,basic_power=power,abilities=[],ai_priority='balanced',skills=[dict(id='summon_skill_'+id,name=n+' Segment',description='A bounded temporary guest performance.',target='enemy' if op=='damage' else 'ally',category='direct' if op=='damage' else 'support',ap=2,cooldown=2,accuracy=.94,critical=False,animation=typ,effects=effects)]))
save('summons',dict(max_per_team=3,max_per_owner=1,max_total_per_team=8,max_total_per_owner=2,lifetime='rounds',templates=summons))
LEX={
'shot':('Opening Shot','Eröffnungseinstellung','Plan d’ouverture','Plano inicial','Inquadratura iniziale'),
'precision':('Close-Up','Nahaufnahme','Gros plan','Primer plano','Primo piano'),
'control':('Cue Interruption','Einsatzunterbrechung','Interruption de repère','Interrupción de señal','Interruzione segnale'),
'area':('Wide Shot','Totale','Plan large','Plano general','Campo lungo'),
'heal':('Recovery Take','Erholungstake','Prise de récupération','Toma de recuperación','Ripresa recupero'),
'teamheal':('Ensemble Recovery','Teamerholung','Récupération collective','Recuperación colectiva','Recupero collettivo'),
'protect':('Cover the Cast','Besetzung schützen','Protéger la distribution','Cubrir reparto','Proteggere il cast'),
'guard':('Protect the Set','Set schützen','Protéger le décor','Proteger plató','Proteggere il set'),
'teamguard':('Stage Protection','Bühnenschutz','Protection de scène','Protección del escenario','Protezione palco'),
'rally':('Standing Ovation','Stehende Ovationen','Ovation debout','Ovación de pie','Standing ovation'),
'cleanse':('Edit the Interference','Störung herausschneiden','Corriger les interférences','Editar interferencia','Correggere interferenza'),
'repair':('Restore Transmission','Übertragung retten','Restaurer la transmission','Restaurar emisión','Ripristinare trasmissione'),
'dispel':('Cut the Cue','Einsatz streichen','Couper le signal','Cortar señal','Tagliare segnale'),
'drain':('Jam the Frequency','Frequenz stören','Brouiller la fréquence','Interferir frecuencia','Disturbare frequenza'),
'feed':('Share the Spotlight','Rampenlicht teilen','Partager le projecteur','Compartir foco','Condividere riflettore'),
'technical':('Resolve the Glitch','Bildfehler beheben','Corriger le défaut','Resolver el fallo','Risolvere difetto'),
'links':('Connect the Segments','Segmente verknüpfen','Relier les segments','Conectar segmentos','Collegare segmenti'),
'social':('Win the Crowd','Publikum gewinnen','Conquérir le public','Ganar al público','Conquistare il pubblico'),
'item':('Recover the Reel','Band wiederfinden','Récupérer la bobine','Recuperar bobina','Recuperare bobina'),
'reserve':('Rehearsal Break','Probenpause','Pause répétition','Pausa ensayo','Pausa prove'),
'advert':('Commercial Break','Werbeunterbrechung','Pause publicitaire','Pausa publicitaria','Pausa pubblicitaria'),
'emergency':('Emergency Broadcast','Notsendung','Émission d’urgence','Emisión de emergencia','Trasmissione d’emergenza'),
'passive':('Prime Time Veteran','Primetime-Veteran','Vétéran du prime time','Veterano de máxima audiencia','Veterano prima serata'),
'signalpassive':('Signal Resistant','Signalresistent','Résistant au signal','Resistente a señal','Resistente al segnale'),
'ratingpassive':('Audience Favorite','Publikumsliebling','Favori du public','Favorito del público','Preferito dal pubblico'),
'reaction':('Plot Armor','Handlungsschutz','Armure narrative','Armadura de trama','Armatura narrativa'),
'counter':('Reaction Shot','Reaktionseinstellung','Plan de réaction','Plano de reacción','Inquadratura di reazione'),
'mimic':('Instant Replay','Sofortwiederholung','Replay instantané','Repetición instantánea','Replica istantanea'),
'form':('Wrong Channel','Falscher Kanal','Mauvaise chaîne','Canal equivocado','Canale sbagliato'),
'extra':('Cliffhanger','Cliffhanger','Suspense final','Suspenso final','Suspense finale'),
'summon':('Special Guest Appearance','Gastauftritt','Invité spécial','Invitado especial','Ospite speciale'),
'burst':('Dramatic Close-Up','Dramatische Nahaufnahme','Gros plan dramatique','Primer plano dramático','Primo piano drammatico'),
'surge':('Cartoon Logic','Cartoonlogik','Logique animée','Lógica animada','Logica animata'),
'momentum':('Dramatic Timing','Dramatisches Timing','Synchronisation dramatique','Momento dramático','Tempismo drammatico'),
'uncanny':('Technical Difficulties','Technische Probleme','Difficultés techniques','Dificultades técnicas','Difficoltà tecniche'),
'joke':('Laugh Track','Lachspur','Rires enregistrés','Pista de risas','Risate registrate'),
'final':('Final Episode','Letzte Folge','Dernier épisode','Episodio final','Ultimo episodio'),
'final_area':('Season Finale','Staffelfinale','Finale de saison','Final de temporada','Finale stagione'),
'final_heal':('Please Stand By','Bitte warten','Veuillez patienter','Un momento por favor','Attendere prego'),
'final_protect':('Continuity Restored','Kontinuität gerettet','Continuité rétablie','Continuidad restaurada','Continuità ripristinata'),
'final_support':('Prime Time Special','Primetime-Special','Spéciale prime time','Especial de máxima audiencia','Speciale prima serata')}
OPEN={'damage':['shot','precision','control','guard'],'controller':['shot','control','links','technical'],'healer':['shot','heal','protect','cleanse'],'support':['shot','rally','social','protect'],'tank':['shot','guard','protect','counter'],'summoner':['shot','summon','guard','technical']}
PATHS={'damage':['passive','reserve','area','dispel','burst','reaction','mimic','form','extra','drain','momentum','surge','final','final_area'],'controller':['signalpassive','reserve','uncanny','dispel','area','ratingpassive','mimic','form','drain','item','joke','burst','final_area','final_support'],'healer':['passive','reserve','teamheal','repair','advert','reaction','feed','form','emergency','item','teamguard','technical','final_heal','final_protect'],'support':['ratingpassive','reserve','teamheal','feed','advert','passive','mimic','form','links','item','teamguard','technical','final_heal','final_support'],'tank':['reaction','reserve','teamguard','dispel','repair','passive','form','extra','drain','guard','teamheal','burst','final_protect','final_area'],'summoner':['signalpassive','reserve','feed','dispel','uncanny','reaction','mimic','form','drain','links','emergency','burst','final_area','final_support']}
CANON={('news_anchor',1):('Breaking News','Eilmeldung','Dernière minute','Última hora','Ultime notizie'),('weather_presenter',2):('Weather Warning','Wetterwarnung','Alerte météo','Alerta meteorológica','Allerta meteo'),('cartoon_hero',16):LEX['surge'],('action_hero',11):LEX['mimic'],('static_weaver',12):LEX['form'],('cartoon_inventor',2):LEX['summon'],('midnight_monster',17):LEX['final'],('broadcast_technician',17):LEX['final_heal'],('talk_show_host',5):LEX['passive'],('music_performer',5):LEX['ratingpassive'],('signal_manipulator',9):LEX['uncanny'],('stunt_performer',5):LEX['reaction'],('commercial_presenter',9):LEX['advert']}
FORM_MAP={'action_hero':'cel_switch','news_anchor':'drama_switch','midnight_monster':'cartoon_monster_switch','static_weaver':'static_switch','spectral_performer':'puppet_switch','creature_performer':'stop_motion_switch','product_mascot':'stop_motion_switch','cartoon_hero':'live_action_switch'}
SUMMON_MAP={'cartoon_inventor':'broadcast_cartoon_guest','spectral_performer':'broadcast_puppet_guest','signal_manipulator':'broadcast_static_sprite'}
def d(op,power,**kw):return dict(op=op,power=power,**kw)
def st(s,duration=2,chance=.7,**kw):return dict(op='status',status=s,duration=duration,chance=chance,**kw)
n_status={x['id']:x['name'] for x in status}
skills=[];seen=set()
levels=[(1,1)]*4+[(1,5),(1,8),(1,10),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)]
for i,(cid,role,typ,res,*hook) in enumerate(C):
    plan=OPEN[role]+PATHS[role]
    if cid in ('news_anchor','field_reporter','investigative_journalist'):plan[1]='control'
    if cid=='weather_presenter':plan[1]='uncanny'
    if cid=='game_show_host':plan[2]='social'
    if cid=='comedy_performer':plan[2]='joke'
    if cid=='static_weaver':plan[3]='drain'
    for j,code in enumerate(plan,1):
        labels=CANON.get((cid,j),LEX[code]);names=list(labels) if (cid,j) in CANON and labels[0] not in seen else [f'{hook[k]} · {labels[k]}' for k in range(5)]
        if names[0] in seen:names=[n+' '+str(j) for n in names]
        name=tr(*names);seen.add(name)
        factor=.970+((i*18+j)/540)*.060
        h=lambda power,**kw:d('damage',round(power*factor,5),type=typ,**kw)
        p=lambda power:round(power*factor,5)
        neg=['signal_loss','static_interference','out_of_sync','glitched','overexposed','genre_shifted','distorted','laugh_track','interrupted'][i%9]
        pos=['focused','coordinated','applause','warded','inspired','protected','commercial_boost','dramatically_enhanced','plot_protected'][i%9]
        cat,target,ap,cd='direct','enemy',2,1
        costs={res:1};ef=[];enc=None;op=None;kind='active';cp=False
        if code=='shot':
            ef=[h(1.12 if role in ('damage','tank') else 1.03),st(neg,1,.48)]
            if cid=='news_anchor':ef=[h(.96),st('interrupted',1,.6),st('focused',1,1,to='self')];op={'team_intel_delta':1}
        elif code=='precision':ef=[h(1.25,crit_bonus=.08),st('marked',1,.50)];costs={'focus':1}
        elif code=='control':cat='control';cd=2;ef=[h(.62 if role=='controller' else .75),st(neg,2,.75),d('drain_ap',1)]
        elif code=='area':cat,target,ap,cd='area','all_enemies',3,2;costs={res:2};ef=[h(.64),st(neg,1,.55)]
        elif code=='heal':cat,target='support','ally';ef=[d('heal',p(.20)),st(pos,1,1)]
        elif code=='teamheal':cat,target,ap,cd='support','all_allies',3,3;costs={res:2};ef=[d('heal',p(.092)),st('regenerating',2,1)]
        elif code=='protect':cat,target,cd='support','ally',2;ef=[d('shield',p(.165)),st(pos,2,1)]
        elif code=='guard':cat,target,cd='buff','self',2;ef=[d('shield',p(.19)),st('guarded',2,1)]
        elif code=='teamguard':cat,target,ap,cd='support','all_allies',3,3;costs={res:2};ef=[d('shield',p(.085)),st('plot_protected',1,1)]
        elif code=='rally':cat,target,cd='buff','all_allies',2;ef=[st('inspired',2,1),st(pos,1,1),d('shield',p(.045))];op={'team_influence_delta':1}
        elif code=='cleanse':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('cleanse',2),d('heal',p(.08)),st('warded',1,1)]
        elif code=='repair':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('resource',2,resource='signal_strength'),d('drain_resource',2,resource='interference'),d('heal',p(.10))];enc={'individual_delta':8,'stability_delta':3}
        elif code=='dispel':cat,cd='control',2;ef=[h(.77),d('dispel',1),st(neg,1,.55)]
        elif code=='drain':
            cat,cd='debuff',2;ef=[h(.78),d('drain_resource',2,resource='signal_strength'),d('resource',1,resource='interference')]
            enc={'stability_delta':-3} if cid in CL[-2:] else {'individual_delta':4}
        elif code=='feed':cat,target,ap,cd='support','ally',1,2;costs={'focus':1};ef=[d('resource',2,resource='focus'),d('resource',1,resource='signal_strength'),d('shield',p(.04))]
        elif code=='technical':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('shield',p(.11)),st('coordinated',2,1)];op={'objective_progress':{'technical':1+i%2},'team_intel_delta':1}
        elif code=='links':cat,target,cd='support','self',2;costs={'focus':1};ef=[st('focused',2,1),d('shield',p(.05))];op={'objective_progress':{'links':1+i%2},'team_intel_delta':1}
        elif code=='social':cat,target,cd='support','ally',2;ef=[d('heal',p(.075)),st('applause',2,1)];op={'team_influence_delta':2,'negotiation_power':2}
        elif code=='item':cat,target,cd='support','self',2;costs={'focus':1};ef=[d('shield',p(.08)),st('warded',2,1)];op={'objective_progress':{'item':1+i%2},'team_intel_delta':1}
        elif code=='reserve':cat,target,ap,cd='buff','self',1,3;costs={};ef=[d('resource',2,resource=res),d('resource',1,resource='signal_strength'),d('shield',p(.045))]
        elif code=='advert':
            cat,target,ap,cd='support','all_allies',2,4;costs={res:2};ef=[d('heal',p(.055)),st('commercial_boost',2,1),d('resource',1,resource='focus')];enc={'activate':'commercial_block','stability_delta':5}
        elif code=='emergency':cat,target,ap,cd='support','all_allies',3,4;costs={res:2};ef=[d('resource',1,resource='signal_strength'),d('drain_resource',2,resource='interference'),d('shield',p(.055))];enc={'activate':'emergency_broadcast','individual_delta':12,'stability_delta':8}
        elif code in ('passive','signalpassive','ratingpassive','reaction'):
            cat,target,ap,cd,costs='passive','self',0,0,{};kind='reaction' if code=='reaction' else 'passive'
            if code=='reaction':ef=[d('survive',p(.13)),d('passive_mod',p(.025),stat='defense')]
            elif code=='signalpassive':ef=[d('passive_mod',p(.065),stat='status_resistance',resource_condition={'resource':'signal_strength','min':7}),d('passive_type',p(.045),type=typ)]
            elif code=='ratingpassive':ef=[d('passive_mod',p(.06),stat='attack',resource_condition={'resource':'audience_rating','min':7}),d('passive_mod',p(.035),stat='initiative')]
            else:ef=[d('passive_mod',p(.04),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),d('passive_type',p(.052),type=typ)]
        elif code=='counter':cat,target,cd='buff','self',2;ef=[st('counterattack',2,1),d('shield',p(.10))]
        elif code=='mimic':cat,ap,cd='control',2,4;costs={'signal_strength':2};ef=[dict(op='mimic',duration=2,power=1),h(.45)]
        elif code=='form':cat,target,cd='buff','self',4;costs={'signal_strength':2};ef=[dict(op='shapeshift',form=FORM_MAP.get(cid,FORMIDS[i%len(FORMIDS)]),duration=2,power=1,to='self'),d('shield',p(.07))]
        elif code=='extra':cat,target,ap,cd='buff','self',3,4;costs={res:3};ef=[d('extra_action',1,to='self'),st(pos,1,1),d('shield',p(.025))]
        elif code=='summon':
            cat,target,ap,cd='support','self',3,4;costs={res:3};ef=[dict(op='summon',summon=SUMMON_MAP[cid],power=1),d('shield',p(.04))]
        elif code=='burst':ap,cd=3,3;costs={res:3};ef=[h(1.46,execute=.11),st(neg,2,.7)]
        elif code=='surge':cat,target,cd='area','all_enemies',3;ap=3;costs={res:2};ef=[h(.73),st('slowed',1,.7),st('dramatically_enhanced',1,1,to='self')]
        elif code=='momentum':cat,target,cd='buff','self',2;costs={'focus':1};ef=[d('resource',2,resource=res),st('dramatically_enhanced',2,1),d('shield',p(.04))]
        elif code=='uncanny':
            cat,cd='control',3;costs={'signal_strength':1};ef=[h(.68),st('static_interference',2,.76),d('resource',1,resource='interference')]
            enc={'activate':'technical_interruption','stability_delta':-4} if cid in CL[-3:] or cid=='weather_presenter' else {'counter':'technical_interruption','individual_delta':8}
            if cid=='weather_presenter':ef=[h(.66),st('out_of_sync',2,.75),d('drain_ap',1)]
        elif code=='joke':cat,target,cd='control','all_enemies',3;ap=3;costs={res:2};ef=[h(.42),st('laugh_track',2,.78)]
        elif code.startswith('final'):
            kind='ultimate';ap=4;cd=4;costs={res:4,'signal_strength':2} if res!='signal_strength' else {res:4}
            if cid in CL[-2:]:costs={res:3,'signal_strength':1,'interference':2}
            costs['audience_rating']=2
            if code=='final':ef=[h(1.64,execute=.15),st(neg,2,.72)]
            elif code=='final_area':cat,target='area','all_enemies';ef=[h(.88),d('damage',p(.16),type='signal'),st(neg,2,.58)]
            elif code=='final_heal':cat,target='support','all_allies';ef=[d('heal',p(.15)),d('cleanse',1),st('regenerating',2,1)];enc={'individual_delta':12,'stability_delta':8}
            elif code=='final_protect':cat,target='support','all_allies';ef=[d('shield',p(.14)),st('plot_protected',2,1),d('resource',1,resource='signal_strength')]
            elif code=='final_support':cat,target='support','all_allies';ef=[d('heal',p(.08)),d('shield',p(.10)),st('coordinated',2,1)];op={'team_influence_delta':2}
        else:raise ValueError(code)
        if cid=='static_weaver' and code=='drain':costs={'interference':1};ef.append(d('resource',2,resource='interference',to='self'))
        # Authored show signatures exercise every effect family in ordinary
        # combat, rather than leaving television statuses as unused metadata.
        extra_status={
          ('cartoon_villain',9):('stunned',1,.45),
          ('signal_manipulator',9):('off_air',2,.65),
          ('field_reporter',8):('silenced',1,.56),
          ('game_show_host',8):('silenced',1,.48),
          ('comedy_performer',3):('audience_fatigue',2,.60),
          ('commercial_presenter',1):('audience_fatigue',1,.40),
          ('animated_trickster',13):('rewinding',2,1.0),
          ('talk_show_host',6):('rewinding',2,1.0),
          ('sports_champion',15):('haste',2,1.0),
          ('broadcast_technician',16):('temporary_immunity',1,1.0),
          ('horror_protagonist',4):('cloaked',2,1.0),
          ('music_performer',1):('burning',1,.50),
          ('action_hero',2):('bleeding',2,.45),
          ('cartoon_villain',8):('poisoned',2,.50),
          ('weather_presenter',2):('frozen',1,.60),
          ('stunt_performer',13):('disarmed',1,.50),
          ('creature_performer',2):('fortified',2,1.0),
          ('static_weaver',4):('low_signal',2,.75),
          ('broadcast_technician',8):('high_signal',2,1.0),
          ('static_weaver',14):('interference_echo',2,.75),
          ('news_anchor',2):('weakened',1,.65),
          ('field_reporter',2):('exposed',1,.60),
        }
        if (cid,j) in extra_status:
            sid,duration,chance=extra_status[(cid,j)]
            if cat=='passive':raise AssertionError((cid,j,'passive status'))
            # Replace a previous status of the same disposition where possible,
            # otherwise add one capped, short-lived original effect.
            kind_status=next(x['kind'] for x in status if x['id']==sid)
            replace_index=next((k for k,e in enumerate(ef) if e['op']=='status' and next(x['kind'] for x in status if x['id']==e['status'])==kind_status and e.get('to')!='self'),None)
            if replace_index is not None:ef[replace_index]=st(sid,duration,chance)
            else:ef.append(st(sid,duration,chance,**({'to':'self'} if kind_status=='positive' and target in ('enemy','all_enemies') else {})))
            # One-turn interruption is tracked by existing stun guard; it has
            # no repeat privilege and never increases the action count.
            if sid in ('stunned','silenced'):cd=max(cd,3)
        if j in (1,2) and not enc and not op and cat!='passive' and all(e['op'] in ('damage','status','heal','shield','cleanse','dispel') for e in ef):cp=True
        rank,level=levels[j-1]
        effect_txt=[];effect_trans={l:[] for l in LANGS}
        for e in ef:
            opid=e['op'];value=e.get('power',0)
            if opid=='status':
                title=n_status[e['status']]; strings=[f'{title} ({e["duration"]} rounds, {round(e["chance"]*100)}%)']+[f'{L[l].get(title,title)} ({e["duration"]} {r}, {round(e["chance"]*100)}%)' for l,r in zip(LANGS,('Runden','tours','rondas','turni'))]
            elif opid in ('damage','heal','shield','passive_mod','passive_type','survive'):
                labels={'damage':('Damage','Schaden','Dégâts','Daño','Danno'),'heal':('Healing','Heilung','Soins','Curación','Cura'),'shield':('Shield','Schild','Bouclier','Escudo','Scudo'),'passive_mod':('Passive modifier','Passiver Modifikator','Modificateur passif','Modificador pasivo','Modificatore passivo'),'passive_type':('Passive damage bonus','Passiver Schadensbonus','Bonus dégâts passif','Bono de daño pasivo','Bonus danni passivo'),'survive':('Survive once','Einmal überleben','Survivre une fois','Sobrevivir una vez','Sopravvivere una volta')}[opid]
                val=f'{value:.2f}×' if opid=='damage' else f'{value*100:.1f}%';strings=[f'{lab}: {val}' + (' '+str(e.get('stat',e.get('type',''))) if e.get('stat') or e.get('type') else '') for lab in labels]
            else:
                labs={'resource':('Restore','Wiederherstellen','Restaurer','Restaurar','Ripristinare'),'drain_resource':('Drain','Entziehen','Drainer','Drenar','Drenare'),'drain_ap':('Action points removed','Aktionspunkte entzogen','Points d’action retirés','Puntos de acción retirados','Punti azione rimossi'),'cleanse':('Remove negative effects','Negative Effekte entfernen','Dissiper effets négatifs','Eliminar efectos negativos','Rimuovere effetti negativi'),'dispel':('Remove positive effects','Positive Effekte entfernen','Dissiper effets positifs','Eliminar efectos positivos','Rimuovere effetti positivi'),'summon':('Temporary guest','Temporärer Gast','Invité temporaire','Invitado temporal','Ospite temporaneo'),'mimic':('Bounded replay','Begrenzte Wiederholung','Replay limité','Repetición limitada','Replica limitata'),'shapeshift':('Temporary visual format','Temporäre Darstellung','Format visuel temporaire','Formato visual temporal','Formato visivo temporaneo'),'extra_action':('One bounded extra action','Eine begrenzte Zusatzaktion','Une action supplémentaire limitée','Una acción adicional limitada','Un’azione extra limitata')}[opid]
                strings=[f'{lab}: {value if opid not in ("summon","mimic","shapeshift") else e.get("duration",2)}' + (' '+R.get(e.get('resource'),e.get('resource','')) if 'resource' in e else '') for lab in labs]
            effect_txt.append(strings[0]);[effect_trans[l].append(strings[x+1]) for x,l in enumerate(LANGS)]
        if enc:
            effect_txt.append('Programme signal change: '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in enc.items()))
            for l,lab in zip(LANGS,('Signaländerung','Variation du signal','Cambio de señal','Cambio segnale')):effect_trans[l].append(lab+': '+str(enc))
        if op:
            effect_txt.append('Objective support: '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in op.items()))
            for l,lab in zip(LANGS,('Zielunterstützung','Soutien objectif','Apoyo objetivo','Supporto obiettivo')):effect_trans[l].append(lab+': '+str(op))
        desc=tr(name+': '+'; '.join(effect_txt),*[names[x+1]+': '+'; '.join(effect_trans[l]) for x,l in enumerate(LANGS)])
        a=dict(id=f'broadcast_{cid}_{j}',name=name,description=desc,category=cat,target=target,rank=rank,level=level,ap=ap,cooldown=cd,max_level=5,accuracy=.94 if target in ('enemy','all_enemies') else 1.,critical=target in ('enemy','all_enemies'),effects=ef,tags=[typ,cid]+(['broadcast_complex'] if j>=11 and cat!='passive' else []),weight=1.6 if j<=4 else 1.,icon=cat,animation='summon' if code=='summon' else 'healing' if any(e['op']=='heal' for e in ef) else 'barrier' if target not in ('enemy','all_enemies') else typ,icon_prompt=icon(name),classes=[cid],ability_type=kind)
        if costs:a['resource_costs']=costs
        if cp:a['copyable']=True
        if enc:a['encounter_effect']=enc
        if op:a['operation_effect']=op
        if j>=11 and cat!='passive' and not costs.get('signal_strength'):a.setdefault('resource_costs',{})['signal_strength']=1
        if j==15:
            config=json.loads((OUT/'groupings.json').read_text())
            members=next(row['members'] for row in config if row['id']=='network')
            eligible=[x['id'] for x in members if cid in x.get('classes',[])]
            # Every optional signature has at least one valid network, and at
            # least 17 other class skills remain available without this gate.
            if len(eligible)>1:a['groups']={'network':[eligible[0]]}
        skills.append(a)
assert len(skills)==540 and len({a['id'] for a in skills})==540 and len({a['name'] for a in skills})==540
def signature(a):return json.dumps({k:a.get(k) for k in ('target','effects','resource_costs','encounter_effect','operation_effect')},sort_keys=True)
assert len({signature(a) for a in skills})==540
save('abilities',skills)
points=json.loads((ROOT/'modules/great_expedition/content/talents.json').read_text())['points']
trees=[]
def effect(stat,amount,mode='relative'):return dict(stat=stat,label=stat.replace('_',' ').replace(':',': ').title(),mode=mode,amount=amount)
def node(id,name,x,y,cap,cost,level,rank,requires,effects,**kwargs):return dict(id=id,name=name,description='A bounded specialization in fictional programme performance.',position=dict(x=x,y=y),cap=cap,cost=cost,level=level,rank=rank,requires=[dict(id=k,ranks=v) for k,v in requires],effects=effects,icon_prompt=icon(name),**kwargs)
paths_by_role={'damage':('attack','crit','initiative','defense'),'controller':('status_accuracy','accuracy','initiative','status_resistance'),'healer':('healing_power','shield_power','initiative','status_resistance'),'support':('healing_power','status_accuracy','initiative','shield_power'),'tank':('defense','shield_power','attack','status_resistance'),'summoner':('attack','initiative','evasion','shield_power')}
for i,(cid,role,typ,res,*hook) in enumerate(C):
    tid='broadcast_tree_'+cid;root=tid+'_root';title=hook[0]+' Specialization'
    tr(title,*[hook[k]+' – '+lab for k,lab in zip(range(1,5),('Spezialisierung','spécialisation','especialización','specializzazione'))])
    nodes=[node(root,title+' Foundation',475,45,2,1,1,1,[],[effect('initiative',.009)])]
    for j,stat in enumerate(paths_by_role[role]):
        pid=f'{tid}_path{j}';n=hook[0]+' · '+['Performance','Presentation','Rehearsal','Continuity'][j]
        nodes.append(node(pid,n,120+j*240,210,3,1,8,1,[(root,1)],[effect(stat,.012 if stat not in ('attack','defense') else .017)]))
        nodes.append(node(pid+'_mastery',n+' Mastery',120+j*240,400,1,2,27,2,[(pid,2)],[effect(stat,.026),effect('resource_start:'+res,1,'add')],exclusive_group=tid+'_exclusive'))
    trees.append(dict(id=tid,name=title,description='Select one advanced production discipline. Every class has four branching paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=icon(title),background_prompt='Subtle dark navy analog television control-board pattern with cyan lines and no lettering.'))
NETWORKS=['news_network','midnight_horror','saturday_cartoons','commercial_network','action_channel','music_television','sports_network','science_channel','daytime_drama','western_classics','static_entities','lost_programming']
network_stats=['status_accuracy','status_resistance','evasion','healing_power','attack','initiative','crit','accuracy','shield_power','defense','status_accuracy','resistance']
for i,(nid,stat) in enumerate(zip(NETWORKS,network_stats)):
    title=nid.replace('_',' ').title()+' Studio Practice';tid='broadcast_network_'+nid;root=tid+'_root'
    trees.append(dict(id=tid,name=title,description='A shared broadcast discipline.',classes=[],groups={'network':[nid]},cap=3,nodes=[node(root,title,320,45,2,1,1,1,[],[effect(stat,.009,'add')]),node(tid+'_reserve',title+' Reserve',320,240,1,2,20,2,[(root,2)],[effect('resource_max:signal_strength',1,'add')])],icon_prompt=icon(title),background_prompt='A dark analog studio control-panel texture.'))
save('talents',dict(format='graph',enabled=True,points=points,trees=trees))
synergies=[]
for nid,stat in zip(NETWORKS,network_stats):
    title=nid.replace('_',' ').title()+' Team Cue'
    synergies.append(dict(id='broadcast_synergy_'+nid,name=title,description='Two compatible members of this network receive a bounded team advantage.',groups=[],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,group_conditions={'network':{'members':{nid:2}}},effects=[dict(type='stat',stat='healing' if stat=='healing_power' else 'defense' if stat=='shield_power' else stat,power=.022)]))
save('synergies',synergies)
tr('Audience profile','Publikumsprofil','Profil du public','Perfil de audiencia','Profilo pubblico')
tr('Programme rules','Programmregeln','Règles de programme','Reglas del programa','Regole programma')
tr('Programme','Programm','Programme','Programa','Programma')
tr('Team A · Audience rating','Team A · Zuschauerquote','Équipe A · Audience','Equipo A · Audiencia','Squadra A · Ascolto')
tr('Team B · Audience rating','Team B · Zuschauerquote','Équipe B · Audience','Equipo B · Audiencia','Squadra B · Ascolto')
tr('rating at least','Mindestzuschauerquote','Audience minimale','Audiencia mínima','Ascolto minimo')
tr('Signal Stability','Signalstabilität','Stabilité du signal','Estabilidad de señal','Stabilità segnale')
tr('Varied performances favored by this audience raise ratings. Repeating the same ability within two rounds reduces impact; extra actions do not add ratings.','Abwechslungsreiche, vom Publikum bevorzugte Auftritte steigern die Quote. Dieselbe Fähigkeit innerhalb von zwei Runden zu wiederholen verringert die Wirkung; Zusatzaktionen steigern die Quote nicht.','Les performances variées appréciées du public augmentent l’audience. Répéter une aptitude dans les deux tours réduit son impact ; les actions supplémentaires n’ajoutent pas d’audience.','Las actuaciones variadas preferidas por el público aumentan la audiencia. Repetir una habilidad en dos rondas reduce su impacto; las acciones adicionales no suman audiencia.','Le esibizioni varie preferite dal pubblico aumentano gli ascolti. Ripetere un’abilità entro due turni ne riduce l’impatto; le azioni extra non aumentano gli ascolti.')
(ROOT/'scripts/broadcast-combat-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print('Authored',len(skills),'abilities,',len(status),'statuses,',len(trees),'trees,',len(layers),'programme scenes,',len(summons),'temporary guests.')
