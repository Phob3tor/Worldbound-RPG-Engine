"""Original fictional afterlife-office satire; deterministic bounded RPG content."""
from pathlib import Path
import copy,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'modules/celestial-bureaucracy'; C=P/'content'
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
REGIONS=[
('grand_reception','The Grand Reception','Der große Empfang','Le Grand Accueil','La Gran Recepción','La Grande Reception','An impossible marble lobby with a queue extending past the horizon. Ticket 0000 is marked “already called”.','#ada17b'),
('celestial_headquarters','Celestial Headquarters','Himmlische Hauptverwaltung','Siège céleste','Sede Celestial','Sede Celeste','A magnificent administrative complex where the visitor badge takes longer to obtain than eternity itself.','#97aa9c'),
('infernal_revenue_tower','Infernal Revenue Tower','Turm der infernalen Finanzverwaltung','Tour des finances infernales','Torre de Hacienda Infernal','Torre delle entrate infernali','A towering fictional tax office with glowing ledgers. The calculators are unionized and have a better dental plan than their operators.','#995b57'),
('infinite_archive','The Infinite Archive','Das unendliche Archiv','Les Archives infinies','El Archivo Infinito','L’Archivio infinito','Shelves recede into an impossible distance; the archive has a map of itself stored somewhere in the archive.','#9e865d'),
('reincarnation_terminal','Reincarnation Terminal','Wiedergeburtsterminal','Terminal des réincarnations','Terminal de Reencarnaciones','Terminal della reincarnazione','A fantastic station where new fictional lives depart from numbered platforms. Departures are provisional until platform numbers are approved.','#769fa0'),
('miracle_factory','The Miracle Factory','Die Wunderfabrik','La Fabrique de miracles','La Fábrica de Milagros','La Fabbrica dei miracoli','An ornate assembly hall for officially approved imaginary miracles. The coffee machine is the factory’s only spontaneous miracle.','#a99d76'),
('department_404','Department 404','Abteilung 404','Service 404','Departamento 404','Dipartimento 404','An office with a perfectly functioning reception desk whose address and existence are continuously disputed.','#7e8298'),
('complaint_labyrinth','The Complaint Labyrinth','Das Beschwerdelabyrinth','Le Labyrinthe des réclamations','El Laberinto de Reclamaciones','Il Labirinto dei reclami','A maze of windows marked Other Counter. Every map refers visitors to the complaint office about maps.','#ab876e'),
('boardroom_of_eternity','The Boardroom of Eternity','Der Konferenzsaal der Ewigkeit','La Salle du conseil de l’éternité','La Sala de Juntas de la Eternidad','La Sala del consiglio dell’eternità','A sumptuous chamber with twelve exceptional chairs and one chair for the minutes, which has acquired voting rights.','#9b7892'),
('unfinished_business_wing','The Unfinished Business Wing','Flügel für unerledigte Angelegenheiten','L’Aile des affaires inachevées','El Ala de Asuntos Pendientes','L’Ala degli affari incompiuti','Ghosts try to finish their earthly unfinished business while the office refuses to classify what "finished" means.','#879b9d'),
('union_hall','The Union Hall','Die Gewerkschaftshalle','La Salle syndicale','La Sede Sindical','La Sala sindacale','A warm meeting hall of ordinary and extraordinary employees who want predictable hours, decent equipment and permanent chairs.','#9c8877'),
('lost_and_found','The Lost and Found','Das Fundbüro','Le Bureau des objets trouvés','La Oficina de Objetos Perdidos','L’Ufficio oggetti smarriti','A warehouse of lost souls, missing keys and single socks. A sign reads "Found: one unidentified inventory list."','#a89979'),
('destiny_processing_center','The Destiny Processing Center','Das Schicksalsverarbeitungszentrum','Le Centre de traitement des destins','El Centro de Procesamiento del Destino','Il Centro di elaborazione del destino','Punched cards and luminous threads represent fictional possible futures. The timetable lists "unexpected event" twice, for efficiency.','#7694a2'),
('audit_chambers','The Audit Chambers','Die Prüfkammern','Les Chambres d’audit','Las Cámaras de Auditoría','Le Camere di revisione','Neat desks, movable measuring scales and polite quiet. Nothing is more alarming than an auditor saying "Interesting".','#8c8a9b'),
('eternal_break_room','The Eternal Break Room','Der ewige Pausenraum','La Salle de pause éternelle','La Sala de Descanso Eterna','La Sala pausa eterna','A homely office lounge with an infinite supply of yesterday’s coffee and an unread kettle maintenance notice.','#ac9279'),
('restricted_basement','The Restricted Basement','Der gesperrte Keller','Le Sous-sol réservé','El Sótano Restringido','Il Seminterrato riservato','Locked filing cabinets contain rules that were repealed, reinstated by mistake and finally labelled decorative.','#777482'),
('basement_of_unfiled_applications','The Basement of Unfiled Applications','Keller der nicht abgelegten Anträge','Le Sous-sol des dossiers non classés','El Sótano de Solicitudes sin Archivar','Il Seminterrato delle domande non archiviate','A deep vault of paperwork not assigned to a department because the assignment form was filed inside the pile.','#8f8171'),
('forbidden_archive','The Forbidden Archive','Das verbotene Archiv','Les Archives interdites','El Archivo Prohibido','L’Archivio proibito','A secret room of obsolete index cards. A note declares "Forbidden except for authorised acts of finding things."','#9e8968'),
('elevator_without_buttons','The Elevator Without Buttons','Der Aufzug ohne Knöpfe','L’Ascenseur sans boutons','El Ascensor sin Botones','L’Ascensore senza pulsanti','An elevator so advanced that it requires a written request to stop and two copies to open.','#788b92'),
('printer_maintenance_sector','The Printer Maintenance Sector','Sektor für Druckerwartung','Le Secteur de maintenance des imprimantes','El Sector de Mantenimiento de Impresoras','Il Settore manutenzione stampanti','A hall where immortal printers gather in organised rows to threaten each other with obsolete error messages.','#918994'),
('expired_credentials_office','The Expired Credentials Office','Amt für abgelaufene Ausweise','Le Bureau des titres expirés','La Oficina de Credenciales Caducadas','L’Ufficio credenziali scadute','Staff credentials expire thirty seconds before their owners can learn about renewal. A very old copier is the only permanent employee.','#9b9e86'),
('hall_of_endless_signatures','The Hall of Endless Signatures','Halle der endlosen Unterschriften','La Salle des signatures sans fin','La Sala de Firmas Infinitas','La Sala delle firme infinite','An elegant chamber filled with antique desks. All pens are connected to the same approval chain and one is always missing.','#a88c72'),
('abandoned_complaint_department','The Abandoned Complaint Department','Verlassene Beschwerdeabteilung','Le Service des plaintes abandonné','El Departamento de Quejas Abandonado','Il Dipartimento reclami abbandonato','An office allegedly dissolved two centuries ago. Its surviving staff still answer complaints about the dissolution.','#967c81'),
('overflowing_inbox','The Overflowing Inbox','Der überlaufende Posteingang','La Boîte de réception débordante','La Bandeja de Entrada Desbordada','La Casella di posta traboccante','A mountain of lively documents, balanced by an exhausted paperweight on a desk clearly rated for one adjective.','#908284')]
REG={r[0]:dict(id=r[0],name=tr(r[1:6]),description=r[6],color=r[7]) for r in REGIONS}
# Every mission title is localized; briefings contain actual short character
# dialogue in the ordinary story field (visible to the player).
CHAPTERS=[
('welcome_eternal','Welcome to Eternal Employment','Willkommen in der ewigen Beschäftigung','Bienvenue dans l’emploi éternel','Bienvenido al empleo eterno','Benvenuti nell’impiego eterno','Miranda Quill appoints a new division to check an easy receipt. The receipt is marked first and final, and also not yet issued.',[
('Welcome Packet','Willkommensmappe','Dossier de bienvenue','Carpeta de bienvenida','Pacchetto di benvenuto','grand_reception','Miranda Quill: “Congratulations on existing in our system. Training is mandatory; understanding is optional.” Complete the introductory assessment.','team'),
('The Unassigned Desk','Der nicht zugewiesene Schreibtisch','Le bureau non attribué','El escritorio sin asignar','La scrivania non assegnata','celestial_headquarters','Mortimer Graves has borrowed a desk belonging to an entirely different century. His request to keep it is waiting for its own furniture assessment.','approval'),
('A Stamp Is Not a Name','Ein Stempel ist kein Name','Un tampon n’est pas un nom','Un sello no es un nombre','Un timbro non è un nome','grand_reception','Sealbert: “My name is NOT CONFIRMED. I would like to confirm that.” Help the living seal remain active during the validation trial.','protect'),
('The Two Receipts','Die zwei Quittungen','Les deux reçus','Los dos recibos','Le due ricevute','infinite_archive','Beatrice Blackstamp discovers two receipts for one imaginary event: one confirms it and the other confirms its refusal. File a bounded abstract challenge.','audit'),
('The Premature Apocalypse','Die vorzeitige Apokalypse','L’Apocalypse prématurée','El Apocalipsis prematuro','L’Apocalisse prematura','celestial_headquarters','Quill reads the two decisions aloud. One world-ending event has simultaneously been approved and rejected. “At least our system is consistent about being inconsistent.”','leader')]),
('please_take_number','Please Take a Number','Bitte ziehen Sie eine Nummer','Veuillez prendre un numéro','Por favor, tome un número','Prenda un numero, per favore','The application cannot be reviewed until a live queue proves the existence of the people in it. The team must keep the department working.',[
('Queue Ticket Zero','Wartemarke Null','Ticket de file zéro','Turno cero','Numero zero','grand_reception','A living ticket declares itself previous in line to everyone and immediately asks to be excused from waiting. Complete the bounded queue assessment.','paperwork'),
('The Number After Last','Die Nummer nach der letzten','Le numéro après le dernier','El número después del último','Il numero dopo l’ultimo','complaint_labyrinth','Sealbert: “Next.” A customer presents the next ticket, which has been printed on both sides. Resolve an abstract workplace dispute.','review'),
('Lunch Break Application','Pausenantrag','Demande de pause déjeuner','Solicitud de pausa','Domanda di pausa pranzo','eternal_break_room','Mortimer is legally on lunch break and physically still at the counter. He challenges the tea committee to a formal one-on-one review.','duel'),
('The Counter for Counters','Der Schalter für Schalter','Le guichet des guichets','La ventanilla de ventanillas','Lo sportello degli sportelli','complaint_labyrinth','Quill negotiates an exception allowing the window numbers to change without requiring a new queue. The original tickets remain valid.','negotiation'),
('Everyone Is Next','Alle sind als Nächste dran','Tout le monde est le prochain','Todos son los siguientes','Tutti sono i prossimi','grand_reception','The ticket dispenser demands an official acknowledgement that it has finished its task. Complete the review, or settle the matter tactically.','leader')]),
('missing_form','The Missing Form','Das fehlende Formular','Le Formulaire manquant','El Formulario Perdido','Il Modulo mancante','The duplicate apocalypse receipts both point to Form 42-C. An archive shelf is listed as absent from the archive that houses it.',[
('A Map of the Map','Eine Karte der Karte','Une carte de la carte','Un mapa del mapa','Una mappa della mappa','infinite_archive','An archive assistant produces the map’s accession number rather than the map. Finish an abstract document review to establish where the record belongs.','applications'),
('The Unindexed Index','Das nicht indizierte Register','L’index non indexé','El índice sin indexar','L’indice non indicizzato','forbidden_archive','A paper golem insists it is the seventh copy of the index and will not admit that the first six share a desk. Clarify the disputed record.','intel'),
('Found: One Form','Gefunden: ein Formular','Trouvé : un formulaire','Encontrado: un formulario','Trovato: un modulo','lost_and_found','Form 42-B introduces itself and explains that its missing sibling 42-C was last seen inside a printer queue. Keep its assigned representative safe.','protect'),
('The Printer Has Opinions','Der Drucker hat Meinungen','L’imprimante a des opinions','La impresora tiene opiniones','La stampante ha opinioni','printer_maintenance_sector','The maintenance supervisor takes a complaint about a printer, then reveals that the printer had already filed a complaint about the supervisor. Conduct a bounded technical assessment.','technical'),
('Original, Copy, Original','Original, Kopie, Original','Original, copie, original','Original, copia, original','Originale, copia, originale','basement_of_unfiled_applications','The custodian finds Form 42-C in the "do not file" folder. It lists a budget review as the apparent cause of one conflicting apocalypse receipt.','leader')]),
('unexpected_audit','An Unexpected Audit','Eine unerwartete Prüfung','Un Audit inattendu','Una Auditoría Inesperada','Una Revisione inattesa','Independent auditors inspect the contradictory forms. The office insists that any audit must first be audited, but the team holds the review to a bounded process.',[
('This Is a Routine Visit','Dies ist ein Routinebesuch','C’est une visite de routine','Es una visita rutinaria','È una visita di routine','audit_chambers','Auditor Ledger: “Nothing dramatic. Merely the routine inspection of an event that should not simultaneously have happened.”','audit'),
('The Invisible Exception','Die unsichtbare Ausnahme','L’exception invisible','La excepción invisible','L’eccezione invisibile','audit_chambers','Blackstamp says the exception is too small to see and too big to ignore. Reveal a defined opposing advantage or finish the tactical test.','reveal'),
('Reasonably Compliant','Hinreichend regelkonform','Raisonnablement conforme','Razonablemente conforme','Ragionevolmente conforme','expired_credentials_office','An auditor’s certification expires during certification. Help colleagues retain enough Approvals to complete the review.','approval'),
('The Audit of the Audit','Die Prüfung der Prüfung','L’audit de l’audit','La auditoría de la auditoría','La revisione della revisione','celestial_headquarters','Auditor Ledger agrees to stop asking whether the review should be reviewed after one formal negotiation. He accepts an agreed written limit.','negotiation'),
('Finding Number Forty-Two','Feststellung Nummer Zweiundvierzig','Conclusion numéro quarante-deux','Conclusión número cuarenta y dos','Conclusione numero quarantadue','audit_chambers','Ledger identifies a budget ledger in which the projected event cost and the rejected event cost both canceled the same expense. One more challenge releases the audit report.','leader')]),
('heaven_budget','Heaven Has Budget Problems','Der Himmel hat Budgetprobleme','Le Ciel a des problèmes budgétaires','El Cielo tiene problemas presupuestarios','Il Cielo ha problemi di bilancio','The fictional Infernal Revenue Service and Ministry of Miracles both insist that the apocalypse was assigned to the other quarter. They must reconcile their books.',[
('Double-Entry Eternity','Doppelte Buchführung der Ewigkeit','L’éternité en partie double','La eternidad por partida doble','L’eternità in partita doppia','infernal_revenue_tower','Lucien Ashworth: “The figures add up perfectly, provided eternity ends on Thursday.” Gather enough abstract reconciliation points.','intel'),
('The Miracles Budget','Das Wunderbudget','Le budget des miracles','El presupuesto de milagros','Il bilancio dei miracoli','miracle_factory','Gabriel Pennington asks whether infinite miracles deserve an infinite budget or a very small voucher. Process a fictional application.','applications'),
('Coffee Is Not Capital','Kaffee ist kein Anlagevermögen','Le café n’est pas un actif','El café no es capital','Il caffè non è capitale','eternal_break_room','A coffee mug is listed as capital equipment, office supplies and a consultant at once. Stay productive for a bounded assessment.','survive'),
('The Approval Voucher','Der Genehmigungsgutschein','Le bon d’autorisation','El vale de autorización','Il buono di autorizzazione','hall_of_endless_signatures','The tax director proposes a voluntary transfer of resources, if the team can reach an agreement on where the missed expense belongs.','negotiation'),
('A Balanced Unbalance','Ein ausgeglichenes Ungleichgewicht','Un déséquilibre équilibré','Un desequilibrio equilibrado','Uno squilibrio equilibrato','infernal_revenue_tower','The books can balance only if the event is postponed rather than erased. The Eternal Tax Collector tests the party’s ability to absorb bounded resource pressure.','leader')]),
('reapers_strike','The Reapers Are on Strike','Die Sensenmänner streiken','Les Faucheurs sont en grève','Los Segadores están en huelga','I Mietitori sono in sciopero','Mortimer explains that delays in the fictional reincarnation schedule were transferred to his colleagues. The Union Hall asks for predictable conditions, not unconditional compliance.',[
('The Picket Desk','Der Streikschalter','Le guichet de grève','La ventanilla de huelga','Lo sportello dello sciopero','union_hall','Mortimer: “We will happily work eternity. We would prefer not to work overtime on eternity.” Begin a constructive meeting.','negotiation'),
('Sensible Equipment','Vernünftige Ausrüstung','L’équipement raisonnable','Equipo razonable','Attrezzatura ragionevole','expired_credentials_office','A reaper asks for glasses that fit above a fictional skull. Protect the colleague representing equipment requests.','protect'),
('An Unfinished Afterlife','Ein unerledigtes Jenseits','Une après-vie inachevée','Una otra vida inacabada','Un aldilà incompiuto','unfinished_business_wing','A ghost previously requested a reaper’s opinion and has now waited long enough to acquire tenure. Process the abstract complaint without erasing the citizen.','appeal'),
('The Committee Chair','Der Ausschussstuhl','La chaise du comité','La silla del comité','La sedia del comitato','union_hall','A chair has joined the meeting to represent the chairs. Form a small useful committee rather than another meaningless meeting.','applications'),
('A Working Arrangement','Eine tragfähige Vereinbarung','Un arrangement viable','Un acuerdo de trabajo','Un accordo di lavoro','union_hall','The Union Representative accepts a documented work arrangement, with an explicit opportunity for both support and tactical teams to complete the assessment. “Finally, a form with a box for people.”','leader')]),
('department_without','The Department That Does Not Exist','Die Abteilung, die nicht existiert','Le Service qui n’existe pas','El Departamento que no existe','Il Dipartimento che non esiste','The recovered ledger points to Department 404, whose administrator cannot sign the decision without an official recognition of the department.',[
('An Address Without an Office','Eine Adresse ohne Büro','Une adresse sans bureau','Una dirección sin oficina','Un indirizzo senza ufficio','department_404','The clerk of Department 404 offers a visitor pass while assuring everyone the building is not here. Clarify its abstract record.','intel'),
('Going Up, Probably','Aufwärts, vermutlich','On monte, probablement','Subiendo, probablemente','Si sale, probabilmente','elevator_without_buttons','The elevator announces the floor where the team intends to go, then requests written consent from the floor. Complete a bounded timed assessment.','survive'),
('The Missing Department Secretary','Die fehlende Abteilungssekretärin','Le secrétariat disparu','La secretaría desaparecida','La segreteria scomparsa','restricted_basement','A living document named Stamp 7 claims to be both a secretary and its own reference. Keep its representative present while the team confirms the records.','protect'),
('404 Is Not a Number Here','404 ist hier keine Nummer','404 n’est pas un nombre ici','404 no es un número aquí','404 non è un numero qui','department_404','The nameless director offers to accept an official definition of the department if the team presents a coherent argument.','negotiation'),
('A Department, Provisionally','Eine Abteilung, vorläufig','Un service, provisoirement','Un departamento, provisionalmente','Un dipartimento, provvisoriamente','department_404','The Director Without a Name reveals a procedural loop: its signature is required to prove it is entitled to sign. Break the bounded challenge without permanently excluding the department.','leader')]),
('reincarnation_backlog','The Reincarnation Backlog','Der Wiedergeburtsrückstau','L’Arriéré des réincarnations','El Atraso de Reencarnaciones','L’Arretrato delle reincarnazioni','Department 404 temporarily inherits the impossible application and delivers it to the Reincarnation Terminal. The platforms are jammed with mutually dependent imaginary applications.',[
('Platform Minus One','Bahnsteig Minus Eins','Quai moins un','Andén menos uno','Binario meno uno','reincarnation_terminal','The departure display says yesterday. A registrar asks the clock office when yesterday will become available. Process a bounded application.','applications'),
('One Soul, Three Destinations','Eine Seele, drei Ziele','Une âme, trois destinations','Un alma, tres destinos','Un’anima, tre destinazioni','lost_and_found','One fictional soul appears on three lists because the lists refer to one another. Correct the abstract catalogue without assigning moral value.','technical'),
('The Future Is Being Revised','Die Zukunft wird überarbeitet','L’avenir est en cours de révision','El futuro está en revisión','Il futuro è in revisione','destiny_processing_center','A destiny clerk presents a schedule with several possible futures and one suspiciously confident footnote. Gather an abstract information advantage.','intel'),
('Please Resubmit Yesterday','Bitte reichen Sie gestern erneut ein','Veuillez renvoyer hier','Vuelva a presentar ayer','Ripresenti ieri, per favore','reincarnation_terminal','A returned application requests the original submission date. An Appeals Specialist proposes a bounded correction rather than an impossible trip through time.','appeal'),
('Departures May Resume','Abfahrten können fortgesetzt werden','Les départs peuvent reprendre','Las salidas pueden reanudarse','Le partenze possono riprendere','reincarnation_terminal','The Registrar of Departures challenges the team to clear the remaining paper backlog. The apocalypse application moves on to the Boardroom.','leader')]),
('apocalypse_pending','Apocalypse Pending Approval','Apokalypse wartet auf Genehmigung','Apocalypse en attente d’approbation','Apocalipsis pendiente de aprobación','Apocalisse in attesa di approvazione','Each department now agrees that the event needs a coherent decision, but no one wants to accept sole responsibility for the original paradox.',[
('The Meeting Notice','Die Besprechungseinladung','L’avis de réunion','El aviso de reunión','L’avviso di riunione','boardroom_of_eternity','A meeting notice requests a preparatory meeting to agree whether the meeting can have noticed itself. Review the bounded workload.','paperwork'),
('Twelve Views of One Form','Zwölf Ansichten eines Formulars','Douze vues d’un formulaire','Doce vistas de un formulario','Dodici visioni di un modulo','hall_of_endless_signatures','A committee of twelve presents twelve legitimate interpretations and one unclaimed chair. Work through a useful application challenge.','applications'),
('The Complaint About Complaints','Die Beschwerde über Beschwerden','La plainte sur les plaintes','La queja sobre las quejas','Il reclamo sui reclami','abandoned_complaint_department','Quill meets the abandoned office, which has been protesting its own closure for two hundred years. Mediate a finite compromise.','negotiation'),
('The Stamp of Temporary Certainty','Der Stempel vorläufiger Gewissheit','Le sceau de certitude temporaire','El sello de certeza temporal','Il timbro di certezza temporanea','miracle_factory','Sealbert discovers that the temporary stamp has permanent binding force only in Room 7. Use the Approval points without eliminating the chance to disagree.','approval'),
('The Committee’s Last Agenda','Die letzte Tagesordnung des Ausschusses','Le dernier ordre du jour du comité','El último orden del día del comité','L’ultimo ordine del giorno del comitato','boardroom_of_eternity','Twelve departments jointly submit the rewritten proposal as a distinct document. The Committee of Twelve challenges the party’s response to shifting procedural conditions.','leader')]),
('final_signature','The Final Signature','Die letzte Unterschrift','La Signature finale','La Firma final','La Firma finale','The apocalypse can finally receive a coherent result rather than contradictory decisions. All departments are invited to witness an accountable, explicitly finite review.',[
('The Voluntary Witness','Der freiwillige Zeuge','Le témoin volontaire','El testigo voluntario','Il testimone volontario','unfinished_business_wing','A spirit who attended the first hearing offers testimony but requests an actual chair this time. Keep their chosen representative safe.','protect'),
('The Clerk’s Last Revision','Die letzte Überarbeitung des Sachbearbeiters','La dernière révision du greffier','La última revisión del funcionario','L’ultima revisione dell’impiegato','infinite_archive','Mortimer, Quill and Form 42-B check that every fixed abstract attachment is present exactly once. Finish the document challenge.','technical'),
('No Further Appeals, Please','Keine weiteren Einsprüche, bitte','Plus de recours, s’il vous plaît','No más recursos, por favor','Nessun altro ricorso, per favore','audit_chambers','The Judge requests one last review of the proposed appeals. The parties agree that a bounded result is better than infinite procedure.','appeal'),
('A Signature for a Signature','Eine Unterschrift für eine Unterschrift','Une signature pour une signature','Una firma por una firma','Una firma per una firma','hall_of_endless_signatures','Sealbert asks for explicit agreement to stop being a travelling stamp. The remaining officials can negotiate without combat.','negotiation'),
('Approved, Finally','Endlich genehmigt','Approuvé, enfin','Aprobado, por fin','Approvato, finalmente','boardroom_of_eternity','The Final Administrator records one coherent decision: suspend the contradictory request pending an accountable, finite review. Quill hands out certificates marked “No further paperwork required.” A tiny asterisk reads “For this achievement.”','final')])]
AFF=['eternal_affairs','infernal_revenue_service','office_of_reincarnation','ministry_of_miracles','final_judgments','unfinished_business','celestial_compliance','divine_complaints','union_of_grim_reapers','ministry_of_destiny','missing_souls','independent_auditors']
PREF=[('angels','miracle_administrator'),('demons','tax_collector'),('grim_reapers','reaper'),('spirits','complaint_handler'),('departed_humans','clerk'),('cherubim','executive_assistant'),('celestial_constructs','documentation_engineer'),('living_documents','forms_specialist'),('living_seals','stamp_master'),('soul_constructs','soul_registrar'),('forgotten_deities','department_director'),('regulatory_entities','regulatory_inspector'),('inkborn','archive_keeper'),('paper_golems','filing_assistant')]
NAMES=[
['The Office Before the Office','Clerk 0001','Welcome Packet Junior','The Receptionist of Last Resort'],
['Celestine Voss','Sealbert’s Deputy','The Acting Acting Supervisor','Beatrice Blackstamp'],
['Lucien Ashworth','Archibald Overdue','The Unbalanced Ledger','Deputy Principal Calculator'],
['The Index Without an Index','Volume Seven-B','The Acting Archivist','Parchment 102'],
['The Unassigned Arrival','Platform 6½','The Late Early Passenger','Registrar Halden Quill'],
['Gabriel Pennington','The Approved Prototype','The Honorary Warranty','Miriam Inkstone'],
['Redacted Employee','Employee 000001','The Acting Nobody','Departmental Evidence'],
['The Complaining Complaint','Miranda Quill','The Counter With No Window','File Pending-42'],
['The Chair of Chairs','Minutes of the Meeting','The Acting Chair’s Chair','The Observing Auditor'],
['The Unfinished Question','Milo Lastword','Complaint 17-C','The Lost Reply'],
['Mortimer Graves','The Chairperson of Chairs','Union Representative Ellis','The Reaper with a Calendar'],
['Unclaimed Receipt','The Missing Label','Keeper of Single Socks','The Lost Inventory'],
['The Preliminary Future','Sable Forecast','The Revised Revision','Deputy Drafter of Tomorrow'],
['Azrael Ledger','Beatrice Blackstamp','The Auditor’s Assistant','The Pending Finding'],
['The Unwashed Mug','Barista of Eternity','Coffee Token 3','The Kettle’s Deputy'],
['The Archived Exception','Form 42-B','The Old Rulebook','The Unstamped Receipt']]
DUNGEONS=[
('basement_of_unfiled_applications','The Custodian of Unfiled Things','paper_golems','filing_assistant','eternal_affairs','A stack of folded paper guards the shelving system it accidentally became. Clear its protective paperwork and resource demands.',('shield','resource_drain','strike')),
('forbidden_archive','The Keeper of Unread Regulations','inkborn','archive_keeper','missing_souls','An entity of ink and writing preserves the old regulations even when the regulations disagree with it.',('purge','repair','pulse')),
('elevator_without_buttons','The Lift Commissioner','celestial_constructs','office_technician','celestial_compliance','A floating administrative automaton switches its destination every third fictional turn, with bounded action point delays.',('drain','shield','strike')),
('printer_maintenance_sector','The Uncooperative Printer’s Supervisor','celestial_constructs','documentation_engineer','ministry_of_miracles','The supervisor demonstrates a printer’s finite diagnostics in an abstract assessment of resource management.',('repair','pulse_debuff','resource_drain')),
('expired_credentials_office','The License Renewal Specialist','living_seals','stamp_master','celestial_compliance','A living seal decides whether an imaginary license may be renewed. It checks buffs, builds a barrier and relents under bounded pressure.',('purge','shield','debuff')),
('hall_of_endless_signatures','The Signature Collector','living_documents','forms_specialist','eternal_affairs','An ancient document rolls from desk to desk, collecting only a limited number of imaginary signatures.',('resource_drain','repair','pulse')),
('abandoned_complaint_department','The Ombudsperson of Closure','spirits','ombudsperson','divine_complaints','A ghost responsible for unresolved closure complaints uses temporary defensive effects, not permanent sanctions.',('debuff','purge','repair')),
('overflowing_inbox','The Stack on the Desk','paper_golems','filing_assistant','unfinished_business','A mountain of papers attempts to file itself while maintaining a very optimistic estimate of office capacity.',('pulse','shield','resource_drain'))]
RAID_BOSSES=[
('auditor_general','The Auditor General','audit_chambers','regulatory_entities','auditor','independent_auditors','A meticulous independent auditor periodically purges selected benefits, then presents increasingly demanding but bounded conditions. No equipment can be lost.',('purge','resource_drain','purge','strike')),
('infinite_printer','The Infinite Printer','printer_maintenance_sector','celestial_constructs','bureaucratic_summoner','ministry_of_miracles','An impossible printer has decided that producing a form is the same as producing work. Its summoned document assistants are strictly limited.',('summon','shield','pulse','resource_drain')),
('commissioner_delays','The Commissioner of Delays','elevator_without_buttons','living_documents','forms_specialist','eternal_affairs','A walking timetable tries to replace available minutes with meeting notices. Action and approval drains are explicitly finite.',('drain','resource_drain','debuff','drain')),
('eternal_tax_collector','The Eternal Tax Collector','infernal_revenue_tower','demons','tax_collector','infernal_revenue_service','A formal accountant applies a contained fictional resource levy. Defensive reserves and a precise final pressure challenge reward thoughtful resource use.',('resource_drain','shield','drain','strike')),
('committee_twelve','The Committee of Twelve','boardroom_of_eternity','regulatory_entities','department_director','eternal_affairs','Twelve fictional departmental microphones form a single game entity. The rotating jurisdiction conditions and finite phases represent competing interpretations.',('shield','debuff','purge','pulse')),
('unappealable_judge','The Unappealable Judge','abandoned_complaint_department','forgotten_deities','legal_advisor','final_judgments','The judge’s decision is described as final until the appeals clerk reminds everyone of the review provision. Bounded effects, no permanent punishment.',('debuff','purge','feedback','repair')),
('nameless_director','The Director Without a Name','department_404','soul_constructs','department_director','eternal_affairs','A nameplate without an owner directs an office without a record. Defensive, resource and offensive phases alternate as different responsibilities become visible.',('shield','resource_drain','pulse_debuff','strike')),
('final_administrator','The Final Administrator','boardroom_of_eternity','celestial_constructs','senior_bureaucrat','celestial_compliance','An impossible committee desk reviews the final application, draining a small reserve, clearing existing benefits, and bringing the finite case to an accountable conclusion.',('resource_drain','purge','shield','pulse_debuff'))]
MATS=['parchment_sheets','celestial_ink','rubber_seals','brass_clips','approval_slips','archive_threads','coffee_tokens','ledger_fragments','union_marks','compliance_badges','miracle_dust','eternal_credentials']
def load_pack():
 data={}
 for n in ('classes','species','factions','groupings','compatibility','anatomy','rarity','status_effects','combat_resources','gear_rules','character_rules','combat_rules','summons'):
  if (C/(n+'.json')).exists():data[n]=read(n)
 return data
def make_identity(data,species,preferred,dep,index=0):
 profiles=data['species']; p=profiles[species]
 ts=p['subtypes']; dims=data.get('groupings',[])
 axis='department' if any(x['id']=='department' for x in dims) else 'affiliation'
 groups={axis:dep};ordered=ts[index%len(ts):]+ts[:index%len(ts)]
 for preferred_only in [True,False]:
  for t in ordered:
   allowed=candidates(species,t['id'],data=data,groups=groups)
   if not allowed or preferred_only and preferred not in allowed:continue
   cl=preferred if preferred in allowed else sorted(allowed)[index%len(allowed)]
   forms=t['forms'];v=forms[(index//len(ts))%len(forms)]['value']
   gender='nonbinary' if p.get('nonbiological') else ['female','male','nonbinary','female','male'][index%5]
   return dict(faction_id=species,archetype=cl,subtype=t['id'],form=v,groups=groups,gender=gender)
 # Some departments disallow certain classes or species. Preserve species and
 # class where possible, selecting a compatible secondary affiliation instead.
 for dept in AFF:
  if dept==dep:continue
  for t in ordered:
   allowed=candidates(species,t['id'],data=data,groups={axis:dept})
   if preferred in allowed:
    return dict(faction_id=species,archetype=preferred,subtype=t['id'],form=t['forms'][0]['value'],groups={axis:dept},gender='nonbinary' if p.get('nonbiological') else ['female','male'][index%2])
 raise ValueError(f'No eligible class: {species} {preferred} {dep}')
def hint(data,idn,n,description):
 p=data['species'][idn['faction_id']];t=next(t for t in p['subtypes'] if t['id']==idn['subtype'])
 parts=[p.get('portrait_hint',''),t.get('portrait_hint',''),idn['form'],description,n]
 return '; '.join(x for x in parts if x)+'. Original fictional afterlife-office fantasy, unmistakable preassigned nonhuman anatomy where applicable, cinematic bureaucratic fantasy, mature adult where humanoid, no references to actual religions, no graphic violence.'
def boss_phases(ops,theme,ix,summon_id=None):
 names={'shield':('Protective Annex','A bounded paper barrier protects the lead opponent. Coordinate pressure and support.'),'repair':('Corrections Processed','The office fixes a few errors, restoring a small amount of game HP.'),'strike':('An Official Finding','A precise administrative strike reaches the highest-current-HP challenger. Guard that colleague.'),'pulse':('Circular Memo','A bounded abstract challenge affects all opponents. Prepare group support.'),'feedback':('Return to Sender','An official response challenges all active opponents and removes one action point. Reinforce the team.'),'pulse_debuff':('New Regulation','A bounded pressure effect briefly imposes a negative game status. Prepare recovery and corrections.'),'resource_drain':('Budget Adjustment','A limited amount of Approval is consumed. Reserve some for later actions.'),'debuff':('A Compliance Hold','A brief abstract condition restricts the party; support can neutralise it.'),'purge':('Independent Audit','The boss removes one temporary positive effect from each active challenger. Plan support recovery.'),'drain':('The Meeting Runs Over','A small action point penalty tests economical abilities.'),'summon':('Emergency Printing','A temporary paper assistant appears for a bounded duration. It cannot generate an unlimited chain.')}
 rows=[]
 for j,op in enumerate(ops):
  if op=='summon' and not summon_id:op='shield'
  name,desc=names[op]
  p=dict(name=name,description=desc,telegraph=desc,threshold=[1,.72,.44,.22][j] if len(ops)==4 else [1,.62,.28][j],mechanic=op,
    power=1 if op in ('summon','drain','purge','debuff') else 2 if op=='resource_drain' else .09 if op=='shield' else .05 if op=='repair' else .07,defense=round(1.09-.055*j,2),attack=round(.98+.045*j,2),initiative=round(1+.02*j,2),theme=theme)
  if op in ('strike','pulse','feedback','pulse_debuff'):p['damage_type']=theme
  if op in ('debuff','pulse_debuff'):p['status']=['red_tape','weakened','slowed','under_review','returned','blinded','compliance_hold','overdue'][ix%8]
  if op=='resource_drain':p['resource']='approval'
  if op=='summon':p['summon']=summon_id
  if op=='shield':p['entry_shield']=.06
  rows.append(p)
 if ix>=8:
  phase_titles=[
   ['Preliminary Finding','Reconcile the Ledger','Second Independent Audit','Final Finding'],
   ['The Printer Prints Its Own Work Order','Paper Jam Protection','Circular Memo Storm','Ink Reserve Review'],
   ['The Meeting Starts Late','The Meeting Is Rescheduled','The Agenda Is Returned','The Meeting Cannot Be Extended'],
   ['Quarterly Approval Levy','Contingency Reserve','Unexpected Service Charge','Final Tax Assessment'],
   ['The Chair Recognises the Committee','Jurisdiction Reassigned','A Motion to Review the Motion','The Minutes Are Adopted'],
   ['Provisional Ruling','Appeal Declared Admissible','Return to the Original Counter','Last Review Before Adjournment'],
   ['Acting Director of Protection','Acting Director of Resources','Acting Director of Compliance','Acting Director of Conclusions'],
   ['Final Budget Review','Review of the Reviews','Last Protective Annex','Final Signature']]
  dialogue=[
   ['"Interesting."','"The figures are not yet figures."','"One more bounded review."','"Finding entered."'],
   ['"I have printed my approval to print."','"Paper tray temporarily unavailable."','"All staff are copied in."','"Please order toner."'],
   ['"We have ten minutes to discuss the delay."','"The delay itself has been delayed."','"Please resubmit before the deadline."','"This deadline is actually final."'],
   ['"A receipt will follow."','"I can account for that."','"There is a small adjustment."','"The books are closed."'],
   ['"The chair has the floor."','"That is now somebody else’s question."','"The motion to deliberate is accepted."','"Minutes confirmed."'],
   ['"You may object once."','"The objection is received."','"One review remains."','"Adjourned."'],
   ['"As acting director of protection..."','"My responsibility has changed."','"New remit, same employee."','"I can sign this in this capacity."'],
   ['"All supporting documents received."','"We have finished reviewing the reviews."','"The last annex is attached."','"Application approved."']]
  for row,name,line in zip(rows,phase_titles[ix-8],dialogue[ix-8]):
   row['name']=name;row['description']=line+' '+row['description'];row['telegraph']=row['description']
 return rows
def create_boss(data,id,title,scene,sp,cl,aff,description,ops,j,raid):
 ident=make_identity(data,sp,cl,aff,j)
 s2,c2=PREF[(j+3)%14];mini=make_identity(data,s2,c2,AFF[(j+7)%12],j+2)
 rank=min(6,2+j//3); cap=data['rarity'][rank-1]['max_level'];level=min(cap,6+j*5)
 theme=['administrative','ink','procedural','miracle','judgment','administrative','karma','ink','procedural','ink','administrative','physical','procedural','judgment','karma','spectral'][j]
 summon_id=None
 if 'summon' in ops:
  from ud.compatibility import evaluate
  facts={'faction':ident['faction_id'],'group:faction':ident['faction_id'],'species':data['species'][ident['faction_id']]['species'],'subtype':ident['subtype'],'class':ident['archetype'],**{'group:'+k:v for k,v in ident['groups'].items()}}
  eligible=[x['id'] for x in data.get('summons',{}).get('templates',[]) if evaluate(facts,'summon',x['id'],data.get('compatibility',{}))]
  summon_id='printer_sprite' if 'printer_sprite' in eligible else next((x for x in eligible if 'paper' in x or 'document' in x or 'clerk' in x),eligible[0] if eligible else None)
 visual=hint(data,ident,title,description)
 override=False
 if id=='boss_infinite_printer':
  visual='Original fictional nonhumanoid celestial construct: an immense ornate brass and dark wood office printing automaton with spools, expressive enchanted indicator lights and living folded sheets. Actual fantasy machine, not a person holding a printer, warm paper tones, centered portrait, no lettering.'
  override=True
 if id=='boss_committee_twelve':
  visual='A single original fictional supernatural regulatory entity represented by twelve tiny floating official seals around a central elevated empty meeting chair, visible papers and gold ink circles, no ordinary human face, immense gothic boardroom, centered fantasy portrait, no lettering.'
  override=True
 return dict(id=id,name=title,description=description,background=scene,color=REG[scene]['color'],**ident,
   **{'minion_'+k:v for k,v in mini.items()},rank=rank,level=level,hp_factor=round((1.45 if not raid else 1.77)+(j%4)*.06,2),attack_factor=round(.9+(j%4)*.025,2),
   portrait_hint=visual,**({'portrait_subject_override':True} if override else {}),set_id=id+'_set',set_name=title.removeprefix('The ')+' Office Issue',resistances={theme:.13,'physical' if theme!='physical' else 'administrative':-.08},phases=boss_phases(ops,theme,j,summon_id))
def bosses(data):
 out=[]
 for j,(scene,title,sp,cl,aff,description,ops) in enumerate(DUNGEONS):out.append(create_boss(data,'dungeon_'+scene,title,scene,sp,cl,aff,description,ops,j,False))
 for j,(id,title,scene,sp,cl,aff,description,ops) in enumerate(RAID_BOSSES):out.append(create_boss(data,'boss_'+id,title,scene,sp,cl,aff,description,ops,8+j,True))
 return out

KINDS={'approval':'approvals_at_least','protect':'protect','audit':'audits_completed','leader':'leader_defeated','paperwork':'workload_at_most','review':'assessment','applications':'applications_executed','intel':'intel_at_least','technical':'solve_technical','reveal':'reveal_information','negotiation':'convince','survive':'survive','appeal':'appeals_resolved','karma':'karma_balanced','final':'approvals_at_least'}
def objective(kind,index=0):
 labels={'approvals_at_least':'Collect Approval','protect':'Protect the Representative','audits_completed':'Complete Audits','leader_defeated':'Complete the Lead Assessment','workload_at_most':'Keep Workload Manageable','assessment':'Complete the Review','applications_executed':'Process Approved Applications','intel_at_least':'Collect Defined Information','solve_technical':'Resolve the Technical Score','reveal_information':'Identify Defined Advantage','convince':'Reach a Workplace Agreement','survive':'Endure the Assessment','appeals_resolved':'Complete Appeals','karma_balanced':'Balance the Fictional Karma Gauge'}
 targets={'approvals_at_least':10+index%4,'protect':4,'audits_completed':1+index%2,'leader_defeated':1,'workload_at_most':50,'assessment':4,'applications_executed':1 if index<5 else 2,'intel_at_least':4+index%3,'solve_technical':2,'reveal_information':2,'convince':6+index%3,'survive':4,'appeals_resolved':1+index%2,'karma_balanced':3}
 out=dict(id=kind,name=labels[kind],kind=kind,target=targets[kind])
 if kind in ('workload_at_most','karma_balanced'):out['rounds']=4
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
   entry=dict(id=('mission_'+slug(title) if title[0].isdigit() else slug(title)),name=title,story=story,rank=rank,level=level,size=sz,reward=8+seq*3,background=scene,difficulty='normal' if seq<27 else 'hard' if seq<45 else 'expert',round_limit=48 if seq<24 else 60,encounter=[])
   if kind=='duel':entry['duel']=True
   elif kind=='negotiation':
    entry['conditions']={'operations':{'objectives':[objective('convince',ci)],'logic':'any','allow_defeat':False,'negotiation':True,'mission_type':'negotiation'}}
    entry['round_limit']=18
   elif kind not in ('team','duel'):
    k=KINDS[kind];obs=[objective(k,ci)]
    # Include a second attainable route for selected reviews, but never block
    # conventional teams by imposing a roster/class requirement.
    if kind=='final':obs.extend([objective('applications_executed',ci),objective('leader_defeated',ci)])
    if kind=='approval' and ci>=4:obs.append(objective('karma_balanced',ci))
    mission_type={'protect':'protection','survive':'general','intel':'information','technical':'technical','reveal':'information','leader':'combat','final':'general'}.get(kind,'general')
    entry['conditions']={'operations':{'objectives':obs,'logic':'any','allow_defeat':True,'mission_type':mission_type}}
    if kind=='protect':entry['conditions']['min_team']=2
    if kind in ('approval','final'):entry['conditions']['processes']={'initial':{'A':{'approval':0,'karma':6 if ci>=4 else 0,'workload':28 if ci>=4 else 0}}}
    if kind=='paperwork':entry['conditions']['processes']={'initial':{'A':{'workload':65 if ci<5 else 82,'karma':0,'approval':2}}}
    if title=='Everyone Is Next' or title=='Departures May Resume':
     entry['conditions']['operations']['objectives'].append(objective('workload_at_most',ci))
     entry['conditions']['processes']={'initial':{'A':{'workload':72,'approval':2}}}
   for k in range(sz):
    sp,cl=PREF[(ri+k*3+seq)%14];ident=make_identity(data,sp,cl,AFF[(ri+k+ci)%12],seq+k)
    name=NAMES[ri%16][(mi+k)%4]+(' · '+str(ci+1) if seq>=16 else '')
    if k==0 and mi==4 and kind!='negotiation':
     b=boss_defs[[0,4,0,8,11,6,14,5,12,15][ci]];ident={key:b[key] for key in ('faction_id','archetype','subtype','form','groups','gender')}
     entry['boss']={key:copy.deepcopy(b[key]) for key in ('id','name','color','hp_factor','attack_factor','phases','set_id','set_name')}
     name=['The Deputy Commissioner','The Queue Ticket Dispenser','The Custodian of Unfiled Things','The Auditor General','The Eternal Tax Collector','The Union Representative','The Director Without a Name','The Registrar of Departures','The Committee of Twelve','The Final Administrator'][ci]
     entry['boss']['name']=name;resist=b['resistances']
    else:resist={}
    char=dict(name=name,appearance=hint(data,ident,name,REG[scene]['description']),level=max(1,level-k//2),**ident,resistances=resist)
    entry['encounter'].append(char)
   ch['missions'].append(entry);seq+=1
  out.append(ch)
 return out
def raids(boss_defs):
 out=[]
 for j,(id,title,scene,sp,cl,aff,description,ops) in enumerate(RAID_BOSSES):
  b=next(b for b in boss_defs if b['id']=='boss_'+id);bid=b['id']; rid='raid_'+id
  neighbor=['expired_credentials_office','overflowing_inbox','elevator_without_buttons','eternal_break_room','hall_of_endless_signatures','abandoned_complaint_department','forbidden_archive','department_404'][j]
  route=['infinite_archive','miracle_factory','grand_reception','infernal_revenue_tower','celestial_headquarters','complaint_labyrinth','restricted_basement','destiny_processing_center'][j]
  rank=b['rank'];lvl=b['level']; diff='hard' if j>3 else 'normal'
  mods=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','charged'],['fast_enemy','supply'],['fortified','drained'],['slow_field','reinforced'],['charged','exposed_enemy']]
  stages=[]
  for k,(tail,desc,bg) in enumerate([('Notice','A formal notice announces the bounded audit challenge.',route),('Interim Review','A different regional rule offers a new tactical assessment.',neighbor),('Final Assessment',description,scene)]):
   st=dict(id=rid+'_stage_'+str(k+1),name=title+': '+tail,description=desc,background=bg,rank=rank,level=max(1,lvl-(2-k)*3),size=min(5,2+j//3),difficulty=diff,round_limit=62,recovery=0 if k==0 else .15,modifiers=mods[(j+k)%8])
   if k==2:st.update(boss_id=bid,boss_tier='street')
   stages.append(st)
  out.append(dict(id=rid,name=title,description=description,background=scene,color=REG[scene]['color'],set_name=title.removeprefix('The ')+' Critical Office Supplies',set_id=rid+'_set',reward=125+20*j,stages=stages))
 return out
def world_rules(data):
 old=base('world_rules')
 tiers=copy.deepcopy(old['boss_tiers'])
 for row,name in zip(tiers.values(),['Routine Incident','Special Incident','Critical Incident']):row['label']=name
 mods={
 'reinforced':dict(name='Stamped Protection',description='Opponents begin with 12% additional defense.',stat='defense',side='B',factor=1.12),
 'fortified':dict(name='Protective Annex',description='Opponents start with a 10% HP barrier.',shield=.10,side='B'),
 'fast_enemy':dict(name='Priority Application',description='Opponents gain 15% initiative.',stat='initiative',side='B',factor=1.15),
 'pressure':dict(name='Administrative Pressure',description='Opponents gain 10% attack.',stat='attack',side='B',factor=1.1),
 'charged':dict(name='Approved Agenda',description='Challengers begin inspired for two turns.',status='inspired',side='A'),
 'drained':dict(name='Mandatory Meeting',description='Challengers lose 1 opening action point.',ap=-1,side='A'),
 'supply':dict(name='Emergency Paper Reserve',description='Challengers start with a 10% HP barrier.',shield=.10,side='A'),
 'slow_field':dict(name='Please Take a Number',description='Challengers lose 10% initiative.',stat='initiative',side='A',factor=.90),
 'exposed_enemy':dict(name='Audit Finding',description='Opponents begin exposed for two turns.',status='exposed',side='B')}
 tower=copy.deepcopy(old['tower']);tower.update(set_id='infinite_inbox_set',set_name='Infinite Inbox Supplies')
 tower['bands']=[['The First In-Tray','The first five folders contain surprisingly straightforward forms.',2,6,4,3,'normal','grand_reception'],
 ['The Overflowing Folder','The next five incidents combine missing signatures and unnecessary duplicates.',3,24,5,4,'normal','overflowing_inbox'],
 ['The Archive Index','Manage shifting procedural conditions and increasingly difficult teams.',4,45,6,4,'hard','infinite_archive'],
 ['The Budget Ledger','Balance abstract resources under heavier procedural pressure.',5,70,6,5,'hard','infernal_revenue_tower'],
 ['The Approval Factory','Coordinate specialists through repeated but bounded approval challenges.',6,96,7,5,'hard','miracle_factory'],
 ['The Committee Agenda','Adapt to increasingly complex departmental compositions.',6,126,6,5,'expert','boardroom_of_eternity'],
 ['Department 404','Respond to rival rules without ignoring the actual objective.',6,150,0,5,'expert','department_404'],
 ['The Final Inbox','Complete a finite final series of forty procedural trials; no real waiting required.',6,150,0,5,'expert','restricted_basement']]
 tower['compositions']=[['clerk','senior_bureaucrat','union_representative','miracle_administrator','filing_assistant'],
 ['auditor','compliance_officer','regulatory_inspector','quality_assurance_officer','investigator'],
 ['tax_collector','debt_collector','documentation_engineer','office_technician','stamp_master'],
 ['reaper','soul_registrar','reincarnation_officer','bureaucratic_summoner','archive_keeper'],
 ['department_director','executive_assistant','appeals_specialist','complaint_handler','forms_specialist','legal_advisor','office_mediator','process_optimizer','ombudsperson','underpaid_intern']]
 bounty=copy.deepcopy(old['bounty']);bounty.update(set_id='celestial_bounty_set',set_name='Independent Office Supplies',adjectives=['Acting','Pending','Provisional','Revised','Overqualified','Stamped','Eternal','Missing','Overdue','Deputy','Administrative','Uncredited'],nouns=['Clerk','Auditor','Application','Secretary','Supervisor','Seal','Index','File','Form','Registration','Chair','Coordinator'],backgrounds=list(REG)[:16],lead_classes=['clerk','auditor','reaper','office_mediator','stamp_master','underpaid_intern'])
 for v,n in zip(bounty['tiers'].values(),['Routine Review','Special Review','Critical Review']):
  v.update(label=n,description='Answer a voluntary, abstract RPG review from an independent fictional official and earn bounded office supplies.')
 mats=[t['id'] for t in data.get('gear_rules',{}).get('material_definitions',[])] or MATS
 def materials(ix,n=2):return {mats[ix%len(mats)]:n,mats[(ix+1)%len(mats)]:n}
 expeditions=[]
 routes=[
 ('reception_round','Reception Rotation','grand_reception','Help the reception staff count the queue without counting it twice.'),
 ('breakroom_visit','Coffee Requisition','eternal_break_room','Obtain a harmless coffee token and a fictional receipt for the receipt.'),
 ('archive_assignment','Archive Index Review','infinite_archive','Find the shelf label containing the instructions for finding shelf labels.'),
 ('complaint_round','Complaint Window Tour','complaint_labyrinth','Deliver completed fictional complaint copies to the designated counter.'),
 ('missing_inventory','Missing Inventory Review','lost_and_found','Return an imaginary inventory fragment to the found inventory list.'),
 ('miracle_exchange','Miracle Supply Exchange','miracle_factory','Collect bounded approved materials for ordinary fictional support.'),
 ('union_round','Union Hall Visit','union_hall','Attend a working-conditions discussion and bring back a clear agenda.'),
 ('terminal_assignment','Terminal Coordination','reincarnation_terminal','Verify a fictional departure timetable with its registrar.'),
 ('destiny_review','Destiny Review','destiny_processing_center','Help compare two abstract future schedule entries without making real-world predictions.'),
 ('audit_round','Independent Audit Visit','audit_chambers','Provide a harmless sample office record for a finite independent review.'),
 ('department_404_visit','Department 404 Accommodation','department_404','Attend the office that officially has no address and return a named certificate of attendance.'),
 ('board_visit','Boardroom Business Trip','boardroom_of_eternity','Return the fictional minutes to the chair that was absent while voting.')]
 for i,(id,name,bg,desc) in enumerate(routes):
  rank=min(6,1+i//2);level=min(data['rarity'][rank-1]['max_level'],1+i*7)
  expeditions.append(dict(id=id,name=name,description=desc,background=bg,kind=id,seconds=[600,900,1200,1800,2400,3600,5400,7200,10800,14400,21600,43200][i],rank=rank,level=level,size=min(3,1+i//4),reward={'promotion':3+i*2,'training':5+i*4,'materials':materials(i,2+i//3),'tokens':{'standard':1} if i>=6 and i%2==0 else {}}))
 def reward(p,t,ix,token=None,marks=0): return {'promotion':p,'training':t,'materials':materials(ix,1+ix%3),'tokens':{token:1} if token else {},'gear_specs':[],'farm_marks':marks}
 daily=[
 [('wins','Procedural reviews completed',2),('arena','Interdepartmental Disputes won',2),('campaign','Administrative Crisis victories',1)],
 [('kills','Opponents in abstract reviews defeated',4),('damage','Abstract review damage',700),('healing','Colleague recovery provided',250)],
 [('uses','Administrative abilities activated',7),('loot','Approved supplies obtained',2),('hard','Difficult reviews completed',1)]]
 weekly=[
 [('wins','Weekly reviews completed',12),('campaign','Administrative records confirmed',5),('boss','Unique Administrative Incidents completed',2)],
 [('arena','Interdepartmental Disputes won',8),('raid','Critical Audits completed',1),('survival','Recurring queues completed',3)],
 [('tower','Infinite Inbox victories',3),('kills','Opponents in abstract reviews defeated',35),('uses','Professional abilities activated',45)]]
 def qs(groups,prefix):
  return [[dict(id=f'{prefix}_{i}_{j}',name=('Work Order: ' if prefix=='daily' else 'Weekly Work Order: ')+label,metric=metric,target=target,label=label,reward=reward((3 if prefix=='daily' else 25)+j*2,(8 if prefix=='daily' else 35)+i*4,i+j,'standard' if j==0 else None,1 if prefix=='daily' else 3)) for j,(metric,label,target) in enumerate(row)] for i,row in enumerate(groups)]
 achievements=[]
 for i,(metric,label,target) in enumerate([
 ('roster','Your First Employee',1),('roster','A Proper Department',10),('classes','Something for Every Function',12),('generated','A Dossier with All Attachments',10),('campaign_clear','Application Approved, Finally',50),
 ('wins','A Hundred Successful Reviews',100),('boss_clear','Outstanding Incident Service',8),('raid_clear','The Critical Audit File',8),('tower_floor','The Inbox Is Empty (For Now)',40),
 ('expedition_claims','Official Business Traveller',20),('max_level','Excel at Existing',75),('max_rank','Exceptional Intern',6),('promotions','Promoted Before Retirement',15),('talent_max','Professional Qualification',3),('gear_upgrade','The Stapler Works',10),('set_pieces','All Supplies Present',3)]):
  achievements.append(dict(id=f'celestial_achievement_{i}',name=label,metric=metric,target=target,label=metric.replace('_',' ').capitalize(),category=['Collection','Progression','Endgame'][min(2,i//5)],reward=reward(10+5*i,10+4*i,i,'elite' if i>5 else 'standard',2+i//4)))
 quests=dict(daily_groups=qs(daily,'daily'),weekly_groups=qs(weekly,'weekly'),achievements=achievements,login_rewards=[reward(i*2,8+i*2,i,'elite' if i==6 else 'standard' if i%2==0 else None,2) for i in range(7)],rotation_salt='celestial-bureaucracy-pending-approval')
 challenges=copy.deepcopy(old['challenges'])
 challenges.update(limited_name='Ordinary Staff Review',limited_description='Complete a bounded trial with the featured limitations.',allegiance_name='Shared Personnel Review',allegiance_description='Include at least two individuals from the featured existence form.')
 challenges['daily']['reward']['materials']=materials(2,3);challenges['weekly']['reward']['materials']=materials(4,4);challenges['weekly']['limited']['size']=3
 challenges['weekly']['rotations']={
  'limited':[dict(name='Junior Staff Review',description='Win with characters of no more than four stars.',restriction={'max_rank':4}),
             dict(name='Without a Director',description='Win without Department Directors.',restriction={'excluded_classes':['department_director']}),
             dict(name='A Representative Office',description='Use three different existence forms.',restriction={'min_distinct_factions':3})],
  'allegiance':[dict(name='Shared Personnel',description='Include at least two members of the featured existence form.',restriction={'min_faction':2,'featured_faction':True}),
                dict(name='Bounded Office Trial',description='Include the featured form and use rank five or less.',restriction={'min_faction':2,'featured_faction':True,'max_rank':5}),
                dict(name='Mixed Department Office',description='Use at least three different existence forms.',restriction={'min_distinct_factions':3})]}
 relationships={'labels':{'Acquaintances':'Former Colleagues','Friends':'Trusted Coworkers','Rivals':'Workplace Rivals','Teammates':'Shared Department'},
    'contexts':[{'id':i,'name':n} for i,n in [('office_friends','Office Friends'),('former_colleagues','Former Colleagues'),('trusted_coworkers','Trusted Coworkers'),('shared_department','Shared Department'),('workplace_rivals','Workplace Rivals'),('mentor_trainee','Mentor and Trainee'),('union_members','Union Members'),('former_supervisor','Former Supervisor'),('professional_respect','Professional Respect'),('coffee_break_companions','Coffee Break Companions'),('mutual_complaint_survivors','Mutual Complaint Survivors'),('travel','Official Business Trip Colleagues')]],
    'bonuses':{'Friends':{'defense':.025,'status_resistance':.03},'Rivals':{'attack':.03},'Teammates':{'initiative':.02}},'training_routes':['breakroom_visit','union_round']}
 crises={'enabled':True,'max_active':3,'max_stages':4,'templates':[]}
 for i,s in enumerate(list(REG)[:16]):
  r=REG[s];rank=min(5,1+i//4)
  crises['templates'].append(dict(id='crisis_'+s,name=r['name']+': Urgent Work Order',description=r['description'],stages=[
   dict(id=s+'_notice',name='First Notice',description='Hear an incompatible fictional account of this work order.',scenes=[s],rank=rank,level=min(data['rarity'][rank-1]['max_level'],2+i*3),size=2,difficulty='normal',round_limit=48),
   dict(id=s+'_review',name='Joint Review',description='Complete an abstract review while preserving the original parties’ rights to an opinion.',scenes=[s,list(REG)[(i+1)%16]],rank=rank,level=min(data['rarity'][rank-1]['max_level'],5+i*3),size=3,difficulty='normal',round_limit=48)],reward={'promotion':15+i,'training':20+i*3,'xp':120+i*12,'materials':materials(i,3),'tokens':{'standard':1}}))
 nemesis={'enabled':True,'max_rivals':8,'max_stage':5,'background':'grand_reception','rank':1,'level':1,'stage_levels':3,'ally_count':1,'alias_prefixes':bounty['adjectives'],'alias_suffixes':bounty['nouns'],'reward':{'promotion':15,'training':20,'xp':70,'materials':materials(0,3),'tokens':{}},'portrait_hint':'Retain the original fictional being’s visible nonhuman morphology where appropriate and individual identity, unchanged. Administrative fantasy office styles and official attire where anatomy permits.','story_hint':'A familiar rival returns with a revised work order, not a permanent grievance. Fictional employee disputes never erase progress or possessions.'}
 time_states={
  'enabled':True,'states':[
   {'id':'opening_hours','name':'Opening Hours','mods':{'accuracy':.015},'resource_regen':{'focus':1}},
   {'id':'review_period','name':'Review Period','mods':{'status_accuracy':.025},'resource_regen':{'approval':1}},
   {'id':'lunch_break','name':'Lunch Break','mods':{'initiative':-.015},'resource_regen':{'stamina':1}},
   {'id':'closing_hours','name':'Closing Hours','mods':{'status_resistance':-.025},'resource_regen':{'focus':1}},
   {'id':'deadline_crisis','name':'Deadline Crisis','mods':{'initiative':-.02}},
   {'id':'board_session','name':'Board Session','mods':{'status_accuracy':.025},'resource_regen':{'approval':1}}],
  'scene_states':{id:([ 'opening_hours','review_period'] if i<6 else ['review_period','closing_hours'] if i<13 else ['deadline_crisis','board_session']) for i,id in enumerate(REG)}}
 return dict(default_scene='grand_reception',legacy_campaign_anchor=None,legacy_campaign_expansion=None,boss_tiers=tiers,raid_modifiers=mods,tower=tower,bounty=bounty,expeditions=expeditions,challenges=challenges,quests=quests,
  enabled_modes=['arena','roster','sandbox','training','campaign','survival','scenario','boss','raid','tower','bounty','daily_boss','weekly_challenge'],scene_conditions={},relationships=relationships,time_states=time_states,duels={'enabled':True,'bounty_slots':[],'weekly_slots':[]},nemesis=nemesis,crises=crises)
RULES=['audit_window','lunch_break','signature_required','office_hours','union_meeting','system_unavailable','expedited_queue','jurisdiction_shift']
def encounter_layers():
 result={}
 for i,(id,r) in enumerate(REG.items()):
  initial={'id':'opening_hours','name':'Opening Hours','description':'The review begins with a defined fictional administrative condition: '+r['description'],'background':id,'stability':78,'rules':[RULES[i%8]]}
  alt=list(REG)[(i+1)%16]
  deeper={'id':'review_period','name':'Review Period','description':'The announced administrative conditions shift to another bounded assessment. No genuine user wait is required.','background':alt,'trigger_round':4+(i%3),'stability':65-(i%4)*4,'rules':[RULES[(i+3)%8]],'resource_delta':{'approval':1}}
  result[id]=[initial,deeper]
  # Authored critical-audit HP phases use the same validated rule interpreter.
  if i>=16 or id in ('boardroom_of_eternity','department_404','audit_chambers','infernal_revenue_tower'):
   result[id].append({'id':'final_review','name':'Final Review','description':'A visible jurisdiction reassignment changes the current bounded procedural condition.','background':id,'boss_phase':2,'stability':50,'rules':[RULES[(i+5)%8]]})
 return result
def main():
 data=load_pack()
 bs=bosses(data);wr('bosses',bs)
 wr('campaign',campaign(data,bs));wr('raids',raids(bs));wr('world_rules',world_rules(data))
 wr('fame',dict(enabled=True,label='Outstanding Service',maximum=10000,tiers=[dict(id=id,name=name,threshold=t,description=desc) for id,name,t,desc in [
 ('new_employee','New Employee',0,'An independent official whose first application has been accepted.'),
 ('known_clerk','Known Clerk',100,'Several counters now recognise your employee number.'),
 ('trusted_official','Trusted Official',500,'Colleagues know you complete more forms than you create.'),
 ('field_specialist','Experienced Specialist',1500,'Your reports are cited by several departments.'),
 ('distinguished','Outstanding Service',4000,'Your file includes a gold star and its necessary supporting evidence.'),
 ('eternal_service','Eternal Service Commendation',10000,'Your commendation is valid without a stamp.')]],points={'win':6,'participation':1,'difficulty_cap':5,'performance_cap':4,'damage_divisor':500,'healing_divisor':350,'kill_cap':2}))
 wr('encounter_layers',encounter_layers())
 (P/'.world-locales.json').write_text(json.dumps(loc,ensure_ascii=False,indent=2)+'\n')
 print('Authored',len(CHAPTERS),'chapters,',sum(len(c[-1]) for c in CHAPTERS),'missions,',len(bs),'bosses,',len(RAID_BOSSES),'raids,',len(REG),'scene layer sets')
if __name__=='__main__':main()
