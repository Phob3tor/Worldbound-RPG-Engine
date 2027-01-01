"""Original 1960s/1970s alternate-world espionage RPG content; abstract rules only."""
from pathlib import Path
import copy,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'modules/midnight-society'; C=P/'content'
FR=ROOT/'modules/dead-mans-frontier/content'
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
def read(n):return json.loads((C/(n+'.json')).read_text())
def wr(n,d):(C/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def base(n):return json.loads((FR/(n+'.json')).read_text())
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
langs=['en','de','fr','es','it']
loc={l:{} for l in langs}
def tr(row):
 for l,x in zip(langs,row):loc[l][row[0]]=x
 return row[0]
# Regions are intentionally invented; encounters never model actual infiltration.
REGIONS=[
('port_azure','Port Azure','Hafen Azure','Port Azure','Puerto Azure','Porto Azure','A Mediterranean shoreline with pastel facades, vintage ferries and a busy arts festival. Its merchants disagree about the Directorate’s financial promises.','#4c8b96'),
('vesper_heights','Vesper Heights','Vesper Heights','Hauteurs de Vesper','Alturas Vesper','Alture di Vesper','An alpine resort with wood-panelled lounges, shuttered chalets and snowy terraces. Its staff host visitors from many organisations.','#7995a6'),
('meridian_city','Meridian City','Meridian City','Cité Méridienne','Ciudad Meridian','Città Meridian','An international capital with anonymous glass offices, monumental plazas and cafes filled with political debate.','#8f9b9e'),
('hotel_nocturne','Hotel Nocturne','Hotel Nocturne','Hôtel Nocturne','Hotel Nocturno','Hotel Notturno','A luxurious hotel of velvet drapery, brass fittings, warm lamps and attentive concierges. A misplaced guestbook provides a narrative clue.','#98785e'),
('ivory_casino','The Ivory Casino','Das Elfenbein-Casino','Le Casino d’ivoire','El Casino de Marfil','Il Casinò d’avorio','An elegant fictional club with ivory-coloured decor, patterned carpet and velvet curtains. Meetings of patrons are represented as bounded social challenges, not wagering.','#ab9172'),
('blackwater_embassy','Blackwater Embassy','Botschaft Blackwater','Ambassade Blackwater','Embajada Blackwater','Ambasciata Blackwater','A diplomatic complex with formal gardens, conference rooms and an impressive reception hall; cooperation is contested but possible.','#657b83'),
('helix_island','Helix Island','Insel Helix','Île Helix','Isla Helix','Isola Helix','An isolated research island with mid-century laboratories and bright terraces; researchers insist that their fictional prototypes belong under civilian oversight.','#65948c'),
('continental_express','The Continental Express','Der Continental Express','Le Continental Express','El Continental Express','Il Continental Express','A fictional luxury train with polished wood, art-deco restaurant cars and snowy landscapes framed by compartment windows.','#99825f'),
('ashford_manor','Ashford Manor','Anwesen Ashford','Domaine Ashford','Mansión Ashford','Tenuta Ashford','A stately country estate whose owner collects unusual inventions, artworks and provocative guests.','#8d7866'),
('silver_coast','Silver Coast','Silberküste','Côte d’argent','Costa Plateada','Costa d’argento','A sunny coast of villas, vintage sports cars, sailboats and coastal cafes where travellers compare stories.','#a2b998'),
('glass_pavilion','The Glass Pavilion','Der Glaspavillon','Le Pavillon de verre','El Pabellón de Cristal','Il Padiglione di vetro','A modernist art gallery whose public exhibitions conceal a contentious abstract provenance dispute.','#a4a9af'),
('white_summit','White Summit','Weißer Gipfel','Sommet blanc','Cumbre Blanca','Vetta Bianca','A snowy research enclave, with a warm common room set against pale mountains and vintage meteorological displays.','#879bab'),
('copper_district','The Copper District','Das Kupferviertel','Le Quartier de cuivre','El Distrito del Cobre','Il Quartiere del rame','A brick industrial neighbourhood with elevated rail lines and empty assembly floors, where records of an interrupted project are argued over.','#a38168'),
('blue_horizon','Blue Horizon','Blauer Horizont','Horizon bleu','Horizonte Azul','Orizzonte Blu','A fictional ocean liner with bright promenade decks, an elegant dining room and lounges filled with guests of competing organisations.','#6591a6'),
('observatory_seven','Observatory Seven','Observatorium Sieben','Observatoire Sept','Observatorio Siete','Osservatorio Sette','A remote observatory surrounded by mountain silhouettes; an unpublished fictional finding is the subject of arbitration.','#7b7896'),
('midnight_headquarters','Midnight Headquarters','Mitternachts-Hauptquartier','Quartier général de Minuit','Cuartel general de Medianoche','Quartier generale di Mezzanotte','A severe modernist headquarters with dramatic windows and a neutral conference atrium, where the Directorate’s competing ideals finally meet.','#645d83'),
('alpine_compound','The Alpine Compound','Der Alpenkomplex','Le Complexe alpin','El Complejo alpino','Il Complesso alpino','A fictional secluded mountain compound where a delegation disputes the use of an old research contract.','#8a9cab'),
('silent_observatory','The Silent Observatory','Das stille Observatorium','L’Observatoire silencieux','El Observatorio silencioso','L’Osservatorio silenzioso','The observatory’s closed presentation hall contains competing fictional charts and a demanding host.','#7f829a'),
('missing_archive','The Missing Archive','Das verschwundene Archiv','Les Archives disparues','El Archivo desaparecido','L’Archivio scomparso','An elegant municipal archive where abstract catalogue tokens have gone missing from the public record.','#998774'),
('island_laboratory','The Island Laboratory','Das Insellabor','Le Laboratoire insulaire','El Laboratorio isleño','Il Laboratorio insulare','A stylised retro science pavilion hosting a disputed demonstration of purely fictional technology.','#78a79e'),
('midnight_auction','The Midnight Auction','Die Mitternachtsauktion','La Vente de minuit','La Subasta de medianoche','L’Asta di mezzanotte','A charity-auction lounge in which three patrons disagree about ownership of a fictional artefact. Transactions are story only.','#ab826c'),
('last_train','The Last Train','Der letzte Zug','Le Dernier train','El Último tren','L’Ultimo treno','The final scheduled luxury train departs an old station, bringing rival delegations into one compartment.','#8d8064'),
('embassy_incident','The Embassy Incident','Der Botschaftsvorfall','L’Incident de l’ambassade','El Incidente de la embajada','L’Incidente dell’ambasciata','A formal reception descends into a dispute about an unusual invitation; participants can reach agreement through abstract Influence.','#7898a2'),
('glass_vault','The Glass Vault','Das Glasgewölbe','La Chambre de verre','La Cámara de Cristal','La Camera di vetro','A public exhibition hall with a glass display enclosure whose contents demand a fictional chain-of-provenance ruling.','#a6b0ae')]
REG={r[0]:dict(id=r[0],name=tr(r[1:6]),description=r[6],color=r[7]) for r in REGIONS}
# Each mission has an original plot beat and a specific optional abstract objective.
CHAPTERS=[
('meridian_briefing','The Meridian Briefing','Die Meridian-Besprechung','Le Briefing Méridien','La Sesión Meridian','Il Briefing Meridian','A Meridian Bureau request to understand a disputed scientific exchange leads the team to a mysterious series of common signatures.',[
('An Invitation at Noon','Eine Einladung am Mittag','Une invitation à midi','Una invitación al mediodía','Un invito a mezzogiorno','meridian_city','Evelyn Sterling asks the team to attend a training assessment before seeing a sealed ledger.','team'),
('The Unfinished Ledger','Das unvollständige Register','Le registre inachevé','El registro inacabado','Il registro incompiuto','hotel_nocturne','A concerned hotel archivist offers a copy of the fictional ledger if the team can explain its conflicting entries.','intel_at_least'),
('The Guest Who Waited','Der wartende Gast','Le client qui attendait','El huésped que esperaba','L’ospite in attesa','hotel_nocturne','A nervous guest is willing to discuss the signature, but only if their designated representative remains active throughout the trial.','protect'),
('A Matter of Confidence','Eine Frage des Vertrauens','Une question de confiance','Una cuestión de confianza','Una questione di fiducia','meridian_city','A skeptical analyst invites a one-to-one professional assessment before sharing an abstract clue.','duel'),
('The Midnight Signature','Die Mitternachtsunterschrift','La signature de minuit','La firma de medianoche','La firma di mezzanotte','meridian_city','A Meridian officer reveals that the same invented symbol appears in several competing organisations. Complete their formal challenge.','leader_defeated')]),
('ivory_whispers','Whispers at the Ivory Casino','Geflüster im Elfenbein-Casino','Murmures au Casino d’ivoire','Susurros en el Casino de Marfil','Sussurri al Casinò d’avorio','A disputed art sponsorship draws the team into a gathering of independent patrons and contacts.',[
('The Ivory Reception','Der Elfenbein-Empfang','La réception d’ivoire','La recepción de marfil','Il ricevimento d’avorio','ivory_casino','The host offers a fictional reception challenge to distinguish interested guests without assuming anyone’s motives.','influence_at_least'),
('A Portrait With No Patron','Ein Porträt ohne Mäzen','Un portrait sans mécène','Un retrato sin mecenas','Un ritratto senza mecenate','glass_pavilion','An art specialist notices two abstract catalogue entries that describe one portrait differently. Connect the records.','link_information'),
('A Quiet Table','Ein ruhiger Tisch','Une table tranquille','Una mesa tranquila','Un tavolo tranquillo','ivory_casino','An independent correspondent proposes a low-attention trial so both parties can talk in peace.','exposure_at_most'),
('The Collector’s Request','Die Bitte des Sammlers','La demande du collectionneur','La petición del coleccionista','La richiesta del collezionista','ashford_manor','A collector, uncertain about a previous investment, asks to discuss responsibility for the fictional acquisition.','negotiation'),
('The Velvet Ledger','Das Samtregister','Le registre de velours','El registro de terciopelo','Il registro di velluto','midnight_auction','A Velvet Circle patron offers the first piece of evidence in exchange for an abstract arbitration challenge. The sponsor was a research consortium.','secure_item')]),
('continental_express','The Continental Express','Der Continental Express','Le Continental Express','El Continental Express','Il Continental Express','The research consortium funded meetings aboard a luxury train. Several passengers remember the same trip in conflicting ways.',[
('Departure from Meridian','Abfahrt aus Meridian','Départ de Méridien','Salida de Meridian','Partenza da Meridian','continental_express','The party boards an invented international journey; two old associates disagree on the itinerary.','team'),
('The Unnumbered Reservation','Die unnummerierte Reservierung','La réservation sans numéro','La reserva sin número','La prenotazione senza numero','continental_express','A reservations clerk offers a fictitious itinerary token as part of a bounded information challenge.','reveal_information'),
('The Dining-Car Agreement','Die Vereinbarung im Speisewagen','L’accord du wagon-restaurant','El acuerdo del coche comedor','L’accordo del vagone ristorante','continental_express','A former diplomat proposes a meeting where rivals can reach an agreement without combat.','negotiation'),
('The Alpine Transfer','Der alpine Umstieg','La correspondance alpine','El transbordo alpino','Il cambio alpino','vesper_heights','Weather delays a scheduled connection. Preserve the designated companion while the party completes a short fictional trial.','survive'),
('The Last Passenger','Der letzte Fahrgast','Le dernier voyageur','El último pasajero','L’ultimo passeggero','last_train','A passenger disputes the purpose of the consortium’s payment. The party challenges their account before arriving in Port Azure.','leader_defeated')]),
('secrets_port_azure','Secrets in Port Azure','Geheimnisse in Port Azure','Secrets à Port Azure','Secretos en Puerto Azure','Segreti a Porto Azure','The harbour delegation claims the funding protected local research. The Grey Network raises doubts about its ownership.',[
('A Letter on the Promenade','Ein Brief an der Promenade','Une lettre sur la promenade','Una carta en el paseo marítimo','Una lettera sul lungomare','port_azure','A newspaper editor presents two incompatible fictional statements from the consortium. Gather abstract Intel to reconcile them.','intel_at_least'),
('The Silver Coast Meeting','Das Treffen an der Silberküste','La rencontre sur la Côte d’argent','La reunión en la Costa Plateada','L’incontro sulla Costa d’argento','silver_coast','The team attends a touring exhibition. A guest offers a conditional statement if the conversation remains calm.','assessment'),
('A Question of Attribution','Eine Frage der Zuschreibung','Une question d’attribution','Una cuestión de atribución','Una questione di attribuzione','glass_pavilion','An art historian asks two parties to confirm a disputed catalogue item.','secure_item'),
('The Copper Correspondent','Der Korrespondent aus dem Kupferviertel','Le correspondant du Cuivre','El corresponsal del Cobre','Il corrispondente del Rame','copper_district','A local correspondent is willing to accompany the team while they compare fictional records; keep them represented in the bounded encounter.','protect'),
('The Archive Dispute','Der Archivstreit','Le litige des archives','La disputa del archivo','La disputa dell’archivio','missing_archive','The missing records identify Helix as a beneficiary, but also name a rival donor. The archive custodian wants a fair ruling.','neutralize_effects')]),
('helix_protocol','The Helix Protocol','Das Helix-Protokoll','Le Protocole Helix','El Protocolo Helix','Il Protocollo Helix','Researchers explain that the Directorate’s interest concerns oversight of a purely fictional scientific demonstration.',[
('A Scientific Reception','Ein wissenschaftlicher Empfang','Une réception scientifique','Una recepción científica','Un ricevimento scientifico','helix_island','A research host invites the party to attend a public demonstration in a bounded support-oriented encounter.','team'),
('The Prototype of Tomorrow','Der Prototyp von morgen','Le prototype de demain','El prototipo del mañana','Il prototipo di domani','island_laboratory','The fictional device is represented only by a puzzle score. Complete a technical abstract goal with engineering or information abilities.','solve_technical'),
('Two Research Notes','Zwei Forschungsnotizen','Deux notes de recherche','Dos notas de investigación','Due note di ricerca','helix_island','Two researchers disagree over which document demonstrates the intended oversight. Connect abstract information tokens.','link_information'),
('The Oversight Committee','Der Aufsichtsausschuss','Le comité de surveillance','El comité de supervisión','Il comitato di vigilanza','white_summit','A scientific adviser wants guarantees that findings will not become a private monopoly. Reach a fictional agreement.','negotiation'),
('The Helix Arbitration','Die Helix-Schlichtung','L’arbitrage Helix','El arbitraje Helix','L’arbitrato Helix','island_laboratory','The research director presents an oversight proposal. A difficult challenge establishes whether the dossier can be reviewed openly.','influence_at_least')]),
('diplomatic_incident','A Diplomatic Incident','Ein diplomatischer Vorfall','Un Incident diplomatique','Un incidente diplomático','Un incidente diplomatico','A public disagreement between Glass Embassy and the Iron Secretariat threatens the negotiations.',[
('The Unusual Invitation','Die ungewöhnliche Einladung','L’invitation inhabituelle','La invitación inusual','L’invito insolito','blackwater_embassy','The team receives two incompatible invitations. The host asks for Influence rather than force.','influence_at_least'),
('The Other Statement','Die andere Erklärung','L’autre déclaration','La otra declaración','L’altra dichiarazione','blackwater_embassy','Compare statements to uncover predefined differences, without treating any party’s attitude as innate.','intel_at_least'),
('An Evening at Sea','Ein Abend auf See','Une soirée en mer','Una velada en el mar','Una serata in mare','blue_horizon','A reception aboard the liner lets the rival delegations cool their disagreement. Complete a low-Exposure assessment.','exposure_at_most'),
('Two Chairs at the Table','Zwei Stühle am Tisch','Deux chaises à la table','Dos sillas en la mesa','Due sedie al tavolo','embassy_incident','One representative of each organisation is ready to deliberate. Reach the required consensus through abstract Influence.','negotiation'),
('A Provisional Accord','Eine vorläufige Einigung','Un accord provisoire','Un acuerdo provisional','Un accordo provvisorio','blackwater_embassy','The Secretariat consents to an independent review of the Directorate’s contracts if its representative sees the party honour the agreed terms.','assessment')]),
('velvet_invitation','The Velvet Invitation','Die samtene Einladung','L’Invitation de velours','La Invitación de terciopelo','L’Invito di velluto','An invitation from the Velvet Circle reveals the commercial incentives behind competing allegiances.',[
('The Manor’s Guests','Die Gäste des Anwesens','Les invités du domaine','Los invitados de la mansión','Gli ospiti della tenuta','ashford_manor','Several patrons discuss the fictional research programme. The team must respond to its host’s ceremonial trial.','team'),
('A Catalogue in Glass','Ein Katalog aus Glas','Un catalogue de verre','Un catálogo de cristal','Un catalogo di vetro','glass_pavilion','A collector provides contradictory abstract paperwork for the public exhibit. Confirm the item’s identity in the game.','secure_item'),
('A Promise in Velvet','Ein Versprechen in Samt','Une promesse de velours','Una promesa de terciopelo','Una promessa di velluto','midnight_auction','A patron promises a public statement, if the team can articulate a mutually acceptable course.','negotiation'),
('The Public Testimony','Die öffentliche Aussage','Le témoignage public','El testimonio público','La testimonianza pubblica','hotel_nocturne','A friendly witness will attend the next meeting; ensure the party can keep their representative active.','protect'),
('The Glass Vault Decision','Die Entscheidung im Glasgewölbe','La décision de la chambre de verre','La decisión de la cámara de cristal','La decisione della camera di vetro','glass_vault','The final catalogue record shows that some signatures were presented without consent. Its custodian demands an abstract re-evaluation.','precision_control')]),
('white_summit_shadows','Shadows over White Summit','Schatten über dem Weißen Gipfel','Ombres sur le Sommet blanc','Sombras sobre la Cumbre Blanca','Ombre sulla Vetta Bianca','A winter research meeting reveals disagreements about the Directorate’s original programme and its later management.',[
('An Alpine Arrival','Eine Ankunft in den Alpen','Une arrivée alpine','Una llegada alpina','Un arrivo alpino','white_summit','Travel arrangements change because of the weather. Take part in an abstract team trial while the delegates regroup.','survive'),
('A Disputed Finding','Ein umstrittenes Ergebnis','Une découverte contestée','Un hallazgo disputado','Una scoperta contestata','observatory_seven','A scientist gives the group two defined findings to compare, strengthening the party’s information advantage.','reveal_information'),
('The Mountain Conference','Die Bergkonferenz','La conférence de montagne','La conferencia de montaña','La conferenza di montagna','alpine_compound','The Directorate’s retired project manager offers a conversation about the ownership of fictional results.','negotiation'),
('A Different Prediction','Eine andere Vorhersage','Une prédiction différente','Una predicción diferente','Una previsione diversa','silent_observatory','Complete a technical score to establish that two contradictory fictional charts can both have limited value.','solve_technical'),
('The White Summit Report','Der Bericht vom Weißen Gipfel','Le rapport du Sommet blanc','El informe de la Cumbre Blanca','Il rapporto della Vetta Bianca','white_summit','The retired project manager admits the Directorate used a single financial claim to encourage several rival investors. The team completes a final trial.','leader_defeated')]),
('directorate_revealed','The Directorate Revealed','Das Direktorat enthüllt','Le Directoire révélé','El Directorio revelado','Il Direttorato rivelato','The organisations discover that a central board has hidden disagreements behind a single brand; its members are not of one mind.',[
('The Industrial Record','Das Industrieregister','Le registre industriel','El registro industrial','Il registro industriale','copper_district','An industrial manager presents an invented allocation chart from the board. Link information rather than assume guilt.','link_information'),
('The Conflicting Assurances','Die widersprüchlichen Zusicherungen','Les garanties contradictoires','Las garantías contradictorias','Le rassicurazioni contraddittorie','meridian_city','Two agents offer conflicting accounts of the same assurance. Test the predefined claims through abstract Intel.','intel_at_least'),
('A Rival’s Request','Die Bitte eines Rivalen','La demande d’un rival','La petición de un rival','La richiesta di un rivale','ashford_manor','An independent rival asks for a one-to-one assessment before publicly changing their position.','duel'),
('The Liner’s Last Reception','Der letzte Empfang an Bord','La dernière réception à bord','La última recepción a bordo','L’ultimo ricevimento a bordo','blue_horizon','The delegates meet on neutral fictional territory; keep the representative safe during their defined trial.','protect'),
('The Board’s Conditions','Die Bedingungen des Vorstands','Les conditions du conseil','Las condiciones del consejo','Le condizioni del consiglio','midnight_headquarters','The board offers a structured negotiation before its public review. No permanent team loss or loyalty penalty is tied to the result.','negotiation')]),
('midnight_never_ends','Midnight Never Ends','Mitternacht endet nie','Minuit ne finit jamais','La medianoche nunca termina','Mezzanotte non finisce mai','Several Directorate representatives prepare an independent review. The party’s network can demonstrate that cooperation need not be unconditional.',[
('The Independent Review','Die unabhängige Prüfung','L’examen indépendant','La revisión independiente','La revisione indipendente','meridian_city','The Glass Embassy proposes a documented review. The team gathers enough abstract Intel to present the alternative proposals.','intel_at_least'),
('The Last Minority Report','Der letzte Minderheitenbericht','Le dernier rapport minoritaire','El último informe minoritario','L’ultimo rapporto di minoranza','observatory_seven','A scientist is worried their dissent will be ignored. Protect their representative while the party completes the assessment.','protect'),
('The Silver Agreement','Das Silberabkommen','L’accord d’argent','El acuerdo de plata','L’accordo d’argento','silver_coast','An independent delegate reviews reciprocal promises through a bounded, noncombat negotiation.','negotiation'),
('A New Set of Signatures','Neue Unterschriften','Un nouvel ensemble de signatures','Un nuevo conjunto de firmas','Una nuova serie di firme','blackwater_embassy','The organisations exchange fictional records, and the party challenges lingering conflicting effects before the review closes.','neutralize_effects'),
('Secrets Never Sleep','Geheimnisse schlafen nie','Les secrets ne dorment jamais','Los secretos nunca duermen','I segreti non dormono mai','midnight_headquarters','The board’s final representative challenges the oversight proposal. Win by an abstract alternative agreement or a conventional RPG tactical victory. The independent network remains active.','final')])]
AFF=['meridian_bureau','directorate_ash','glass_embassy','black_lotus_consortium','division_twelve','grey_network','helix_laboratories','velvet_circle','free_operators','iron_secretariat','white_cipher','midnight_directorate']
CLASSES=['field_agent','infiltrator','counterintelligence_officer','intelligence_analyst','cryptographer','diplomat','negotiator','gadgeteer','engineer','scientist','investigator','marksman','bodyguard','close_combat_specialist','driver','pilot','medical_officer','surveillance_specialist','communications_officer','master_of_disguise','saboteur','security_specialist','double_agent','informant','strategist','handler','forger','socialite','art_specialist','quartermaster']
PREF=['intelligence_analyst','diplomat','field_agent','investigator','socialite','negotiator','scientist','communications_officer','bodyguard','driver','art_specialist','engineer','security_specialist','handler','cryptographer','counterintelligence_officer']
NAMES=[
['Amelia Ferran','Jules Morel','Mara Conti','Victor Salgado'],['Iris Neumann','Julian Keller','Petra Voss','Matthias Leroux'],
['Dorian Vale','Elena Cross','Nora Hale','Anton Weiss'],['Celia Rhodes','Luc Moretti','Clara Benedetti','Anton Blanc'],
['Rosalie Ferrer','Emil Marchand','Lina Calder','Rafael Costa'],['Ingrid Adler','Javier Mora','Aline Vasseur','Hugo Navarro'],
['Mira Kovac','Elias Navarro','Anika Stein','Theo Mercier'],['Lydia Mercier','Matteo Costa','Marta Rinaldi','Oscar Lind'],
['Loren Vale','Eva Norwood','Ivo Caron','Isabelle Moreau'],['Ariane Silva','André Bello','Ines Serra','Viktor Marin'],
['Leonie Vasseur','Oskar Steiner','Rosa Adler','Mathieu Laurent'],['Ilona Horvat','Cédric Martin','Marek Novak','Hanna Sorel'],
['Luisa Romano','Milo Fischer','Vera Klein','Pierce Ashby'],['Cora Wren','Sofia Bianchi','Nils Hansen','Adrian Cole'],
['Irene Heller','Silas Novak','Nadia Marin','Levi Sorel'],['Clara Moreau','Victor Marlow','Mina Voss','Adèle Hollis']]
OPS=[
('alpine_compound','The Vesper Delegate','vesper_heights','diplomat','glass_embassy','A sincere delegate disputes the project’s ownership. A diplomatic shield, pressure and carefully bounded challenge change the stakes.',('shield','resource_drain','strike')),
('silent_observatory','Dr. Irena Valcourt','observatory_seven','scientist','helix_laboratories','A researcher defends the legitimacy of several theoretical results. Fictional protective effects and information pressure alternate.',('repair','debuff','pulse')),
('missing_archive','The Registrar of Meridian','meridian_city','intelligence_analyst','white_cipher','The registrar guards the public record and will not replace one speculative account with another.',('resource_drain','purge','shield')),
('island_laboratory','Dr. Emile Voss','helix_island','engineer','helix_laboratories','A specialist in harmless fictional devices demonstrates bounded technology effects and tests defensive coordination.',('shield','pulse','resource_drain')),
('midnight_auction','The Ivory Curator','ivory_casino','art_specialist','velvet_circle','A curator protects the provenance of an original artefact during a ceremonial social assessment.',('debuff','repair','purge')),
('last_train','The Continental Host','continental_express','handler','grey_network','An independent host maintains order among rival guests in rapidly changing circumstances.',('drain','shield','strike')),
('embassy_incident','Ambassador Elise Varenne','blackwater_embassy','negotiator','glass_embassy','A mediator insists on a mutually acceptable fictional review; the party must counter pressure and coordinate support.',('debuff','resource_drain','repair')),
('glass_vault','The Keeper of Provenance','glass_pavilion','investigator','free_operators','An independent investigator tests the party’s capacity to assess conflicting documents without jumping to conclusions.',('purge','feedback','strike'))]
RAID_BOSSES=[
('ashford','Victor Ashford','ashford_manor','socialite','black_lotus_consortium','An unconventional industrial patron seeks recognition for publicly funding research despite disagreements among investors.',('shield','debuff','purge','strike')),
('helix','Professor Ada Helix','helix_island','scientist','helix_laboratories','A brilliant researcher challenges the party’s ability to protect independent scientific decision-making.',('repair','resource_drain','pulse','shield')),
('silver','Silvia Argent','silver_coast','diplomat','glass_embassy','An elegant mediator tests whether public agreements can endure pressure, rather than demanding unlimited loyalty.',('debuff','drain','repair','feedback')),
('ferro','Magnus Ferro','copper_district','security_specialist','iron_secretariat','A security representative insists that stable administration must not be confused with unlimited control.',('shield','pulse_debuff','purge','resource_drain')),
('vermilion','The Vermilion Guest','hotel_nocturne','double_agent','directorate_ash','A former agent disputes the official narrative, changing their abstract identity and tactics at each stage.',('feedback','purge','shield','drain')),
('sable','Sable Marlow','blue_horizon','informant','grey_network','An elusive information broker compares participants’ promises and demands a transparent agreement.',('resource_drain','debuff','strike','repair')),
('chronos','Dr. Julian Chronos','observatory_seven','gadgeteer','helix_laboratories','An unconventional inventor demonstrates a fictional board-game device in a bounded trial, shifting technical bonuses and initiative.',('pulse','shield','resource_drain','feedback')),
('midnight','Alexandra Midnight','midnight_headquarters','strategist','midnight_directorate','An exacting board representative holds the last oversight challenge. The party must show it can handle information, pressure and coordination.',('purge','drain','pulse_debuff','strike'))]
def load_pack():
 data={}
 for n in ('classes','factions','groupings','compatibility','rarity','status_effects','combat_resources','gear_rules','character_rules','combat_rules'):
  if (C/(n+'.json')).exists():data[n]=read(n)
 return data
def make_identity(data,f,cl,index):
 c=candidates(f,data=data)
 cl=cl if cl in c else (PREF[index%len(PREF)] if PREF[index%len(PREF)] in c else sorted(c)[index%len(c)])
 # Use exact allowed authored origin/profession pair if present: solver
 # considers supplied groups, never makes morality or ability racial.
 groups={}
 for dim in data.get('groupings',[]):
  if dim['id'] not in ('cultural_origin','professional_background','specialization'):continue
  options=[v['id'] for v in dim['members'] if cl in candidates(f,data=data,groups={**groups,dim['id']:v['id']},only_class=cl)]
  if options:groups[dim['id']]=options[index%len(options)]
 return dict(faction_id=f,archetype=cl,gender=['female','male','male','female','nonbinary'][index%5],**({'groups':groups} if groups else {}))
def local_name(ident,index):
 n=json.loads((P/'names/names.json').read_text());origin=ident.get('groups',{}).get('cultural_origin','international')
 pool=n['pools'].get(origin,n['pools']['international']);first=pool.get('first_'+ident['gender'],pool['first']);last=pool.get('last_'+ident['gender'],pool['last'])
 return first[(index*7+3)%len(first)]+' '+last[(index*11+index//len(first))%len(last)]
def hint(data,idn,n,description):
 c=next(x for x in data['classes'] if x['id']==idn['archetype']); f=data['factions']['factions'][idn['faction_id']]
 groups=idn.get('groups',{}); dims={x['id']:x for x in data.get('groupings',[])}
 labels=[next((m.get('name',v) for m in dims[k]['members'] if m['id']==v),v) for k,v in groups.items() if k in dims]
 return '; '.join([n,description,c['name'],f['name'],*labels,'original adult fictional person, elegant mid-century alternate 1960s–1970s clothing, analogue film grain, varied natural facial features and individual style; cinematic retro thriller, no modern devices, no famous likeness, no graphic violence'])
def phases(ops,theme,ix):
 names={'shield':('Protective reserve','A bounded barrier protects the lead opponent. Coordinate pressure and support.'),'repair':('Technical recovery','A finite recovery bonus restores a small amount of game HP.'),'strike':('Focused response','A marked opponent faces a bounded abstract tactical strike.'),'pulse':('Collective pressure','A bounded abstract challenge affects the opposing team.'),'feedback':('A calculated reply','A tactical response targets the team’s active contributor.'),'pulse_debuff':('Disputed evidence','A bounded pressure effect briefly imposes a negative game status.'),'resource_drain':('Attention diverted','A finite amount of Intel is consumed. Reserve information for later decisions.'),'debuff':('Opposing claim','A brief abstract condition interrupts the party; support can neutralise it.'),'purge':('A rebuttal','The opponent removes selected temporary negative effects.'),'drain':('The short deadline','A small action point penalty tests economical abilities.')}
 rows=[]
 for j,op in enumerate(ops):
  name,desc=names[op]
  p=dict(name=name,description=desc,telegraph=desc,threshold=[1,.72,.44,.22][j] if len(ops)==4 else [1,.62,.28][j],mechanic=op,
    power=2 if op=='resource_drain' else 1 if op in ('drain','purge','debuff') else .09 if op=='shield' else .05 if op=='repair' else .07,defense=round(1.09-.055*j,2),attack=round(.98+.045*j,2),initiative=round(1+.02*j,2),theme=theme)
  if op in ('strike','pulse','feedback','pulse_debuff'):p['damage_type']=theme
  if op in ('debuff','pulse_debuff'):p['status']=['exposed','weakened','slowed','compromised','distraction','blinded','silenced','marked'][ix%8]
  if op=='resource_drain':p['resource']='intel'
  if op=='shield':p['entry_shield']=.06
  rows.append(p)
 return rows
def create_boss(data,id,title,scene,cl,f,description,ops,j,raid):
 ident=make_identity(data,f,cl,j)
 if 'groups' in ident and 'cultural_origin' in ident['groups']:ident['groups']['cultural_origin']='francophone' if j in (1,3,6,9,10) else 'british_isles'
 ident['gender']='female' if j in (1,6,9,10,12,13,15) else 'male'
 mini=make_identity(data,AFF[(j+7)%12],PREF[(j+3)%16],j+2)
 rank=min(6,2+j//3); cap=data['rarity'][rank-1]['max_level'];level=min(cap,6+j*5)
 theme=['tactical','technical','social','technical','pressure','impact','social','precision','pressure','technical','social','tactical','disruptive','pressure','technical','tactical'][j]
 return dict(id=id,name=title,description=description,background=scene,color=REG[scene]['color'],**ident,
   **{'minion_'+k:v for k,v in mini.items()},rank=rank,level=level,hp_factor=round((1.45 if not raid else 1.77)+(j%4)*.06,2),attack_factor=round(.9+(j%4)*.025,2),
   portrait_hint=hint(data,ident,title,description),set_id=id+'_set',set_name=title.removeprefix('The ')+' Dossier Set',resistances={theme:.13,'physical' if theme!='physical' else 'technical':-.08},phases=phases(ops,theme,j))
def bosses(data):
 out=[]
 for j,(scene,title,associated,cl,f,description,ops) in enumerate(OPS):
  out.append(create_boss(data,'operation_'+scene,title,scene,cl,f,description,ops,j,False))
 for j,(id,title,scene,cl,f,description,ops) in enumerate(RAID_BOSSES):
  out.append(create_boss(data,'boss_'+id,title,scene,cl,f,description,ops,8+j,True))
 return out

def objective(kind,index=0):
 labels={'intel_at_least':'Collect Intelligence','influence_at_least':'Reach Agreement','exposure_at_most':'Keep Exposure Limited','survive':'Endure the Assessment','protect':'Protect the Representative','secure_item':'Confirm the Catalogue Entry','solve_technical':'Resolve the Technical Score','link_information':'Connect Information','neutralize_effects':'Neutralise Effects','leader_defeated':'Complete the Lead Challenge','assessment':'Complete the Safe Assessment','convince':'Reach a Consensus','reveal_information':'Reveal Defined Information','precision_control':'Resolve Control Effects'}
 targets={'intel_at_least':4+index%3,'influence_at_least':4+index%3,'exposure_at_most':60,'survive':4,'protect':4,'secure_item':1,'solve_technical':2,'link_information':2,'neutralize_effects':2,'leader_defeated':1,'assessment':4,'convince':6+index%3,'reveal_information':2,'precision_control':2}
 out=dict(id=kind,name=labels[kind],kind=kind,target=targets[kind])
 if kind in ('exposure_at_most','assessment'):out['rounds']=4
 if kind=='protect':out['index']=0
 if kind=='assessment':out['limit']=70
 return out
def campaign(data,boss_defs):
 out=[];seq=0
 for ci,(id,en,de,fr,es,it,story,missions) in enumerate(CHAPTERS):
  ch=dict(id=id,name=tr((en,de,fr,es,it)),story=story,background=missions[0][5],color=REG[missions[0][5]]['color'],missions=[])
  for mi,m in enumerate(missions):
   title=tr(m[:5]);scene,story,kind=m[5:];ri=list(REG).index(scene);rank=min(6,1+seq//8)
   cap=data['rarity'][rank-1]['max_level'];level=min(cap,1+seq*2);sz=1 if kind=='duel' else min(5,2+seq//14)
   entry=dict(id=slug(title),name=title,story=story,rank=rank,level=level,size=sz,reward=8+seq*3,background=scene,difficulty='normal' if seq<27 else 'hard' if seq<45 else 'expert',round_limit=48 if seq<24 else 60,encounter=[])
   if kind=='duel':entry['duel']=True
   if kind=='negotiation':
    entry['conditions']={'operations':{'objectives':[objective('convince',ci)],'logic':'any','allow_defeat':False,'negotiation':True,'mission_type':'negotiation'}}
    entry['round_limit']=18
   elif kind not in ('team','duel'):
    k=kind if kind!='final' else 'influence_at_least';obs=[objective(k,ci)]
    if mi==4 and kind in ('final','assessment','neutralize_effects','influence_at_least','precision_control','secure_item'):obs.append(objective('leader_defeated',ci))
    mission_type={'protect':'protection','survive':'travel','intel_at_least':'information','influence_at_least':'social','secure_item':'information','exposure_at_most':'reconnaissance','assessment':'social','solve_technical':'technical','link_information':'information','reveal_information':'information','neutralize_effects':'combat','precision_control':'combat','leader_defeated':'combat','final':'general'}.get(kind,'general')
    entry['conditions']={'operations':{'objectives':obs,'logic':'any','allow_defeat':True,'mission_type':mission_type}}
    if kind=='protect':entry['conditions']['min_team']=2
   for k in range(sz):
    cl=PREF[(ri+k*3+seq)%16];ident=make_identity(data,AFF[(ri+k+ci)%12],cl,seq+k)
    name=local_name(ident,seq*5+k)
    if k==0 and mi==4 and kind!='negotiation':
     b=boss_defs[[0,4,5,2,3,6,7,1,12,15][ci]];ident={key:b[key] for key in ('faction_id','archetype','groups','gender') if key in b}
     entry['boss']={key:copy.deepcopy(b[key]) for key in ('id','name','color','hp_factor','attack_factor','phases','set_id','set_name')}
     name=['The Meridian Officer','The Velvet Patron','The Last Passenger','The Archive Custodian','The Helix Director','The Secretariat Delegate','The Exhibition Curator','The Retired Project Manager','The Directorate Envoy','Alexandra Midnight'][ci]
     entry['boss']['name']=name;resist=b['resistances']
    else:resist={}
    char=dict(name=name,appearance=hint(data,ident,name,REG[scene]['description']),level=max(1,level-k//2),**ident,resistances=resist)
    entry['encounter'].append(char)
   ch['missions'].append(entry);seq+=1
  out.append(ch)
 return out
def raids(boss_defs):
 out=[]
 for j,(id,title,scene,cl,f,description,ops) in enumerate(RAID_BOSSES):
  b=next(b for b in boss_defs if b['id']=='boss_'+id);bid=b['id']; rid='raid_'+id
  neighbor=['midnight_auction','island_laboratory','embassy_incident','missing_archive','glass_vault','last_train','silent_observatory','alpine_compound'][j]
  route=['hotel_nocturne','silver_coast','blackwater_embassy','meridian_city','glass_pavilion','continental_express','white_summit','midnight_headquarters'][j]
  rank=b['rank'];lvl=b['level']; diff='hard' if j>3 else 'normal'
  mods=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','charged'],['fast_enemy','supply'],['fortified','drained'],['slow_field','reinforced'],['charged','exposed_enemy']]
  stages=[]
  for k,(tail,desc,bg) in enumerate([('Briefing','Review the shared fictional objective before a conventional team trial.',route),('Review','Present another abstract game challenge with new conditions.',neighbor),('Final Assessment',description,scene)]):
   st=dict(id=rid+'_stage_'+str(k+1),name=title+': '+tail,description=desc,background=bg,rank=rank,level=max(1,lvl-(2-k)*3),size=min(5,2+j//3),difficulty=diff,round_limit=62,recovery=0 if k==0 else .15,modifiers=mods[(j+k)%8])
   if k==2:st.update(boss_id=bid,boss_tier='street')
   stages.append(st)
  out.append(dict(id=rid,name=title,description=description,background=scene,color=REG[scene]['color'],set_name=title.removeprefix('The ')+' Critical Files',set_id=rid+'_set',reward=125+20*j,stages=stages))
 return out
MATERIALS=['ledger_pages','brass_fittings','precision_parts','analog_modules','protective_fabric','archive_seals','glass_elements','signal_capsules','technical_notes','courier_marks','research_tokens','midnight_credentials']
def world_rules(data):
 old=base('world_rules')
 tiers=copy.deepcopy(old['boss_tiers'])
 for row,name in zip(tiers.values(),['Routine Assessment','Special Assignment','Critical Assignment']):row['label']=name
 mods={
 'reinforced':dict(name='Prepared Defenses',description='Opponents begin with 12% additional defense.',stat='defense',side='B',factor=1.12),
 'fortified':dict(name='Protective Reserve',description='Opponents start with a 10% HP barrier.',shield=.10,side='B'),
 'fast_enemy':dict(name='Short Deadline',description='Opponents gain 15% initiative.',stat='initiative',side='B',factor=1.15),
 'pressure':dict(name='Conflicting Claims',description='Opponents gain 10% attack.',stat='attack',side='B',factor=1.1),
 'charged':dict(name='Tactical Briefing',description='Challengers begin inspired for two turns.',status='inspired',side='A'),
 'drained':dict(name='Incomplete Preparation',description='Challengers lose 1 opening action point.',ap=-1,side='A'),
 'supply':dict(name='Prepared Reserve',description='Challengers start with a 10% HP barrier.',shield=.10,side='A'),
 'slow_field':dict(name='Unexpected Delay',description='Challengers lose 10% initiative.',stat='initiative',side='A',factor=.90),
 'exposed_enemy':dict(name='Clarified Information',description='Opponents begin exposed for two turns.',status='exposed',side='B')}
 tower=copy.deepcopy(old['tower']);tower.update(set_id='black_file_set',set_name='Black File Collection')
 tower['bands']=[['Introductory Assessment','The first five files establish professional coordination.',2,6,4,3,'normal','meridian_city'],
 ['International Guests','Complete the next five contested case assessments.',3,24,5,4,'normal','hotel_nocturne'],
 ['Disputed Briefings','Compare positions as time pressure rises.',4,45,6,4,'hard','blackwater_embassy'],
 ['Research Review','Maintain coordination through fictional technical disagreements.',5,70,6,5,'hard','helix_island'],
 ['Velvet Society','Confront the social and resource advantages of senior rivals.',6,96,7,5,'hard','midnight_auction'],
 ['Winter Files','Sustain team support across demanding late operations.',6,126,6,5,'expert','white_summit'],
 ['The Directorate Record','Confront competing tactical styles within the Directorate.',6,150,0,5,'expert','observatory_seven'],
 ['The Final File','Complete a final bounded series of difficult assessments.',6,150,0,5,'expert','midnight_headquarters']]
 tower['compositions']=[['field_agent','bodyguard','medical_officer','intelligence_analyst','handler'],
 ['diplomat','negotiator','socialite','strategist','counterintelligence_officer'],
 ['engineer','scientist','gadgeteer','communications_officer','quartermaster'],
 ['marksman','security_specialist','investigator','master_of_disguise','close_combat_specialist'],
 ['driver','pilot','cryptographer','informant','double_agent','art_specialist']]
 bounty=copy.deepcopy(old['bounty']);bounty.update(set_id='society_bounty_set',set_name='Independent Files',adjectives=['Silver','Pale','Velvet','Ivory','Grey','Azure','Midnight','Amber','Silent','Brass'],nouns=['Orchid','Swan','Courier','Guest','Analyst','Witness','Falcon','Fox','Echo','Scholar'],backgrounds=list(REG)[:16],lead_classes=['field_agent','diplomat','investigator','bodyguard','negotiator','handler'])
 for v,n in zip(bounty['tiers'].values(),['Routine Challenge','Special Challenge','Critical Challenge']):v.update(label=n,description='Complete an original, abstract RPG assessment against an independent rival and earn bounded rewards.')
 mats=[t['id'] for t in data.get('gear_rules',{}).get('material_definitions',[])] or MATERIALS
 def materials(ix,n=2):return {mats[ix%len(mats)]:n,mats[(ix+1)%len(mats)]:n}
 expeditions=[]
 routes=[
 ('meridian_round','Meridian Office Visit','meridian_city','Deliver fictional briefing notes to the regional office.'),
 ('hotel_guest_visit','Hotel Correspondence','hotel_nocturne','Attend a hotel reception and collect a fictional invitation.'),
 ('gallery_opening','Gallery Opening','glass_pavilion','Join a public exhibition and gather catalogue copies.'),
 ('harbour_round','Port Azure Liaison','port_azure','Exchange fictional project status summaries with the harbour delegation.'),
 ('silver_coast_trip','Silver Coast Roadshow','silver_coast','Attend an abstract resource trade exhibition, with an optional vehicle and crew.'),
 ('research_delegation','Helix Delegation','helix_island','Visit a research pavilion for a fictional demonstration.'),
 ('continental_journey','Continental Journey','continental_express','Deliver a delegation to the next scheduled conference.'),
 ('alpine_round','Vesper Conference','vesper_heights','Attend a prearranged gathering of fictional project managers.'),
 ('white_summit_visit','White Summit Review','white_summit','Help transport delegates for a bounded research review.'),
 ('liner_exchange','Blue Horizon Exchange','blue_horizon','Attend a cordial exchange among rival delegations.'),
 ('observatory_review','Observatory Review','observatory_seven','Travel to a scheduled fictional scientific presentation.'),
 ('board_visit','Midnight Board Review','midnight_headquarters','Deliver invented public-record copies to an independent review panel.')]
 for i,(id,name,bg,desc) in enumerate(routes):
  rank=min(6,1+i//2);level=min(data['rarity'][rank-1]['max_level'],1+i*7)
  row=dict(id=id,name=name,description=desc,background=bg,kind=id,seconds=[600,900,1200,1800,2400,3600,5400,7200,10800,14400,21600,43200][i],rank=rank,level=level,size=min(3,1+i//4),reward={'promotion':3+i*2,'training':5+i*4,'materials':materials(i,2+i//3),'tokens':{'standard':1} if i>=6 and i%2==0 else {}})
  if i>=4:
   row['vehicle']={'required_roles':['coordinator'] if i<8 else ['coordinator','liaison'],'min_quality':1 if i<7 else 2 if i<10 else 3,'min_vehicle_level':1 if i<8 else 4 if i<10 else 8,'success_chance':.82 if i<8 else .8,'xp':30+i*5,'member_xp':20+i*3,'events':['early_arrival','pleasant_meeting','extra_record','weather_delay','schedule_change','quiet_journey']}
  expeditions.append(row)
 def reward(p,t,ix,token=None,marks=0): return {'promotion':p,'training':t,'materials':materials(ix,1+ix%3),'tokens':{token:1} if token else {},'gear_specs':[],'farm_marks':marks}
 daily=[
 [('wins','Professional assessments won',2),('arena','Tactical Assessment victories',2),('campaign','Classified Operations victories',1)],
 [('kills','Opponents in fictional trials defeated',4),('damage','Abstract tactical damage',700),('healing','Team recovery provided',250)],
 [('uses','Support and tactical abilities activated',7),('loot','Equipment records obtained',2),('hard','Challenging assessments completed',1)]]
 weekly=[
 [('wins','Assignments completed',12),('campaign','Classified records recovered',5),('boss','Unique Special Operations completed',2)],
 [('arena','Tactical Assessment victories',8),('raid','Critical Operations completed',1),('survival','Recurring assessments won',3)],
 [('tower','Black File victories',3),('kills','Opponents in abstract trials defeated',35),('uses','Professional abilities activated',45)]]
 def qs(groups,prefix):
  return [[dict(id=f'{prefix}_{i}_{j}',name=('Mission Briefing: ' if prefix=='daily' else 'Weekly Assignment: ')+label,metric=metric,target=target,label=label,reward=reward((3 if prefix=='daily' else 25)+j*2,(8 if prefix=='daily' else 35)+i*4,i+j,'standard' if j==0 else None,1 if prefix=='daily' else 3)) for j,(metric,label,target) in enumerate(row)] for i,row in enumerate(groups)]
 achievements=[]
 for i,(metric,label,target) in enumerate([
 ('roster','First Agent',1),('roster','An International Network',10),('classes','Different Professions',12),('generated','A Dossier Complete',10),('campaign_clear','Secrets Never Sleep',50),
 ('wins','A Hundred Assessments',100),('boss_clear','Special Service',8),('raid_clear','A Complete Critical Record',8),('tower_floor','The Black File Complete',40),
 ('expedition_claims','An International Career',20),('max_level','Distinguished Veteran',75),('max_rank','Exceptional Service',6),('promotions','Professional Development',15),('talent_max','Field Expertise',3),('gear_upgrade','Gadget Laboratory Expert',10),('set_pieces','Complete Issue',3)]):
  achievements.append(dict(id=f'society_achievement_{i}',name=label,metric=metric,target=target,label=metric.replace('_',' ').capitalize(),category=['Collection','Progression','Endgame'][min(2,i//5)],reward=reward(10+5*i,10+4*i,i,'elite' if i>5 else 'standard',2+i//4)))
 quests=dict(daily_groups=qs(daily,'daily'),weekly_groups=qs(weekly,'weekly'),achievements=achievements,login_rewards=[reward(i*2,8+i*2,i,'elite' if i==6 else 'standard' if i%2==0 else None,2) for i in range(7)],rotation_salt='midnight-society-secrets-never-sleep')
 challenges=copy.deepcopy(old['challenges'])
 challenges.update(limited_name='Professional Assessment',limited_description='Complete a bounded trial with the featured limitations.',allegiance_name='Shared Organisation Assessment',allegiance_description='Include at least two individuals from the featured organisation.')
 challenges['daily']['reward']['materials']=materials(2,3);challenges['weekly']['reward']['materials']=materials(4,4);challenges['weekly']['limited']['size']=3
 challenges['weekly']['rotations']={
  'limited':[dict(name='Independent Professionals',description='Win with characters of no more than four stars.',restriction={'max_rank':4}),
             dict(name='Alternate Team',description='Win without Field Agents.',restriction={'excluded_classes':['field_agent']}),
             dict(name='Joint Session',description='Use three different organisations.',restriction={'min_distinct_factions':3})],
  'allegiance':[dict(name='Shared Organisation',description='Include at least two members of the featured organisation.',restriction={'min_faction':2,'featured_faction':True}),
                dict(name='Bounded Assignment',description='Include the featured organisation and use rank five or less.',restriction={'min_faction':2,'featured_faction':True,'max_rank':5}),
                dict(name='Joint Delegation',description='Use at least three organisations.',restriction={'min_distinct_factions':3})]}
 relationships={'labels':{'Acquaintances':'Professional Contacts','Friends':'Trusted Partners','Rivals':'Longtime Rivals','Teammates':'Colleagues'},
    'contexts':[{'id':i,'name':n} for i,n in [('travel','Former Partners'),('old_treaty','Trusted Contacts'),('friends','Childhood Friends'),('rivals','Longtime Rivals'),('mentor','Former Handler'),('shared_lore','Shared History'),('homeland','Professional Respect'),('expedition','Field Assignment Partners'),('academic_colleagues','Academic Colleagues'),('diplomatic_associates','Diplomatic Associates'),('reluctant_allies','Reluctant Allies')]],
    'bonuses':{'Friends':{'defense':.025,'status_resistance':.03},'Rivals':{'attack':.03},'Teammates':{'initiative':.02}},'training_routes':['meridian_round','gallery_opening']}
 crises={'enabled':True,'max_active':3,'max_stages':4,'templates':[]}
 for i,s in enumerate(list(REG)[:16]):
  r=REG[s];rank=min(5,1+i//4)
  crises['templates'].append(dict(id='crisis_'+s,name=r['name']+': A Disputed File',description=r['description'],stages=[
   dict(id=s+'_review',name='Initial Review',description='Hear an incompatible fictional account of this file.',scenes=[s],rank=rank,level=min(data['rarity'][rank-1]['max_level'],2+i*3),size=2,difficulty='normal',round_limit=48),
   dict(id=s+'_assessment',name='Joint Assessment',description='Complete an abstract review without demanding uniform allegiance.',scenes=[s,list(REG)[(i+1)%16]],rank=rank,level=min(data['rarity'][rank-1]['max_level'],5+i*3),size=3,difficulty='normal',round_limit=48)],reward={'promotion':15+i,'training':20+i*3,'xp':120+i*12,'materials':materials(i,3),'tokens':{'standard':1}}))
 nemesis={'enabled':True,'evolve_factions':True,'evolve_covers':True,'max_rivals':8,'max_stage':5,'background':'meridian_city','rank':1,'level':1,'stage_levels':3,'ally_count':1,'alias_prefixes':bounty['adjectives'],'alias_suffixes':bounty['nouns'],'reward':{'promotion':15,'training':20,'xp':70,'materials':materials(0,3),'tokens':{}},'portrait_hint':'Original fictional adult professional from an alternative 1960s–1970s world; retain individual identity and period-appropriate attire; no famous likeness.','story_hint':'A familiar rival returns to a new professional assessment with another fictional allegiance or perspective. Relationships never delete characters or equipment.'}
 # Existing vehicle/crew system: these are abstract travel game modifiers.
 vehicle_rows=[
 ('classical_sportscar','Classic Sports Car','a generic midnight-blue mid-century sports coupe, chrome trim, soft rounded body',1,[52,75,73,25,2,48]),
 ('executive_limousine','Executive Limousine','an original cream-coloured vintage long-wheelbase sedan with discreet classic detailing',1,[68,54,45,53,4,70]),
 ('touring_utility','Touring Utility Vehicle','a classic generic olive boxy utility station wagon',2,[78,54,67,65,4,57]),
 ('continental_motorcycle','Continental Motorcycle','a generic period-correct burgundy touring motorcycle',1,[50,82,84,20,2,45]),
 ('azure_motorboat','Azure Motorboat','a fictional period varnished wooden cabin motorboat',2,[69,69,67,52,4,60]),
 ('silver_yacht','Silver Coast Yacht','an original compact white classical sailing yacht',3,[76,55,47,74,6,83]),
 ('helix_research_plane','Helix Research Aircraft','a generic civilian twin-prop research airplane with period striping',3,[71,87,62,69,5,62]),
 ('private_aircraft','Private Aircraft','a generic retro civil passenger business aircraft, original paint scheme',4,[74,92,55,78,6,75]),
 ('mountain_helicopter','Mountain Charter Helicopter','a generic classic civilian charter helicopter, original cream and teal design',4,[68,86,79,56,4,58]),
 ('continental_carriage','Luxury Train Carriage','an original fictional deep-blue and cream luxury railway carriage, ornate windows',5,[91,67,28,95,9,92])]
 types=[]
 statkeys=['durability','speed','maneuver','cargo','crew','armament']
 for i,(id,n,visual,q,stats) in enumerate(vehicle_rows):
  types.append(dict(id=id,name=n,description=n+' is a fictional travel option with abstract reliability, travel pace, mobility, capacity, comfort and discretion scores.',quality=q,min_level=1 if i==0 else min(10,1+(i//2)*2),cost={'promotion':0 if i==0 else 20+8*i,'materials':{} if i==0 else materials(i,2+i//2)},stats=dict(zip(statkeys,stats)),portrait_prompt=visual+', original generic design, full profile view on a neutral grey background, cinematic vintage product photography, no logos, no text'))
 slot_map=[('comfort','Comfort Finishing'),('capacity','Personal Storage'),('mobility','Travel Package'),('reliability','Service Level'),('discretion','Discretion Rating')]
 slots=[dict(id=id,name=name) for id,name in slot_map]
 parts=[]
 for i,(id,name) in enumerate(slot_map):
  for grade in range(1,4):
   stat=['armament','cargo','maneuver','durability','armament'][i]
   parts.append(dict(id=f'{id}_grade_{grade}',name=f'{name} {grade}',slot=id,description='Abstract expedition rating improvement, not a component plan or technical instruction.',min_level=1+(grade-1)*3,cost={'promotion':8*grade,'materials':materials(i,grade)},bonuses={stat:3*grade}))
 roles=[
 ('coordinator','Journey Coordinator',['discipline','charisma'],['handler','strategist','quartermaster'],'duration',.12),
 ('liaison','Regional Liaison',['charisma','willpower'],['diplomat','negotiator','socialite'],'success',.12),
 ('analyst','Research Liaison',['intelligence','perception'],['intelligence_analyst','scientist','investigator'],'reward',.10),
 ('crew_support','Crew Support',['vitality','endurance'],['medical_officer','bodyguard'],'event',.10),
 ('travel_specialist','Travel Specialist',['agility','dexterity'],['driver','pilot'],'duration',.13),
 ('supplies','Supplies Coordinator',['discipline','intelligence'],['quartermaster','engineer'],'materials',.12),
 ('communications','Communications Liaison',['perception','discipline'],['communications_officer','cryptographer'],'success',.10)]
 events=[
 ('early_arrival','Early Arrival','bonus','The fictional delegation arrives ahead of the scheduled presentation.',.08,0,.03,1),
 ('pleasant_meeting','Pleasant Meeting','bonus','A courteous host shares additional abstract game resources.',.10,.06,.02,1),
 ('extra_record','Extra Record','bonus','A participant volunteers a harmless invented catalogue note.',.06,.12,0,1),
 ('weather_delay','Weather Delay','hazard','The route encounters a weather-related delay; reward remains bounded.',-.08,0,-.04,.8),
 ('schedule_change','Schedule Change','hazard','An unexpectedly changed fictional schedule reduces one minor reward.',-.05,-.04,-.03,.8),
 ('quiet_journey','Quiet Journey','neutral','The delegation travels uneventfully.',0,0,0,2)]
 vehicle={'enabled':True,'name':'Travel Fleet','singular':'Vehicle','starter_type':'classical_sportscar','max_level':30,'max_owned':12,'stats_labels':{'durability':'Reliability','speed':'Travel Pace / Range','maneuver':'Mobility','cargo':'Capacity','crew':'Crew Seats','armament':'Comfort / Discretion'},'types':types,'slots':slots,'equipment':parts,
 'roles':[dict(id=id,name=name,attributes=attrs,classes=cl,benefit=benefit,weight=weight) for id,name,attrs,cl,benefit,weight in roles],
 'events':[dict(id=id,name=name,kind=kind,description=desc,reward_bonus=r,material_bonus=m,success_bonus=s,weight=w) for id,name,kind,desc,r,m,s,w in events]}
 return dict(default_scene='meridian_city',legacy_campaign_anchor=None,legacy_campaign_expansion=None,boss_tiers=tiers,raid_modifiers=mods,tower=tower,bounty=bounty,expeditions=expeditions,challenges=challenges,quests=quests,
  enabled_modes=['arena','roster','sandbox','training','campaign','survival','scenario','boss','raid','tower','bounty','daily_boss','weekly_challenge'],scene_conditions={},relationships=relationships,duels={'enabled':True,'bounty_slots':[],'weekly_slots':[]},nemesis=nemesis,crises=crises,expedition_vehicles=vehicle)

RULES=['formal_reception','time_pressure','technical_screen','open_exchange','prepared_briefing','diplomatic_pause','tight_focus','resource_review']
FORMS=['diplomat','businessperson','journalist','art_collector','scientific_advisor','hotel_guest','event_guest','technical_specialist','private_detective','luxury_traveler','legal_advisor','security_employee']
def encounter_layers():
 result={}
 for i,(id,r) in enumerate(REG.items()):
  initial={'id':'briefing','name':'Briefing','description':'The operation begins with a defined fictional assessment: '+r['description'],'background':id,'stability':78,'rules':[RULES[i%8]]}
  alt=list(REG)[(i+1)%16]
  deeper={'id':'assessment','name':'Assessment','description':'The announced operational conditions shift to another bounded assessment.','background':alt,'trigger_round':4+(i%3),'stability':65-(i%4)*4,'rules':[RULES[(i+3)%8]],'resource_delta':{'intel':1}}
  result[id]=[initial,deeper]
  # Authored boss health phases can switch temporary cover bonuses.
  if i>=16:
   result[id].append({'id':'final_review','name':'Final Review','description':'The opponent’s flexible professional role changes for a bounded duration.','background':id,'boss_phase':2,'stability':50,'rules':[RULES[(i+5)%8]],'enemy_form':FORMS[i%12],'enemy_form_duration':2})
 return result

def operations():
 # Noncombat choices change following encounters via bounded readiness modifiers.
 def choice(id,name,desc,focus):
  return dict(id=id,name=name,description=desc,focus=focus)
 def stage(typ,name,desc,scene,**extra):return dict(type=typ,name=name,description=desc,scene=scene,**extra)
 def options(typ):
  return {
   'briefing':[choice('analyse','Analyse the Briefing','Begin with a small abstract Intel advantage.','intel'),choice('liaise','Liaise with the Delegation','Begin with bounded Influence.','influence')],
   'preparation':[choice('protect','Protect the Team','Prepare a small defensive reserve.','protection'),choice('discretion','Quiet Professionalism','Prepare abstract Exposure reduction.','exposure')],
   'exploration':[choice('review','Review the Public Record','Add a small Intel score.','intel'),choice('cooperate','Cooperate with the Host','Add a bounded Influence score.','influence')],
   'social':[choice('rapport','Build Rapport','Add a small Influence score.','influence'),choice('respect','Respect the Setting','Reduce abstract Exposure.','exposure')],
   'analysis':[choice('compare','Compare Fictional Records','Add a small Intel score.','intel'),choice('support','Prepare a Contingency','Add a bounded defensive reserve.','protection')],
   'debriefing':[choice('record','Record the Conclusion','Save a fictional operation record.','intel'),choice('recognise','Recognise Contributors','Record the delegation’s represented interests.','influence')]}[typ]
 defs=[
 ('meridian_initial','The Meridian Assignment','classified','meridian_city',1,3,2,['briefing','preparation','tactical','debriefing'],None,'intel_at_least',None),
 ('hotel_correspondence','The Nocturne Correspondence','counterintelligence','hotel_nocturne',1,8,2,['briefing','exploration','analysis','tactical','debriefing'],None,'reveal_information',None),
 ('ivory_guest','The Ivory Reception','high_society','ivory_casino',2,14,2,['briefing','social','negotiation','debriefing'],None,'convince',None),
 ('train_dossier','The Continental File','classified','continental_express',2,20,3,['briefing','preparation','exploration','tactical','analysis','tactical','debriefing'],'operation_last_train','link_information',None),
 ('port_record','The Port Azure Review','counterintelligence','port_azure',3,25,3,['briefing','exploration','analysis','tactical','debriefing'],None,'exposure_at_most',None),
 ('helix_review','The Helix Oversight Session','classified','helix_island',3,34,3,['briefing','preparation','analysis','tactical','debriefing'],'operation_island_laboratory','solve_technical',None),
 ('blackwater_accord','The Blackwater Accord','high_society','blackwater_embassy',4,40,3,['briefing','social','negotiation','analysis','debriefing'],None,'convince',{'id':'isabelle_vale','trust':2}),
 ('glass_collection','The Glass Collection','high_society','glass_pavilion',4,52,3,['briefing','social','exploration','tactical','debriefing'],'operation_glass_vault','secure_item',None),
 ('blue_horizon_meeting','Blue Horizon Meeting','classified','blue_horizon',4,57,4,['briefing','preparation','social','negotiation','tactical','debriefing'],None,'assessment',{'id':'victor_hale','trust':2}),
 ('alpine_file','The White Summit File','black_file','white_summit',5,68,4,['briefing','preparation','analysis','tactical','tactical','debriefing'],'operation_alpine_compound','protect',None),
 ('observatory_file','The Observatory File','black_file','observatory_seven',5,80,4,['briefing','exploration','analysis','tactical','tactical','debriefing'],'boss_chronos','neutralize_effects',None),
 ('midnight_file','The Final Black File','black_file','midnight_headquarters',6,100,5,['briefing','preparation','analysis','negotiation','tactical','tactical','debriefing'],'boss_midnight','leader_defeated',{'id':'nadia_bellamy','trust':3})]
 out=[]
 for i,(id,name,mode,home,rank,level,size,types,boss,kind,contact) in enumerate(defs):
  ss=[];last=max(j for j,t in enumerate(types) if t in ('tactical','negotiation'))
  for j,typ in enumerate(types):
   scene=home if j==0 or j==last else list(REG)[(list(REG).index(home)+(j%3))%16]
   if typ=='tactical':
    k=kind if kind!='convince' else 'intel_at_least';obj=objective(k,i)
    ss.append(stage(typ,'Final Assessment' if j==last else 'Tactical Assessment','Complete the bounded fictional RPG objective or a conventional tactical victory.',scene,objectives=[obj],logic='any',allow_defeat=True,**({'boss':boss} if boss and j==last else {})))
   elif typ=='negotiation':ss.append(stage(typ,'Professional Deliberation','Reach an abstract agreement through bounded Influence. No HP combat is required.',scene,objectives=[objective('convince',i)],logic='any',allow_defeat=False))
   else:
    title={'briefing':'Mission Briefing','preparation':'Team Preparation','exploration':'Scheduled Meeting','social':'Social Encounter','analysis':'Public Record Review','debriefing':'Mission Debriefing'}[typ]
    ss.append(stage(typ,title,'Choose a predefined abstract score advantage; no real-world operational procedure is represented.',scene,choices=options(typ)))
  row=dict(id=id,name=name,description='An original fictional operation centred on '+REG[home]['name']+' with documented, bounded objectives.',mode=mode,scene=home,rank=rank,level=level,size=size,stages=ss,reward={'training':20+i*6,'promotion':12+i*4})
  if mode=='black_file' and i>9:row['unlock']=defs[i-1][0]
  if contact:row['contact']=contact
  out.append(row)
 return {'enabled':True,'locations':[{k:r[k] for k in ('id','name','description')} for r in list(REG.values())[:16]],'operations':out}
def main():
 data=load_pack()
 bs=bosses(data);wr('bosses',bs)
 wr('campaign',campaign(data,bs));wr('raids',raids(bs));wr('world_rules',world_rules(data))
 wr('fame',dict(enabled=True,label='Professional Reputation',maximum=10000,tiers=[dict(id=id,name=name,threshold=t,description=desc) for id,name,t,desc in [
 ('new_contact','New Contact',0,'An independent professional starting a new assignment.'),
 ('known_professional','Known Professional',100,'Several organisations recognise your work.'),
 ('trusted_associate','Trusted Associate',500,'The regional contacts value your participation.'),
 ('field_specialist','Field Specialist',1500,'Your colleagues rely on your bounded RPG expertise.'),
 ('distinguished','Distinguished Agent',4000,'Your service has become part of the shared records.'),
 ('senior_delegate','Senior Delegate',10000,'A trusted participant whose work respects independent fictional allegiances.')]],points={'win':6,'participation':1,'difficulty_cap':5,'performance_cap':4,'damage_divisor':500,'healing_divisor':350,'kill_cap':2}))
 wr('encounter_layers',encounter_layers());wr('operations',operations())
 (P/'.world-locales.json').write_text(json.dumps(loc,ensure_ascii=False,indent=2)+'\n')
 print('Authored',len(CHAPTERS),'chapters,',sum(len(c[-1]) for c in CHAPTERS),'missions,',len(bs),'bosses,',len(RAID_BOSSES),'raids,',len(REG),'scene layer sets,',len(operations()['operations']),'classified operations paths')
if __name__=='__main__':main()
