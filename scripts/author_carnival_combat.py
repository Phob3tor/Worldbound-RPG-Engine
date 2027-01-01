"""Authored bounded Carnival of Shadows combat content; no executable module data."""
import json,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/carnival_of_shadows/content'
OUT.mkdir(parents=True,exist_ok=True)
LANGS=('de','fr','es','it')
L={l:{} for l in LANGS}
def tr(en,*translations):
    for l,v in zip(LANGS,translations):L[l][en]=v
    return en
def save(k,v): (OUT/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def icon(name): return f"A single centered original Belle Époque circus emblem symbolizing {name}. Render it in antique gold and rich burgundy enamel on a medium neutral gray background. Use a simple bold silhouette without lettering or logos."
# ID, role, damage, specialty resource, distinctive on-air hook and translations.
C=[('ringmaster', 'support', 'radiant', 'focus', 'Ringmaster', 'Zirkusdirektion', 'Maître de piste', 'Maestro de pista', 'Direttore di pista'), ('clown', 'damage', 'physical', 'stamina', 'Clown', 'Clown', 'Clown', 'Payaso', 'Clown'), ('harlequin', 'damage', 'illusion', 'arcane_energy', 'Harlequin', 'Harlekin', 'Arlequin', 'Arlequín', 'Arlecchino'), ('jester', 'damage', 'psychic', 'stamina', 'Jester', 'Narr', 'Bouffon', 'Bufón', 'Giullare'), ('comedian', 'support', 'psychic', 'focus', 'Comedian', 'Komiker', 'Comique', 'Cómico', 'Comico'), ('mime', 'controller', 'illusion', 'focus', 'Mime', 'Pantomime', 'Mime', 'Mimo', 'Mimo'), ('storyteller', 'support', 'psychic', 'focus', 'Storyteller', 'Erzähler', 'Conteur', 'Narrador', 'Narratore'), ('stage_actor', 'support', 'radiant', 'focus', 'Stage Actor', 'Bühnendarsteller', 'Comédien', 'Actor teatral', 'Attore'), ('acrobat', 'damage', 'physical', 'stamina', 'Acrobat', 'Akrobat', 'Acrobate', 'Acróbata', 'Acrobata'), ('trapeze_artist', 'damage', 'physical', 'stamina', 'Trapeze Artist', 'Trapezakrobat', 'Trapéziste', 'Trapecista', 'Trapezista'), ('tightrope_walker', 'damage', 'physical', 'stamina', 'Tightrope Walker', 'Seiltänzer', 'Funambule', 'Funambulista', 'Funambolo'), ('contortionist', 'damage', 'physical', 'stamina', 'Contortionist', 'Kontorsionist', 'Contorsionniste', 'Contorsionista', 'Contorsionista'), ('strongman', 'tank', 'physical', 'stamina', 'Strongman', 'Kraftartist', 'Homme fort', 'Forzudo', 'Uomo forte'), ('escape_artist', 'controller', 'illusion', 'stamina', 'Escape Artist', 'Entfesselungskünstler', 'Artiste d’évasion', 'Escapista', 'Escapista'), ('juggler', 'damage', 'physical', 'stamina', 'Juggler', 'Jongleur', 'Jongleur', 'Malabarista', 'Giocoliere'), ('stunt_performer', 'damage', 'physical', 'stamina', 'Stunt Performer', 'Stuntartist', 'Cascadeur', 'Especialista', 'Cascatore'), ('illusionist', 'controller', 'illusion', 'arcane_energy', 'Illusionist', 'Illusionist', 'Illusionniste', 'Ilusionista', 'Illusionista'), ('mirror_illusionist', 'summoner', 'illusion', 'arcane_energy', 'Mirror Illusionist', 'Spiegelillusionist', 'Illusionniste des miroirs', 'Ilusionista de espejos', 'Illusionista degli specchi'), ('shadow_performer', 'damage', 'shadow', 'arcane_energy', 'Shadow Performer', 'Schattenartist', 'Artiste des ombres', 'Artista de sombras', 'Artista delle ombre'), ('hypnotist', 'controller', 'psychic', 'focus', 'Hypnotist', 'Hypnotiseur', 'Hypnotiseur', 'Hipnotista', 'Ipnotista'), ('mentalist', 'controller', 'psychic', 'focus', 'Mentalist', 'Mentalist', 'Mentaliste', 'Mentalista', 'Mentalista'), ('fortune_teller', 'support', 'arcane', 'arcane_energy', 'Fortune Teller', 'Wahrsager', 'Voyant', 'Adivino', 'Indovino'), ('spirit_medium', 'healer', 'spectral', 'arcane_energy', 'Spirit Medium', 'Geistermedium', 'Médium', 'Médium', 'Medium'), ('mask_weaver', 'support', 'arcane', 'arcane_energy', 'Mask Weaver', 'Maskenweber', 'Faiseur de masques', 'Tejedor de máscaras', 'Tessitore di maschere'), ('puppeteer', 'summoner', 'illusion', 'focus', 'Puppeteer', 'Puppenspieler', 'Marionnettiste', 'Titiritero', 'Burattinaio'), ('marionette_performer', 'summoner', 'illusion', 'mechanical_energy', 'Marionette Performer', 'Marionettenartist', 'Artiste marionnette', 'Artista marioneta', 'Artista marionetta'), ('clockwork_artisan', 'healer', 'mechanical', 'mechanical_energy', 'Clockwork Artisan', 'Uhrwerkhandwerker', 'Artisan mécanique', 'Artesano mecánico', 'Artigiano meccanico'), ('prop_master', 'support', 'mechanical', 'focus', 'Prop Master', 'Requisiteur', 'Accessoiriste', 'Utilero', 'Attrezzista'), ('costume_designer', 'support', 'radiant', 'focus', 'Costume Designer', 'Kostümbildner', 'Costumier', 'Figurinista', 'Costumista'), ('stage_technician', 'healer', 'mechanical', 'mechanical_energy', 'Stage Technician', 'Bühnentechniker', 'Technicien de scène', 'Técnico de escena', 'Tecnico di scena')]
CL=[r[0] for r in C]
types=['physical','arcane','illusion','shadow','spectral','mechanical','psychic','radiant']
save('damage_types',types)
for n,g,f,s,it in [('physical','Physisch','Physique','Físico','Fisico'),('arcane','Arkan','Arcanique','Arcano','Arcano'),('illusion','Illusion','Illusion','Ilusión','Illusione'),('shadow','Schatten','Ombre','Sombra','Ombra'),('spectral','Spektral','Spectral','Espectral','Spettrale'),('mechanical','Mechanisch','Mécanique','Mecánico','Meccanico'),('psychic','Psychisch','Psychique','Psíquico','Psichico'),('radiant','Strahlend','Rayonnant','Radiante','Radiante')]:tr(n,g,f,s,it)
resources=[
('stamina','Stamina','#b2d8a1',12,8,2,0,'Ausdauer','Endurance','Resistencia','Resistenza'),
('focus','Focus','#a4da83',12,8,2,0,'Fokus','Concentration','Concentración','Concentrazione'),
('applause','Applause','#ea8fc9',12,3,0,0,'Applaus','Applaudissements','Aplausos','Applausi'),
('suspense','Suspense','#ffc778',12,4,0,1,'Spannung','Suspense','Suspenso','Suspense'),
('stage_presence','Stage Presence','#e8c285',12,9,1,0,'Bühnenpräsenz','Présence scénique','Presencia escénica','Presenza scenica'),
('arcane_energy','Arcane Energy','#a2a3ed',12,6,2,0,'Arkane Energie','Énergie arcanique','Energía arcana','Energia arcana'),
('mechanical_energy','Mechanical Energy','#d8a98b',12,7,2,0,'Mechanische Energie','Énergie mécanique','Energía mecánica','Energia meccanica')]

R={id:tr(n,g,f,e,i) for id,n,c,m,st,r,a,g,f,e,i in resources}
Rdesc={'stamina':'Physical energy renewed each round.','focus':'A precision pool refilled at each stage round.','applause':'Varied successful acts earn applause; repeated acts lose impact.','suspense':'Build suspense by acting or deliberately rehearsing; spend it to reveal a finale.','stage_presence':'Stage presence strengthens precision and control resistance; advanced tricks consume it.','arcane_energy':'Regenerating arcane energy used by supernatural specialists.','mechanical_energy':'Regenerating mechanical energy for clockwork specialists.'}
all_pools=['focus','applause','suspense','stage_presence']
pool_by_cl={cid:list(dict.fromkeys(all_pools+[res]+(['stamina'] if cid in ('harlequin','marionette_performer') else []))) for cid,role,typ,res,*_ in C}
save('combat_resources',{'definitions':[dict(id=id,name=n,color=c,max=m,start=st,regen=r,action_gain=a,regen_timing='round',description=Rdesc[id],icon_prompt=icon(n)) for id,n,c,m,st,r,a,*_ in resources],'classes':pool_by_cl,'default':all_pools,'species':{'automata':['mechanical_energy'],'specters':['arcane_energy'],'mirrorborn':['arcane_energy'],'shadowborn':['arcane_energy'],'candle_spirits':['arcane_energy'],'illusionborn':['arcane_energy']},'ap_mode':'both'})

def S(id,labels,kind,typ,mods=None,dot=0,hot=0,**flags):
    n=tr(*labels); mods=mods or {}
    parts=[f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()]
    if dot:parts.append(f'{dot*100:.1f}% of maximum HP lost each turn')
    if hot:parts.append(f'{hot*100:.1f}% of maximum HP restored each turn')
    if flags.get('stun'):parts.append('Skips one turn; repeated stun has built-in protection')
    if flags.get('silence'):parts.append('Blocks special actions')
    if flags.get('counter'):parts.append('Allows a bounded counter action')
    if flags.get('immunity'):parts.append('Blocks negative status application')
    if flags.get('disarm'):parts.append('Blocks selected physical and mechanical actions')
    if flags.get('suppress_tags'):parts.append('Suppresses complex stage actions while active')
    if flags.get('resource_condition'):
        c=flags['resource_condition'];parts.append(f'Only active while {R.get(c["resource"],c["resource"])} is between {c.get("min",0)} and {c.get("max",20)}')
    desc=n+': '+('; '.join(parts) or 'Bounded temporary game effect.')
    return dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=desc,icon_prompt=icon(n),**flags)
status=[
S('stunned',('Stunned', 'Betäubt', 'Étourdi', 'Aturdido', 'Stordito'),'negative','illusion',stun=True),
S('silenced',('Silenced', 'Verstummt', 'Silence', 'Silenciado', 'Silenziato'),'negative','arcane',silence=True),
S('weakened',('Weakened','Geschwächt','Affaibli','Debilitado','Indebolito'),'negative','physical',{'attack':-.12}),
S('exposed',('Exposed','Entblößt','Exposé','Expuesto','Esposto'),'negative','radiant',{'defense':-.12}),
S('marked',('Marked', 'Markiert', 'Marqué', 'Marcado', 'Marcato'),'negative','arcane',{'damage_taken':.09}),
S('slowed',('Slowed', 'Verlangsamt', 'Ralenti', 'Ralentizado', 'Rallentato'),'negative','physical',{'initiative':-.12}),
S('guarded',('Guarded','Geschützt','Gardé','Protegido','Guardato'),'positive','physical',{'defense':.13}),
S('inspired',('Inspired','Inspiriert','Inspiré','Inspirado','Ispirato'),'positive','radiant',{'accuracy':.04,'status_resistance':.07}),
S('protected',('Protected','Abgeschirmt','Protégé','Protegido','Protetto'),'positive','arcane',{'damage_taken':-.10}),
S('focused',('Focused','Fokussiert','Concentré','Concentrado','Concentrato'),'positive','arcane',{'accuracy':.09,'crit':.04}),
S('haste',('Perfect Pace', 'Perfekter Takt', 'Cadence parfaite', 'Ritmo perfecto', 'Cadenza perfetta'),'positive','physical',{'initiative':.12}),
S('counterattack',('Counterstep', 'Gegenschritt', 'Contrepas', 'Contrapaso', 'Contropasso'),'positive','physical',counter=True),
S('temporary_immunity',('Safety Curtain', 'Schutzvorhang', 'Rideau protecteur', 'Telón protector', 'Sipario protettivo'),'positive','arcane',immunity=True),
S('stage_fright',('Stage Fright', 'Lampenfieber', 'Trac', 'Pánico escénico', 'Paura del palco'),'negative','arcane',{'status_resistance':-.12},.008),
S('distracted',('Distracted', 'Abgelenkt', 'Distrait', 'Distraído', 'Distratto'),'negative','shadow',{'accuracy':-.10},.012),
S('entangled',('Entangled', 'Verstrickt', 'Entravé', 'Enredado', 'Intrappolato'),'negative','arcane',{'initiative':-.10,'evasion':-.04}),
S('clockwork_failure',('Clockwork Failure', 'Uhrwerkstörung', 'Panne mécanique', 'Fallo mecánico', 'Guasto meccanico'),'negative','mechanical',{'status_accuracy':-.10},.014),
S('mesmerized',('Mesmerized', 'Hypnotisiert', 'Hypnotisé', 'Hipnotizado', 'Ipnotizzato'),'negative','arcane',{'attack':-.08,'accuracy':-.05},suppress_tags=['stage_complex']),
S('overwhelmed',('Overwhelmed', 'Überwältigt', 'Submergé', 'Abrumado', 'Sopraffatto'),'negative','radiant',{'damage_taken':.10}),
S('dramatically_enhanced',('Dramatically Enhanced','Dramatisch verstärkt','Dramatiquement amplifié','Dramáticamente mejorado','Drammaticamente potenziato'),'positive','radiant',{'attack':.11,'crit':.035}),
S('perfect_timing',('Perfect Timing', 'Perfektes Timing', 'Synchronisation parfaite', 'Sincronización perfecta', 'Tempismo perfetto'),'positive','radiant',{'defense':.07},hot=.018),
S('terrified',('Terrified', 'Verängstigt', 'Terrifié', 'Aterrorizado', 'Terrorizzato'),'negative','psychic',{'attack':-.06,'healing':-.08}),
S('reflected',('Reflected', 'Gespiegelt', 'Reflété', 'Reflejado', 'Riflesso'),'positive','arcane',{'evasion':.055},hot=.025),
S('shadowbound',('Shadowbound', 'Schattengebunden', 'Lié aux ombres', 'Atado a sombras', 'Legato alle ombre'),'negative','shadow',{'status_resistance':-.08,'defense':-.055}),
S('masked',('Masked', 'Maskiert', 'Masqué', 'Enmascarado', 'Mascherato'),'positive','radiant',{'damage_taken':-.10,'defense':.045}),
S('cursed',('Cursed', 'Verflucht', 'Maudit', 'Maldito', 'Maledetto'),'negative','arcane',{'accuracy':-.055,'status_accuracy':-.055}),
S('illuminated',('Illuminated', 'Erleuchtet', 'Illuminé', 'Iluminado', 'Illuminato'),'negative','arcane',{'evasion':-.08,'status_resistance':-.05}),
S('puppet_strings',('Puppet Strings', 'Puppenfäden', 'Fils de marionnette', 'Hilos de marioneta', 'Fili di marionetta'),'negative','psychic',{'accuracy':-.07,'attack':-.04}),
S('applauded',('Applauded', 'Bejubelt', 'Applaudi', 'Aplaudido', 'Applaudito'),'positive','radiant',{'initiative':.07,'accuracy':.035}),
S('regenerating',('Recovering', 'Erholung', 'Récupération', 'Recuperación', 'Recupero'),'positive','arcane',{},hot=.026),
S('hidden',('Hidden', 'Verborgen', 'Caché', 'Oculto', 'Nascosto'),'positive','spectral',{'evasion':.11}),
S('burning',('Burning', 'Brennend', 'Brûlant', 'Ardiendo', 'Bruciante'),'negative','radiant',{},dot=.018),
S('bleeding',('Bleeding', 'Blutend', 'Saignement', 'Sangrado', 'Sanguinamento'),'negative','physical',{},dot=.013),
S('poisoned',('Poisoned', 'Vergiftet', 'Empoisonné', 'Envenenado', 'Avvelenato'),'negative','shadow',{},dot=.017),
S('frozen',('Suspended Motion', 'Stillstand', 'Mouvement suspendu', 'Movimiento suspendido', 'Moto sospeso'),'negative','arcane',{'initiative':-.1},dot=.008),
S('disarmed',('Disarmed', 'Entwaffnet', 'Désarmé', 'Desarmado', 'Disarmato'),'negative','physical',disarm=True),
S('warded',('Warded', 'Abgewehrt', 'Protégé', 'Resguardado', 'Protetto'),'positive','arcane',{'status_resistance':.12}),
S('fortified',('Fortified', 'Verstärkt', 'Fortifié', 'Fortificado', 'Fortificato'),'positive','physical',{'defense':.14}),
S('coordinated',('Coordinated', 'Koordiniert', 'Coordonné', 'Coordinado', 'Coordinato'),'positive','arcane',{'initiative':.08,'evasion':.03}),
S('low_presence',('Fading Presence', 'Verblassende Präsenz', 'Présence déclinante', 'Presencia menguante', 'Presenza in calo'),'negative','arcane',{'status_accuracy':-.09},resource_condition={'resource':'stage_presence','min':0,'max':3}),
S('high_presence',('Commanding Presence', 'Gebieterische Präsenz', 'Présence imposante', 'Presencia imponente', 'Presenza imponente'),'positive','arcane',{'status_resistance':.08},resource_condition={'resource':'stage_presence','min':8}),
S('mirror_echo',('Mirror Echo', 'Spiegelecho', 'Écho du miroir', 'Eco del espejo', 'Eco dello specchio'),'negative','shadow',{'attack':-.07},resource_condition={'resource':'suspense','min':6}),
]
save('status_effects',status)
# Eight distinct audience preferences, fixed values and no LLM authorship.
profiles=[
('adult_variety','Children-Free Adult Variety Audience',['damage','heal','shield'],CL[:8],'Erwachsenes Varietépublikum','Public adulte de variétés','Público adulto de variedades','Pubblico adulto di varietà'),
('mystery_enthusiasts','Mystery Enthusiasts',['status','mimic','dispel'],CL[16:22],'Mystery-Fans','Amateurs de mystères','Aficionados al misterio','Appassionati di misteri'),
('comedy_audience','Comedy Audience',['heal','mimic','status'],CL[1:6],'Comedy-Publikum','Public comique','Público de comedia','Pubblico comico'),
('theatre_critics','Theatre Critics',['cleanse','resource','shield'],['ringmaster','storyteller','stage_actor','costume_designer'],'Theaterkritiker','Critiques de théâtre','Críticos teatrales','Critici teatrali'),
('acrobatics_fans','Acrobatics Fans',['damage','extra_action','shield'],CL[8:16],'Akrobatikfans','Amateurs d’acrobatie','Fans de acrobacia','Appassionati di acrobazie'),
('supernatural_enthusiasts','Supernatural Enthusiasts',['shapeshift','summon','status'],CL[16:25],'Fans des Übernatürlichen','Amateurs du surnaturel','Aficionados a lo sobrenatural','Appassionati del soprannaturale'),
('aristocratic_audience','Aristocratic Audience',['shield','heal','resource'],['ringmaster','mask_weaver','costume_designer','fortune_teller'],'Adliges Publikum','Public aristocratique','Público aristocrático','Pubblico aristocratico'),
('curious_villagers','Curious Villagers',['summon','cleanse','resource'],CL[24:30],'Neugierige Dorfbewohner','Villageois curieux','Aldeanos curiosos','Paesani curiosi')]
profile_defs=[dict(id=id,name=tr(n,g,f,s,it),ops=ops,classes=classes) for id,n,ops,classes,g,f,s,it in profiles]
genres=[
('center_stage','Center Stage','Bühnenmitte','Centre de scène','Centro del escenario','Centro scena','All performers gain confident presence.',{'status_resistance':.05,'accuracy':.04},'adult_variety',CL[:8]),
('spotlight','Spotlight','Rampenlicht','Projecteur','Foco','Riflettore','Spectacular acts gain precision and initiative.',{'accuracy':.06,'initiative':.04},'theatre_critics',CL[8:16]),
('complete_darkness','Complete Darkness','Völlige Dunkelheit','Obscurité totale','Oscuridad total','Oscurità totale','Perfect darkness reduces visibility for both teams.',{'accuracy':-.07,'evasion':.05},'mystery_enthusiasts',['shadow_performer','spirit_medium','illusionist']),
('mirror_stage','Mirror Stage','Spiegelbühne','Scène des miroirs','Escenario de espejos','Palco degli specchi','Reflections reward a small defensive advantage.',{'evasion':.065,'status_accuracy':.03},'mystery_enthusiasts',['mirror_illusionist','illusionist','mask_weaver']),
('silent_audience','Silent Audience','Stilles Publikum','Public silencieux','Público silencioso','Pubblico silenzioso','Audience enthusiasm is harder to build in silence.',{'healing':-.025},'theatre_critics',CL[5:8]),
('standing_ovation','Standing Ovation','Stehende Ovationen','Ovation debout','Ovación de pie','Standing ovation','The audience rewards team support and recovery.',{'healing':.12,'defense':.045},'adult_variety',['ringmaster','comedian','storyteller','stage_actor','costume_designer']),
('mechanical_stage','Mechanical Stage','Mechanische Bühne','Scène mécanique','Escenario mecánico','Palco meccanico','Mechanical equipment makes precision and preparation easier.',{'accuracy':.06,'status_resistance':.04},'curious_villagers',CL[24:30]),
('shadow_theatre','Shadow Theatre','Schattentheater','Théâtre d’ombres','Teatro de sombras','Teatro delle ombre','Uncertain outlines reward careful control.',{'status_accuracy':.07},'supernatural_enthusiasts',CL[16:24]),
('comedy_act','Comedy Act','Komödiennummer','Numéro comique','Acto cómico','Numero comico','A lighter act restores confidence and agility.',{'evasion':.035,'healing':.06},'comedy_audience',CL[1:6]),
('grand_finale','Grand Finale','Großes Finale','Grand final','Gran final','Gran finale','The finishing sequence rewards committed performances.',{'attack':.08,'initiative':.035},'acrobatics_fans',['ringmaster','illusionist','acrobat','trapeze_artist','strongman']),
('rehearsal_stage','Rehearsal Stage','Probebühne','Scène de répétition','Escenario de ensayo','Palco prove','A measured rehearsal improves precision and focus.',{'accuracy':.055},'curious_villagers',CL[24:30]),
('lantern_interlude','Lantern Interlude','Laternenzwischenspiel','Interlude des lanternes','Interludio de faroles','Intermezzo di lanterne','A gentle lantern scene rewards supernatural support.',{'status_resistance':.06},'aristocratic_audience',['spirit_medium','fortune_teller','mask_weaver'])]
G={r[0]:r for r in genres}
scene_programs=dict(zip(['carnival_grounds','paris','london','vienna','prague','venice','budapest','barcelona','amsterdam','edinburgh','lantern_village','abandoned_theatre','mirror_realm','grand_circus_tent','acrobatics_arena','hall_of_mirrors','illusionist_stage','marionette_theatre','clockwork_workshop','costume_department','mask_atelier','prop_workshop','fortune_teller_caravan','shadow_theatre','rehearsal_grounds','performer_caravans','curiosity_cabinet','administration_office','medical_wagon'],['center_stage','spotlight','comedy_act','grand_finale','shadow_theatre','mirror_stage','mechanical_stage','comedy_act','rehearsal_stage','complete_darkness','lantern_interlude','silent_audience','mirror_stage','center_stage','spotlight','mirror_stage','shadow_theatre','comedy_act','mechanical_stage','rehearsal_stage','lantern_interlude','mechanical_stage','lantern_interlude','shadow_theatre','rehearsal_stage','standing_ovation','mirror_stage','silent_audience','standing_ovation']))
rules=[]
for id,n,g,f,e,i,desc,mods,audience,classes in genres:
    tr(n,g,f,e,i)
    extra={}
    if id=='silent_audience':extra=dict(audience_delta=-1)
    if id=='standing_ovation':extra=dict(resource_regen={'stage_presence':1,'focus':1},clear_statuses=['stage_fright'],blocked_statuses=['terrified'])
    if id=='mechanical_stage':extra=dict(resource_regen={'mechanical_energy':1})
    if id=='center_stage':extra=dict(resource_regen={'stage_presence':1})
    if id=='grand_finale':extra=dict(resource_regen={'suspense':1})
    rules.append(dict(id=id,name=n,description=desc,duration=2 if id in ('silent_audience','standing_ovation') else 4,priority=80 if id=='standing_ovation' else 60,conflicts=[x[0] for x in genres if x[0]!=id]+[x[0]+'_specialty' for x in genres if x[0]!=id],mods=mods,**extra))
    specialty=n+' · '+tr('Stage Expertise','Bühnenexpertise','Expertise scénique','Experiencia escénica','Competenza scenica')
    rules.append(dict(id=id+'_specialty',name=specialty,description='Performers trained for this stage receive a small additional bonus.',duration=2 if id in ('silent_audience','standing_ovation') else 4,priority=50,classes=classes,conflicts=[x[0]+'_specialty' for x in genres if x[0]!=id],mods={'status_resistance':.045} if id in ('silent_audience','rehearsal_stage','lantern_interlude') else {'attack':.04} if id in ('grand_finale','shadow_theatre','spotlight','mirror_stage') else {'accuracy':.04}))
layers={}
keys=list(G)
for j,(scene,initial) in enumerate(scene_programs.items()):
    nexts=[initial,'silent_audience' if initial!='silent_audience' else 'rehearsal_stage',keys[(j+3)%12],'mirror_stage','standing_ovation','grand_finale']
    for k in range(1,len(nexts)):
        if nexts[k]==nexts[k-1]:nexts[k]=keys[(keys.index(nexts[k])+1)%12]
    rows=[]
    for i,(id,rnd) in enumerate(zip(nexts,(1,4,6,10,14,18))):
        row=dict(id=f'stage_{i+1}',name=G[id][1],description=G[id][6],background=scene,rules=[id,id+'_specialty'])
        if i:row['trigger_round']=rnd
        if id=='standing_ovation':row['resource_delta']={'focus':1,'stage_presence':1}
        if id=='grand_finale':row['resource_delta']={'suspense':2,'stage_presence':1}
        rows.append(row)
    layers[scene]=rows
save('encounter_layers',layers)
hazard_rows=[
('mirror_shard','Mirror Shard','A magical reflection briefly distorts the scene.','mirror_echo','illusion',['mirror_illusionist','mask_weaver'],['mirrorborn'],'illusion',['mirror_realm','hall_of_mirrors']),
('shadow_drift','Shadow Drift','An uncanny silhouette briefly interrupts the stage.','shadowbound','shadow',['shadow_performer','spirit_medium'],['shadowborn'],'shadow',['shadow_theatre','abandoned_theatre']),
('lantern_haze','Lantern Haze','A shifting lantern briefly blurs the outline.','distracted','spectral',['fortune_teller','spirit_medium'],['candle_spirits'],'spectral',['lantern_village','fortune_teller_caravan']),
('gear_stutter','Gear Stutter','Fictional stage machinery briefly disrupts the rhythm.','clockwork_failure','mechanical',['clockwork_artisan','stage_technician'],['automata'],'mechanical',['clockwork_workshop','prop_workshop']),
('string_snag','String Snag','An animated stage thread momentarily catches the performers.','entangled','illusion',['puppeteer','marionette_performer'],['living_marionettes'],'illusion',['marionette_theatre']),
('footlight_glare','Footlight Glare','Bright footlights briefly distract the actors.','overwhelmed','radiant',['stage_actor','ringmaster'],['illusionborn'],'radiant',['grand_circus_tent','carnival_grounds'])]
hazards={'definitions':{},'scenes':{}}
for id,n,desc,status_id,typ,cls,species,boost,scenes_ in hazard_rows:
    hazards['definitions'][id]=dict(name=n,description=desc,countermeasures='Compatible stagecraft and resistance reduce this temporary shared exposure.',status=status_id,duration=1,interval=6,resistance_type=typ,class_protection={c:.22 for c in cls},species_protection={x:.22 for x in species},resource_penalty=0,damage_modifiers={boost:.05})
    hazards['scenes'].update({x:id for x in scenes_})
save('hazards',hazards)

forms=[('ordinary_form','Original Form',{'defense':.035}),('guest_form','Alternate Stage Form',{'evasion':.04,'status_resistance':.06}),('mask_switch','Masked Stage Identity',{'status_resistance':.085,'defense':.025}),('reflection_switch','Silver Reflection',{'evasion':.085,'attack':.025}),('shadow_switch','Shadow Silhouette',{'initiative':.065,'evasion':.045}),('puppet_switch','Marionette Act',{'healing':.08,'evasion':.045}),('clockwork_switch','Clockwork Act',{'defense':.10,'initiative':-.045}),('veiled_switch','Veiled Performance',{'accuracy':.075,'defense':.035})]
FORMIDS=[x[0] for x in forms]
for id,n,mods in forms:tr(n,{'ordinary_form':'Originalform','guest_form':'Alternative Bühnenform','mask_switch':'Maskierte Bühnenidentität','reflection_switch':'Silbernes Spiegelbild','shadow_switch':'Schattensilhouette','puppet_switch':'Marionettennummer','clockwork_switch':'Uhrwerknummer','veiled_switch':'Verschleierter Auftritt'}[id],n,n,n)
combo_rows=[('distracted','illusion','entangled','Misdirection'),('marked','physical','overwhelmed','Acrobatic Cue'),('overwhelmed','psychic','terrified','Dramatic Reveal'),('slowed','physical','exposed','Perfect Landing'),('shadowbound','spectral','cursed','Lantern Shadow'),('clockwork_failure','mechanical','distracted','Staggered Rhythm')]
combos=[dict(id='carnival_combo_'+str(i),name=n,required_statuses=[sid],damage_types=[typ],require_partner=True,bonus_damage=.07,effects=[dict(op='status',status=ex,duration=1,chance=.65)],consume_statuses=[sid],cooldown=2,max_per_turn=1) for i,(sid,typ,ex,n) in enumerate(combo_rows)]
thresholds=[dict(id=k,name=n,at=at,description='Temporary pressure during a stage performance.',mods=mods,opponent_intel=0) for k,n,at,mods in [('off_stage','Off Stage',0,{}),('observed','Being Watched',35,{}),('overexposed','Public Pressure',70,{'evasion':-.025})]]
save('combat_rules',dict(basic_type='physical',basic_name='Rehearsed Move',disarm_types=['physical','mechanical'],revive_cap=1,enforce_ability_classes=True,effect_aware_ai=True,attrition=dict(start=9,damage_per_round=.05,damage_cap=.85,recovery_per_round=.08,recovery_cap=.8),max_combo_chain=2,status_combos=combos,forms=[dict(id=id,name=n,mods=mods,abilities=[],replace_abilities=False) for id,n,mods in forms],encounter=dict(stability_name='Stage Stability',initial_stability=80,individual_initial=75,individual_initial_by_class={'shadow_performer':42,'mirror_illusionist':55},round_delta=-1,individual_round_delta=-1,stability_affinity={cl:('unstable' if cl in ('shadow_performer','mirror_illusionist') else 'stable') for cl in CL},group_stability_affinity={'troupe':{'black_lantern_company':'unstable'}},max_active=2,max_layers=6,rules=rules,replace_active_on_layer=True,default_scene='carnival_grounds',signal_resource='stage_presence',audience=dict(resource='applause',profiles=profile_defs,rule_profiles={r[0]:r[8] for r in genres},default_profile='adult_variety')),operations=dict(opt_in=True,intel_resource='focus',influence_resource='applause',rating_resource='applause',team_intel_max=20,team_intel_start=0,team_influence_max=20,team_influence_start=0,exposure_start=0,exposure_thresholds=thresholds,negotiation=dict(enabled=True,round_limit=12,goal=14))))
summon_rows=[
('carnival_reflection','Mirror Reflection','A tiny translucent silver reflection with a clearly glass-like body.','mirror_illusionist','illusion','shield'),
('carnival_marionette','Stringbound Marionette','A small articulated wooden marionette with visible strings.','puppeteer','illusion','damage'),
('carnival_clockwork','Clockwork Assistant','A miniature brass automaton with an ornate clockwork shell.','clockwork_artisan','mechanical','heal'),
('carnival_shadow','Shadow Double','A small living silhouette, unmistakably a shadow rather than a human.','shadow_performer','shadow','damage'),
('carnival_mask','Living Mask','A floating miniature Venetian mask with no human body.','marionette_performer','arcane','shield'),
('carnival_lantern','Lantern Spirit','A small translucent candlelit spirit hovering over the stage.','spirit_medium','spectral','heal')]

summons=[]
for id,n,desc,cl,typ,op in summon_rows:
    power=.45 if op=='damage' else .08
    effects=[dict(op=op,power=power,**({'type':typ} if op=='damage' else {}))]
    summons.append(dict(id=id,name=n,description=desc,portrait_hint=desc,animation=typ,archetype=cl,duration=2,owner_death='remove',order='after_owner',target_priority='normal',resources=[],stats=dict(hp=.25,attack=.30,defense=.52,initiative=.84),damage_type=typ,basic_action=op,basic_power=power,abilities=[],ai_priority='balanced',skills=[dict(id='summon_skill_'+id,name=n+' Act',description='A bounded temporary stage performance.',target='enemy' if op=='damage' else 'ally',category='direct' if op=='damage' else 'support',ap=2,cooldown=2,accuracy=.94,critical=False,animation=typ,effects=effects)]))
save('summons',dict(max_per_team=3,max_per_owner=1,max_total_per_team=8,max_total_per_owner=2,lifetime='rounds',templates=summons))
LEX={'shot': ('Opening Act', 'Eröffnungsnummer', 'Numéro d’ouverture', 'Acto de apertura', 'Numero d’apertura'), 'precision': ('Perfect Timing', 'Perfektes Timing', 'Synchronisation parfaite', 'Sincronización perfecta', 'Tempismo perfetto'), 'control': ('Misdirection', 'Ablenkung', 'Diversion', 'Distracción', 'Distrazione'), 'area': ('Ensemble Act', 'Ensemblenummer', 'Numéro collectif', 'Acto colectivo', 'Numero collettivo'), 'heal': ('Restorative Gesture', 'Heilende Geste', 'Geste réparateur', 'Gesto restaurador', 'Gesto riparatore'), 'teamheal': ('Reassure the Cast', 'Ensemble beruhigen', 'Rassurer la troupe', 'Tranquilizar al elenco', 'Rassicurare il cast'), 'protect': ('Cover the Cast', 'Ensemble schützen', 'Protéger la troupe', 'Cubrir al elenco', 'Proteggere il cast'), 'guard': ('Safety Net', 'Sicherheitsnetz', 'Filet de sécurité', 'Red de seguridad', 'Rete di sicurezza'), 'teamguard': ('Curtain Shield', 'Vorhangschild', 'Rideau protecteur', 'Telón protector', 'Sipario protettivo'), 'rally': ('Standing Ovation', 'Stehende Ovationen', 'Ovation debout', 'Ovación de pie', 'Standing ovation'), 'cleanse': ('Behind the Mask', 'Hinter der Maske', 'Derrière le masque', 'Tras la máscara', 'Dietro la maschera'), 'repair': ('Restore the Act', 'Nummer wiederherstellen', 'Rétablir le numéro', 'Restaurar el acto', 'Ripristinare il numero'), 'dispel': ('Expose the Trick', 'Trick enthüllen', 'Révéler le tour', 'Revelar el truco', 'Svelare il trucco'), 'drain': ('Steal the Spotlight', 'Rampenlicht stehlen', 'Voler la vedette', 'Robar el foco', 'Rubare la scena'), 'feed': ('Share the Spotlight', 'Rampenlicht teilen', 'Partager la vedette', 'Compartir el foco', 'Condividere la scena'), 'technical': ('Set the Stage', 'Bühne vorbereiten', 'Préparer la scène', 'Preparar el escenario', 'Preparare il palco'), 'links': ('Ensemble Cue', 'Ensemble-Einsatz', 'Repère collectif', 'Señal colectiva', 'Segnale collettivo'), 'social': ('Captivate the Crowd', 'Publikum fesseln', 'Captiver le public', 'Cautivar al público', 'Affascinare il pubblico'), 'item': ('Recover the Prop', 'Requisite bergen', 'Récupérer l’accessoire', 'Recuperar atrezo', 'Recuperare l’attrezzo'), 'reserve': ('Dramatic Pause', 'Dramatische Pause', 'Pause dramatique', 'Pausa dramática', 'Pausa drammatica'), 'advert': ('Curtain Call', 'Schlussapplaus', 'Rappel', 'Saludo final', 'Richiamo finale'), 'emergency': ('Lantern Interlude', 'Laternenzwischenspiel', 'Interlude des lanternes', 'Interludio de faroles', 'Intermezzo di lanterne'), 'passive': ('Seasoned Performer', 'Erfahrener Artist', 'Artiste chevronné', 'Artista veterano', 'Artista esperto'), 'signalpassive': ('Commanding Presence', 'Gebieterische Präsenz', 'Présence imposante', 'Presencia imponente', 'Presenza imponente'), 'ratingpassive': ('Audience Favorite', 'Publikumsliebling', 'Favori du public', 'Preferido del público', 'Preferito dal pubblico'), 'reaction': ('Vanishing Act', 'Verschwinden', 'Disparition', 'Desaparición', 'Sparizione'), 'counter': ('Counterstep', 'Gegenschritt', 'Contrepas', 'Contrapaso', 'Contropasso'), 'mimic': ('Shattered Reflection', 'Zersprungenes Spiegelbild', 'Reflet brisé', 'Reflejo roto', 'Riflesso infranto'), 'form': ('Behind the Veil', 'Hinter dem Schleier', 'Derrière le voile', 'Tras el velo', 'Dietro il velo'), 'extra': ('Dance of Strings', 'Tanz der Fäden', 'Danse des fils', 'Danza de hilos', 'Danza dei fili'), 'summon': ('Puppet Parade', 'Puppenparade', 'Défilé de marionnettes', 'Desfile de marionetas', 'Parata di marionette'), 'burst': ('Dramatic Reveal', 'Dramatische Enthüllung', 'Révélation dramatique', 'Revelación dramática', 'Rivelazione drammatica'), 'surge': ('Spectacular Flourish', 'Spektakuläre Kür', 'Figure spectaculaire', 'Floritura espectacular', 'Figura spettacolare'), 'momentum': ('Build Suspense', 'Spannung aufbauen', 'Créer le suspense', 'Crear suspense', 'Creare suspense'), 'uncanny': ('Mirror Maze', 'Spiegellabyrinth', 'Labyrinthe de miroirs', 'Laberinto de espejos', 'Labirinto di specchi'), 'joke': ('Painted Smile', 'Gemaltes Lächeln', 'Sourire peint', 'Sonrisa pintada', 'Sorriso dipinto'), 'final': ('Final Curtain', 'Letzter Vorhang', 'Dernier rideau', 'Último telón', 'Ultimo sipario'), 'final_area': ('Grand Finale', 'Großes Finale', 'Grand final', 'Gran final', 'Gran finale'), 'final_heal': ('Perfect Performance', 'Perfekte Vorstellung', 'Performance parfaite', 'Actuación perfecta', 'Esibizione perfetta'), 'final_protect': ('Final Safety Curtain', 'Letzter Schutzvorhang', 'Dernier rideau protecteur', 'Último telón protector', 'Ultimo sipario protettivo'), 'final_support': ('Grand Ovation', 'Große Ovation', 'Grande ovation', 'Gran ovación', 'Grande ovazione')}
OPEN={'damage':['shot','precision','control','guard'],'controller':['shot','control','links','technical'],'healer':['shot','heal','protect','cleanse'],'support':['shot','rally','social','protect'],'tank':['shot','guard','protect','counter'],'summoner':['shot','summon','guard','technical']}
PATHS={'damage':['passive','reserve','area','dispel','burst','reaction','mimic','form','extra','drain','momentum','surge','final','final_area'],'controller':['signalpassive','reserve','uncanny','dispel','area','ratingpassive','mimic','form','drain','item','joke','burst','final_area','final_support'],'healer':['passive','reserve','teamheal','repair','advert','reaction','feed','form','emergency','item','teamguard','technical','final_heal','final_protect'],'support':['ratingpassive','reserve','teamheal','feed','advert','passive','mimic','form','links','item','teamguard','technical','final_heal','final_support'],'tank':['reaction','reserve','teamguard','dispel','repair','passive','form','extra','drain','guard','teamheal','burst','final_protect','final_area'],'summoner':['signalpassive','reserve','feed','dispel','uncanny','reaction','mimic','form','drain','links','emergency','burst','final_area','final_support']}
CANON={('ringmaster',1):('Grand Entrance','Großer Auftritt','Grande entrée','Gran entrada','Grande entrata'),('ringmaster',2):LEX['rally'],('clown',4):LEX['joke'],('tightrope_walker',4):('Tightrope Balance','Seilbalance','Équilibre sur corde','Equilibrio en cuerda','Equilibrio sulla corda'),('shadow_performer',3):('Shadow Waltz','Schattenwalzer','Valse des ombres','Vals de sombras','Valzer delle ombre'),('clockwork_artisan',2):('Clockwork Precision','Uhrwerkpräzision','Précision mécanique','Precisión mecánica','Precisione meccanica'),('mirror_illusionist',2):LEX['summon'],('mirror_illusionist',11):LEX['mimic'],('puppeteer',2):LEX['summon'],('illusionist',9):LEX['uncanny'],('mask_weaver',4):LEX['cleanse'],('ringmaster',18):LEX['final_support']}
FORM_MAP={'ringmaster':'veiled_switch','mask_weaver':'mask_switch','mirror_illusionist':'reflection_switch','shadow_performer':'shadow_switch','marionette_performer':'puppet_switch','clockwork_artisan':'clockwork_switch','illusionist':'veiled_switch'}
SUMMON_MAP={'mirror_illusionist':'carnival_reflection','puppeteer':'carnival_marionette','marionette_performer':'carnival_mask','clockwork_artisan':'carnival_clockwork','shadow_performer':'carnival_shadow','spirit_medium':'carnival_lantern'}

def d(op,power,**kw):return dict(op=op,power=power,**kw)
def st(s,duration=2,chance=.7,**kw):return dict(op='status',status=s,duration=duration,chance=chance,**kw)
n_status={x['id']:x['name'] for x in status}
skills=[];seen=set()
levels=[(1,1)]*4+[(1,5),(1,8),(1,10),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)]
for i,(cid,role,typ,res,*hook) in enumerate(C):
    plan=OPEN[role]+PATHS[role]
    if cid=='ringmaster':plan[1]='rally'
    if cid=='clown':plan[3]='guard'
    if cid=='tightrope_walker':plan[3]='guard'
    if cid=='illusionist':plan[10]='mimic'
    if cid=='mask_weaver':plan[3]='cleanse'
    if cid in ('clockwork_artisan','spirit_medium','shadow_performer'):plan[8]='summon'
    if cid=='illusionist':plan[8]='uncanny'
    if cid=='puppeteer':plan[12]='extra'

    for j,code in enumerate(plan,1):
        labels=CANON.get((cid,j),LEX[code]);names=list(labels) if (cid,j) in CANON and labels[0] not in seen else [f'{hook[k]} · {labels[k]}' for k in range(5)]
        if names[0] in seen:names=[n+' '+str(j) for n in names]
        name=tr(*names);seen.add(name)
        factor=.970+((i*18+j)/540)*.060
        h=lambda power,**kw:d('damage',round(power*factor,5),type=typ,**kw)
        p=lambda power:round(power*factor,5)
        neg=['stage_fright','distracted','entangled','clockwork_failure','overwhelmed','illuminated','shadowbound','puppet_strings','cursed'][i%9]
        pos=['focused','coordinated','applauded','warded','inspired','protected','perfect_timing','dramatically_enhanced','masked'][i%9]
        cat,target,ap,cd='direct','enemy',2,1
        costs={res:1};ef=[];enc=None;op=None;kind='active';cp=False
        if code=='shot':
            ef=[h(1.12 if role in ('damage','tank') else 1.03),st(neg,1,.48)]
            if cid=='ringmaster':ef=[h(.96),st('focused',1,1,to='self'),d('resource',1,resource='stage_presence',to='self')];op={'team_intel_delta':1}
        elif code=='precision':ef=[h(1.25,crit_bonus=.08),st('marked',1,.50)];costs={'focus':1}
        elif code=='control':cat='control';cd=2;ef=[h(.62 if role=='controller' else .75),st(neg,2,.75),d('drain_ap',1)]
        elif code=='area':cat,target,ap,cd='area','all_enemies',3,2;costs={res:2};ef=[h(.64),st(neg,1,.55)]
        elif code=='heal':cat,target='support','ally';ef=[d('heal',p(.20)),st(pos,1,1)]
        elif code=='teamheal':cat,target,ap,cd='support','all_allies',3,3;costs={res:2};ef=[d('heal',p(.092)),st('regenerating',2,1)]
        elif code=='protect':cat,target,cd='support','ally',2;ef=[d('shield',p(.165)),st(pos,2,1)]
        elif code=='guard':cat,target,cd='buff','self',2;ef=[d('shield',p(.19)),st('guarded',2,1)]
        elif code=='teamguard':cat,target,ap,cd='support','all_allies',3,3;costs={res:2};ef=[d('shield',p(.085)),st('masked',1,1)]
        elif code=='rally':cat,target,cd='buff','all_allies',2;ef=[st('inspired',2,1),st(pos,1,1),d('shield',p(.045))];op={'team_influence_delta':1}
        elif code=='cleanse':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('cleanse',2),d('heal',p(.08)),st('warded',1,1)]
        elif code=='repair':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('resource',2,resource='stage_presence'),d('resource',1,resource='suspense'),d('heal',p(.10))];enc={'individual_delta':8,'stability_delta':3}
        elif code=='dispel':cat,cd='control',2;ef=[h(.77),d('dispel',1),st(neg,1,.55)]
        elif code=='drain':
            cat,cd='debuff',2;ef=[h(.78),d('drain_resource',2,resource='stage_presence'),d('drain_resource',1,resource='suspense')]
            enc={'stability_delta':-3} if cid in ('illusionist','shadow_performer') else {'individual_delta':4}
        elif code=='feed':cat,target,ap,cd='support','ally',1,2;costs={'focus':1};ef=[d('resource',2,resource='focus'),d('resource',1,resource='stage_presence'),d('shield',p(.04))]
        elif code=='technical':cat,target,cd='support','ally',2;costs={'focus':1};ef=[d('shield',p(.11)),st('coordinated',2,1)];op={'objective_progress':{'technical':1+i%2},'team_intel_delta':1}
        elif code=='links':cat,target,cd='support','self',2;costs={'focus':1};ef=[st('focused',2,1),d('shield',p(.05))];op={'objective_progress':{'links':1+i%2},'team_intel_delta':1}
        elif code=='social':cat,target,cd='support','ally',2;ef=[d('heal',p(.075)),st('applauded',2,1)];op={'team_influence_delta':2,'negotiation_power':2}
        elif code=='item':cat,target,cd='support','self',2;costs={'focus':1};ef=[d('shield',p(.08)),st('warded',2,1)];op={'objective_progress':{'item':1+i%2},'team_intel_delta':1}
        elif code=='reserve':cat,target,ap,cd='buff','self',1,3;costs={};ef=[d('resource',2,resource='suspense'),d('resource',1,resource=res),d('resource',1,resource='stage_presence'),d('shield',p(.045))]
        elif code=='advert':
            cat,target,ap,cd='support','all_allies',2,4;costs={res:2};ef=[d('heal',p(.055)),st('perfect_timing',2,1),d('resource',1,resource='focus')];enc={'activate':'standing_ovation','stability_delta':5}
        elif code=='emergency':cat,target,ap,cd='support','all_allies',3,4;costs={res:2};ef=[d('resource',1,resource='stage_presence'),d('resource',1,resource='suspense'),d('shield',p(.055))];enc={'activate':'lantern_interlude','individual_delta':12,'stability_delta':8}
        elif code in ('passive','signalpassive','ratingpassive','reaction'):
            cat,target,ap,cd,costs='passive','self',0,0,{};kind='reaction' if code=='reaction' else 'passive'
            if code=='reaction':ef=[d('survive',p(.13)),d('passive_mod',p(.025),stat='defense')]
            elif code=='signalpassive':ef=[d('passive_mod',p(.065),stat='status_resistance',resource_condition={'resource':'stage_presence','min':7}),d('passive_type',p(.045),type=typ)]
            elif code=='ratingpassive':ef=[d('passive_mod',p(.06),stat='status_accuracy',resource_condition={'resource':'applause','min':7}),d('passive_mod',p(.035),stat='initiative')]
            else:ef=[d('passive_mod',p(.04),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),d('passive_type',p(.052),type=typ)]
        elif code=='counter':cat,target,cd='buff','self',2;ef=[st('counterattack',2,1),d('shield',p(.10))]
        elif code=='mimic':cat,ap,cd='control',2,4;costs={'stage_presence':2};ef=[dict(op='mimic',duration=2,power=1),h(.45)]
        elif code=='form':cat,target,cd='buff','self',4;costs={'stage_presence':2};ef=[dict(op='shapeshift',form=FORM_MAP.get(cid,'guest_form'),duration=2,power=1,to='self'),d('shield',p(.07))]
        elif code=='extra':cat,target,ap,cd='buff','self',3,4;costs={res:3};ef=[d('extra_action',1,to='self'),st(pos,1,1),d('shield',p(.025))]
        elif code=='summon':
            cat,target,ap,cd='support','self',3,4;costs={res:3};ef=[dict(op='summon',summon=SUMMON_MAP[cid],power=1),d('shield',p(.04))]
        elif code=='burst':ap,cd=3,3;costs={res:3};ef=[h(1.46,execute=.11),st(neg,2,.7)]
        elif code=='surge':cat,target,cd='area','all_enemies',3;ap=3;costs={res:2};ef=[h(.73),st('slowed',1,.7),st('dramatically_enhanced',1,1,to='self')]
        elif code=='momentum':cat,target,cd='buff','self',2;costs={'focus':1};ef=[d('resource',2,resource='suspense'),st('dramatically_enhanced',2,1),d('shield',p(.04))]
        elif code=='uncanny':
            cat,cd='control',3;costs={'stage_presence':1};ef=[h(.68),st('distracted',2,.76),d('drain_resource',1,resource='suspense')]
            enc={'activate':'silent_audience','stability_delta':-4} if cid in ('illusionist','mirror_illusionist','shadow_performer') or cid=='fortune_teller' else {'counter':'silent_audience','individual_delta':8}
            if cid=='fortune_teller':ef=[h(.66),st('entangled',2,.75),d('drain_ap',1)]
        elif code=='joke':cat,target,cd='control','all_enemies',3;ap=3;costs={res:2};ef=[h(.42),st('puppet_strings',2,.78)]
        elif code.startswith('final'):
            kind='ultimate';ap=4;cd=4;costs={res:3,'stage_presence':2,'suspense':4}
            if cid in ('illusionist','mentalist','ringmaster'):costs={res:2,'stage_presence':1,'suspense':5}
            costs['applause']=2
            if code=='final':ef=[h(1.64,execute=.15),st(neg,2,.72)]
            elif code=='final_area':cat,target='area','all_enemies';ef=[h(.88),d('damage',p(.16),type='arcane'),st(neg,2,.58)]
            elif code=='final_heal':cat,target='support','all_allies';ef=[d('heal',p(.15)),d('cleanse',1),st('regenerating',2,1)];enc={'individual_delta':12,'stability_delta':8}
            elif code=='final_protect':cat,target='support','all_allies';ef=[d('shield',p(.14)),st('masked',2,1),d('resource',1,resource='stage_presence')]
            elif code=='final_support':cat,target='support','all_allies';ef=[d('heal',p(.08)),d('shield',p(.10)),st('coordinated',2,1)];op={'team_influence_delta':2}
        else:raise ValueError(code)
        
        # Authored show signatures exercise every effect family in ordinary
        # combat, rather than leaving television statuses as unused metadata.
        extra_status={
          ('hypnotist',9):('stunned',1,.45),
          ('illusionist',9):('mesmerized',2,.65),
          ('mime',8):('silenced',1,.56),
          ('mentalist',8):('silenced',1,.48),
          ('comedian',1):('terrified',2,.60),
          ('jester',1):('terrified',1,.40),
          ('harlequin',13):('reflected',2,1.0),
          ('stage_actor',6):('reflected',2,1.0),
          ('acrobat',15):('haste',2,1.0),
          ('stage_technician',16):('temporary_immunity',1,1.0),
          ('escape_artist',4):('hidden',2,1.0),
          ('storyteller',1):('burning',1,.50),
          ('stunt_performer',2):('bleeding',2,.45),
          ('clown',8):('poisoned',2,.50),
          ('fortune_teller',1):('frozen',1,.60),
          ('strongman',13):('disarmed',1,.50),
          ('strongman',2):('fortified',2,1.0),
          ('shadow_performer',3):('low_presence',2,.75),
          ('clockwork_artisan',8):('high_presence',2,1.0),
          ('mirror_illusionist',13):('mirror_echo',2,.75),
          ('ringmaster',1):('weakened',1,.65),
          ('mime',2):('exposed',1,.60),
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
        # One bespoke signature per profession, not merely a different multiplier.
        # All are bounded and use the same validated engine effects as ordinary skills.
        if j==3:
            specific={
             'ringmaster':('Master of Ceremonies','Zeremonienmeister','Maître de cérémonie','Maestro de ceremonias','Maestro di cerimonie'),
             'clown':('Painted Smile','Gemaltes Lächeln','Sourire peint','Sonrisa pintada','Sorriso dipinto'),
             'harlequin':('Harlequin’s Flourish','Harlekins Kür','Fioriture d’Arlequin','Floritura de Arlequín','Volteggio d’Arlecchino'),
             'jester':('Fool’s Reversal','Narrenfinte','Feinte du bouffon','Finta del bufón','Finta del giullare'),
             'comedian':('Punchline','Pointe','Chute comique','Remate','Battuta finale'),
             'mime':('Invisible Wall','Unsichtbare Wand','Mur invisible','Muro invisible','Muro invisibile'),
             'storyteller':('Suspenseful Tale','Spannende Geschichte','Récit captivant','Relato de suspense','Racconto avvincente'),
             'stage_actor':('Dramatic Monologue','Dramatischer Monolog','Monologue dramatique','Monólogo dramático','Monologo drammatico'),
             'acrobat':('Aerial Pirouette','Luftpirouette','Pirouette aérienne','Pirueta aérea','Piroetta aerea'),
             'trapeze_artist':('Swinging Catch','Schwingender Fang','Attrapé en vol','Captura en vuelo','Presa in volo'),
             'tightrope_walker':('Tightrope Balance','Seilbalance','Équilibre sur corde','Equilibrio en cuerda','Equilibrio sulla corda'),
             'contortionist':('Impossible Escape','Unmögliche Flucht','Évasion impossible','Escape imposible','Fuga impossibile'),
             'strongman':('Atlas Pose','Atlaspose','Pose d’Atlas','Pose de Atlas','Posa di Atlante'),
             'escape_artist':('Unfastened Bonds','Gelöste Fesseln','Liens défaits','Ataduras sueltas','Legami sciolti'),
             'juggler':('Cascading Clubs','Keulenkaskade','Cascade de massues','Cascada de mazas','Cascata di clave'),
             'stunt_performer':('Daring Landing','Gewagte Landung','Atterrissage audacieux','Aterrizaje atrevido','Atterraggio audace'),
             'illusionist':('Vanishing Act','Verschwinden','Disparition','Desaparición','Sparizione'),
             'mirror_illusionist':('Mirror Maze','Spiegellabyrinth','Labyrinthe de miroirs','Laberinto de espejos','Labirinto di specchi'),
             'shadow_performer':('Shadow Waltz','Schattenwalzer','Valse des ombres','Vals de sombras','Valzer delle ombre'),
             'hypnotist':('Slow Pendulum','Langsames Pendel','Pendule lent','Péndulo lento','Pendolo lento'),
             'mentalist':('Unspoken Prediction','Unausgesprochene Vorhersage','Prédiction tacite','Predicción tácita','Predizione tacita'),
             'fortune_teller':('Turn the Tarot','Tarot wenden','Retourner le tarot','Girar el tarot','Voltare i tarocchi'),
             'spirit_medium':('Lantern Séance','Laternenséance','Séance aux lanternes','Sesión de farol','Seduta alla lanterna'),
             'mask_weaver':('Unmask the Curse','Fluch entmaskieren','Démasquer la malédiction','Desenmascarar la maldición','Smascherare la maledizione'),
             'puppeteer':('Dance of Strings','Tanz der Fäden','Danse des fils','Danza de hilos','Danza dei fili'),
             'marionette_performer':('Porcelain Pirouette','Porzellanpirouette','Pirouette de porcelaine','Pirueta de porcelana','Piroetta di porcellana'),
             'clockwork_artisan':('Clockwork Precision','Uhrwerkpräzision','Précision mécanique','Precisión mecánica','Precisione meccanica'),
             'prop_master':('Hidden Compartment','Geheimfach','Compartiment caché','Compartimento oculto','Scomparto nascosto'),
             'costume_designer':('Quick Costume Change','Schneller Kostümwechsel','Changement rapide de costume','Cambio rápido de vestuario','Cambio rapido di costume'),
             'stage_technician':('Perfect Stage Cue','Perfekter Bühneneinsatz','Repère scénique parfait','Señal escénica perfecta','Segnale scenico perfetto')}
            names=list(specific[cid])
            # Avoid duplicate name aliases if an earlier canonical skill used it.
            if names[0] in seen:names=[hook[k]+' · '+names[k] for k in range(5)]
            seen.remove(name);seen.add(names[0]);name=tr(*names)
            cat,target,ap,cd='support','ally',2,2;enc=None;op=None
            if cid=='ringmaster':cat,target='buff','all_allies';ef=[st('coordinated',1,1),d('resource',1,resource='suspense'),d('shield',p(.04))]
            elif cid=='clown':cat,target='buff','self';ef=[st('masked',2,1),st('counterattack',1,1),d('shield',p(.075))]
            elif cid=='harlequin':cat,target='direct','enemy';ef=[h(.84),st('reflected',2,1,to='self'),d('dispel',1)]
            elif cid=='jester':cat,target='control','enemy';ef=[h(.72),st('puppet_strings',2,.76),st('haste',1,1,to='self')]
            elif cid=='comedian':cat,target='support','all_allies';ef=[d('heal',p(.06)),d('cleanse',1),st('applauded',1,1)]
            elif cid=='mime':cat,target='support','ally';ef=[d('shield',p(.17)),st('hidden',1,1)]
            elif cid=='storyteller':ef=[d('resource',2,resource='suspense'),st('dramatically_enhanced',1,1)]
            elif cid=='stage_actor':cat,target='buff','all_allies';ef=[st('inspired',2,1),d('resource',1,resource='stage_presence')]
            elif cid=='acrobat':cat,target='direct','enemy';ef=[h(.96),st('haste',2,1,to='self'),d('shield',p(.04),to='self')]
            elif cid=='trapeze_artist':ef=[d('shield',p(.12)),st('guarded',1,1),d('resource',1,resource='focus')]
            elif cid=='tightrope_walker':cat,target='buff','self';ef=[st('focused',2,1),st('warded',2,1),st('hidden',1,1)]
            elif cid=='contortionist':cat,target='buff','self';ef=[d('cleanse',2),st('hidden',2,1),d('shield',p(.055))]
            elif cid=='strongman':cat,target='support','all_allies';ap=3;ef=[d('shield',p(.07)),st('fortified',1,1)]
            elif cid=='escape_artist':cat,target='support','ally';ef=[d('cleanse',2),st('haste',1,1),st('warded',1,1)]
            elif cid=='juggler':cat,target,ap='area','all_enemies',3;ef=[h(.54),st('distracted',1,.70)]
            elif cid=='stunt_performer':cat,target='direct','enemy';ef=[h(.95),st('marked',2,.65),d('shield',p(.06),to='self')]
            elif cid=='illusionist':cat,target='buff','self';ef=[d('cleanse',1),st('hidden',2,1),d('resource',2,resource='suspense')]
            elif cid=='mirror_illusionist':cat,target,ap='control','all_enemies',3;ef=[h(.43),st('distracted',2,.72),st('reflected',1,1,to='self')]
            elif cid=='shadow_performer':cat,target='control','enemy';ef=[h(.76),st('shadowbound',2,.72),st('low_presence',2,.50)]
            elif cid=='hypnotist':cat,target='control','enemy';ef=[h(.61),st('mesmerized',1,.78),d('drain_resource',1,resource='focus')];cd=3
            elif cid=='mentalist':cat,target='buff','self';ef=[d('resource',3,resource='suspense'),st('focused',2,1)]
            elif cid=='fortune_teller':ef=[d('heal',p(.07)),st('warded',2,1),d('resource',1,resource='suspense')]
            elif cid=='spirit_medium':cat,target,ap='support','all_allies',3;ef=[d('heal',p(.08)),st('regenerating',2,1),d('cleanse',1)]
            elif cid=='mask_weaver':ef=[d('cleanse',2),st('masked',2,1),d('shield',p(.05))]
            elif cid=='puppeteer':cat,target='control','enemy';ef=[h(.73),st('entangled',2,.74),d('drain_ap',1)]
            elif cid=='marionette_performer':cat,target='buff','self';ef=[st('haste',2,1),st('guarded',2,1),d('resource',1,resource='mechanical_energy')]
            elif cid=='clockwork_artisan':ef=[d('heal',p(.12)),st('perfect_timing',2,1),d('resource',1,resource='mechanical_energy')]
            elif cid=='prop_master':ef=[d('shield',p(.11)),st('focused',2,1),d('resource',1,resource='focus')]
            elif cid=='costume_designer':ef=[st('masked',2,1),st('protected',1,1),d('cleanse',1)]
            elif cid=='stage_technician':cat,target='support','all_allies';ap=3;ef=[d('resource',1,resource='focus'),st('coordinated',2,1),d('shield',p(.04))]
            else:raise AssertionError(cid)
            costs={res:1}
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
            effect_txt.append('Stage condition change: '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in enc.items()))
            for l,lab in zip(LANGS,('Signaländerung','Variation du signal','Cambio de señal','Cambio segnale')):effect_trans[l].append(lab+': '+str(enc))
        if op:
            effect_txt.append('Objective support: '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in op.items()))
            for l,lab in zip(LANGS,('Zielunterstützung','Soutien objectif','Apoyo objetivo','Supporto obiettivo')):effect_trans[l].append(lab+': '+str(op))
        desc=tr(name+': '+'; '.join(effect_txt),*[names[x+1]+': '+'; '.join(effect_trans[l]) for x,l in enumerate(LANGS)])
        a=dict(id=f'carnival_{cid}_{j}',name=name,description=desc,category=cat,target=target,rank=rank,level=level,ap=ap,cooldown=cd,max_level=5,accuracy=.94 if target in ('enemy','all_enemies') else 1.,critical=target in ('enemy','all_enemies'),effects=ef,tags=[typ,cid]+(['stage_complex'] if j>=11 and cat!='passive' else []),weight=1.6 if j<=4 else 1.,icon=cat,animation='summon' if code=='summon' else 'healing' if any(e['op']=='heal' for e in ef) else 'barrier' if target not in ('enemy','all_enemies') else typ,icon_prompt=icon(name),classes=[cid],ability_type=kind)
        if costs:a['resource_costs']=costs
        if cp:a['copyable']=True
        if enc:a['encounter_effect']=enc
        if op:a['operation_effect']=op
        if j>=11 and cat!='passive' and not costs.get('stage_presence'):a.setdefault('resource_costs',{})['stage_presence']=1
        if j==15 and (OUT/'groupings.json').exists():
            config=json.loads((OUT/'groupings.json').read_text())
            members=next(row['members'] for row in config if row['id']=='troupe')
            eligible=[x['id'] for x in members if cid in x.get('classes',[])]
            # Every optional signature has at least one valid network, and at
            # least 17 other class skills remain available without this gate.
            if len(eligible)>1:a['groups']={'troupe':[eligible[0]]}
        skills.append(a)
assert len(skills)==540 and len({a['id'] for a in skills})==540 and len({a['name'] for a in skills})==540
def signature(a):return json.dumps({k:a.get(k) for k in ('target','effects','resource_costs','encounter_effect','operation_effect')},sort_keys=True)
assert len({signature(a) for a in skills})==540
save('abilities',skills)
points=json.loads((ROOT/'modules/great_expedition/content/talents.json').read_text())['points']
trees=[]
def effect(stat,amount,mode='relative'):return dict(stat=stat,label=stat.replace('_',' ').replace(':',': ').title(),mode=mode,amount=amount)
def node(id,name,x,y,cap,cost,level,rank,requires,effects,**kwargs):return dict(id=id,name=name,description='A bounded specialization in circus stagecraft.',position=dict(x=x,y=y),cap=cap,cost=cost,level=level,rank=rank,requires=[dict(id=k,ranks=v) for k,v in requires],effects=effects,icon_prompt=icon(name),**kwargs)
paths_by_role={'damage':('attack','crit','initiative','defense'),'controller':('status_accuracy','accuracy','initiative','status_resistance'),'healer':('healing_power','shield_power','initiative','status_resistance'),'support':('healing_power','status_accuracy','initiative','shield_power'),'tank':('defense','shield_power','attack','status_resistance'),'summoner':('attack','initiative','evasion','shield_power')}
for i,(cid,role,typ,res,*hook) in enumerate(C):
    tid='carnival_tree_'+cid;root=tid+'_root';title=hook[0]+' Specialization'
    tr(title,*[hook[k]+' – '+lab for k,lab in zip(range(1,5),('Spezialisierung','spécialisation','especialización','specializzazione'))])
    nodes=[node(root,title+' Foundation',475,45,2,1,1,1,[],[effect('initiative',.009)])]
    for j,stat in enumerate(paths_by_role[role]):
        pid=f'{tid}_path{j}';n=hook[0]+' · '+['Performance','Presentation','Rehearsal','Continuity'][j]
        nodes.append(node(pid,n,120+j*240,210,3,1,8,1,[(root,1)],[effect(stat,.012 if stat not in ('attack','defense') else .017)]))
        nodes.append(node(pid+'_mastery',n+' Mastery',120+j*240,400,1,2,27,2,[(pid,2)],[effect(stat,.026),effect('resource_start:'+res,1,'add')],exclusive_group=tid+'_exclusive'))
    trees.append(dict(id=tid,name=title,description='Select one advanced stage discipline. Every class has four branching paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=icon(title),background_prompt='Subtle dark navy Belle Époque theatre curtain pattern with gold lines and no lettering.'))
NETWORKS=['crimson_carnival','velvet_masquerade','hollow_marionettes','midnight_menagerie','order_of_the_painted_smile','silver_acrobats','candlelight_theatre','house_of_mirrors','clockwork_circus','whispering_oracle','black_lantern_company','wandering_performers']

network_stats=['status_accuracy','status_resistance','evasion','healing_power','attack','initiative','crit','accuracy','shield_power','defense','status_accuracy','resistance']
for i,(nid,stat) in enumerate(zip(NETWORKS,network_stats)):
    title=nid.replace('_',' ').title()+' Troupe Practice';tid='carnival_troupe_'+nid;root=tid+'_root'
    trees.append(dict(id=tid,name=title,description='A shared troupe discipline.',classes=[],groups={'troupe':[nid]},cap=3,nodes=[node(root,title,320,45,2,1,1,1,[],[effect(stat,.009,'add')]),node(tid+'_reserve',title+' Reserve',320,240,1,2,20,2,[(root,2)],[effect('resource_max:stage_presence',1,'add')])],icon_prompt=icon(title),background_prompt='A dark velvet stage curtain texture.'))
save('talents',dict(format='graph',enabled=True,points=points,trees=trees))
synergies=[]
for nid,stat in zip(NETWORKS,network_stats):
    title=nid.replace('_',' ').title()+' Ensemble Cue'
    synergies.append(dict(id='carnival_synergy_'+nid,name=title,description='Two compatible members of this troupe receive a bounded team advantage.',groups=[],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,group_conditions={'troupe':{'members':{nid:2}}},effects=[dict(type='stat',stat='healing' if stat=='healing_power' else 'defense' if stat=='shield_power' else stat,power=.022)]))
save('synergies',synergies)
tr('Audience profile','Publikumsprofil','Profil du public','Perfil de audiencia','Profilo pubblico')
tr('Stage rules','Bühnenregeln','Règles de scène','Reglas escénicas','Regole di scena')
tr('Stage','Bühne','Scène','Escenario','Palco')
tr('Team A · Applause','Team A · Applaus','Équipe A · Applaudissements','Equipo A · Aplausos','Squadra A · Applausi')
tr('Team B · Applause','Team B · Applaus','Équipe B · Applaudissements','Equipo B · Aplausos','Squadra B · Applausi')
tr('rating at least','Mindestapplaus','Audience minimale','Audiencia mínima','Ascolto minimo')
tr('Stage Stability','Bühnenstabilität','Stabilité de scène','Estabilidad escénica','Stabilità del palco')
tr('Varied performances favored by this audience raise applause. Repeating the same ability within two rounds reduces impact; extra actions do not add applause.','Abwechslungsreiche, vom Publikum bevorzugte Auftritte steigern den Applaus. Dieselbe Fähigkeit innerhalb von zwei Runden zu wiederholen verringert die Wirkung; Zusatzaktionen steigern den Applaus nicht.','Les performances variées appréciées du public augmentent les applaudissements. Répéter une aptitude dans les deux tours réduit son impact ; les actions supplémentaires n’ajoutent pas d’applaudissements.','Las actuaciones variadas preferidas por el público aumentan los aplausos. Repetir una habilidad en dos rondas reduce su impacto; las acciones adicionales no suman aplausos.','Le esibizioni varie apprezzate dal pubblico aumentano gli applausi. Ripetere un’abilità entro due turni ne riduce l’impatto; le azioni extra non aumentano gli applausi.')
(ROOT/'scripts/carnival-combat-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print('Authored',len(skills),'abilities,',len(status),'statuses,',len(trees),'trees,',len(layers),'programme scenes,',len(summons),'temporary guests.')
