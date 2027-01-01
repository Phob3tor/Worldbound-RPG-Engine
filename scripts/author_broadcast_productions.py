"""Generate original, deterministic television production content."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules'/'last_broadcast'/'content'
OUT.mkdir(parents=True,exist_ok=True)
L={x:{} for x in ('de','fr','es','it')}
def tr(en,de,fr=None,es=None,it=None):
    for k,v in zip(L,(de,fr,es,it)):
        if v:L[k][en]=v
    return en
def write(name,d):(OUT/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def ids(items):return [x['id'] for x in items]
# One genre corresponding to each distinct television location.
R=[
('channel_one','Channel One','News desk','Nachrichtensendung','news_studio','documentary_viewers',['news_anchor','field_reporter','weather_presenter','investigative_journalist','talk_show_host'],'A public bulletin stumbles into the impossible: reports of things no one remembers filming.','Eine Nachrichtensendung stößt auf unmögliche Meldungen, deren Aufnahmen niemand kennt.','a newsroom desk and wall of analog weather maps','a misplaced reporter reel','news'),
('cartoon_dimension','Cartoon Dimension','Saturday adventure','Samstagsabenteuer','cartoon_animation_studio','cartoon_fans',['cartoon_hero','cartoon_villain','animated_trickster','cartoon_inventor','cartoon_sidekick'],'A hand-painted universe where sight gags, invented scenery and impossible props come alive.','Eine handgemalte Welt, in der Gags, erfundene Kulissen und unmögliche Requisiten lebendig werden.','a bright hand-painted cartoon valley','a painted animation cel with its background missing','cartoon'),
('commercial_city','Commercial City','Sponsor showcase','Werbeprogramm','commercial_studio','commercial_enthusiasts',['commercial_presenter','product_mascot','infomercial_host','game_show_host','comedy_performer'],'An absurd commercial paradise of smiling fictional mascots and impossible domestic products.','Ein absurdes Werbeparadies voller erfundener Maskottchen und unmöglicher Haushaltsprodukte.','a bright fictional kitchen set','a product mascot costume whose label is blank','commercial'),
('midnight_frequency','Midnight Frequency','Midnight feature','Mitternachtsfilm','horror_film_studio','horror_enthusiasts',['creature_performer','horror_protagonist','midnight_monster','spectral_performer','practical_effects_specialist'],'An atmospheric practical-effects showcase where the monsters are better prepared than the human cast.','Eine atmosphärische Monsterkulisse, in der die Monster besser vorbereitet sind als die menschliche Besetzung.','a painted gothic castle backdrop','an expressive handmade monster mask','horror'),
('action_boulevard','Action Boulevard','Action premiere','Actionpremiere','action_film_set','action_fans',['action_hero','stunt_performer','field_reporter','practical_effects_specialist','cartoon_hero'],'A neon city set with ambitious action sequences and ingenious fictional stunt performers.','Eine Neonstadtkulisse mit ambitionierten Actionszenen und erfinderischen Stuntfiguren.','a stylized neon alley soundstage','a collapsible theatrical prop','action'),
('sports_arena','Sports Arena','Sports special','Sportsendung','sports_studio','sports_audience',['sports_champion','fitness_instructor','weather_presenter','game_show_host','stunt_performer'],'A stadium where the crowd applauds championship performances nobody expected.','Ein Stadion, in dem das Publikum unerwartete Meisterleistungen beklatscht.','an indoor analog sports arena','an oversized rehearsal scoreboard','sports'),
('melodrama_county','Melodrama County','Daytime drama','Tagesdrama','production_office','comedy_audience',['talk_show_host','comedy_performer','horror_protagonist','investigative_journalist','infomercial_host'],'A soap-opera neighborhood where every missing teacup becomes a devastating secret.','Eine Seifenoper-Nachbarschaft, in der jede verschwundene Teetasse zum dramatischen Geheimnis wird.','a pastel suburban living-room set','a sentimental family photograph from a fictional script','drama'),
('science_laboratory','Science Laboratory','Curiosity hour','Forscherstunde','research_department','documentary_viewers',['television_scientist','documentary_presenter','broadcast_technician','cartoon_inventor','weather_presenter'],'A playful documentary workshop filled with safe fictional demonstrations and remarkable discoveries.','Eine verspielte Dokumentarwerkstatt mit sicheren erfundenen Vorführungen und erstaunlichen Entdeckungen.','a retro documentary laboratory set','a model of an invented satellite','science'),
('sunset_frontier','Sunset Frontier','Westward theatre','Western-Theater','action_film_set','action_fans',['action_hero','stunt_performer','field_reporter','horror_protagonist','comedy_performer'],'A painted western town with dramatic entrances, weathered costumes and unlikely friendships.','Eine gemalte Westernstadt mit dramatischen Auftritten, abgetragenen Kostümen und ungewöhnlichen Freundschaften.','a warm frontier street soundstage','a weathered painted wanted poster for an invented role','western'),
('music_district','Music District','Neon showcase','Neon-Musikshow','music_studio','late_night_viewers',['music_performer','fitness_instructor','talk_show_host','comedy_performer','broadcast_technician'],'A luminous music-video stage built entirely from fictional performers and imagined performances.','Eine leuchtende Musikvideobühne mit erfundenen Künstlern und imaginären Auftritten.','an analog neon performance stage','a blank cassette sleeve with neon geometry','music'),
('lost_channel','Lost Channel','Archive revival','Archiv-Wiederaufführung','vhs_archive','late_night_viewers',['investigative_journalist','documentary_presenter','spectral_performer','practical_effects_specialist','broadcast_technician'],'Forgotten sets and incomplete episodes become the stars of a surreal archival special.','Vergessene Kulissen und unvollständige Episoden werden zu Stars eines surrealen Archivspecials.','a lost miniature soundstage of conflicting formats','an anonymous pilot cassette with missing credits','archive'),
('static_void','Static Void','Test signal','Testsignal','signal_control_room','late_night_viewers',['signal_manipulator','static_weaver','broadcast_technician','cartoon_inventor','spectral_performer'],'An unstable void of abstract color bars and living transmission fragments, staged as an original fictional special.','Eine instabile Leere aus abstrakten Farbbalken und lebendigen Signalfragmenten als erfundenes Special.','a geometric test pattern landscape','a translucent impossible test-pattern panel','static'),
]
region_de=['Kanal Eins','Zeichentrickdimension','Werbestadt','Mitternachtsfrequenz','Actionboulevard','Sportarena','Melodrama-Bezirk','Wissenschaftslabor','Sonnenuntergangsgrenze','Musikviertel','Verlorener Kanal','Rauschleere']
resources=[
 ('film','Film stock','Filmmaterial'),('tape','Tape reels','Bandspulen'),('props','Stage props','Requisiten'),('energy','Studio energy','Studioenergie'),('signal','Signal reserve','Signalreserve'),('edits','Editing time','Schnittzeit')]
stages=[
 ('genre','Genre development','Genreentwicklung'),('casting','Casting','Besetzung'),('technical','Technical assignments','Technische Zuweisung'),('studio','Studio setup','Studioaufbau'),('preparation','Preparation','Vorbereitung'),('recording','Recording','Aufzeichnung'),('unexpected','Unexpected events','Unerwartete Ereignisse'),('broadcast','Airing','Ausstrahlung'),('evaluation','Evaluation','Auswertung')]
aud=[
 ('action_fans','Action Fans','Actionfans',['action_hero','stunt_performer','sports_champion'],['entertainment_value']),
 ('horror_enthusiasts','Horror Enthusiasts','Horrorbegeisterte',['creature_performer','midnight_monster','spectral_performer'],['genre_authenticity','originality']),
 ('cartoon_fans','Cartoon Fans','Cartoonfans',['cartoon_hero','cartoon_villain','animated_trickster','cartoon_inventor','cartoon_sidekick'],['originality','genre_authenticity']),
 ('documentary_viewers','Documentary Viewers','Dokumentarzuschauer',['news_anchor','television_scientist','documentary_presenter','investigative_journalist'],['technical_quality','genre_authenticity']),
 ('sports_audience','Sports Audience','Sportpublikum',['sports_champion','fitness_instructor','stunt_performer'],['entertainment_value','audience_appeal']),
 ('comedy_audience','Comedy Audience','Comedy-Publikum',['comedy_performer','talk_show_host','animated_trickster'],['originality','entertainment_value']),
 ('late_night_viewers','Late-Night Viewers','Nachtprogramm-Publikum',['music_performer','static_weaver','signal_manipulator','spectral_performer'],['signal_stability','originality']),
 ('commercial_enthusiasts','Commercial Enthusiasts','Werbefans',['commercial_presenter','product_mascot','infomercial_host','game_show_host'],['audience_appeal','entertainment_value'])]
slots=[
 ('morning','Morning Broadcast','Morgensendung',['channel_one','science_laboratory']),
 ('daytime','Daytime Programming','Tagesprogramm',['commercial_city','melodrama_county','sports_arena']),
 ('afternoon','Afternoon Cartoons','Nachmittags-Cartoons',['cartoon_dimension','commercial_city']),
 ('evening','Evening News','Abendnachrichten',['channel_one','sports_arena','science_laboratory']),
 ('prime','Prime Time','Hauptsendezeit',['action_boulevard','sunset_frontier','music_district']),
 ('late','Late-Night Programming','Spätprogramm',['music_district','lost_channel','melodrama_county']),
 ('midnight','Midnight Horror','Mitternachtshorror',['midnight_frequency','lost_channel']),
 ('overnight','Overnight Test Signal','Nächtliches Testsignal',['static_void','lost_channel'])]
prefixes=['Moonlit','Pocket-Sized','The Bright','The Last','The Impossible','The Hidden','The Small','Neon','Cardboard','Paper','The Friendly','The Forgotten','The Amazing','The Unscheduled','The Unfinished','Velvet','Polka-Dot','Silver-Toned','The Curious','The Curious Case of','The Midnight','The Unlikely','The Starry','The Painted']
suffixes=['Signal','Hour','Weekend','Story','Window','Workshop','Broadcast','Adventure','Notebook','Rehearsal','Spotlight','Intermission','Invitation','Episode','Performance','Festival','Parade','Mystery','Showcase','Chronicle','Premiere','Channel','Riddle','Studio']
genres=[dict(id=r[0],name=tr(r[2],r[3]),label=r[2],preferred_classes=r[6],studios=list(dict.fromkeys([r[4],'production_office'])),audience=r[5]) for r in R]
prod=dict(enabled=True,genres=genres,slots=[{'id':i,'name':tr(n,d),'preferred_genres':g} for i,n,d,g in slots],audiences=[{'id':i,'name':tr(n,d),'preferred_classes':c,'preferred_metrics':m} for i,n,d,c,m in aud],technical_classes=['broadcast_technician','signal_manipulator','television_scientist','static_weaver','cartoon_inventor','practical_effects_specialist'],titles={'prefixes':prefixes,'suffixes':suffixes},years=[1975,1989],archive_unlocks={'lost_channel':['cartoon_dimension','commercial_city','midnight_frequency'],'static_void':['science_laboratory','music_district']})
prod['archive_categories']={
 'channel_one':['aircheck','interview','archive_footage','documentary'],
 'cartoon_dimension':['pilot_episode','lost_episode','vhs_cassette','special_production'],
 'commercial_city':['commercial','commercial','aircheck','special_production'],
 'midnight_frequency':['lost_episode','vhs_cassette','pilot_episode','special_production'],
 'action_boulevard':['pilot_episode','vhs_cassette','special_production','archive_footage'],
 'sports_arena':['aircheck','archive_footage','interview'],
 'melodrama_county':['lost_episode','pilot_episode','vhs_cassette','aircheck'],
 'science_laboratory':['documentary','documentary','archive_footage','test_pattern','interview'],
 'sunset_frontier':['vhs_cassette','archive_footage','lost_episode'],
 'music_district':['special_production','aircheck','interview','vhs_cassette'],
 'lost_channel':['lost_episode','lost_episode','pilot_episode','archive_footage','vhs_cassette'],
 'static_void':['test_pattern','test_pattern','aircheck','lost_episode']}
write('broadcast_production',prod)
jj=dict(enabled=True,resources=[{'id':i,'name':tr(n,d),'max':10} for i,n,d in resources],stages=[{'id':i,'name':tr(n,d)} for i,n,d in stages],regions=[],events=[],base_capacity=27,per_member_capacity=2,max_team=5,max_active=3,max_presets=20,max_history=500)
# Authored stage beats, resource costs and unique regional scenery. All are abstract fictional choices.
beats=[
 ('Format meeting','Formatbesprechung','Choose a clear premise for the upcoming show.','Wähle ein klares Konzept für die nächste Sendung.','Pitch the unusual format','Das ungewöhnliche Format vorschlagen','explain the experimental idea to the team','edits',2,'genre'),
 ('Casting callbacks','Casting-Rückrufe','The performers offer radically different interpretations of the same role.','Die Darsteller bieten völlig unterschiedliche Interpretationen derselben Rolle an.','Try an ensemble audition','Ein Ensemble-Vorsprechen versuchen','build a distinctive, cooperative ensemble','props',1,'genre'),
 ('Crew briefing','Crewbesprechung','The control room requests a technical run-through before production.','Der Kontrollraum verlangt vor der Produktion eine technische Probe.','Test the production signal','Das Produktionssignal testen','verify the fictional signal in a controlled rehearsal','signal',2,'tech'),
 ('Set construction','Kulissenaufbau','The studio needs the look and feeling of the chosen programme.','Das Studio benötigt das Aussehen und Gefühl des gewählten Programms.','Build an expressive set','Eine ausdrucksstarke Kulisse bauen','use the available props for a coherent period set','props',2,'genre'),
 ('Dress rehearsal','Generalprobe','Several timing cues are missing from the original rehearsal sheet.','Mehrere Hinweise fehlen auf dem ursprünglichen Probenblatt.','Rehearse the transition','Den Übergang proben','arrange a coordinated timing rehearsal','edits',2,'genre'),
 ('Recording session','Aufzeichnung','A surprisingly moving performance is about to be recorded.','Eine überraschend bewegende Aufführung steht vor der Aufzeichnung.','Capture the distinctive scene','Die unverwechselbare Szene aufnehmen','preserve a memorable original performance','tape',3,'genre'),
 ('Unscheduled incident','Ungeplantes Ereignis','An inexplicable interruption threatens to become the highlight of the show.','Eine unerklärliche Unterbrechung droht zum Höhepunkt der Sendung zu werden.','Turn the interruption into a feature','Die Unterbrechung zum Höhepunkt machen','transform the interruption into a scripted scene','energy',2,'tech'),
 ('Broadcast window','Sendezeit','The programme is ready to air inside the fictional television universe.','Das Programm ist bereit für seine Ausstrahlung im fiktiven Fernsehuniversum.','Deliver a polished broadcast','Eine gelungene Sendung ausstrahlen','bring the planned programme to a satisfying conclusion','signal',2,'tech'),
 ('Review panel','Rezensionsrunde','Audience members gather to discuss the original show and its oddest moments.','Das Publikum bespricht die eigene Sendung und ihre seltsamsten Momente.','Review the archival cut','Die Archivfassung bewerten','complete the production record and catalogue the unique footage','film',1,'genre'),
 ]
for ri,r in enumerate(R):
    id,name,_,_,_,_,cl,descr,descde,setpiece,prop,kind=r
    unlock=[] if ri<10 else (['channel_one'] if ri==10 else ['lost_channel'])
    jj['regions'].append(dict(id=id,name=tr(name,region_de[ri]),description=tr(descr,descde),scene=id,x=12+(ri%4)*25,y=18+(ri//4)*29,environment='studio',conditions=[tr('Original fictional television','Erfundene Originalsendung'),tr('Analogue signal','Analoges Signal')],unlock=unlock,target=19 if ri<10 else 20,reward={'promotion':25+ri*2,'training':36+ri*3,'xp':45+ri*3},recommended={'film':4,'tape':4,'props':5,'energy':4,'signal':5,'edits':5},adaptation_traits=['broadcast_trait_method_actor','broadcast_trait_signal_resistant'],adaptation_species=[]))
    for si,(sid,*_) in enumerate(stages):
        title,de,description,descriptionde,action,actionde,verb,costkey,cost,group=beats[si]
        classes=prod['technical_classes'] if group=='tech' else cl
        context=[
         f'The concept revolves around {prop}.',
         f'The opening performance takes place on {setpiece}.',
         f'The fictional signal must preserve the characteristic appearance of {setpiece}.',
         f'The art director selects {prop} as its centerpiece.',
         f'The cast rehearses around {prop}.',
         f'A carefully planned camera frame reveals {setpiece}.',
         f'Unexpectedly, {prop} appears in the wrong shot.',
         f'The signature broadcast image shows {setpiece}.',
         f'The panel debates the unusual importance of {prop}.'][si]
        text=description+' '+context
        tr(text,descriptionde+' '+tr(name,region_de[ri])+'.')
        ev=dict(id=id+'_'+sid,name=tr(name+' — '+title,region_de[ri]+' — '+de),description=text,stage=sid,regions=[id],weight=10,choices=[])
        disc={'kind':'character_achievement' if si in (1,5,7) else 'phenomenon' if si in (6,) else 'inscription_deciphered' if si==8 else 'region_discovered','label':tr(name+' — '+title+' recorded',region_de[ri]+' — '+de+' dokumentiert')}
        adapted=['broadcast_trait_technical_talent','broadcast_trait_signal_resistant','broadcast_trait_steady_camera'] if group=='tech' else ['broadcast_trait_born_entertainer','broadcast_trait_method_actor','broadcast_trait_improvisational_flair']
        ev['choices']=[
         dict(id='showcase_'+sid,name=tr(action,actionde),description=tr('Use production resources to '+verb+'.','Nutze Produktionsmittel für diese ausgearbeitete Szene.'),cost={costkey:cost},chance=75 if si!=6 else 66,classes=classes,traits=adapted,success={'progress':4,'insight':2,'fatigue':0,'discovery':disc},failure={'progress':1,'insight':1,'fatigue':1}),
         dict(id='specialist_'+sid,name=tr('Specialist contribution','Fachbeitrag'),description=tr('Invite a genre or technical specialist to improve the segment.','Lade einen Genre- oder Technikexperten ein, diesen Abschnitt zu verbessern.'),cost={},chance=78,requires_classes=classes,classes=classes,traits=adapted,success={'progress':3,'insight':3,'fatigue':0,'discovery':disc},failure={'progress':1,'fatigue':1}),
         dict(id='improvise_'+sid,name=tr('Improvise a modest scene','Eine bescheidene Szene improvisieren'),description=tr('Accept modest immediate progress while preserving supplies.','Akzeptiere geringere Fortschritte und schone Vorräte.'),cost={},chance=82,classes=cl,success={'progress':3,'insight':1,'fatigue':1},failure={'progress':1,'fatigue':2}),
         dict(id='safe_'+sid,name=tr('Keep the programme simple','Das Programm einfach halten'),description=tr('Use a reliable basic scene without extra resources.','Nutze eine zuverlässige einfache Szene ohne zusätzliche Mittel.'),cost={},chance=100,safe=True,success={'progress':2,'insight':1,'fatigue':-1},failure={})
        ]
        jj['events'].append(ev)
write('expedition_journeys',jj)
# Fictional archive, reusable museum records. Unique show titles and categories;
# research never destroys a recording, preserving identity and image state.
departments=[
 ('episodes','Episode Library','Episodenbibliothek'),('production_material','Production Archive','Produktionsarchiv'),('commercial_records','Commercial Records','Werbearchiv'),('documentary_records','Documentary Records','Dokumentararchiv'),('lost_signals','Lost Signals','Verlorene Signale')]
categories=[
 ('vhs_cassette','VHS Cassette','VHS-Kassette','episodes','boxed analog video cassette with a unique original illustrated sleeve'),
 ('lost_episode','Lost Episode','Verlorene Episode','episodes','damaged boxed recording with a fictional title design and abstract vintage illustration'),
 ('pilot_episode','Pilot Episode','Pilotfolge','episodes','rare test screening cassette in a bold original sleeve'),
 ('archive_footage','Archive Footage','Archivaufnahme','production_material','weathered reels in a distinctive illustrated preservation case'),
 ('commercial','Commercial','Werbespot','commercial_records','bright original fictitious product demonstration cassette sleeve'),
 ('documentary','Television Documentary','Fernsehdokumentation','documentary_records','archival documentary tape case with an original period illustrated cover'),
 ('aircheck','Broadcast Recording','Sendemitschnitt','production_material','analog recording tape and illustrated off-air sleeve'),
 ('test_pattern','Test Pattern','Testbild','lost_signals','original geometric color-bar archive recording in a distinctive case'),
 ('interview','Interview','Interview','documentary_records','original talk show head silhouette cover and historical recording case'),
 ('special_production','Special Production','Sonderproduktion','episodes','distinctive anniversary programme tape case with painted imagery')]
museum=dict(enabled=True,departments=[dict(id=i,name=tr(n,d)) for i,n,d in departments],categories=[dict(id=i,name=tr(n,d),department=dep,materials=['analog tape','magnetic cassette','archival recording'],visual=visual) for i,n,d,dep,visual in categories],regions=[r[0] for r in R],conditions=[tr(a,b) for a,b in [('Unplayable','Nicht abspielbar'),('Heavily Degraded','Stark beschädigt'),('Damaged','Beschädigt'),('Watchable','Abspielbar'),('Well Preserved','Gut erhalten'),('Pristine','Makellos')]],epithets=suffixes,adjectives=prefixes,properties=[dict(id='historical',name=tr('Original recording','Originalaufnahme'),mods={},drawback=''),dict(id='linked_discovery',name=tr('Lost programme clue','Hinweis auf eine verschollene Sendung'),mods={},drawback=''),dict(id='signal_echo',name=tr('Signal echo','Signalecho'),mods={'precision':.025},drawback=''),dict(id='studio_memento',name=tr('Studio memento','Studio-Andenken'),mods={'initiative':.02},drawback=''),dict(id='continuity_record',name=tr('Continuity record','Kontinuitätsaufnahme'),mods={'defense':.025},drawback='')],research_cost={'tape_reels':1,'archive_tokens':1},restore_cost={'tape_reels':2,'film_stock':1},upgrade_cost={'production_materials':2,'archive_tokens':2},specialists=['broadcast_technician','documentary_presenter','investigative_journalist','signal_manipulator'],symbols=['◯','▢','△','◇','✦','☰','≋','⊕'],max_artifacts=1000)
write('discovery_museum',museum)
# These string keys are consumed by existing locale dictionaries.
for a,b in [
 ('Television Productions','Fernsehproduktionen'),('VHS Archive','VHS-Archiv'),('Production Journal','Produktionschronik'),('Programme plan','Programmplan'),('Studio','Studio'),('Programme slot','Sendeplatz'),('Technical crew','Technische Mitarbeiter'),('Performers','Darsteller'),('Start production','Produktion starten'),('Resume production','Produktion fortsetzen'),('Production completed','Produktion abgeschlossen'),('Audience Appeal','Publikumswirkung'),('Technical Quality','Technische Qualität'),('Genre Authenticity','Genreauthentizität'),('Entertainment Value','Unterhaltungswert'),('Originality','Originalität'),('Signal Stability','Signalstabilität'),('Fictional broadcast slots never depend on the real clock.','Fiktive Sendeplätze hängen nie von der realen Uhrzeit ab.'),('Save production preset','Produktionsvorlage speichern'),('No production scheduled','Keine Produktion geplant'),('Build studio first','Zuerst das Studio bauen'),('Archive recording','Archivaufnahme'),('Unidentified recording','Nicht identifizierte Aufnahme'),('Production year','Produktionsjahr'),('Recovered programme','Wiedergefundenes Programm'),('Music or video is never produced.','Es wird niemals tatsächlich Musik oder Video produziert.'),('Complete productions to recover original fictional recordings.','Schließe Produktionen ab, um originale fiktive Aufnahmen zu finden.'),('Choose one or more cast members; mark technical crew separately.','Wähle einen oder mehrere Darsteller; kennzeichne technische Mitarbeiter separat.'),('Programme rating','Programmwertung'),('Return to programme plan','Zurück zum Programmplan'),('Production materials','Produktionsmittel'),('Production objectives','Produktionsziele'),('Audience profile','Publikumsprofil'),('Make a selection','Treffe eine Auswahl'),('Live production','Laufende Produktion'),('Production history','Produktionsgeschichte'),('Production archive','Produktionsarchiv'),('Activate programme preset','Programmvorlage aktivieren'),('Complete prerequisite productions first','Schließe zuerst vorausgesetzte Produktionen ab'),('No progression rewards. The archive is preserved.','Keine Fortschrittsbelohnung. Das Archiv bleibt erhalten.'),('An unexpected cult classic.','Ein unerwarteter Kultklassiker.'),('Viewers request another episode.','Die Zuschauer wünschen eine weitere Folge.'),('A charming production, with a few technical difficulties.','Eine charmante Produktion mit einigen technischen Schwierigkeiten.'),('The test signal was more entertaining.','Das Testsignal war unterhaltsamer.')]:
 tr(a,b)
(ROOT/'scripts'/'broadcast-production-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print(len(jj['events']),'events,',len(jj['regions']),'genres;',len(categories),'VHS categories')

if (ROOT/'scripts'/'localize_broadcast_productions.py').exists():
    import runpy
    runpy.run_path(str(ROOT/'scripts'/'localize_broadcast_productions.py'))
