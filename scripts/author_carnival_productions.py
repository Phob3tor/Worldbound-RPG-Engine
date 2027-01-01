"""Original carnival shows, authored city-specific tour decisions and cabinet."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'modules'/'carnival_of_shadows'/'content';OUT.mkdir(parents=True,exist_ok=True)
L={k:{} for k in ('de','fr','es','it')}
def tr(en,*v):
 for k,x in zip(L,v):
  if x:L[k][en]=x
 return en
def write(name,d):(OUT/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
# City history is invented; each venue and object is fictional and authored.
cities=[
('paris','Paris','Paris','Paris','París','Parigi','the painted rose pavilion','a silk flower that changes its color','aristocratic_audience',['masquerade','illusion','theatre'],'A glittering theatre district demands elegance and unexpected artistry.'),
('london','London','London','Londres','Londres','Londra','the fogbound moon theatre','a mysterious invitation sealed in blue wax','mystery_enthusiasts',['mystery','illusion','shadow'],'Fog drifts between theatres whose doors open at impossible hours.'),
('vienna','Vienna','Wien','Vienne','Viena','Vienna','the velvet clock auditorium','a clockwork usher who forgets the time','theatre_critics',['theatre','mechanical','masquerade'],'Critics gather in velvet-lined auditoria to debate the language of movement.'),
('prague','Prague','Prag','Prague','Praga','Praga','the painted puppet courtyard','an unfamiliar jointed wooden performer without a troupe','supernatural_enthusiasts',['puppetry','mechanical','mystery'],'Puppet workshops and curious stories hide beneath ancient-looking theatrical facades.'),
('venice','Venice','Venedig','Venise','Venecia','Venezia','the silver mask salon','a mirror that reflects a different stage','aristocratic_audience',['masquerade','illusion','shadow'],'Costumed visitors fill shadowy courtyards beside brilliant theatrical waterways.'),
('budapest','Budapest','Budapest','Budapest','Budapest','Budapest','the lantern river pavilion','a retired acrobat with an old programme','acrobatics_fans',['acrobatics','theatre','comedy'],'A riverside pavilion welcomes physical artistry and warm-hearted spectacle.'),
('barcelona','Barcelona','Barcelona','Barcelone','Barcelona','Barcellona','the sunburst circus ring','a brightly painted juggling prop that seems too cheerful','comedy_audience',['comedy','acrobatics','puppetry'],'A colorful outdoor venue rewards surprising humor and bold visual design.'),
('amsterdam','Amsterdam','Amsterdam','Amsterdam','Ámsterdam','Amsterdam','the crooked canal stage','a poster depicting an impossible carousel','adult_variety',['comedy','theatre','mechanical'],'Independent performers share an intimate canal-side stage and unusual curiosities.'),
('edinburgh','Edinburgh','Edinburgh','Édimbourg','Edimburgo','Edimburgo','the lantern-lit hill theatre','a music box that plays only in silence','mystery_enthusiasts',['mystery','shadow','theatre'],'An evening theatre celebrates eerie stories and understated theatrical craft.'),
('lantern_village','Lantern Village','Laternendorf','Village aux lanternes','Aldea de los faroles','Villaggio delle lanterne','the traveling market tent','a tiny toy figure hidden in a borrowed coat','curious_villagers',['comedy','puppetry','acrobatics'],'A friendly fictional village gathers to see a traveling stage for the first time.'),
('abandoned_theatre','Abandoned Theatre','Verlassenes Theater','Théâtre abandonné','Teatro abandonado','Teatro abbandonato','the shuttered opera stage','a curtain whose pattern changes between scenes','supernatural_enthusiasts',['shadow','mystery','illusion'],'A forgotten opera house seems to applaud its own performers.'),
('mirror_realm','Mirror Realm','Spiegelreich','Royaume des miroirs','Reino de los espejos','Regno degli specchi','the reflective impossible pavilion','a reflection that asks to join the cast','supernatural_enthusiasts',['illusion','masquerade','shadow'],'An invented reflective realm reverses the order of ordinary stage events.')]
genres=[
('acrobatics','Acrobatic spectacle','Akrobatikspektakel','Spectacle acrobatique','Espectáculo acrobático','Spettacolo acrobatico','acrobatics_arena',['acrobat','trapeze_artist','tightrope_walker','contortionist','strongman','escape_artist','juggler','stunt_performer'],'a sweeping brightly lit circus ring','a silk ribbon whose colors trail through the air'),
('comedy','Comedy revue','Komikrevue','Revue comique','Revista cómica','Rivista comica','grand_circus_tent',['clown','harlequin','jester','comedian','mime','storyteller'],'an absurd painted parlor set','an enormous comically misplaced hat'),
('illusion','Illusion spectacular','Illusionsspektakel','Spectacle d’illusions','Espectáculo de ilusiones','Spettacolo di illusioni','illusionist_stage',['illusionist','mirror_illusionist','hypnotist','mentalist','escape_artist','mask_weaver'],'a glittering fictional magic stage','a theatrical mirror concealing an impossible vista'),
('theatre','Dramatic theatre','Dramatisches Theater','Théâtre dramatique','Teatro dramático','Teatro drammatico','grand_circus_tent',['ringmaster','storyteller','stage_actor','mime','comedian'],'an elaborate painted proscenium','a brocade curtain from an invented drama'),
('puppetry','Marionette theatre','Marionettentheater','Théâtre de marionnettes','Teatro de marionetas','Teatro di marionette','marionette_theatre',['puppeteer','marionette_performer','prop_master','costume_designer','clockwork_artisan'],'a hand-painted miniature stage','an expressive jointed puppet'),
('mechanical','Clockwork revue','Mechanische Revue','Revue mécanique','Revista mecánica','Rivista meccanica','clockwork_workshop',['clockwork_artisan','stage_technician','prop_master','puppeteer','marionette_performer'],'a clockwork-themed theatrical stage','a decorative brass automaton'),
('shadow','Shadow ballet','Schattenballett','Ballet des ombres','Ballet de sombras','Balletto delle ombre','shadow_theatre',['shadow_performer','mirror_illusionist','spirit_medium','illusionist','stage_actor'],'a backlit velvet silhouette stage','an independent theatrical shadow'),
('mystery','Mystery evening','Mysteriöser Abend','Soirée mystérieuse','Velada misteriosa','Serata misteriosa','fortune_teller_caravan',['fortune_teller','spirit_medium','mentalist','hypnotist','storyteller'],'a candlelit theatrical salon','a crystal sphere reflecting an imagined scene'),
('masquerade','Masquerade gala','Maskengala','Gala masqué','Gala de máscaras','Gala mascherato','mask_atelier',['mask_weaver','costume_designer','harlequin','stage_actor','illusionist','ringmaster'],'a velvet ballroom with decorative mirrors','an ornate anonymous theatrical mask')]
technical=['stage_technician','prop_master','costume_designer','clockwork_artisan','mask_weaver','puppeteer']
audience=[
('adult_variety','Variety enthusiasts','Varietéfreunde','Amateurs de variété','Aficionados a variedades','Amanti del varietà',['ringmaster','juggler','comedian'],'entertainment_value'),
('mystery_enthusiasts','Mystery enthusiasts','Mysterienfreunde','Amateurs de mystère','Aficionados al misterio','Amanti del mistero',['mentalist','illusionist','fortune_teller'],'originality'),
('comedy_audience','Comedy audience','Komikpublikum','Public comique','Público de comedia','Pubblico comico',['clown','jester','comedian','mime'],'audience_appeal'),
('theatre_critics','Theatre critics','Theaterkritiker','Critiques de théâtre','Críticos teatrales','Critici teatrali',['stage_actor','storyteller','ringmaster'],'dramatic_coherence'),
('acrobatics_fans','Acrobatics fans','Akrobatikfans','Amateurs d’acrobatie','Aficionados a acrobacias','Amanti dell’acrobazia',['acrobat','trapeze_artist','juggler'],'technical_precision'),
('supernatural_enthusiasts','Supernatural enthusiasts','Übernatürlichkeitsfans','Amateurs de surnaturel','Aficionados a lo sobrenatural','Amanti del soprannaturale',['spirit_medium','shadow_performer','mirror_illusionist'],'originality'),
('aristocratic_audience','Aristocratic audience','Aristokratisches Publikum','Public aristocratique','Público aristocrático','Pubblico aristocratico',['costume_designer','mask_weaver','stage_actor'],'visual_presentation'),
('curious_villagers','Curious villagers','Neugierige Dorfbewohner','Villageois curieux','Aldeanos curiosos','Paesani curiosi',['clown','puppeteer','storyteller'],'audience_appeal')]
res=[('props','Stage props','Requisiten','Accessoires','Atrezo','Oggetti di scena'),('costumes','Costumes','Kostüme','Costumes','Vestuario','Costumi'),('focus','Rehearsal focus','Probenfokus','Concentration','Concentración','Concentrazione'),('energy','Stage energy','Bühnenenergie','Énergie de scène','Energía escénica','Energia scenica'),('lights','Theatre lighting','Bühnenlicht','Éclairage','Iluminación','Illuminazione'),('supplies','Travel supplies','Reisevorräte','Provisions','Provisiones','Scorte')]
stages_show=[('theme','Choose a theme','Thema wählen','Choix du thème','Elegir tema','Scelta del tema'),('cast','Select performers','Artisten auswählen','Choisir les artistes','Elegir artistas','Scegliere artisti'),('support','Technical support','Technische Unterstützung','Soutien technique','Apoyo técnico','Supporto tecnico'),('costume','Costume preparation','Kostümvorbereitung','Préparer les costumes','Preparar vestuario','Preparare costumi'),('opening','Opening act','Eröffnungsnummer','Ouverture','Número inicial','Apertura'),('attractions','Main attractions','Hauptattraktionen','Attractions principales','Atracciones principales','Attrazioni principali'),('incident','Unexpected event','Unerwartetes Ereignis','Événement imprévu','Suceso imprevisto','Evento inatteso'),('finale','Grand finale','Großes Finale','Grand final','Gran final','Gran finale'),('review','Audience evaluation','Publikumsauswertung','Évaluation du public','Valoración del público','Valutazione del pubblico')]
stages_tour=[('departure','Departure','Abreise','Départ','Salida','Partenza'),('travel','Journey','Reise','Voyage','Viaje','Viaggio'),('arrival','Arrival','Ankunft','Arrivée','Llegada','Arrivo'),('prepare','Local preparation','Vorbereitung vor Ort','Préparation locale','Preparación local','Preparazione locale'),('meeting','Local encounters','Örtliche Begegnungen','Rencontres locales','Encuentros locales','Incontri locali'),('show','Tour performance','Tourneevorstellung','Représentation en tournée','Actuación de gira','Spettacolo in tournée'),('event','Local incidents','Örtliche Ereignisse','Incidents locaux','Sucesos locales','Eventi locali'),('curiosity','Curiosity discovery','Kuriositätenfund','Découverte de curiosité','Descubrimiento curioso','Scoperta curiosa'),('onward','Onward travel','Weiterreise','Poursuite du voyage','Continuar el viaje','Proseguire il viaggio')]
show_beats=[
('Pitch an unusual premise','Present a memorable premise around the central prop.','Eine ungewöhnliche Idee vorschlagen','Proposer un concept insolite','Proponer una premisa insólita','Proporre un’idea insolita','focus',2),
('Try a collaborative audition','Find a strong ensemble and a complementary partner.','Ein Ensemble-Vorsprechen versuchen','Essayer une audition collective','Probar una audición conjunta','Provare un’audizione collettiva','energy',1),
('Review the stage cues','Invite a technical artist to coordinate the fictional stage cues.','Bühnensignale besprechen','Vérifier les signaux de scène','Revisar las señales escénicas','Verificare i segnali scenici','lights',2),
('Design a period costume','Prepare a distinctive period costume for the scene.','Zeittypisches Kostüm entwerfen','Concevoir un costume d’époque','Diseñar un vestuario de época','Ideare un costume d’epoca','costumes',2),
('Open with charm','Begin the performance with a carefully coordinated stage entrance.','Charmant eröffnen','Ouvrir avec charme','Abrir con encanto','Aprire con fascino','energy',2),
('Showcase the attraction','Bring the headline attraction to the imaginary audience.','Die Hauptattraktion zeigen','Présenter l’attraction principale','Mostrar la atracción principal','Presentare l’attrazione principale','props',3),
('Incorporate the surprise','Turn a strange interruption into a memorable invented scene.','Die Überraschung einbauen','Intégrer la surprise','Incorporar la sorpresa','Integrare la sorpresa','focus',2),
('Deliver the finale','Tie the recurring motif back to a memorable closing performance.','Das Finale aufführen','Présenter le final','Presentar el final','Presentare il finale','lights',2),
('Invite the critics','Listen to audience reactions and preserve the original programme.','Die Kritiker einladen','Inviter les critiques','Invitar a los críticos','Invitare i critici','focus',1)]
tour_beats=[
('Prepare the departing troupe','Check the troupe is ready for its imagined route.','Die abreisende Truppe vorbereiten','Préparer la troupe au départ','Preparar la compañía','Preparare la compagnia','supplies',2),
('Follow the unusual route','The troupe notices a strange prop in its baggage.','Der ungewöhnlichen Route folgen','Suivre l’itinéraire insolite','Seguir la ruta insólita','Seguire il percorso insolito','supplies',2),
('Visit the new venue','The local host welcomes an unfamiliar troupe to the venue.','Den neuen Spielort besuchen','Visiter la nouvelle salle','Visitar el nuevo recinto','Visitare il nuovo luogo','focus',1),
('Prepare a local scene','A local artist suggests an original adjustment to the stage plan.','Eine örtliche Szene vorbereiten','Préparer une scène locale','Preparar una escena local','Preparare una scena locale','props',2),
('Meet the unexpected guest','A surprising visitor offers an unusual collaboration.','Den unerwarteten Gast treffen','Rencontrer l’invité imprévu','Conocer al invitado inesperado','Incontrare l’ospite inatteso','energy',1),
('Offer a local performance','The audience responds to a distinctive act at the venue.','Eine örtliche Vorstellung geben','Offrir un spectacle local','Ofrecer una actuación local','Offrire uno spettacolo locale','costumes',2),
('Respond to local surprise','An unusual interruption becomes an opportunity for an original encounter.','Auf die örtliche Überraschung reagieren','Réagir à la surprise locale','Responder a la sorpresa local','Rispondere alla sorpresa locale','focus',2),
('Document the curiosity','Preserve the unique fictional curiosity and its story.','Die Kuriosität dokumentieren','Documenter la curiosité','Documentar la curiosidad','Documentare la curiosità','props',1),
('Leave a lasting memory','The troupe bids farewell and records what happened before moving on.','Eine bleibende Erinnerung hinterlassen','Laisser un souvenir durable','Dejar un recuerdo duradero','Lasciare un ricordo duraturo','supplies',1)]
def journey(is_show):
 st=stages_show if is_show else stages_tour
 j=dict(enabled=True,resources=[dict(id=i,name=tr(n,*loc),max=10) for i,n,*loc in res],stages=[dict(id=i,name=tr(n,*loc)) for i,n,*loc in st],regions=[],events=[],base_capacity=27,per_member_capacity=2,max_team=5,max_active=3,max_presets=20,max_history=500)
 src=genres if is_show else cities
 for ri,r in enumerate(src):
  id,n,*loc=r[:6];place=r[8] if is_show else r[6];prop=r[9] if is_show else r[7];klass=r[7] if is_show else next(g[7] for g in genres if g[0]==r[9][0]);scene=r[6] if is_show else id
  desc=f'An original theatrical challenge featuring {prop} in {place}.' if is_show else r[10]
  j['regions'].append(dict(id=id,name=tr(n,*loc),description=desc,scene=scene,x=13+(ri%4)*24,y=18+(ri//4)*29,environment='stage' if is_show else 'city',conditions=[tr('Fictional theatrical setting','Fiktive Theaterkulisse','Décor théâtral fictif','Escenario teatral ficticio','Scenario teatrale immaginario')],unlock=[] if is_show or ri<10 else ['lantern_village'] if ri==10 else ['abandoned_theatre'],target=19 if ri<10 else 20,reward={'promotion':22+ri*2,'training':34+ri*3,'xp':45+ri*3},recommended={'props':5,'costumes':5,'focus':5,'energy':4,'lights':4,'supplies':4},adaptation_traits=[],adaptation_species=[]))
  for si,(sid,sname,*sloc) in enumerate(st):
   action,body,*tail=(show_beats if is_show else tour_beats)[si];aloc=tail[:4];costkey,cost=tail[4:]
   title=tr(n+' — '+sname,*[loc[i]+' — '+sloc[i] for i in range(4)])
   # Each stage has specific city/genre imagery and a semantic action, not merely a generic duplicate.
   context=[f'The first impression is shaped by {prop}.',f'The troupe imagines the scene at {place}.',f'A new arrangement centers on {prop}.',f'The stage crew adapts {place}.',f'The guests notice {prop}.',f'The atmosphere of {place} surprises the ensemble.',f'Unexpectedly, {prop} interrupts the plan.',f'The performers incorporate {prop} into their collective story.',f'The audience remembers {place}.'][si]
   ev=dict(id=id+'_'+sid,name=title,description=body+' '+context,stage=sid,regions=[id],weight=10,choices=[])
   disc={'kind':'character_achievement' if si in (1,5,7) else 'phenomenon' if si==6 else 'region_discovered','label':tr(title+' recorded',*[loc[i]+' — '+sloc[i]+x for i,x in enumerate([' dokumentiert',' consigné',' registrado',' registrato'])])}
   specialist=technical if si in (2,3,6,8) else klass
   ev['choices']=[
    dict(id='showcase_'+sid,name=tr(action,*aloc),description=body,cost={costkey:cost},chance=75 if si!=6 else 66,classes=specialist,success={'progress':4,'insight':2,'fatigue':0,'discovery':disc},failure={'progress':1,'insight':1,'fatigue':1}),
    dict(id='specialist_'+sid,name=tr('Specialist contribution','Fachbeitrag','Contribution spécialisée','Aporte especializado','Contributo specialistico'),description=tr('Invite a specialist to improve the scene.','Bitte einen Spezialisten, die Szene zu verbessern.','Invitez un spécialiste à améliorer la scène.','Invita a un especialista a mejorar la escena.','Invita uno specialista a migliorare la scena.'),cost={},chance=78,requires_classes=specialist,classes=specialist,success={'progress':3,'insight':3,'fatigue':0,'discovery':disc},failure={'progress':1,'fatigue':1}),
    dict(id='improvise_'+sid,name=tr('Improvise a modest scene','Eine bescheidene Szene improvisieren','Improviser une scène modeste','Improvisar una escena modesta','Improvvisare una scena modesta'),description=tr('Use a modest spontaneous contribution.','Nutze einen bescheidenen spontanen Beitrag.','Proposez une contribution spontanée et modeste.','Usa una aportación espontánea y modesta.','Usa un contributo spontaneo e modesto.'),cost={},chance=80,classes=klass,success={'progress':3,'insight':1,'fatigue':1},failure={'progress':1,'fatigue':2}),
    dict(id='safe_'+sid,name=tr('Choose the dependable option','Die verlässliche Option wählen','Choisir l’option fiable','Elegir la opción fiable','Scegliere l’opzione affidabile'),description=tr('Accept steady progress without spending extra supplies.','Akzeptiere stetigen Fortschritt ohne zusätzliche Vorräte.','Acceptez un progrès régulier sans ressources supplémentaires.','Acepta un progreso constante sin recursos adicionales.','Accetta progressi costanti senza risorse aggiuntive.'),cost={},chance=100,safe=True,success={'progress':2,'insight':1,'fatigue':-1},failure={})
   ]
   j['events'].append(ev)
 return j
tour=journey(False);show=journey(True);write('expedition_journeys',tour)
perf=dict(enabled=True,journey=show,genres=[dict(id=g[0],name=g[1],label=g[1],preferred_classes=g[7],studios=list(dict.fromkeys([g[6],'grand_circus_tent','administration_office']))) for g in genres],slots=[dict(id=c[0],name=c[1],audience=c[8],preferred_genres=c[9]) for c in cities],audiences=[dict(id=i,name=tr(n,de,fr,es,it),preferred_classes=cl,preferred_metric=metric) for i,n,de,fr,es,it,cl,metric in audience],technical_classes=technical,titles=dict(prefixes=['The Crimson','The Velvet','The Painted','The Moonlit','The Silver','The Silent','The Golden','The Lantern','The Mysterious','The Laughing','The Strange','The Forgotten','The Candlelit','The Glass','The Porcelain','The Clockwork'],suffixes=['Carnival','Fantasia','Parade','Masquerade','Dream','Revue','Ballet','Spectacle','Twilight','Nocturne','Rhapsody','Wonder','Fable','Portrait','Jubilee','Midnight']))
write('carnival_performances',perf)
# masks and curiosity categories. Head morphology requirements authored rather than inferred.
species=['humans','vampires','specters','living_marionettes','automata','shadowborn','mirrorborn','living_masks','dreamlings','revenants','illusionborn','candle_spirits','porcelain_folk','cursed_ones']
maskdata=[
('venetian_mask','Venetian Mask','Venezianische Maske','Masque vénitien','Máscara veneciana','Maschera veneziana',['silk','velvet','porcelain'],'a slender ornate Venetian stage mask',['humans','vampires','revenants','illusionborn','cursed_ones'],'shield','ally',.15,'defense'),
('porcelain_mask','Porcelain Mask','Porzellanmaske','Masque de porcelaine','Máscara de porcelana','Maschera di porcellana',['porcelain','paint'],'a delicately painted porcelain mask',['humans','porcelain_folk','living_marionettes','vampires','cursed_ones'],'heal','ally',.15,'precision'),
('wooden_mask','Wooden Mask','Holzmaske','Masque de bois','Máscara de madera','Maschera di legno',['wood','paint'],'a hand-carved wooden theatrical mask',['humans','living_marionettes','revenants','cursed_ones'],'shield','self',.17,'defense'),
('harlequin_mask','Harlequin Mask','Harlekinmaske','Masque d’arlequin','Máscara de arlequín','Maschera di Arlecchino',['velvet','silk','paint'],'a vividly patterned Harlequin mask',['humans','vampires','dreamlings','illusionborn','porcelain_folk','cursed_ones'],'heal','self',.13,'initiative'),
('animal_mask','Animal-Themed Mask','Tiermaske','Masque animalier','Máscara animal','Maschera animale',['wood','velvet','brass'],'an imagined animal-themed stage mask',['humans','vampires','revenants','dreamlings','illusionborn'],'damage','enemy',.88,'initiative'),
('spirit_mask','Spirit Mask','Geistermaske','Masque spirituel','Máscara espiritual','Maschera spirituale',['wax','silk','glass'],'a translucent ethereal spirit mask',['specters','dreamlings','candle_spirits','illusionborn','shadowborn','cursed_ones'],'heal','ally',.18,'precision'),
('mechanical_mask','Mechanical Mask','Mechanische Maske','Masque mécanique','Máscara mecánica','Maschera meccanica',['brass','glass','wood'],'a decorative brass mechanical mask with articulated panels',['automata','living_marionettes','porcelain_folk','humans'],'shield','ally',.18,'defense'),
('shadow_mask','Shadow Mask','Schattenmaske','Masque d’ombre','Máscara de sombras','Maschera d’ombra',['velvet','wax','glass'],'an abstract dark theatrical mask with ethereal outline',['shadowborn','specters','dreamlings','vampires','cursed_ones'],'damage','enemy',.85,'initiative'),
('mirror_mask','Mirror Mask','Spiegelmaske','Masque miroir','Máscara de espejo','Maschera a specchio',['glass','brass','porcelain'],'a fractured mirror-like theatrical mask',['mirrorborn','illusionborn','automata','porcelain_folk','humans'],'shield','self',.19,'precision'),
('cursed_mask','Cursed Mask','Verfluchte Maske','Masque maudit','Máscara maldita','Maschera maledetta',['wax','porcelain','wood'],'an unsettling mask with invented arcane patterns',['cursed_ones','living_masks','revenants','vampires','specters','shadowborn','mirrorborn'],'damage','enemy',.92,'defense')]
relics=[
('cards','Unusual Playing Cards','Ungewöhnliche Spielkarten','Cartes insolites','Naipes insólitos','Carte insolite','a deck of invented decorative cards'),
('toy','Living Toy','Lebendiges Spielzeug','Jouet vivant','Juguete viviente','Giocattolo vivente','a strange handmade jointed toy'),
('theatre_mask','Enchanted Theatre Mask','Verzauberte Theatermaske','Masque de théâtre enchanté','Máscara teatral encantada','Maschera teatrale incantata','a mysterious ornamental mask not intended for wear'),
('poster','Circus Poster','Zirkusplakat','Affiche de cirque','Cartel de circo','Manifesto circense','an original illustrated period circus poster without readable brands'),
('crystal','Crystal Sphere','Kristallkugel','Boule de cristal','Bola de cristal','Sfera di cristallo','an ornate theatrical crystal sphere'),
('watch','Pocket Watch','Taschenuhr','Montre de poche','Reloj de bolsillo','Orologio da tasca','a decorative historical pocket watch'),
('case','Illusionist Case','Illusionistenkoffer','Mallette d’illusionniste','Maletín de ilusionista','Valigetta da illusionista','a closed velvet-lined stage case'),
('music_box','Music Box','Musikdose','Boîte à musique','Caja de música','Carillon','a decorative music box with hand-painted design'),
('mirror','Whispering Mirror','Flüsternder Spiegel','Miroir chuchotant','Espejo susurrante','Specchio sussurrante','an original theatrical mirror with shifting invented patterns'),
('marionette','Mechanical Marionette','Mechanische Marionette','Marionnette mécanique','Marioneta mecánica','Marionetta meccanica','a mechanical theatrical puppet'),
('prop','Historical Stage Prop','Historische Bühnenrequisite','Accessoire de scène ancien','Atrezo escénico histórico','Oggetto scenico storico','a weathered period theatrical prop'),
('instrument','Unknown Stage Instrument','Unbekanntes Bühneninstrument','Instrument de scène inconnu','Instrumento escénico desconocido','Strumento scenico sconosciuto','an imaginary ornate stage instrument')]
masks={};cats=[];properties=[dict(id='historical',name=tr('Stage memorabilia','Bühnenerinnerung','Souvenir de scène','Recuerdo escénico','Ricordo di scena'),mods={},drawback=''),dict(id='curiosity_echo',name=tr('Unusual echo','Ungewöhnliches Echo','Écho insolite','Eco insólito','Eco insolito'),mods={'precision':.025},drawback=''),dict(id='curiosity_precision',name=tr('Artisan precision','Handwerkspräzision','Précision artisanale','Precisión artesanal','Precisione artigianale'),mods={'initiative':.025},drawback=''),dict(id='curiosity_guard',name=tr('Protective presence','Schützende Präsenz','Présence protectrice','Presencia protectora','Presenza protettiva'),mods={'defense':.025},drawback=''),dict(id='curiosity_curse',name=tr('Restless keepsake','Ruheloses Andenken','Souvenir inquiet','Recuerdo inquieto','Ricordo inquieto'),mods={'precision':.035,'initiative':-.025},drawback=tr('An optional fictional curse reduces initiative until its symbols are understood.','Ein optionaler fiktiver Fluch senkt die Initiative, bis seine Symbole verstanden sind.','Une malédiction fictive réduit l’initiative jusqu’à ce que ses symboles soient compris.','Una maldición ficticia reduce la iniciativa hasta comprender sus símbolos.','Una maledizione immaginaria riduce l’iniziativa finché i simboli non sono compresi.'))]
for i,n,de,fr,es,it,mats,visual,compatible,op,target,power,stat in maskdata:
 cats.append(dict(id=i,name=tr(n,de,fr,es,it),department='masks',materials=mats,visual=visual));masks[i]=dict(species=compatible,shape=visual,active=dict(id='mask_'+i.removesuffix('_mask'),name=n+' — Stage Gift',category='direct' if op=='damage' else 'support',target=target,ap=2,cooldown=4,rank=1,level=1,accuracy=.9,weight=1,max_level=1,classes=[],effects=[dict(op=op,power=power,**({'type':'illusion'} if op=='damage' else {}))],description='An equipment-only, bounded theatrical gift.',animation='spark'),stat=stat)
for i,n,de,fr,es,it,visual in relics:cats.append(dict(id=i,name=tr(n,de,fr,es,it),department='curiosities' if i in ('crystal','mirror','marionette','toy','music_box') else 'memorabilia',materials=['wood','brass','velvet','porcelain','paper'],visual=visual))
cats.append(dict(id='programme',name=tr('Performance Programme','Programmheft','Programme de spectacle','Programa de espectáculo','Programma dello spettacolo'),department='programmes',materials=['paper','silk','velvet'],visual='an original illustrated Belle Époque programme booklet, no existing logos or readable brand text'))
cur=dict(enabled=True,masks=masks,origins=['Venetian atelier','Velvet travelling workshop','Clockwork artisan studio','Lantern Village crafts guild','Fictional Parisian mask atelier','Unknown theatre collection'],epithets=['the Silent Theatre','the Moonlit Stage','the Painted Smile','the Velvet Curtain','the Forgotten Carousel','the Silver Lantern','the Mirror Realm','the Midnight Rehearsal'],curse_chance=.22,programme_category='programme')
write('carnival_curiosities',cur)
museum=dict(enabled=True,departments=[dict(id=i,name=tr(n,de,fr,es,it)) for i,n,de,fr,es,it in [('masks','Mask Gallery','Maskengalerie','Galerie de masques','Galería de máscaras','Galleria di maschere'),('curiosities','Curiosity Cabinet','Kuriositätenkabinett','Cabinet de curiosités','Gabinete de curiosidades','Gabinetto delle curiosità'),('memorabilia','Stage Memorabilia','Bühnenerinnerungen','Souvenirs de scène','Recuerdos escénicos','Ricordi di scena'),('programmes','Programme Library','Programmbibliothek','Bibliothèque des programmes','Biblioteca de programas','Biblioteca dei programmi')]],categories=cats,regions=[c[0] for c in cities],conditions=[tr(a,*b) for a,*b in [('Ruined','Ruiniert','Ruiné','Arruinado','Rovinato'),('Fragile','Zerbrechlich','Fragile','Frágil','Fragile'),('Damaged','Beschädigt','Endommagé','Dañado','Danneggiato'),('Serviceable','Brauchbar','Utilisable','Utilizable','Utilizzabile'),('Well Preserved','Gut erhalten','Bien conservé','Bien conservado','Ben conservato'),('Pristine','Makellos','Impeccable','Impecable','Impeccabile')]],epithets=cur['epithets'],adjectives=['Golden','Silver','Velvet','Crimson','Moonlit','Painted','Quiet','Strange'],properties=properties,research_cost={'thread':1,'paint':1},restore_cost={'costume_materials':1,'wood':1},upgrade_cost={'costume_materials':2,'brass':2},specialists=['mask_weaver','prop_master','clockwork_artisan','costume_designer'],symbols=['◯','▢','△','◇','✦','☰','≋','⊕'],max_artifacts=1000)
write('discovery_museum',museum)
# UI labels, actual translations rather than fallback copies.
for row in [
('Grand Performances','Große Vorstellungen','Grandes représentations','Grandes funciones','Grandi spettacoli'),
('Performance city','Aufführungsort','Ville de représentation','Ciudad de actuación','Città dello spettacolo'),
('Technical artists','Technische Artisten','Artistes techniques','Artistas técnicos','Artisti tecnici'),
('Performers','Artisten','Artistes','Artistas','Artisti'),
('Start performance','Vorstellung starten','Commencer le spectacle','Iniciar función','Iniziare lo spettacolo'),
('Resume performance','Vorstellung fortsetzen','Reprendre le spectacle','Reanudar función','Riprendere lo spettacolo'),
('Performance completed','Vorstellung abgeschlossen','Spectacle terminé','Función completada','Spettacolo completato'),
('Performance plan','Vorstellungsplan','Plan de représentation','Plan de funciones','Piano degli spettacoli'),
('Performance history','Vorstellungschronik','Historique des spectacles','Historial de funciones','Cronologia degli spettacoli'),
('Performance rating','Bewertung der Vorstellung','Évaluation du spectacle','Valoración de función','Valutazione dello spettacolo'),
('Entertainment Value','Unterhaltungswert','Valeur divertissante','Valor de entretenimiento','Valore di intrattenimento'),
('Technical Precision','Technische Präzision','Précision technique','Precisión técnica','Precisione tecnica'),
('Originality','Originalität','Originalité','Originalidad','Originalità'),
('Audience Appeal','Publikumswirkung','Attrait du public','Atractivo para el público','Richiamo sul pubblico'),
('Dramatic Coherence','Dramaturgische Kohärenz','Cohérence dramatique','Coherencia dramática','Coerenza drammatica'),
('Visual Presentation','Visuelle Präsentation','Présentation visuelle','Presentación visual','Presentazione visiva'),
('Team Coordination','Teamkoordination','Coordination de l’équipe','Coordinación del equipo','Coordinamento della squadra'),
('Curiosity Cabinet','Kuriositätenkabinett','Cabinet de curiosités','Gabinete de curiosidades','Gabinetto delle curiosità'),
('Performance Programmes','Programmhefte','Programmes de spectacle','Programas de espectáculo','Programmi dello spettacolo'),
('Aficionados applaud another performance.','Das Publikum applaudiert einer weiteren Vorstellung.','Les amateurs applaudissent un autre spectacle.','Los aficionados aplauden otra función.','Gli appassionati applaudono un altro spettacolo.'),
('A charming but modest performance.','Eine charmante, bescheidene Vorstellung.','Un spectacle charmant mais modeste.','Una función encantadora pero modesta.','Uno spettacolo affascinante ma modesto.'),
('A legendary evening of theatre.','Ein legendärer Theaterabend.','Une soirée théâtrale légendaire.','Una velada teatral legendaria.','Una serata teatrale leggendaria.'),
('Mask Gift','Maskengabe','Don du masque','Don de máscara','Dono della maschera'),
('Wear mask','Maske tragen','Porter le masque','Llevar máscara','Indossare la maschera'),
('Remove mask','Maske abnehmen','Retirer le masque','Quitar máscara','Rimuovere la maschera'),
('Curse','Fluch','Malédiction','Maldición','Maledizione'),
('Artistic origin','Künstlerische Herkunft','Origine artistique','Origen artístico','Origine artistica'),
('Compatible forms','Kompatible Formen','Formes compatibles','Formas compatibles','Forme compatibili'),
('Programme cover','Programmheftcover','Couverture du programme','Portada del programa','Copertina del programma'),
('Show date','Vorstellungsdatum','Date du spectacle','Fecha de función','Data dello spettacolo'),
('Audience reaction','Publikumsreaktion','Réaction du public','Reacción del público','Reazione del pubblico'),
('Main attractions','Hauptattraktionen','Attractions principales','Atracciones principales','Attrazioni principali'),
('Special events','Besondere Ereignisse','Événements spéciaux','Sucesos especiales','Eventi speciali'),
('Cabinet collections','Kabinettsammlungen','Collections du cabinet','Colecciones del gabinete','Collezioni del gabinetto'),
('Curiosities','Kuriositäten','Curiosités','Curiosidades','Curiosità'),
('Mask slot already occupied','Maskenplatz bereits belegt','Emplacement de masque déjà occupé','Ranura de máscara ocupada','Slot della maschera occupato'),
('Incompatible mask anatomy','Unvereinbare Maskenanatomie','Anatomie incompatible avec le masque','Anatomía de máscara incompatible','Anatomia incompatibile con la maschera'),
('Stage Gift','Bühnengabe','Don de scène','Don escénico','Dono scenico')]:tr(*row)
(ROOT/'scripts'/'carnival-productions-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print(len(tour['events']),'tour events;',len(show['events']),'performance events;',len(cats),'cabinet categories')

if (ROOT/'scripts'/'localize_carnival_productions.py').exists():
 import runpy
 runpy.run_path(str(ROOT/'scripts'/'localize_carnival_productions.py'))
