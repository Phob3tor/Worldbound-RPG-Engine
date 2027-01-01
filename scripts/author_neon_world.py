"""Neon Divide original game data; all signal and technical interactions fictional abstractions."""
from __future__ import annotations
import json,re,copy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C=ROOT/'modules/neon_divide/content'; B=ROOT/'modules/carnival_of_shadows/content'
C.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
LANGS=('de','fr','es','it')
loc={l:{} for l in LANGS}
def tr(*x):
    if len(x)==1 and isinstance(x[0],(tuple,list)):x=x[0]
    assert len(x)==5,x
    for i,l in enumerate(LANGS):loc[l][x[0]]=x[i+1]
    return x[0]
def title(x):return x.replace('_',' ').title()
def slug(x):return re.sub(r'[^a-z0-9]+','_',x.lower()).strip('_')
def base(n):return json.loads((B/(n+'.json')).read_text())
def rd(n):return json.loads((C/(n+'.json')).read_text())
def wr(n,d):(C/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def decorated(n,ext):return tr(n+ext[0],*[loc[l].get(n,n)+ext[i+1] for i,l in enumerate(LANGS)])
CL='street_samurai urban_mercenary corporate_enforcer chrome_brawler tactical_marksman security_specialist bodyguard drone_commander neural_operative signal_hacker digital_analyst network_guardian cyber_intelligence_specialist virtual_duelist synthetic_controller signal_disruptor cybernetic_surgeon implant_engineer biotechnician field_medic robotics_engineer systems_technician augmentation_specialist drone_engineer corporate_negotiator information_broker urban_nomad underground_journalist bioadaptation_specialist synthetic_philosopher'.split()
FORMS='humans lightly_augmented_humans cyborgs full_conversion_cyborgs androids synthetic_organisms bioengineered_humans clones transferred_minds digital_entities holographic_beings autonomous_machines'.split()
AFFILIATIONS='megacorporations street_syndicates ghost_network chrome_legion organic_resistance synthetic_collective black_market_federation neon_nomads biotech_consortium corporate_security underground_clinics digital_ascendants'.split()
MATS='cyberware_materials technical_components research_data biotech_resources district_marks polymer ceramic alloy optic_glass energy_cells smart_fabric interface_tokens'.split()
def rowlines(s):return [tuple(x.split('|')) for x in s.strip().splitlines()]
REG_NAMES=rowlines("""
lower_city|Lower City|Unterstadt|Ville basse|Ciudad baja|Città bassa
neon_market|Neon Market|Neonmarkt|Marché néon|Mercado neón|Mercato neon
chrome_quarter|Chrome Quarter|Chromviertel|Quartier chromé|Barrio cromado|Quartiere cromato
glass_district|Glass District|Glasviertel|Quartier de verre|Distrito de cristal|Distretto di vetro
synthetic_gardens|Synthetic Gardens|Synthetische Gärten|Jardins synthétiques|Jardines sintéticos|Giardini sintetici
signal_district|Signal District|Signalviertel|Quartier du signal|Distrito de señal|Distretto del segnale
biosector|Biosector|Biosektor|Biosecteur|Biosector|Biosettore
old_metro|Old Metro|Alte Metro|Ancien métro|Metro antiguo|Vecchia metro
industrial_basin|Industrial Basin|Industriebecken|Bassin industriel|Cuenca industrial|Bacino industriale
nomad_perimeter|Nomad Perimeter|Nomadenring|Périmètre nomade|Perímetro nómada|Perimetro nomade
entertainment_mile|Entertainment Mile|Vergnügungsmeile|Avenue du spectacle|Milla del espectáculo|Viale dello spettacolo
null_zone|Null Zone|Nullzone|Zone nulle|Zona nula|Zona nulla
""")
REG_DESC=rowlines("""
Sunlit concrete terraces, ordinary kitchens and an active community courtyard.|Sonnige Betonterrassen, Wohnküchen und ein belebter Gemeinschaftshof.|Terrasses ensoleillées, cuisines ordinaires et cour animée.|Terrazas soleadas, cocinas y patio comunitario animado.|Terrazze assolate, cucine e cortile comunitario animato.
Colourful market stalls sell purely fictional curiosities beneath a twilight canopy.|Bunte Stände unter einem Dämmerungsdach verkaufen fiktive Kuriositäten.|Des étals colorés proposent des curiosités fictives au crépuscule.|Puestos coloridos venden curiosidades ficticias al anochecer.|Bancarelle colorate vendono curiosità fittizie al crepuscolo.
Warm amber workshop windows surround quiet chrome-clad homes.|Warme bernsteinfarbene Werkstattfenster umgeben ruhige verchromte Häuser.|Des ateliers aux fenêtres ambrées entourent des maisons chromées.|Ventanas de talleres ámbar rodean hogares cromados.|Finestre ambrate di officine circondano case cromate.
Bright towers and planted office plazas reflect a clear midday sky.|Helle Türme und bepflanzte Büroplätze spiegeln einen klaren Mittagshimmel.|Tours lumineuses et places végétales reflètent un ciel de midi.|Torres claras y plazas ajardinadas reflejan el cielo del mediodía.|Torri luminose e piazze verdi riflettono il cielo di mezzogiorno.
Artificial streams and botanical conservatories welcome synthetic communities.|Künstliche Bäche und botanische Gewächshäuser empfangen synthetische Gemeinschaften.|Ruisseaux artificiels et serres accueillent les communautés synthétiques.|Arroyos artificiales e invernaderos acogen comunidades sintéticas.|Ruscelli artificiali e serre accolgono comunità sintetiche.
White signal halls and imaginary translucent virtual courtyards alternate with quiet offices.|Weiße Signalhallen und fiktive transparente virtuelle Höfe wechseln mit stillen Büros.|Halles blanches et cours virtuelles imaginaires alternent avec des bureaux calmes.|Salas blancas y patios virtuales imaginarios alternan con oficinas tranquilas.|Sale bianche e cortili virtuali immaginari si alternano a uffici tranquilli.
Daylit imagined laboratories adjoin greenhouses and bright recovery lounges.|Tageshelle fiktive Labore grenzen an Gewächshäuser und helle Ruheräume.|Laboratoires fictifs éclairés du jour jouxtent serres et salons calmes.|Laboratorios ficticios iluminados por el sol junto a invernaderos y salones.|Laboratori fittizi illuminati dal sole accanto a serre e sale tranquille.
Old station mosaics and empty platforms glow in restored amber lights.|Alte Stationsmosaike und leere Bahnsteige leuchten bernsteinfarben.|Mosaïques anciennes et quais vides brillent sous une lumière ambrée.|Mosaicos antiguos y andenes vacíos brillan con luz ámbar.|Mosaici antichi e banchine vuote brillano di luce ambrata.
Vast industrial galleries, geometric machinery and bright maintenance lounges.|Weite Industriehallen, geometrische Maschinen und helle Aufenthaltsräume.|Vastes galeries industrielles, machines géométriques et salons clairs.|Galerías industriales, máquinas geométricas y salones claros.|Gallerie industriali, macchine geometriche e sale luminose.
Open sunny plains and independent caravans gather near a low horizon.|Offene sonnige Ebenen und unabhängige Karawanen am niedrigen Horizont.|Plaines ensoleillées et caravanes indépendantes près de l’horizon.|Llanuras soleadas y caravanas independientes cerca del horizonte.|Pianure assolate e carovane indipendenti vicino all’orizzonte.
Lavender lounges, open-air concert terraces and colourful evening marquees.|Lavendelfarbene Lounges, Konzertterrassen und bunte Abendlichter.|Salons lavande, terrasses de concert et enseignes colorées.|Salones lavanda, terrazas de conciertos y luces coloridas.|Sale lavanda, terrazze per concerti e luci colorate.
A fictional unstable realm of abstract luminous shapes and distant calm refuges.|Ein fiktives instabiles Reich aus abstrakten Leuchtformen und fernen ruhigen Zufluchten.|Un royaume fictif instable de formes lumineuses et refuges calmes.|Un reino ficticio inestable de formas luminosas y refugios tranquilos.|Un regno fittizio instabile di forme luminose e rifugi tranquilli.
""")
AFFS='organic_resistance black_market_federation chrome_legion megacorporations synthetic_collective ghost_network biotech_consortium street_syndicates corporate_security neon_nomads underground_clinics digital_ascendants'.split()
REG={r[0]:dict(id=r[0],name=tr(*r[1:]),description=tr(*REG_DESC[i]),affiliation=AFFS[i],classes=CL[i*2:i*2+8]) for i,r in enumerate(REG_NAMES)}
FIDS='underground_clinic cyberware_workshop robotics_laboratory signal_control_center cybernetics_research_department biotech_laboratory training_facility drone_workshop medical_center information_exchange equipment_storage virtual_simulation_room residential_quarters operations_center'.split()
SCENES=['neon_hub']+list(REG)+FIDS
FAC_REG='lower_city chrome_quarter industrial_basin signal_district glass_district biosector lower_city industrial_basin synthetic_gardens neon_market nomad_perimeter signal_district entertainment_mile null_zone'.split()
SCENE_REG={k:k for k in REG};SCENE_REG['neon_hub']='lower_city';SCENE_REG.update(zip(FIDS,FAC_REG))
PALETTE=['#b5d3c7','#e8a9d2','#95aecb','#c7e8f4','#a6dfb0','#a4cafa','#b9d1ad','#d5a77c','#bbc0cb','#e3c697','#e1b5df','#aab4ea']
def color_for(scene):return PALETTE[list(REG).index(SCENE_REG[scene])]
# 50 separately authored stories; digital puzzles have no real-world procedures.
CHAPTER_NAMES=rowlines("""
Life Below the Neon|Leben unter Neon|La vie sous le néon|La vida bajo el neón|La vita sotto il neon
Chrome and Concrete|Chrom und Beton|Chrome et béton|Cromo y hormigón|Cromo e cemento
Ghosts in the Signal|Geister im Signal|Fantômes dans le signal|Fantasmas en la señal|Fantasmi nel segnale
Corporate Shadows|Konzernschatten|Ombres des entreprises|Sombras corporativas|Ombre aziendali
Human by Choice|Mensch aus Überzeugung|Humain par choix|Humano por elección|Umano per scelta
Beyond the Interface|Jenseits der Schnittstelle|Au-delà de l’interface|Más allá de la interfaz|Oltre l’interfaccia
The Synthetic Question|Die synthetische Frage|La question synthétique|La cuestión sintética|La questione sintetica
Fractured Systems|Zerbrochene Systeme|Systèmes fracturés|Sistemas fracturados|Sistemi fratturati
City of Divided Minds|Stadt geteilter Geister|Ville des esprits divisés|Ciudad de mentes divididas|Città di menti divise
Neon Divide|Neon Divide|Neon Divide|Neon Divide|Neon Divide
""")
MISSION_ROWS=rowlines("""
The Courtyard Council|Der Hofrat|Le conseil de la cour|El consejo del patio|Il consiglio del cortile|lower_city|influence_at_least|Neighbours disagree about access to a shared sunlit courtyard.|Nachbarn streiten über den Zugang zum sonnigen Gemeinschaftshof.|Des voisins débattent de l’accès à une cour ensoleillée.|Vecinos discrepan sobre el acceso al patio soleado.|I vicini discutono l’accesso al cortile assolato.
The Green Ticket|Die grüne Karte|Le billet vert|El billete verde|Il biglietto verde|neon_market|secure_item|A vendor offers an old travel keepsake with an unfamiliar name.|Ein Händler bietet ein altes Reiseandenken mit unbekanntem Namen an.|Un marchand offre un souvenir de voyage au nom inconnu.|Un vendedor ofrece un recuerdo de viaje con nombre desconocido.|Un mercante offre un ricordo di viaggio dal nome ignoto.
Rooms of Our Own|Eigene Räume|Des pièces à nous|Habitaciones propias|Stanze nostre|residential_quarters|solve_technical|Match imagined room emblems to the residents who chose them.|Ordne fiktive Raumsymbole den Bewohnern zu, die sie wählten.|Associez les emblèmes imaginaires aux habitants qui les ont choisis.|Asocia emblemas imaginarios con sus residentes.|Abbina emblemi immaginari ai residenti che li hanno scelti.
A Shared Promise|Ein gemeinsames Versprechen|Une promesse commune|Una promesa compartida|Una promessa comune|underground_clinic|link_information|Compare voluntary testimonies about the origin of the clinic.|Vergleiche freiwillige Aussagen über die Entstehung der Klinik.|Comparez des témoignages volontaires sur la création de la clinique.|Compara testimonios voluntarios sobre el origen de la clínica.|Confronta testimonianze volontarie sull’origine della clinica.
The Concrete Sentinel|Der Betonwächter|La sentinelle de béton|El centinela de hormigón|La sentinella di cemento|lower_city|resolve|A rival guardian demands a supervised fictional contest for the courtyard charter.|Ein rivalisierender Wächter verlangt einen beaufsichtigten Wettstreit um die Hofcharta.|Un gardien rival exige un concours fictif supervisé pour la charte.|Un guardián rival exige una competición ficticia supervisada por la carta.|Un guardiano rivale chiede una gara fittizia sorvegliata per la carta.
A Mirror of Chrome|Ein Chromspiegel|Un miroir de chrome|Un espejo de cromo|Uno specchio di cromo|chrome_quarter|secure_item|A resident lends a commemorative plate from their former body.|Ein Bewohner leiht eine Erinnerungsplatte seines früheren Körpers.|Un résident prête une plaque de son ancien corps.|Un residente presta una placa de su antiguo cuerpo.|Un residente presta una targa del corpo precedente.
Different Hands|Andere Hände|Des mains différentes|Manos diferentes|Mani diverse|cyberware_workshop|influence_at_least|An artisan and a client debate whether continuity depends on appearance.|Handwerker und Kunde debattieren, ob Kontinuität vom Aussehen abhängt.|Un artisan et un client débattent du lien entre continuité et apparence.|Artesano y cliente debaten si la continuidad depende de la apariencia.|Artigiano e cliente discutono se la continuità dipenda dall’aspetto.
The First Portrait|Das erste Porträt|Le premier portrait|El primer retrato|Il primo ritratto|chrome_quarter|link_information|Find where a voluntarily shared portrait belongs in a family archive.|Finde den Platz eines freiwillig geteilten Porträts im Familienarchiv.|Retrouvez la place d’un portrait partagé dans une archive familiale.|Ubica un retrato compartido en un archivo familiar.|Trova il posto di un ritratto condiviso in un archivio familiare.
A Brief Interruption|Eine kurze Unterbrechung|Une brève interruption|Una breve interrupción|Una breve interruzione|robotics_laboratory|survive|Maintain the group through a finite fictional simulation interval.|Halte die Gruppe während eines begrenzten fiktiven Simulationsintervalls zusammen.|Maintenez le groupe pendant une simulation fictive limitée.|Mantén el grupo durante una simulación ficticia limitada.|Mantieni il gruppo durante una simulazione fittizia limitata.
The Chrome Architect|Der Chromarchitekt|L’architecte chromé|El arquitecto cromado|L’architetto cromato|chrome_quarter|resolve|The architect offers a fictional design contest of adaptive bodies.|Der Architekt bietet einen fiktiven Wettstreit anpassungsfähiger Körper an.|L’architecte propose un concours fictif de corps adaptatifs.|El arquitecto propone un concurso ficticio de cuerpos adaptables.|L’architetto propone una gara fittizia di corpi adattabili.
The Signal Garden|Der Signalgarten|Le jardin du signal|El jardín de la señal|Il giardino del segnale|signal_district|solve_technical|Align coloured imaginary symbols to reveal a virtual botanical sculpture.|Ordne farbige fiktive Symbole zu einer virtuellen Pflanzenskulptur.|Alignez des symboles imaginaires en une sculpture végétale virtuelle.|Alinea símbolos imaginarios para una escultura vegetal virtual.|Allinea simboli immaginari in una scultura vegetale virtuale.
Five Missing Letters|Fünf fehlende Briefe|Cinq lettres manquantes|Cinco cartas perdidas|Cinque lettere mancanti|information_exchange|link_information|Match five consensually donated fictional memory fragments.|Ordne fünf freiwillig gespendete fiktive Erinnerungsfragmente.|Associez cinq fragments de mémoire fictifs donnés librement.|Asocia cinco fragmentos ficticios de memoria donados.|Abbina cinque frammenti di memoria fittizi donati.
The Voice at Noon|Die Mittagsstimme|La voix de midi|La voz del mediodía|La voce di mezzogiorno|signal_control_center|influence_at_least|A digital citizen requests recognition of their chosen name.|Ein digitaler Bürger bittet um Anerkennung seines gewählten Namens.|Un citoyen numérique demande la reconnaissance de son nom choisi.|Un ciudadano digital pide reconocer su nombre elegido.|Un cittadino digitale chiede il riconoscimento del proprio nome.
The Virtual Lantern|Die virtuelle Laterne|La lanterne virtuelle|La linterna virtual|La lanterna virtuale|virtual_simulation_room|solve_technical|Complete an invented colour sequence in a virtual lantern exhibition.|Vervollständige eine erfundene Farbfolge in einer virtuellen Laternenausstellung.|Complétez une suite de couleurs imaginaire dans une exposition virtuelle.|Completa una secuencia cromática imaginaria en una exposición virtual.|Completa una sequenza cromatica immaginaria in una mostra virtuale.
Neural Sovereign|Neuronaler Souverän|Souverain neural|Soberano neural|Sovrano neurale|signal_district|resolve|A self-appointed sovereign challenges independently chosen virtual forms.|Ein selbsternannter Souverän fordert unabhängig gewählte virtuelle Formen heraus.|Un souverain autoproclamé défie des formes virtuelles librement choisies.|Un soberano autoproclamado desafía formas virtuales elegidas libremente.|Un sovrano autoproclamato sfida forme virtuali scelte liberamente.
Lunch in the Plaza|Mittagessen auf der Plaza|Déjeuner sur la place|Almuerzo en la plaza|Pranzo in piazza|glass_district|influence_at_least|Office workers and synthetic neighbours negotiate a common rest area.|Bürokräfte und synthetische Nachbarn vereinbaren einen gemeinsamen Ruhebereich.|Employés et voisins synthétiques négocient un espace de repos commun.|Empleados y vecinos sintéticos negocian un descanso común.|Impiegati e vicini sintetici negoziano uno spazio di riposo comune.
The Transparent Ledger|Das transparente Buch|Le registre transparent|El registro transparente|Il registro trasparente|glass_district|link_information|Compare public fictional statements from three conflicting organisations.|Vergleiche öffentliche fiktive Aussagen dreier widersprüchlicher Organisationen.|Comparez les déclarations fictives publiques de trois organisations.|Compara declaraciones ficticias públicas de tres organizaciones.|Confronta dichiarazioni fittizie pubbliche di tre organizzazioni.
The Archive Seal|Das Archivsiegel|Le sceau des archives|El sello del archivo|Il sigillo dell’archivio|cybernetics_research_department|secure_item|An archivist voluntarily releases a symbolic plaque of the original charter.|Eine Archivarin überlässt freiwillig eine symbolische Plakette der ursprünglichen Charta.|Une archiviste confie une plaque symbolique de la charte originale.|Una archivera entrega una placa simbólica de la carta original.|Un’archivista consegna una targa simbolica della carta originale.
The Three Proposals|Die drei Vorschläge|Les trois propositions|Las tres propuestas|Le tre proposte|operations_center|solve_technical|Match fictional council emblems with their stated priorities.|Ordne fiktive Ratssymbole den erklärten Prioritäten zu.|Associez les emblèmes fictifs aux priorités déclarées.|Asocia emblemas ficticios con prioridades declaradas.|Abbina emblemi fittizi alle priorità dichiarate.
The Glass Arbiter|Der Glasrichter|L’arbitre de verre|El árbitro de cristal|L’arbitro di vetro|glass_district|resolve|A public simulation tournament decides who may convene the next hearing.|Ein öffentlicher Simulationswettstreit entscheidet, wer die nächste Anhörung einberuft.|Un tournoi simulé décide qui convoquera la prochaine audience.|Un torneo simulado decide quién convoca la próxima audiencia.|Un torneo simulato decide chi convoca la prossima udienza.
The Unaltered Signature|Die unveränderte Unterschrift|La signature intacte|La firma intacta|La firma intatta|lower_city|influence_at_least|A person choosing no modification seeks equal participation in the network.|Eine Person ohne Modifikationen sucht gleichberechtigte Teilnahme am Netzwerk.|Une personne sans modification souhaite participer à égalité.|Una persona sin modificación busca participación igualitaria.|Una persona senza modifiche cerca pari partecipazione.
A Living Orchard|Ein lebender Obstgarten|Un verger vivant|Un huerto vivo|Un frutteto vivo|synthetic_gardens|secure_item|Gardeners donate a decorative seed marker from their founding orchard.|Gärtner spenden einen dekorativen Samenmarker ihres Gründungsgartens.|Des jardiniers donnent un marqueur décoratif du verger fondateur.|Jardineros donan un marcador decorativo del huerto fundador.|Giardinieri donano un segnalino ornamentale del frutteto originario.
Tea with a Clone|Tee mit einem Klon|Thé avec un clone|Té con un clon|Tè con un clone|biosector|link_information|Two relatives with shared origins describe divergent lives and distinct hopes.|Zwei Verwandte gleicher Herkunft erzählen unterschiedliche Leben und Hoffnungen.|Deux proches aux origines communes racontent des vies divergentes.|Dos parientes de origen común narran vidas distintas.|Due parenti di origine comune raccontano vite diverse.
The Quiet Ward|Die stille Station|Le service paisible|La sala tranquila|Il reparto tranquillo|medical_center|survive|Stay with recovering companions during a bounded fictional emergency rehearsal.|Bleibe bei genesenden Gefährten während einer begrenzten fiktiven Notfallprobe.|Restez auprès des compagnons pendant un exercice d’urgence fictif.|Acompaña a los compañeros durante un ensayo de emergencia ficticio.|Resta con i compagni durante un’esercitazione fittizia.
Helix Prototype|Helix-Prototyp|Prototype Hélix|Prototipo Hélice|Prototipo Elica|biosector|resolve|A biomechanical participant demonstrates competing symbolic adaptation phases.|Ein biomechanischer Teilnehmer zeigt konkurrierende symbolische Anpassungsphasen.|Un participant biomécanique présente des phases symboliques d’adaptation.|Un participante biomecánico muestra fases simbólicas de adaptación.|Un partecipante biomeccanico mostra fasi simboliche di adattamento.
The Second Horizon|Der zweite Horizont|Le second horizon|El segundo horizonte|Il secondo orizzonte|signal_district|solve_technical|Arrange imaginary horizon emblems in a virtual installation.|Ordne fiktive Horizontsymbole in einer virtuellen Installation.|Arrangez des emblèmes imaginaires dans une installation virtuelle.|Ordena emblemas imaginarios en una instalación virtual.|Disponi emblemi immaginari in un’installazione virtuale.
An Empty Avatar|Ein leerer Avatar|Un avatar vide|Un avatar vacío|Un avatar vuoto|virtual_simulation_room|influence_at_least|A digital person wishes to exist without a visible humanoid representation.|Eine digitale Person möchte ohne humanoide Darstellung existieren.|Une personne numérique souhaite exister sans représentation humanoïde.|Una persona digital desea existir sin representación humanoide.|Una persona digitale vuole esistere senza rappresentazione umanoide.
The Chosen Memory|Die gewählte Erinnerung|Le souvenir choisi|El recuerdo elegido|Il ricordo scelto|signal_control_center|secure_item|A transferred mind lends a personal memory emblem for an exhibition.|Ein übertragenes Bewusstsein leiht ein persönliches Erinnerungssymbol für eine Ausstellung.|Un esprit transféré prête un emblème personnel pour une exposition.|Una mente transferida presta un emblema personal para una exposición.|Una mente trasferita presta un emblema personale per una mostra.
The Blue Commons|Die blaue Allmende|Les communs bleus|Los comunes azules|I beni comuni blu|signal_district|link_information|Compare voluntary pledges about access to the imagined shared virtual space.|Vergleiche freiwillige Zusagen zum Zugang zum fiktiven virtuellen Gemeinschaftsraum.|Comparez les engagements volontaires d’accès à l’espace virtuel fictif.|Compara acuerdos voluntarios de acceso al espacio virtual ficticio.|Confronta impegni volontari di accesso allo spazio virtuale fittizio.
The Absent Witness|Der abwesende Zeuge|Le témoin absent|El testigo ausente|Il testimone assente|signal_district|resolve|A holographic witness requests a bounded simulation to display another identity.|Ein holografischer Zeuge bittet um eine begrenzte Simulation einer anderen Identität.|Un témoin holographique demande une simulation limitée d’une autre identité.|Un testigo holográfico pide una simulación limitada de otra identidad.|Un testimone olografico chiede una simulazione limitata di un’altra identità.
The Open Conservatory|Das offene Gewächshaus|La serre ouverte|El invernadero abierto|La serra aperta|synthetic_gardens|influence_at_least|Organic and synthetic gardeners agree how to share a beautiful park.|Organische und synthetische Gärtner vereinbaren die gemeinsame Nutzung eines Parks.|Jardiniers organiques et synthétiques conviennent de partager un parc.|Jardineros orgánicos y sintéticos acuerdan compartir un parque.|Giardinieri organici e sintetici concordano la condivisione di un parco.
The Machine’s Birthday|Der Geburtstag der Maschine|L’anniversaire de la machine|El cumpleaños de la máquina|Il compleanno della macchina|industrial_basin|secure_item|An autonomous machine offers its self-selected birthday memento.|Eine autonome Maschine bietet ihr selbst gewähltes Geburtstagsandenken an.|Une machine autonome offre son souvenir d’anniversaire choisi.|Una máquina autónoma ofrece su recuerdo de cumpleaños elegido.|Una macchina autonoma offre il proprio ricordo di compleanno.
The Workshop Exhibition|Die Werkstattausstellung|L’exposition de l’atelier|La exposición del taller|La mostra dell’officina|drone_workshop|solve_technical|Pair fictional model exhibits to their invented decorative labels.|Ordne fiktive Modell-Exponate ihren erfundenen Schmuckschildern zu.|Associez des maquettes fictives à leurs étiquettes décoratives.|Asocia maquetas ficticias con sus rótulos decorativos.|Abbina modellini fittizi alle etichette decorative.
The Working Chorus|Der Arbeitschor|Le chœur des travailleurs|El coro laboral|Il coro dei lavoratori|industrial_basin|link_information|Record voluntary stories from retired industrial companions.|Sammle freiwillige Berichte pensionierter Industriebegleiter.|Recueillez les récits volontaires de compagnons industriels retraités.|Registra relatos voluntarios de compañeros industriales retirados.|Raccogli racconti volontari di compagni industriali in pensione.
The Silent Core|Der stille Kern|Le noyau silencieux|El núcleo silencioso|Il nucleo silenzioso|industrial_basin|resolve|A machine cycles through symbolic operating states in a public game.|Eine Maschine wechselt symbolische Betriebszustände in einem öffentlichen Spiel.|Une machine alterne des états symboliques dans un jeu public.|Una máquina alterna estados simbólicos en un juego público.|Una macchina alterna stati simbolici in un gioco pubblico.
The Forgotten Platform|Der vergessene Bahnsteig|Le quai oublié|El andén olvidado|La banchina dimenticata|old_metro|secure_item|A curator lends an obsolete transit emblem to the district archive.|Ein Kurator leiht ein altes Verkehrssymbol dem Bezirksarchiv.|Un conservateur prête un ancien emblème de transport aux archives.|Un conservador presta un antiguo emblema de transporte al archivo.|Un curatore presta un vecchio emblema di trasporto all’archivio.
Market of Soft Lights|Markt sanfter Lichter|Marché des lumières douces|Mercado de luces suaves|Mercato delle luci soffuse|neon_market|influence_at_least|Neighbourhood traders request a fair shared exhibition agreement.|Händler bitten um eine faire Vereinbarung zur gemeinsamen Ausstellung.|Des marchands demandent un accord équitable d’exposition commune.|Comerciantes piden un acuerdo justo de exposición común.|Commercianti chiedono un accordo equo per una mostra comune.
The Nomad Banner|Das Nomadenbanner|La bannière nomade|El estandarte nómada|Lo stendardo nomade|nomad_perimeter|link_information|Connect the different voluntarily shared journeys represented on a banner.|Verbinde die freiwillig geteilten Reisen, die ein Banner darstellt.|Reliez les voyages librement partagés représentés sur une bannière.|Une los viajes compartidos representados en un estandarte.|Collega i viaggi condivisi rappresentati su uno stendardo.
A Passing Storm|Ein vorüberziehender Sturm|Un orage passager|Una tormenta pasajera|Un temporale passeggero|nomad_perimeter|survive|Keep the expedition together during a short fictional weather interval.|Halte die Expedition während eines kurzen fiktiven Wetterintervalls zusammen.|Maintenez l’expédition unie pendant un bref épisode météo fictif.|Mantén unida la expedición durante un breve clima ficticio.|Mantieni unita la spedizione durante un breve evento meteo fittizio.
The Platform Custodian|Der Bahnsteigkurator|Le conservateur du quai|El custodio del andén|Il custode della banchina|old_metro|resolve|A former platform guardian issues a supervised historical simulation challenge.|Ein ehemaliger Bahnsteigwächter stellt eine beaufsichtigte historische Simulationsaufgabe.|Un ancien gardien propose une simulation historique supervisée.|Un antiguo guardián propone un desafío histórico simulado.|Un ex guardiano propone una simulazione storica sorvegliata.
A Song for Many Forms|Ein Lied für viele Formen|Une chanson aux multiples formes|Una canción para muchas formas|Una canzone per molte forme|entertainment_mile|influence_at_least|Performers seek a venue that acknowledges every chosen identity.|Artisten suchen einen Ort, der jede gewählte Identität anerkennt.|Des artistes cherchent un lieu reconnaissant chaque identité choisie.|Artistas buscan un lugar que reconozca cada identidad elegida.|Artisti cercano un luogo che riconosca ogni identità scelta.
The Shared Stage|Die gemeinsame Bühne|La scène partagée|El escenario compartido|Il palco condiviso|entertainment_mile|solve_technical|Arrange invented stage-colour tokens for a collaborative performance.|Ordne erfundene Bühnenfarbmarken für einen gemeinsamen Auftritt.|Arrangez les jetons de couleurs fictifs pour une prestation commune.|Ordena fichas cromáticas ficticias para una actuación común.|Disponi gettoni di colore fittizi per una performance comune.
The Empty Chair|Der leere Stuhl|La chaise vide|La silla vacía|La sedia vuota|glass_district|link_information|Collect fictional testimony about citizens who declined the invitation.|Sammle fiktive Aussagen über Bürger, die die Einladung ablehnten.|Recueillez des témoignages fictifs sur les citoyens ayant décliné l’invitation.|Recoge testimonios ficticios sobre quienes rechazaron la invitación.|Raccogli testimonianze fittizie sui cittadini che hanno declinato.
A City in Balance|Eine Stadt im Gleichgewicht|Une ville en équilibre|Una ciudad en equilibrio|Una città in equilibrio|operations_center|survive|Maintain the symbolic community meeting through a finite changing simulation.|Halte das symbolische Treffen durch eine begrenzte wechselnde Simulation aufrecht.|Maintenez la réunion symbolique pendant une simulation changeante limitée.|Mantén la reunión simbólica durante una simulación cambiante limitada.|Mantieni l’incontro simbolico durante una simulazione limitata mutevole.
The City’s Echo|Das Echo der Stadt|L’écho de la ville|El eco de la ciudad|L’eco della città|entertainment_mile|resolve|An animated civic emblem tests different visions of the future.|Ein animiertes Stadtsymbol prüft verschiedene Zukunftsvisionen.|Un emblème civique animé éprouve différentes visions de l’avenir.|Un emblema cívico animado pone a prueba distintas visiones del futuro.|Un emblema civico animato mette alla prova diverse visioni del futuro.
The Null Refuge|Die Nullzuflucht|Le refuge nul|El refugio nulo|Il rifugio nullo|null_zone|secure_item|A virtual caretaker offers a symbolic token representing a safe shared refuge.|Ein virtueller Betreuer bietet eine symbolische Marke einer sicheren Zuflucht an.|Un gardien virtuel offre un jeton symbolisant un refuge partagé.|Un cuidador virtual ofrece una ficha simbólica de refugio compartido.|Un custode virtuale offre un gettone simbolico di rifugio condiviso.
Unwritten Identities|Ungeschriebene Identitäten|Identités non écrites|Identidades no escritas|Identità non scritte|virtual_simulation_room|solve_technical|Assemble entirely invented identity glyphs into an open-ended fictional gallery.|Füge erfundene Identitätsglyphen zu einer offenen fiktiven Galerie zusammen.|Assemblez des glyphes d’identité inventés dans une galerie fictive ouverte.|Reúne glifos inventados en una galería ficticia abierta.|Assembla glifi inventati in una galleria fittizia aperta.
The Right to Differ|Das Recht auf Unterschied|Le droit à la différence|El derecho a diferir|Il diritto alla differenza|null_zone|influence_at_least|Invite several independent minds to describe their own future without compulsion.|Lade unabhängige Geister ein, ihre Zukunft ohne Zwang zu beschreiben.|Invitez des esprits indépendants à décrire leur avenir sans contrainte.|Invita a mentes independientes a describir su futuro sin obligación.|Invita menti indipendenti a descrivere il futuro senza costrizione.
One Last Interval|Ein letztes Intervall|Un dernier intervalle|Un último intervalo|Un ultimo intervallo|null_zone|survive|Protect fictional virtual companions until their public exhibition concludes.|Schütze fiktive virtuelle Gefährten bis zum Ende ihrer Ausstellung.|Protégez les compagnons virtuels fictifs jusqu’à la fin de leur exposition.|Protege a compañeros virtuales ficticios hasta terminar su exposición.|Proteggi compagni virtuali fittizi fino alla fine della mostra.
The Divided Mind|Der geteilte Geist|L’esprit divisé|La mente dividida|La mente divisa|null_zone|resolve|Competing manifestations meet in a final symbolic tournament over self-determination.|Konkurrierende Manifestationen treffen im letzten symbolischen Wettstreit um Selbstbestimmung aufeinander.|Des manifestations rivales jouent un tournoi symbolique final sur l’autodétermination.|Manifestaciones rivales se reúnen en un torneo simbólico final de autodeterminación.|Manifestazioni rivali si incontrano in un torneo simbolico finale sull’autodeterminazione.
""")
CHAPTERS=[(n,tuple(MISSION_ROWS[i*5][7:]),MISSION_ROWS[i*5:i*5+5]) for i,n in enumerate(CHAPTER_NAMES)]
# Each boss has contrasting, threshold-gated game states.
BOSS_ROWS=rowlines("""
concrete_sentinel|The Concrete Sentinel|Der Betonwächter|La sentinelle de béton|El centinela de hormigón|La sentinella di cemento|lower_city|bodyguard|humans|shield,pulse,repair|kinetic
chrome_architect|The Chrome Architect|Der Chromarchitekt|L’architecte chromé|El arquitecto cromado|L’architetto cromato|chrome_quarter|implant_engineer|cyborgs|shield,resource_drain,pulse_debuff,repair|electrical
neural_sovereign|Neural Sovereign|Neuronaler Souverän|Souverain neural|Soberano neural|Sovrano neurale|signal_district|virtual_duelist|digital_entities|summon,resource_drain,shield,pulse|digital
glass_arbiter|The Glass Arbiter|Der Glasrichter|L’arbitre de verre|El árbitro de cristal|L’arbitro di vetro|glass_district|corporate_negotiator|humans|debuff,purge,shield|energy
helix_prototype|Helix Prototype|Helix-Prototyp|Prototype Hélix|Prototipo Hélice|Prototipo Elica|biosector|bioadaptation_specialist|synthetic_organisms|repair,pulse_debuff,purge,shield|biological
absent_witness|The Absent Witness|Der abwesende Zeuge|Le témoin absent|El testigo ausente|Il testimone assente|signal_district|synthetic_philosopher|holographic_beings|summon,shield,debuff|digital
silent_core|The Silent Core|Der stille Kern|Le noyau silencieux|El núcleo silencioso|Il nucleo silenzioso|industrial_basin|systems_technician|autonomous_machines|shield,pulse,resource_drain,repair|energy
platform_custodian|The Platform Custodian|Der Bahnsteigkurator|Le conservateur du quai|El custodio del andén|Il custode della banchina|old_metro|security_specialist|full_conversion_cyborgs|shield,drain,feedback|physical
city_echo|The City’s Echo|Das Echo der Stadt|L’écho de la ville|El eco de la ciudad|L’eco della città|entertainment_mile|neural_operative|holographic_beings|summon,pulse,resource_drain|energy
market_chorus|The Market Chorus|Der Marktchor|Le chœur du marché|El coro del mercado|Il coro del mercato|neon_market|information_broker|lightly_augmented_humans|debuff,purge,pulse|digital
orchard_keeper|The Orchard Keeper|Der Gartenhüter|Le gardien du verger|El guardián del huerto|Il custode del frutteto|synthetic_gardens|biotechnician|bioengineered_humans|repair,shield,pulse|biological
perimeter_envoy|The Perimeter Envoy|Der Ringgesandte|L’émissaire du périmètre|El enviado del perímetro|L’inviato del perimetro|nomad_perimeter|urban_nomad|clones|purge,drain,shield|kinetic
clinic_curator|The Clinic Curator|Der Klinikkurator|Le conservateur de la clinique|El curador de la clínica|Il curatore della clinica|underground_clinic|cybernetic_surgeon|humans|repair,purge,debuff|energy
prism_director|The Prism Director|Der Prismadirektor|Le directeur du prisme|El director del prisma|Il direttore del prisma|glass_district|corporate_enforcer|androids|shield,pulse_debuff,feedback|electrical
gentle_engine|The Gentle Engine|Die sanfte Maschine|La machine douce|La máquina amable|La macchina gentile|industrial_basin|drone_engineer|transferred_minds|summon,repair,shield|thermal
divided_mind|The Divided Mind|Der geteilte Geist|L’esprit divisé|La mente dividida|La mente divisa|null_zone|synthetic_controller|digital_entities|summon,pulse_debuff,resource_drain,summon|digital
""")
BOSS_DESC={r[0]:r[1:] for r in rowlines('concrete_sentinel|A former community guardian rotates between shielding, pulse and renewal game states.|Ein ehemaliger Gemeinschaftswächter wechselt Schutz-, Impuls- und Erneuerungszustände.|Un ancien gardien alterne protection, impulsion et renouveau.|Un antiguo guardián alterna protección, pulso y renovación.|Un ex guardiano alterna protezione, impulso e rinnovamento.\nchrome_architect|A modified designer shifts among four symbolic implant states: shield, reserve shift, interference and renewal.|Ein modifizierter Designer wechselt vier symbolische Implantatzustände: Schutz, Reservewechsel, Interferenz und Erneuerung.|Un concepteur modifié alterne quatre états symboliques : protection, réserve, interférence et renouveau.|Un diseñador modificado alterna cuatro estados simbólicos: protección, reserva, interferencia y renovación.|Un progettista modificato alterna quattro stati simbolici: protezione, riserva, interferenza e rinnovamento.\nneural_sovereign|A digital consciousness changes game manifestation, briefly calls a projection, shifts reserves and shields itself before the final pulse.|Ein digitales Bewusstsein wechselt seine Spielmanifestation, ruft kurz eine Projektion, verschiebt Reserven und schützt sich vor dem letzten Impuls.|Une conscience numérique change de manifestation, appelle brièvement une projection, modifie ses réserves puis se protège avant l’impulsion finale.|Una conciencia digital cambia de manifestación, llama brevemente una proyección, altera reservas y se protege antes del pulso final.|Una coscienza digitale cambia manifestazione, richiama una proiezione temporanea, altera riserve e si protegge prima dell’impulso finale.\nglass_arbiter|A public simulation host introduces conflicting conditions, clears them and presents a protected final state.|Ein öffentlicher Simulationsleiter führt widersprüchliche Zustände ein, bereinigt sie und zeigt einen geschützten Endzustand.|Un hôte de simulation introduit des états contradictoires, les efface puis présente un état protégé.|Un anfitrión de simulación introduce estados contradictorios, los elimina y presenta un estado protegido.|Un ospite di simulazione introduce stati conflittuali, li elimina e presenta uno stato protetto.\nhelix_prototype|An experimental biomechanical citizen changes symbolic adaptation phases: renewal, interference, cleansing and protection.|Ein experimenteller biomechanischer Bürger wechselt symbolische Anpassungsphasen: Erneuerung, Interferenz, Reinigung und Schutz.|Un citoyen biomécanique expérimental alterne renouveau, interférence, purification et protection.|Un ciudadano biomecánico experimental alterna renovación, interferencia, limpieza y protección.|Un cittadino biomeccanico sperimentale alterna rinnovamento, interferenza, purificazione e protezione.\nabsent_witness|A holographic witness briefly manifests a separate companion, then shields and changes symbolic conditions.|Ein holografischer Zeuge manifestiert kurz einen Begleiter, schützt sich und wechselt symbolische Zustände.|Un témoin holographique manifeste brièvement un compagnon, se protège et change les états symboliques.|Un testigo holográfico manifiesta un compañero breve, se protege y cambia condiciones simbólicas.|Un testimone olografico manifesta un compagno temporaneo, si protegge e cambia condizioni simboliche.\nsilent_core|An autonomous machine alternates four defensive and offensive game states: shield, pulse, reserve shift and repair.|Eine autonome Maschine wechselt vier defensive und offensive Spielzustände: Schutz, Impuls, Reservewechsel und Reparatur.|Une machine autonome alterne quatre états de jeu : bouclier, impulsion, réserve et réparation.|Una máquina autónoma alterna cuatro estados de juego: escudo, pulso, reserva y reparación.|Una macchina autonoma alterna quattro stati di gioco: scudo, impulso, riserva e riparazione.\nplatform_custodian|A retired transport guardian presents protection, fading reserves and reflected momentum in a historical simulation.|Ein pensionierter Verkehrswächter präsentiert Schutz, schwindende Reserven und reflektierte Dynamik in einer historischen Simulation.|Un gardien des transports retraité présente protection, réserve déclinante et réflexion.|Un guardián de transporte retirado presenta protección, reserva menguante y reflejo.|Un guardiano dei trasporti pensionato presenta protezione, riserva calante e riflessione.\ncity_echo|A civic hologram displays a fleeting companion and changing symbolic city conditions.|Ein Stadthologramm zeigt einen flüchtigen Begleiter und wechselnde symbolische Stadtzustände.|Un hologramme civique présente un compagnon fugace et des états urbains symboliques.|Un holograma cívico muestra un compañero fugaz y condiciones urbanas simbólicas.|Un ologramma civico presenta un compagno fugace e condizioni urbane simboliche.\nmarket_chorus|An information broker tests how the team adapts to conflicting, clear and changing game states.|Ein Informationshändler prüft Anpassung an widersprüchliche, klare und wechselnde Spielzustände.|Un courtier teste l’adaptation aux états contradictoires, clairs et changeants.|Un intermediario prueba la adaptación a estados contradictorios, claros y cambiantes.|Un intermediario prova l’adattamento a stati conflittuali, chiari e mutevoli.\norchard_keeper|A gardener protects a symbolic botanical exhibit through recovery and pulse phases.|Ein Gärtner schützt eine symbolische Botanikschau durch Erholung und Impulse.|Un jardinier protège une exposition botanique symbolique par récupération et impulsions.|Un jardinero protege una muestra botánica simbólica mediante recuperación y pulsos.|Un giardiniere protegge una mostra botanica simbolica con recupero e impulsi.\nperimeter_envoy|A traveller changes symbolic reserves and finishes with a protective state.|Ein Reisender verändert symbolische Reserven und endet im Schutzzustand.|Un voyageur modifie des réserves symboliques et termine sous protection.|Un viajero altera reservas simbólicas y termina protegido.|Un viaggiatore modifica riserve simboliche e termina protetto.\nclinic_curator|A clinic volunteer tests fictional renewal, cleansing and temporary conditions.|Ein Klinikfreiwilliger prüft fiktive Erneuerung, Reinigung und Zeitzustände.|Un bénévole teste le renouveau, la purification et les états temporaires fictifs.|Un voluntario prueba renovación, limpieza y estados temporales ficticios.|Un volontario prova rinnovamento, purificazione e condizioni temporanee fittizie.\nprism_director|A director cycles through shielding and interference before a reflective game state.|Ein Direktor durchläuft Schutz und Interferenz vor einem reflektierenden Spielzustand.|Un directeur alterne protection et interférence avant un état réflexif.|Un director alterna protección e interferencia antes de un estado reflejo.|Un direttore alterna protezione e interferenza prima di uno stato riflessivo.\ngentle_engine|A transferred mind calls a temporary repair companion before adopting renewal and protection states.|Ein übertragenes Bewusstsein ruft einen vorübergehenden Reparaturbegleiter vor Erneuerung und Schutz.|Un esprit transféré appelle un compagnon temporaire avant renouveau et protection.|Una mente transferida llama un compañero temporal antes de renovación y protección.|Una mente trasferita richiama un compagno temporaneo prima di rinnovamento e protezione.\ndivided_mind|Competing digital manifestations appear as a bounded decoy and projection, separated by interference and reserve shifts.|Konkurrierende digitale Manifestationen erscheinen als begrenztes Trugbild und Projektion, getrennt durch Interferenz und Reservewechsel.|Des manifestations numériques rivales apparaissent comme leurre et projection limités, séparés par interférence et réserve.|Manifestaciones digitales rivales aparecen como señuelo y proyección limitados, separados por interferencia y reserva.|Manifestazioni digitali rivali appaiono come esca e proiezione limitate, separate da interferenza e riserve.')}
PH_ROWS=rowlines("""
shield|Protective State|Schutzzustand|État protecteur|Estado protector|Stato protettivo|A symbolic game shield appears for a bounded phase.|Ein symbolisches Spielschild erscheint begrenzt.|Un bouclier de jeu symbolique apparaît brièvement.|Aparece un escudo simbólico temporal.|Appare uno scudo simbolico temporaneo.
pulse|Changing State|Zustandswechsel|État changeant|Estado cambiante|Stato mutevole|A finite game-wide pulse changes the encounter rhythm.|Ein begrenzter Spielimpuls ändert den Rhythmus.|Une impulsion de jeu limitée change le rythme.|Un pulso de juego limitado cambia el ritmo.|Un impulso di gioco limitato cambia il ritmo.
repair|Renewal State|Erneuerung|Renouveau|Renovación|Rinnovamento|A modest fictional recovery occurs.|Eine kleine fiktive Erholung tritt ein.|Une récupération fictive modeste survient.|Ocurre una recuperación ficticia modesta.|Avviene un recupero fittizio modesto.
resource_drain|Reserve Shift|Reservewechsel|Variation de réserve|Cambio de reserva|Cambio di riserva|An imaginary bounded resource briefly changes.|Eine begrenzte fiktive Ressource ändert sich kurz.|Une ressource fictive limitée change brièvement.|Una reserva ficticia limitada cambia brevemente.|Una riserva fittizia limitata cambia brevemente.
pulse_debuff|Uncertain State|Unsicherer Zustand|État incertain|Estado incierto|Stato incerto|A symbolic temporary condition accompanies a game pulse.|Ein symbolischer Zeitzustand begleitet einen Spielimpuls.|Un état symbolique temporaire accompagne une impulsion.|Un estado simbólico temporal acompaña un pulso.|Una condizione simbolica temporanea accompagna un impulso.
summon|Temporary Manifestation|Vorübergehende Manifestation|Manifestation temporaire|Manifestación temporal|Manifestazione temporanea|An auxiliary fictional companion appears for a limited number of rounds.|Ein fiktiver Begleiter erscheint für begrenzte Runden.|Un compagnon fictif apparaît pour un nombre limité de tours.|Aparece un compañero ficticio durante rondas limitadas.|Un compagno fittizio appare per turni limitati.
debuff|Conflicting State|Widersprüchlicher Zustand|État conflictuel|Estado conflictivo|Stato conflittuale|A short-lived symbolic status changes a participant’s game statistics.|Ein kurzlebiger symbolischer Zustand ändert Spielwerte.|Un état symbolique bref modifie les statistiques du jeu.|Un estado simbólico breve cambia estadísticas del juego.|Uno stato simbolico breve modifica statistiche di gioco.
purge|Clear State|Klarer Zustand|État clair|Estado claro|Stato chiaro|The encounter clears a bounded fictional status.|Die Begegnung entfernt einen begrenzten fiktiven Zustand.|La rencontre élimine un état fictif limité.|El encuentro elimina un estado ficticio limitado.|L’incontro rimuove uno stato fittizio limitato.
drain|Fading Reserve|Schwindende Reserve|Réserve déclinante|Reserva menguante|Riserva calante|A fictional reserve decreases temporarily.|Eine fiktive Reserve sinkt vorübergehend.|Une réserve fictive diminue temporairement.|Una reserva ficticia disminuye temporalmente.|Una riserva fittizia diminuisce temporaneamente.
feedback|Reflection State|Reflexionszustand|État de réflexion|Estado de reflejo|Stato di riflessione|A bounded game effect reflects the contest’s momentum.|Ein begrenzter Spieleffekt spiegelt den Wettstreit wider.|Un effet de jeu limité reflète le rythme du concours.|Un efecto de juego limitado refleja el ritmo del concurso.|Un effetto di gioco limitato riflette il ritmo della gara.
""")
PH={r[0]:(tr(*r[1:6]),tr(*r[6:])) for r in PH_ROWS}
def phases(ops,damage,i):
    out=[]
    for j,op in enumerate(ops):
        n,d=PH[op]
        p=dict(name=n,description=d,telegraph=d,threshold=([1,.73,.46,.24] if len(ops)==4 else [1,.62,.28])[j],mechanic=op,power=2 if op=='resource_drain' else 1 if op in ('drain','purge','debuff','summon') else .09 if op=='shield' else .05 if op=='repair' else .065,defense=round(1.11-.052*j,2),attack=round(.98+.037*j,2),initiative=round(1+.02*j,2))
        if op in ('feedback','pulse','pulse_debuff','strike'):p['damage_type']=damage
        if op in ('debuff','pulse_debuff'):p['status']=['system_glitch','signal_disrupted','weakened','neural_fatigue','thermal_stress'][i%5]
        if op=='resource_drain':p['resource']=['focus','neural_headroom','stamina'][i%3]
        if op=='shield':p['entry_shield']=.06
        if op=='summon':p['summon']=['neon_projection','neon_decoy','neon_repair_drone','neon_support_drone'][0 if i==2 else (1 if j==0 else 0) if i==15 else 2 if i==14 else 3]
        out.append(p)
    return out
_cache={}
def id_candidates(data,scene):
    if scene in _cache:return _cache[scene]
    troupe=REG[SCENE_REG[scene]]['affiliation'];g={'affiliation':troupe}
    pref=REG[SCENE_REG[scene]]['classes'];rows=[]
    for sp,profile in data['species'].items():
        for t in profile['subtypes']:
            legal=sorted(candidates(sp,t['id'],data=data,groups=g))
            if legal:rows.append((sp,t,legal,[c for c in pref if c in legal] or legal))
    assert rows,(scene,troupe)
    _cache[scene]=(g,rows);return g,rows
def identity(data,scene,ix,preferred=None,sp_wanted=None):
    g,valid=id_candidates(data,scene)
    if preferred:
        exact=[p for p in valid if preferred in p[2] and (sp_wanted is None or p[0]==sp_wanted)]
        if not exact:
            # Bosses with exact intended class/form use another compatible troupe
            # when a guest is appearing in a city not normally home to that troupe.
            for troup in AFFILIATIONS:
                group={'affiliation':troup}
                exact=[(sp,t,[preferred],[preferred]) for sp,p in data['species'].items() for t in p['subtypes'] if (sp_wanted is None or sp==sp_wanted) and preferred in candidates(sp,t['id'],data=data,groups=group)]
                if exact:g=group;break
        if exact:valid=exact
    elif sp_wanted:
        exact=[p for p in valid if p[0]==sp_wanted]
        if exact:valid=exact
    fs=sorted({p[0] for p in valid});sp=fs[ix%len(fs)];op=[p for p in valid if p[0]==sp];_,t,legal,cs=op[(ix//len(fs))%len(op)]
    cl=preferred if preferred in legal else cs[ix%len(cs)]
    return dict(faction_id=sp,archetype=cl,subtype=t['id'],form=t['forms'][0]['value'],groups=g,gender='female' if ix%2==0 else 'male')
FN=[['Amina','Aya','Mara','Celia','Nora','Rita','Alma','Sylvia','Dana','Vera','Robin','Margot','Elise','Irene','Kira','Yara'],['Idris','Walter','Victor','Vincent','Andre','Leon','Claude','Basil','Ivo','Jules','Arden','Kai','Caspian','Oskar','Emil','Zoltan']]
LN=['Morrow','Dawson','Quill','Fenn','Harlow','Harbour','Larkin','Vance','Merrit','Bramwell','Merrick','Frost','Aster','Vale','Hart','Denholm','Mercer','Lark','Raven','Moss','Farr','Carter','Penn','Bell','Ashwood','Norwood','Rowan']
ADJ=['Copper','Violet','Velvet','Indigo','Pastel','Silver','Golden','Crimson','Amber','Mercury','Lemon','Tangerine','Azure','Peach','Ivory','Cobalt','Coral','Mint','Cyan','Fuchsia','Magenta','Plum','Copperlight','Blueglass']
NOUN=dict(zip(FORMS,['Citizen','Resident','Artisan','Companion','Sculptor','Gardener','Botanist','Neighbour','Witness','Echo','Prism','Machine']))
used=set()
def opponent_name(ide,ix):
    sp=ide['faction_id']
    for off in range(1000):
        j=ix+off
        if sp in FORMS[:4]+['bioengineered_humans','clones']:
            fn=FN[0 if ide['gender']=='female' else 1];n=fn[j%len(fn)]+' '+LN[(j//len(fn)+j*3)%len(LN)]
        else:n='The '+ADJ[j%len(ADJ)]+' '+NOUN[sp]+(' '+str(1+j//len(ADJ)) if j>=len(ADJ) else '')
        if n not in used:used.add(n);return n
    raise AssertionError('opponent names exhausted')
def portrait(data,ide,n,scene):
    p=data['species'][ide['faction_id']];t=next(t for t in p['subtypes'] if t['id']==ide['subtype'])
    hint=(t.get('portrait_hint') or p.get('portrait_hint') or p.get('description','')).strip(' .;')
    return f"An original fictional near-future citizen called {n}. {hint}. The scene evokes {REG[SCENE_REG[scene]]['name']}. Preserve the specified body form and anatomy, no unauthorized implants, recognizable real person, weapons or technical schematics."
def boss_defs(data):
    out=[]
    for i,row in enumerate(BOSS_ROWS):
        id=row[0]; n=tr(*row[1:6]); scene,cl,sp,op,damage=row[6:];ops=op.split(','); d=tr(*BOSS_DESC[id]);ide=identity(data,scene,i,cl,sp);mini=identity(data,scene,i+11);rank=min(6,2+i//3);lvl=min(data['rarity'][rank-1]['max_level'],6+i*7)
        sid='boss_'+id.lower();sn=decorated(n,(' District Collection',' – Bezirkskollektion',' – collection de quartier',' – colección del distrito',' – collezione distrettuale'))
        out.append(dict(id=sid,name=n,description=d,background=scene,color=color_for(scene),**ide,**{'minion_'+k:v for k,v in mini.items()},rank=rank,level=lvl,hp_factor=round(1.42+.04*(i%4)+.14*(i>=8),2),attack_factor=round(.9+.035*(i%4),2),portrait_hint=portrait(data,ide,n,scene),set_id=sid+'_set',set_name=sn,resistances={damage:.15,'physical' if damage!='physical' else 'energy':-.08},phases=phases(ops,damage,i)))
    return out
GOALS={
 'solve_technical':tr('Resolve the symbolic puzzle','Symbolisches Rätsel lösen','Résoudre l’énigme symbolique','Resolver el enigma simbólico','Risolvere l’enigma simbolico'),
 'link_information':tr('Compare voluntary records','Freiwillige Berichte vergleichen','Comparer les récits volontaires','Comparar relatos voluntarios','Confrontare racconti volontari'),
 'secure_item':tr('Receive the chosen keepsake','Gewähltes Erinnerungsstück erhalten','Recevoir le souvenir choisi','Recibir el recuerdo elegido','Ricevere il ricordo scelto'),
 'influence_at_least':tr('Reach voluntary agreement','Freiwillige Zustimmung erzielen','Obtenir un accord volontaire','Lograr acuerdo voluntario','Ottenere accordo volontario'),
 'survive':tr('Endure the programmed interval','Simulationsintervall überstehen','Tenir pendant l’intervalle','Resistir el intervalo','Resistere all’intervallo'),
}
FINAL_BOSS={i:i for i in range(9)}|{9:15}
def build_campaign(data,bs):
    out=[];seq=0
    for ci,(n,story,missions) in enumerate(CHAPTERS):
        ch=dict(id=slug(n[0]),name=tr(*n),story=tr(*story),background=missions[0][5],color=color_for(missions[0][5]),missions=[])
        for mi,row in enumerate(missions):
            n=tr(*row[:5]);scene,goal=row[5:7];story=tr(*row[7:]);rank=min(6,1+seq//8);lvl=min(data['rarity'][rank-1]['max_level'],1+seq*2);size=min(5,2+seq//14)
            d=dict(id=slug(n),name=n,story=story,rank=rank,level=lvl,size=size,reward=8+seq*3,background=scene,difficulty='normal' if seq<25 else 'hard' if seq<43 else 'expert',round_limit=48 if seq<24 else 60,encounter=[])
            if goal!='resolve':
                kind='rating_at_least' if goal=='rating' else goal
                target={'solve_technical':2+ci//3,'link_information':2+ci//3,'secure_item':1,'influence_at_least':3+ci//2,'survive':3+ci//3,'rating_at_least':35+ci}[kind]
                obj=dict(id=kind,name=GOALS[kind],kind=kind,target=target)
                if goal=='rating':obj['rounds']=2+ci//5
                d['conditions']={'operations':{'objectives':[obj],'allow_defeat':False,'logic':'all','mission_type':'social' if goal=='rating' else 'negotiation' if goal=='influence_at_least' else 'information' if goal in ('link_information','solve_technical','secure_item') else 'general',**({'negotiation':True} if goal in ('link_information','solve_technical','secure_item','influence_at_least') else {})}}
            for i in range(size):
                ide=identity(data,scene,seq*5+i);name=opponent_name(ide,seq*5+i);res={}
                if mi==4 and goal=='resolve' and i==0:
                    b=bs[FINAL_BOSS[ci]]
                    ide={k:b[k] for k in ('faction_id','archetype','subtype','form','groups','gender')}
                    name=b['name'];res=b['resistances']
                    d['boss']={k:copy.deepcopy(b[k]) for k in ('id','name','color','hp_factor','attack_factor','phases','set_id','set_name')}
                d['encounter'].append(dict(name=name,appearance=portrait(data,ide,name,scene),level=max(1,lvl-i//2),**ide,resistances=res))
            ch['missions'].append(d);seq+=1
        out.append(ch)
    return out
def raids(bs):
    out=[]
    tail=[tr('Entry Simulation','Eingangssimulation','Simulation d’entrée','Simulación de entrada','Simulazione d’ingresso'),tr('Changing Context','Wechselnder Kontext','Contexte changeant','Contexto cambiante','Contesto mutevole'),tr('Final Contest','Finalwettstreit','Concours final','Concurso final','Gara finale')]
    desc=[tr('Enter an abstract fictional simulation with the group.','Betritt mit der Gruppe eine abstrakte fiktive Simulation.','Entrez dans une simulation fictive abstraite.','Entra en una simulación ficticia abstracta.','Entra in una simulazione fittizia astratta.'),tr('Encounter changed symbolic game conditions and recover between stages.','Erlebe veränderte symbolische Spielbedingungen und erhole dich zwischen Phasen.','Rencontrez des conditions symboliques modifiées et récupérez entre phases.','Encuentra condiciones simbólicas distintas y recupérate entre fases.','Incontra condizioni simboliche diverse e recupera fra le fasi.')]
    mods=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','charged'],['fast_enemy','supply'],['fortified','drained'],['slow_field','reinforced'],['charged','exposed_enemy']]
    for i,b in enumerate(bs[8:]):
        id='legendary_'+b['id'].removeprefix('boss_')
        set_name=decorated(b['name'],(' Legendary District Collection',' – legendäre Bezirkskollektion',' – collection légendaire du quartier',' – colección legendaria del distrito',' – collezione distrettuale leggendaria'))
        st=[]
        for j in range(3):
            n=tr(b['name']+': '+tail[j],*[loc[l][b['name']]+': '+loc[l][tail[j]] for l in LANGS])
            st.append(dict(id=id+'_stage_'+str(j+1),name=n,description=desc[j] if j<2 else b['description'],background=b['background'] if j!=1 else list(REG)[(i+5)%len(REG)],rank=b['rank'],level=max(1,b['level']-3*(2-j)),size=min(5,2+i//3),difficulty='normal' if i<4 else 'hard',round_limit=65,recovery=0 if j==0 else .17,modifiers=mods[(i+j)%len(mods)],**(dict(boss_id=b['id'],boss_tier='street') if j==2 else {})))
        out.append(dict(id=id,name=b['name'],description=b['description'],background=b['background'],color=b['color'],set_name=set_name,set_id=id+'_set',reward=125+i*22,stages=st))
    return out
SLOT_TEXT="""main_hand|Main Hand|Haupthand|Main principale|Mano principal|Mano primaria|attack
off_hand|Off Hand|Nebenhand|Main secondaire|Mano secundaria|Mano secondaria|defense
headwear|Headwear|Kopfbedeckung|Coiffe|Tocado|Copricapo|status_resistance
upper_body|Upper Body|Oberkörper|Torse|Torso|Busto|hp
outerwear|Outerwear|Oberbekleidung|Veste|Abrigo|Giacca|defense
legwear|Legwear|Beinbekleidung|Jambes|Piernas|Gambe|initiative
footwear|Footwear|Schuhe|Chaussures|Calzado|Calzature|initiative
gloves|Gloves|Handschuhe|Gants|Guantes|Guanti|accuracy
utility_belt|Utility Belt|Nutzgürtel|Ceinture utilitaire|Cinturón multiuso|Cintura multiuso|evasion
class_equipment|Class Equipment|Klassenausrüstung|Équipement de classe|Equipo de clase|Attrezzatura di classe|attack
technical_accessory|Technical Accessory|Technikzubehör|Accessoire technique|Accesorio técnico|Accessorio tecnico|status_accuracy
personal_keepsake|Personal Keepsake|Persönliches Andenken|Souvenir personnel|Recuerdo personal|Ricordo personale|status_resistance
protective_equipment|Protective Equipment|Schutzausrüstung|Équipement protecteur|Equipo protector|Equipaggiamento protettivo|defense
interface_module|External Interface|Externes Interface|Interface externe|Interfaz externa|Interfaccia esterna|attack
external_frame|External Frame|Außenrahmen|Cadre externe|Marco externo|Telaio esterno|hp
sensor_mount|External Sensor Mount|Externer Sensorhalter|Support de capteur externe|Soporte externo de sensor|Supporto sensore esterno|accuracy
projection_focus|Projection Focus|Projektionsfokus|Focus de projection|Foco de proyección|Focus di proiezione|status_resistance"""
SLOT_ROWS=[(x[0],x[1:6],x[6]) for x in rowlines(SLOT_TEXT)];SLOTS=[s[0] for s in SLOT_ROWS]
MATERIAL_ROWS="""cyberware_materials|Cyberware Materials|Cyberware-Material|Matériaux cybernétiques|Materiales cibernéticos|Materiali cibernetici
technical_components|Technical Components|Technikkomponenten|Composants techniques|Componentes técnicos|Componenti tecnici
research_data|Research Data|Forschungsdaten|Données de recherche|Datos de investigación|Dati di ricerca
biotech_resources|Biotech Resources|Biotech-Ressourcen|Ressources biotech|Recursos biotecnológicos|Risorse biotech
district_marks|District Marks|Bezirksmarken|Marques de quartier|Marcas distritales|Marchi distrettuali
polymer|Polymer|Polymer|Polymère|Polímero|Polimero
ceramic|Ceramic|Keramik|Céramique|Cerámica|Ceramica
alloy|Alloy|Legierung|Alliage|Aleación|Lega
optic_glass|Optic Glass|Optikglas|Verre optique|Vidrio óptico|Vetro ottico
energy_cells|Energy Cells|Energiezellen|Cellules d’énergie|Celdas energéticas|Celle energetiche
smart_fabric|Smart Fabric|Smartstoff|Tissu intelligent|Tejido inteligente|Tessuto intelligente
interface_tokens|Interface Tokens|Interface-Marken|Jetons d’interface|Fichas de interfaz|Gettoni d’interfaccia"""
MNAME={x[0]:tr(*x[1:]) for x in rowlines(MATERIAL_ROWS)}
ITEM_STEMS={
'main_hand':"""Simulation Baton|Simulationsstab|Bâton de simulation|Bastón de simulación|Asta da simulazione
Utility Stylus|Nutzstift|Stylet utilitaire|Lápiz utilitario|Stilo multiuso
Portable Reader|Portables Lesegerät|Lecteur portable|Lector portátil|Lettore portatile
Prism Wand|Prismenstab|Baguette prismatique|Varita prismática|Bacchetta prismatica
Focus Rod|Fokusstab|Tige de concentration|Vara de concentración|Asta di concentrazione
Repair Case|Reparaturkoffer|Mallette de réparation|Maletín de reparación|Valigetta di riparazione""",
'off_hand':"""Protective Panel|Schutzplatte|Panneau protecteur|Panel protector|Pannello protettivo
Handheld Display|Handdisplay|Écran portatif|Pantalla portátil|Schermo portatile
Field Notebook|Feldnotizbuch|Carnet de terrain|Cuaderno de campo|Taccuino da campo
Optic Tablet|Optiktablet|Tablette optique|Tableta óptica|Tablet ottico
Circular Emblem|Kreisemblem|Emblème circulaire|Emblema circular|Emblema circolare
Diagnostic Slate|Diagnosetafel|Ardoise de diagnostic|Pizarra diagnóstica|Lavagna diagnostica""",
'headwear':"""Shade Visor|Schattenvisier|Visière ombrée|Visera de sombra|Visiera ombreggiata
Ceramic Helmet|Keramikhelm|Casque céramique|Casco cerámico|Casco ceramico
Light Hood|Leichthaube|Capuche légère|Capucha ligera|Cappuccio leggero
Optic Goggles|Optikbrille|Lunettes optiques|Gafas ópticas|Occhiali ottici
Fabric Cap|Stoffkappe|Casquette en tissu|Gorra de tela|Berretto di tessuto
Clear Headband|Klarstirnband|Bandeau transparent|Diadema transparente|Fascia trasparente""",
'upper_body':"""City Tunic|Stadttunika|Tunique citadine|Túnica urbana|Tunica urbana
Padded Vest|Polsterweste|Gilet rembourré|Chaleco acolchado|Gilet imbottito
Smart Shirt|Smarthemd|Chemise intelligente|Camisa inteligente|Camicia intelligente
Garden Smock|Gartenschürze|Blouse de jardin|Bata de jardín|Grembiule da giardino
Workshop Apron|Werkstattschürze|Tablier d’atelier|Delantal de taller|Grembiule da officina
Ceramic Vest|Keramikweste|Gilet céramique|Chaleco cerámico|Gilet ceramico""",
'outerwear':"""Neon Jacket|Neonjacke|Veste néon|Chaqueta neón|Giacca neon
Glass Coat|Glasmantel|Manteau de verre|Abrigo de cristal|Cappotto di vetro
Canvas Overcoat|Segeltuchmantel|Pardessus de toile|Abrigo de lona|Soprabito di tela
Daylight Parka|Tageslichtparka|Parka de jour|Parka diurna|Parka diurna
Nomad Cloak|Nomadenumhang|Cape nomade|Capa nómada|Mantello nomade
Office Blazer|Büroblazer|Veste de bureau|Blazer de oficina|Blazer da ufficio""",
'legwear':"""Travel Trousers|Reisehose|Pantalon de voyage|Pantalón de viaje|Pantaloni da viaggio
Utility Jeans|Nutzjeans|Jean utilitaire|Vaqueros utilitarios|Jeans multiuso
Garden Leggings|Gartenleggings|Legging de jardin|Mallas de jardín|Leggings da giardino
City Skirt|Stadtrock|Jupe citadine|Falda urbana|Gonna urbana
Training Pants|Trainingshose|Pantalon d’entraînement|Pantalón deportivo|Pantaloni da allenamento
Workshop Overalls|Werkstatthose|Salopette d’atelier|Mono de taller|Salopette da officina""",
'footwear':"""Transit Shoes|Transitschuhe|Chaussures de transport|Zapatos de tránsito|Scarpe da transito
Canvas Boots|Segeltuchstiefel|Bottes de toile|Botas de lona|Stivali di tela
Garden Sandals|Gartensandalen|Sandales de jardin|Sandalias de jardín|Sandali da giardino
Office Loafers|Büroslipper|Mocassins de bureau|Mocasines de oficina|Mocassini da ufficio
Nomad Trainers|Nomadenturnschuhe|Baskets nomades|Zapatillas nómadas|Scarpe sportive nomadi
Light Greaves|Leichte Beinschoner|Jambières légères|Grebas ligeras|Schinieri leggeri""",
'gloves':"""Fabric Gloves|Stoffhandschuhe|Gants en tissu|Guantes de tela|Guanti di tessuto
Ceramic Mitts|Keramikfäustlinge|Moufles céramiques|Manoplas cerámicas|Muffole ceramiche
Clinic Gloves|Klinikhandschuhe|Gants cliniques|Guantes clínicos|Guanti clinici
Garden Gloves|Gartenhandschuhe|Gants de jardin|Guantes de jardín|Guanti da giardino
Workshop Gloves|Werkstatthandschuhe|Gants d’atelier|Guantes de taller|Guanti da officina
Light Gauntlets|Leichte Stulpen|Gantelets légers|Guanteletes ligeros|Guanti lunghi leggeri""",
'utility_belt':"""Travel Pouch|Reisetasche|Pochette de voyage|Bolsa de viaje|Tasca da viaggio
Fabric Sash|Stoffschärpe|Écharpe de tissu|Faja de tela|Fascia di tessuto
Supply Belt|Vorratsgürtel|Ceinture de provisions|Cinturón de suministros|Cintura di provviste
Notebook Carrier|Notizbuchhalter|Porte-carnet|Portacuaderno|Porta taccuino
Garden Satchel|Gartentasche|Sacoche de jardin|Bolsa de jardín|Borsa da giardino
Ceramic Clips|Keramikclips|Clips céramiques|Clips cerámicos|Clip ceramiche""",
'class_equipment':"""Arena Badge|Arenaabzeichen|Insigne d’arène|Insignia de arena|Distintivo d’arena
Care Emblem|Pflegeemblem|Emblème de soin|Emblema de cuidado|Emblema di cura
Signal Talisman|Signaltalisman|Talisman de signal|Talismán de señal|Talismano del segnale
Virtual Compass|Virtueller Kompass|Boussole virtuelle|Brújula virtual|Bussola virtuale
Research Journal|Forschungsjournal|Journal de recherche|Diario de investigación|Diario di ricerca
Workshop Medallion|Werkstattmedaillon|Médaillon d’atelier|Medallón de taller|Medaglione da officina
Negotiator Seal|Verhandlungssiegel|Sceau de médiation|Sello negociador|Sigillo negoziale
Identity Bookmark|Identitätslesezeichen|Marque-page d’identité|Marcapáginas de identidad|Segnalibro d’identità""",
'technical_accessory':"""Pocket Translator|Taschenübersetzer|Traducteur de poche|Traductor de bolsillo|Traduttore tascabile
City Map Tile|Stadtplankachel|Tuile cartographique|Ficha de mapa urbano|Tessera di mappa urbana
Abstract Signal Bead|Signalperle|Perle de signal abstraite|Cuenta de señal abstracta|Perla di segnale astratta
Optic Clip|Optikclip|Clip optique|Clip óptico|Clip ottico
Window Projector|Fensterprojektor|Projecteur de fenêtre|Proyector de ventana|Proiettore da finestra
Contact Bracelet|Kontaktarmband|Bracelet de contact|Pulsera de contacto|Bracciale di contatto""",
'personal_keepsake':"""Portrait Locket|Porträtmedaillon|Médaillon portrait|Medallón retrato|Medaglione ritratto
Transit Token|Fahrmarke|Jeton de transport|Ficha de tránsito|Gettone di transito
Pressed Leaf|Gepresstes Blatt|Feuille pressée|Hoja prensada|Foglia pressata
Family Ribbon|Familienband|Ruban familial|Cinta familiar|Nastro di famiglia
Memory Prism|Erinnerungsprisma|Prisme de mémoire|Prisma de memoria|Prisma di memoria
Choice Pendant|Wahl-Anhänger|Pendentif du choix|Colgante de elección|Pendente della scelta""",
'protective_equipment':"""Travel Padding|Reisepolster|Rembourrage de voyage|Acolchado de viaje|Imbottitura da viaggio
Ceramic Overlay|Keramikauflage|Surcouche céramique|Cubierta cerámica|Rivestimento ceramico
Fabric Guard|Stoffschutz|Protection textile|Protector textil|Protezione tessile
Prism Cover|Prismenabdeckung|Couvercle prismatique|Cubierta prismática|Copertura prismatica
Reflective Wrap|Reflexhülle|Enveloppe réfléchissante|Envoltura reflectante|Involucro riflettente
Padded Harness|Polstergurt|Harnais rembourré|Arnés acolchado|Imbracatura imbottita"""
}
def materials(i,n=2):return {MATS[i%12]:n,MATS[(i+1)%12]:n}
def item_prompt(n,detail):return f"Single original fictional futuristic inventory object: {n}. {detail} Centered on medium gray with margins, clear silhouette, no text, logo, person, anatomy alteration, or schematic."
def gear_data(data,bs,rs):
    g=base('gear_rules');g['slots']=SLOTS;g['slot_labels']={s[0]:tr(*s[1]) for s in SLOT_ROWS}
    sets=copy.deepcopy(data['factions']['sets'])
    for id,f in data['factions']['reputation_factions'].items():sets.setdefault(f['set_id'],dict(name=f['set_name'],theme=f['theme'],bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.007},'6':{'attack':2}},boss_only=True,requirements={'group:affiliation':[id]}))
    regsets=[
    ('courtyard_set',('Courtyard Community','Hofgemeinschaft','Communauté de cour','Comunidad del patio','Comunità del cortile'),'soft fabric and daylight colours','defense'),
    ('chrome_set',('Chrome Quarter','Chromviertel','Quartier chromé','Barrio cromado','Quartiere cromato'),'polished silver external accessories','initiative'),
    ('signal_set',('Signal Gallery','Signalgalerie','Galerie du signal','Galería de señal','Galleria del segnale'),'abstract translucent geometric shapes','status_accuracy'),
    ('garden_set',('Botanical Commons','Gartenallmende','Communs botaniques','Comunes botánicos','Beni botanici comuni'),'green ceramic ornament','evasion'),
    ('market_set',('Market Colours','Marktfarben','Couleurs du marché','Colores del mercado','Colori del mercato'),'vivid fabric and decorative glass','attack'),
    ('nomad_set',('Perimeter Travel','Ringreise','Voyage du périmètre','Viaje perimetral','Viaggio perimetrale'),'earth tones, fabric and decorative buckles','status_resistance'),
    ('glass_set',('Glass Plaza','Glasplaza','Place de verre','Plaza de cristal','Piazza di vetro'),'clean white, glass and soft blue','hp')]
    for id,n,theme,stat in regsets:sets[id]=dict(name=tr(*n),theme=theme,bonuses={'2':{stat:2 if stat in ('hp','attack','defense','initiative') else .006},'4':{'status_accuracy':.006,'status_resistance':.006}},boss_only=False)
    for b in bs:sets[b['set_id']]=dict(name=b['set_name'],theme=f"An original fictional district emblem inspired by {b['name']}.",bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.007},'6':{'attack':2}},boss_only=True)
    for r in rs:sets[r['set_id']]=dict(name=r['set_name'],theme=f"An original legendary Neon district emblem inspired by {r['name']}.",bonuses={'2':{'defense':2},'4':{'initiative':2,'status_accuracy':.007},'6':{'attack':2}},boss_only=True)
    for id,n in [('signal_tower_set',('Signal Tower Collection','Signalturm-Kollektion','Collection tour du signal','Colección torre de señal','Collezione torre del segnale')),('underground_arena_set',('Underground Arena Collection','Untergrundarena-Kollektion','Collection arène souterraine','Colección arena subterránea','Collezione arena sotterranea'))]:sets[id]=dict(name=tr(*n),theme='Original futuristic accessories made of ceramic, glass and fabric.',bonuses={'2':{'initiative':2},'4':{'defense':3},'6':{'attack':2,'accuracy':.009}},boss_only=True)
    g.update(sets=sets,bases={},categories={},affixes={},slot_metadata={},slot_requirements={},slot_exclusions={});catalog=[]
    d=tr('Original fictional removable external equipment, distinct from body implants.','Originelle fiktive abnehmbare Außenausrüstung, getrennt von Implantaten.','Équipement fictif externe amovible distinct des implants.','Equipo ficticio externo extraíble distinto de implantes.','Attrezzatura fittizia esterna rimovibile distinta dagli impianti.')
    affiliation_member={m['id']:m for group in data['groupings'] if group['id']=='affiliation' for m in group['members']}
    shapes=data['anatomy']['types']
    for pos,(id,n,stat) in enumerate(SLOT_ROWS):
        name=g['slot_labels'][id];g['slot_metadata'][id]={'type':id,'optional':True}
        g['affixes'][id]=[[stat],['attack','defense','hp','initiative','accuracy','evasion','crit','status_accuracy','status_resistance']]
        g['bases'][id]=[]
        forms={sp for sp,p in data['species'].items() if any(id in t.get('natural_slots',shapes.get(t.get('anatomy_id'),{}).get('allowed_slots',[])) for t in p['subtypes'])}
        if not forms:raise AssertionError(f'No anatomy for slot {id}')
        # Explicit gate for structural slots; ordinary slots rely on anatomy.
        special=pos>=13
        if special:g['slot_requirements'][id]={'species':sorted(forms)}
        compatible_affiliations={k for k,m in affiliation_member.items() if not m.get('species') or set(m['species'])&forms}
        allowed=[x for x in sets if (not x.startswith('form_') or x.removeprefix('form_') in forms) and (not x.startswith('affiliation_') or x.removeprefix('affiliation_') in compatible_affiliations)]
        # Components are independent extra anchors; reduce each extra affix
        # rather than making an anatomical decision a raw power advantage.
        cat=dict(id=id,name=name,description=d,slots=[id],icon='package',icon_prompt=item_prompt(name,'An abstract external equipment emblem.'),prompt=item_prompt(name,'One original removable external object.'),sets=allowed)
        if special:cat['affix_scale']=.60
        g['categories'][id]=cat
        if special:
            mats=['polymer','ceramic','alloy','optic_glass','smart_fabric','interface_tokens']
            items=[(MNAME[m]+' '+name,*[loc[l][MNAME[m]]+' – '+loc[l][name] for l in LANGS]) for m in mats]
        else:items=rowlines(ITEM_STEMS[id])
        for j,r in enumerate(items):
            n=tr(*r);kid=slug(n);rec=dict(id=kid,name=n,category=id,visual=item_prompt(n,'A visible removable external accessory in a fictional near-future city.'))
            basebon=round((2 if stat=='hp' else 1.2)+j*.16,3) if stat in ('hp','attack','defense','initiative') else round(.006+.001*j,3)
            if special:basebon=round(basebon*.60,3)
            cr=dict(id='catalog_'+id+'_'+kid,name=n,slot=id,category=id,bonuses={stat:basebon},cost=16+j*4,rank=min(6,1+j//2))
            if id=='class_equipment':
                rec['requirements']={'classes':CL[j*4:min(30,j*4+4)]};cr['requirements']=rec['requirements']
            if id=='technical_accessory' and j in (0,2,4):
                rec['requirements']={'group:affiliation':[['ghost_network','digital_ascendants'],['organic_resistance','underground_clinics'],['chrome_legion','synthetic_collective']][j//2]};cr['requirements']=rec['requirements']
            if rec.get('requirements'):
                cid=id+'_'+kid;g['categories'][cid]=dict(cat,id=cid,name=n,sets=[x for x in allowed if not x.startswith(('form_','affiliation_'))]);rec['category']=cr['category']=cid
            if j in (4,7) and id not in ('class_equipment','technical_accessory'):
                rec['passive_effects']=[{'op':'passive_mod','power':.018,'stat':['healing','damage_taken','status_accuracy'][j%3]}]
            g['bases'][id].append(rec);catalog.append(cr)
    g.update(boss_sets={b['id']:b['set_id'] for b in bs},raid_sets={r['id']:r['set_id'] for r in rs},tower_set='signal_tower_set',bounty_set='underground_arena_set')
    md=tr('An abstract fictional resource used in the city’s game economy.','Eine abstrakte fiktive Ressource der Stadt-Spielwirtschaft.','Une ressource fictive abstraite de l’économie du jeu.','Un recurso ficticio abstracto de la economía urbana.','Una risorsa fittizia astratta dell’economia cittadina.')
    g['material_definitions']=[dict(id=k,name=n,description=md,icon_prompt=item_prompt(n,'One visible decorative material sample.')) for k,n in MNAME.items()]
    g['workshop_materials']={'components':'technical_components','alloy':'alloy','cores':'energy_cells'};g['workshop_extra']={'salvage':{'polymer':1},'upgrade':{'optic_glass':1},'reroll':{'smart_fabric':1}}
    g['regular_set_chance']=.65
    return g,catalog
def crafting(g):
    c=base('crafting');c['stations']={};c['components']={};c['enchantments']={};c['recipes']={};c['categories']={}
    for id,n in [('gear_bench',('Gear Bench','Ausrüstungsbank','Établi équipement','Banco de equipo','Banco attrezzature')),('fabric_bench',('Fabric Bench','Stoffbank','Établi textile','Banco textil','Banco tessile')),('frame_bench',('Frame Bench','Rahmenbank','Établi cadre','Banco de marcos','Banco telai')),('interface_bench',('Interface Bench','Interfacebank','Établi interface','Banco de interfaz','Banco interfaccia'))]:
        nm=tr(*n);c['stations'][id]=dict(id=id,name=nm,description=tr('A fictional exchange area for external gear, not a technical assembly procedure.','Fiktiver Tauschplatz für Außenausrüstung, kein technisches Montageverfahren.','Un lieu fictif d’échange d’équipement externe, sans procédure technique.','Área ficticia de intercambio de equipo externo, sin procedimiento técnico.','Area fittizia di scambio di attrezzatura esterna, senza procedura tecnica.'),icon_prompt=item_prompt(nm,'Abstract category pictogram.'),background_prompt=f"Wide interior of an original fictional future city exchange area representing {nm}. Decorative objects, no text or technical schematic.")
    cz=tr('Acquire compatible removable game equipment with abstract materials.','Erhalte kompatible abnehmbare Spielausrüstung mit abstrakten Materialien.','Obtenez un équipement amovible compatible avec des matériaux abstraits.','Obtén equipo extraíble compatible con materiales abstractos.','Ottieni attrezzatura rimovibile compatibile con materiali astratti.')
    for i,slot in enumerate(SLOTS):
        n=g['slot_labels'][slot];cn=decorated(n,(' Exchange','-Tausch',' – échange',' – intercambio',' – scambio'))
        c['categories'][slot]=dict(id=slot,name=cn,description=cz,icon_prompt=item_prompt(n,'A futuristic category emblem.'))
        for j,(grade,rank,level) in enumerate([('Common',1,1),('Rare',3,20),('Epic',4,48)] if i<13 else [('Common',1,1),('Rare',3,20)]):
            id=f'neon_recipe_{slot}_{j}';labels={'Common':('Standard','Standard','Estándar','Standard'),'Rare':('Selten','Rare','Raro','Raro'),'Epic':('Episch','Épique','Épico','Epico')}
            nm=tr(f'{grade} {cn}',*[labels[grade][x]+' '+loc[l][cn] for x,l in enumerate(LANGS)])
            station='frame_bench' if slot=='external_frame' else 'interface_bench' if i>=13 else 'fabric_bench' if slot in ('headwear','upper_body','outerwear','legwear','footwear','gloves') else 'gear_bench'
            c['recipes'][id]=dict(id=id,name=nm,description=cz,icon_prompt=item_prompt(n,'A fictional exchange token.'),station=station,category=slot,cost={'training':8+j*10,'promotion':j*2,'materials':{MATS[i%12]:3+j*2,MATS[(i+2)%12]:2+j}},duration=[0,180,600][j],unlocks={'min_rank':1+j,'min_level':level},result={'kind':'gear','base_ids':[f"{slot}:{x['id']}" for x in g['bases'][slot]],'rarity_weights':{str(rank):4,str(rank+1):2},'level':level,'amount':1})
    c['socket_types']={}
    for id,n in [('focus',('Technical Focus','Technikfokus','Concentration technique','Concentración técnica','Concentrazione tecnica')),('balance',('Equipment Balance','Ausrüstungsbalance','Équilibre équipement','Equilibrio de equipo','Equilibrio attrezzature')),('reserve',('Energy Reserve','Energiereserve','Réserve d’énergie','Reserva energética','Riserva energetica'))]:
        nm=tr(*n);c['socket_types'][id]=dict(id=id,name=nm,description=tr('A bounded fictional accessory slot.','Ein begrenzter fiktiver Zubehörplatz.','Un emplacement d’accessoire fictif limité.','Una ranura ficticia limitada para accesorios.','Uno slot accessorio fittizio limitato.'),icon_prompt=item_prompt(nm,'A simple abstract external component.'),removable=True,return_component=True,install_cost={'training':1,'promotion':0,'materials':{}},remove_cost={'training':2,'promotion':0,'materials':{}})
    for i,(id,name) in enumerate(MNAME.items()):
        stat=['accuracy','evasion','status_accuracy','status_resistance','defense','attack'][i%6]
        c['components'][id]=dict(id=id,name=name,description=tr('A small bounded abstract equipment enhancement.','Eine kleine begrenzte abstrakte Ausrüstungsverbesserung.','Une petite amélioration abstraite limitée.','Una pequeña mejora abstracta limitada.','Un piccolo miglioramento astratto limitato.'),icon_prompt=item_prompt(name,'An abstract small equipment enhancement.'),type=['focus','balance','reserve'][i%3],material_id=id,rarity=2+i%4,bonuses={stat:1.5 if stat in ('attack','defense') else .006})
    for i,res in enumerate(('stamina','focus','power_supply','heat_headroom','neural_headroom','digital_integrity','adaptation')):
        nm=title(res)+' Reserve';c['enchantments'][res+'_reserve']=dict(id=res+'_reserve',name=nm,description=tr('A small fictional reserve of a bounded combat resource.','Eine kleine fiktive Reserve einer begrenzten Kampfressource.','Une petite réserve fictive de ressource limitée.','Una pequeña reserva ficticia de un recurso limitado.','Una piccola riserva fittizia di una risorsa limitata.'),icon_prompt=item_prompt(nm,'A fictional resource emblem.'),rarity=3,max_level=1,bonuses={'resource_regen:'+res:1},cost={'training':8,'promotion':0,'materials':{MATS[(i+5)%12]:2,MATS[i]:1}},remove_cost={'training':2,'promotion':0,'materials':{}},removable=True,remove_refund=0)
    for r in c['combat_materials']:r['weights']={m:4 if i<6 else 2 if i<9 else 1 for i,m in enumerate(MATS)}
    return c
def early_data():
    data={n:rd(n) for n in ('classes','species','factions','groupings','compatibility','anatomy','appearance','character_rules','rarity','progression')}
    for t,labels in zip(data['progression']['token_definitions'],[('Common','Gewöhnlicher','Commun','Común','Comune'),('Elite','Elite','Élite','Élite','Élite'),('Rare','Seltener','Rare','Raro','Raro'),('Epic','Epischer','Épique','Épico','Epico'),('Legendary','Legendärer','Légendaire','Legendario','Leggendario'),('Mythic','Mythischer','Mythique','Mítico','Mitico')]):
        a,b,c,d,e=labels;tr(a+' Credential',b+' Zugangsnachweis','Accréditation '+c.lower(),'Credencial '+d.lower(),'Credenziale '+e.lower())
    bs=boss_defs(data);rs=raids(bs);gear,catalog=gear_data(data,bs,rs)
    wr('bosses',bs);wr('raids',rs);wr('gear_rules',gear);wr('equipment',catalog);wr('crafting',crafting(gear));wr('campaign',build_campaign(data,bs));data['gear_rules']=gear
    return data,bs,rs
if __name__=='__main__' and '--early' in sys.argv:
    early_data();print('Early Neon gear, bosses, raids, campaign written.')
FAC_NAMES=rowlines("""
Underground Clinic|Untergrundklinik|Clinique souterraine|Clínica subterránea|Clinica sotterranea
Cyberware Workshop|Cyberware-Werkstatt|Atelier cybernétique|Taller cibernético|Officina cibernetica
Robotics Laboratory|Robotiklabor|Laboratoire robotique|Laboratorio robótico|Laboratorio robotico
Signal Control Center|Signalkontrollzentrum|Centre de contrôle du signal|Centro de control de señal|Centro di controllo del segnale
Cybernetics Research Department|Cybernetik-Forschungsabteilung|Service de recherche cybernétique|Departamento de investigación cibernética|Reparto ricerca cibernetica
Biotech Laboratory|Biotech-Labor|Laboratoire biotech|Laboratorio biotecnológico|Laboratorio biotech
Training Facility|Trainingsanlage|Centre d’entraînement|Centro de entrenamiento|Centro di allenamento
Drone Workshop|Drohnenwerkstatt|Atelier de drones|Taller de drones|Officina droni
Medical Center|Medizinisches Zentrum|Centre médical|Centro médico|Centro medico
Information Exchange|Informationsbörse|Bourse d’information|Intercambio de información|Scambio di informazioni
Equipment Storage|Ausrüstungslager|Dépôt d’équipement|Almacén de equipo|Deposito attrezzature
Virtual Simulation Room|Virtueller Simulationsraum|Salle de simulation virtuelle|Sala de simulación virtual|Sala di simulazione virtuale
Residential Quarters|Wohnquartiere|Quartiers résidentiels|Barrios residenciales|Quartieri residenziali
Operations Center|Operationszentrum|Centre des opérations|Centro de operaciones|Centro operativo
""")
FAC_CL=[['cybernetic_surgeon','field_medic'],['implant_engineer','augmentation_specialist'],['robotics_engineer','systems_technician'],['signal_hacker','signal_disruptor','network_guardian'],['implant_engineer','digital_analyst','cyber_intelligence_specialist'],['biotechnician','bioadaptation_specialist'],CL[:7],['drone_engineer','drone_commander'],['field_medic','cybernetic_surgeon'],['information_broker','underground_journalist'],['urban_nomad','systems_technician'],['virtual_duelist','synthetic_controller'],['synthetic_philosopher','bodyguard'],['corporate_negotiator','security_specialist']]
FAC_D=rowlines("""
A quiet clinic supports fictional character readiness and maintenance.|Eine stille Klinik unterstützt fiktive Bereitschaft und Wartung.|Une clinique calme soutient la préparation fictive.|Una clínica tranquila apoya la preparación ficticia.|Una clinica tranquilla sostiene la preparazione fittizia.
Bright benches display removable fictional equipment and cosmetic models.|Helle Bänke zeigen fiktive Außenausrüstung und kosmetische Modelle.|Des établis lumineux présentent des objets externes fictifs.|Bancos luminosos muestran equipo externo ficticio.|Banchi luminosi mostrano attrezzatura esterna fittizia.
An imagined laboratory welcomes autonomous machines to voluntary study.|Ein fiktives Labor empfängt autonome Maschinen zu freiwilligen Studien.|Un laboratoire fictif accueille les machines autonomes volontaires.|Un laboratorio ficticio recibe máquinas autónomas voluntarias.|Un laboratorio fittizio accoglie macchine autonome volontarie.
An abstract hall displays colourful imagined signal emblems.|Eine abstrakte Halle zeigt bunte fiktive Signalsymbole.|Une salle abstraite expose des emblèmes de signal imaginaires.|Una sala abstracta muestra emblemas imaginarios de señal.|Una sala astratta espone emblemi immaginari del segnale.
A research lounge supports fictional studies of different body choices.|Eine Forschungslounge unterstützt fiktive Studien verschiedener Körperentscheidungen.|Un salon de recherche étudie les choix corporels fictifs.|Una sala de investigación estudia elecciones corporales ficticias.|Una sala di ricerca studia scelte corporee fittizie.
Sunlit greenhouses support abstract biological game research.|Sonnige Gewächshäuser unterstützen abstrakte biologische Spielforschung.|Des serres ensoleillées soutiennent la recherche biologique fictive.|Invernaderos soleados apoyan investigación biológica ficticia.|Serre assolate sostengono ricerca biologica fittizia.
A supervised arena provides abstract training for every body form.|Eine beaufsichtigte Arena ermöglicht abstraktes Training für jede Körperform.|Une arène supervisée offre un entraînement abstrait à chaque forme.|Una arena supervisada ofrece entrenamiento abstracto para cada forma.|Un’arena sorvegliata offre allenamento astratto per ogni forma.
Decorative fictional support models are displayed in a friendly showroom.|Dekorative fiktive Unterstützungsmodelle stehen in einem freundlichen Schauraum.|Des modèles fictifs décoratifs sont exposés dans une salle accueillante.|Modelos ficticios decorativos se exhiben en una sala acogedora.|Modelli fittizi decorativi sono esposti in una sala accogliente.
A restful fictional recovery lounge welcomes all compatible citizens.|Ein ruhiger fiktiver Erholungsraum begrüßt alle kompatiblen Bürger.|Un salon paisible fictif accueille tous les citoyens compatibles.|Una sala tranquila ficticia recibe a todos los ciudadanos compatibles.|Una sala tranquilla fittizia accoglie tutti i cittadini compatibili.
A public archive collects voluntarily shared fictional stories.|Ein öffentliches Archiv sammelt freiwillig geteilte fiktive Geschichten.|Une archive publique recueille les récits fictifs volontaires.|Un archivo público reúne historias ficticias voluntarias.|Un archivio pubblico raccoglie storie fittizie volontarie.
Organised racks preserve ordinary removable external equipment.|Geordnete Regale bewahren gewöhnliche abnehmbare Außenausrüstung.|Des rayonnages conservent l’équipement externe amovible.|Estantes ordenados guardan equipo externo extraíble.|Scaffali ordinati conservano attrezzatura esterna rimovibile.
A fictional simulation gallery displays impossible abstract environments.|Eine fiktive Simulationsgalerie zeigt unmögliche abstrakte Landschaften.|Une galerie fictive expose des paysages abstraits impossibles.|Una galería ficticia muestra paisajes abstractos imposibles.|Una galleria fittizia mostra paesaggi astratti impossibili.
Warm apartments and green balconies provide voluntary communal spaces.|Warme Wohnungen und grüne Balkone bieten freiwillige Gemeinschaftsräume.|Appartements chaleureux et balcons verts offrent des lieux communs.|Apartamentos cálidos y balcones verdes ofrecen espacios comunes.|Appartamenti accoglienti e balconi verdi offrono spazi comuni.
A civic meeting room coordinates bounded district game tasks.|Ein städtischer Sitzungsraum koordiniert begrenzte Bezirksaufgaben.|Une salle de réunion coordonne des tâches de quartier limitées.|Una sala cívica coordina tareas distritales limitadas.|Una sala civica coordina attività distrettuali limitate.
""")
def settlement_data(data):
    rows=[];attrs={x['id'] for x in data['character_rules']['attributes']}
    for i,id in enumerate(FIDS):
        name=tr(*FAC_NAMES[i]);desc=tr(*FAC_D[i]);gate={4:'cyberware_workshop',7:'robotics_laboratory',11:'signal_control_center'}.get(i)
        at=['intelligence','dexterity','discipline','perception'][i%4]
        if at not in attrs:at=next(iter(sorted(attrs)))
        e=['training_cost','craft_duration','production_bonus','expedition_duration'][i%4]
        rows.append(dict(id=id,name=name,description=desc,art_prompt=f"Wide interior of an original fictional future city facility: {name}. {desc} Everyday humane environment, clear lighting and diverse materials, no readable writing, weapons, procedures or technical schematic.",max_level=5,initial_level=0 if gate else 1,assignment_capacity=3,preferred_classes=FAC_CL[i],attribute=at,production={MATS[i%12]:.70 if gate else 1.0},cost={'materials':{'polymer':2,'technical_components':1},'training':4,'promotion':1},effects={e:.009},requirements={gate:{'base':1,'every':0}} if gate else {}))
    return dict(enabled=True,name=tr('Underground Network','Untergrundnetzwerk','Réseau souterrain','Red subterránea','Rete sotterranea'),description=tr('Develop optional facilities, assign free personnel and collect limited offline materials.','Entwickle optionale Einrichtungen, teile verfügbares Personal zu und sammle begrenzte Offline-Materialien.','Développez des installations facultatives, affectez le personnel libre et collectez des matériaux hors ligne limités.','Desarrolla instalaciones opcionales, asigna personal disponible y recoge materiales sin conexión limitados.','Sviluppa strutture facoltative, assegna personale libero e raccogli materiali offline limitati.'),offline_cap_hours=24,buildings=rows)
def reward(p,t,i,token=None,marks=0):return {'promotion':p,'training':t,'materials':materials(i,1+i%3),'tokens':{token:1} if token else {},'gear_specs':[],'farm_marks':marks}
def world_rules(data):
    old=base('world_rules');tiers=copy.deepcopy(old['boss_tiers'])
    for row,n in zip(tiers.values(),rowlines("""Local Encounter|Lokale Begegnung|Rencontre locale|Encuentro local|Incontro locale
District Encounter|Bezirksbegegnung|Rencontre de quartier|Encuentro distrital|Incontro distrettuale
City Encounter|Stadtbegegnung|Rencontre urbaine|Encuentro urbano|Incontro urbano""")):row['label']=tr(*n)
    mods=copy.deepcopy(old['raid_modifiers'])
    renames=rowlines("""Protective Context|Schutzkontext|Contexte protecteur|Contexto protector|Contesto protettivo
Opening Barrier|Anfangsbarriere|Barrière initiale|Barrera inicial|Barriera iniziale
Rapid Context|Schneller Kontext|Contexte rapide|Contexto rápido|Contesto rapido
Charged Context|Geladener Kontext|Contexte chargé|Contexto cargado|Contesto carico
Prepared Network|Bereites Netzwerk|Réseau préparé|Red preparada|Rete preparata
Dim Context|Gedämpfter Kontext|Contexte tamisé|Contexto atenuado|Contesto attenuato
Network Readiness|Netzwerkbereitschaft|Préparation du réseau|Preparación de red|Preparazione della rete
Slow Simulation|Langsame Simulation|Simulation lente|Simulación lenta|Simulazione lenta
Exposed Context|Offener Kontext|Contexte exposé|Contexto expuesto|Contesto esposto""")
    prevloc=json.load(open(ROOT/'scripts/broadcast-world-locales.json'))
    for x,n in zip(mods.values(),renames):
        x['name']=tr(*n)
        if all(x['description'] in prevloc[l] for l in LANGS):tr(x['description'],*[prevloc[l][x['description']] for l in LANGS])
    tower=copy.deepcopy(old['tower']);tower.update(set_id='signal_tower_set',set_name=tr('Signal Tower Collection','Signalturm-Kollektion','Collection tour du signal','Colección torre de señal','Collezione torre del segnale'))
    ts=rowlines("""Entry Lobby|Eingangshalle|Hall d’entrée|Vestíbulo de entrada|Atrio d’ingresso
Glass Corridor|Glaskorridor|Couloir de verre|Corredor de cristal|Corridoio di vetro
Botanical Gallery|Botanikgalerie|Galerie botanique|Galería botánica|Galleria botanica
Signal Floor|Signalebene|Étage du signal|Piso de señal|Piano del segnale
Industrial Level|Industrieebene|Étage industriel|Nivel industrial|Livello industriale
Transit Archive|Verkehrsarchiv|Archive des transports|Archivo de tránsito|Archivio del transito
Virtual Horizon|Virtueller Horizont|Horizon virtuel|Horizonte virtual|Orizzonte virtuale
Signal Tower|Signalturm|Tour du signal|Torre de señal|Torre del segnale""")
    td=tr('Complete five progressively demanding original simulated encounters.','Schließe fünf zunehmend anspruchsvolle Simulationsbegegnungen ab.','Terminez cinq rencontres simulées de difficulté croissante.','Completa cinco encuentros simulados de dificultad creciente.','Completa cinque incontri simulati di difficoltà crescente.')
    tower['bands']=[[tr(*n),td,r,l,s,z,d,scene] for n,(r,l,s,z,d,scene) in zip(ts,[(2,6,4,3,'normal','lower_city'),(3,24,5,4,'normal','glass_district'),(4,45,6,4,'hard','synthetic_gardens'),(5,70,6,5,'hard','signal_district'),(6,96,7,5,'hard','industrial_basin'),(6,126,6,5,'expert','old_metro'),(6,150,0,5,'expert','virtual_simulation_room'),(6,150,0,5,'expert','null_zone')])]
    tower['compositions']=[CL[i:i+6] for i in range(0,30,6)]
    bounty=copy.deepcopy(old['bounty']);bounty.update(set_id='underground_arena_set',set_name=tr('Underground Arena Collection','Untergrundarena-Kollektion','Collection arène souterraine','Colección arena subterránea','Collezione arena sotterranea'),adjectives=['Chrome','Glass','Silver','Ivory','Amber','Azure','Green','Cobalt','Prism','Copper'],nouns=['Citizen','Guest','Guardian','Machine','Echo','Nomad','Analyst','Artisan','Companion','Witness'],backgrounds=list(REG),lead_classes=[CL[0],CL[1],CL[8],CL[17],CL[22],CL[26]])
    for row,n in zip(bounty['tiers'].values(),rowlines("""Local Trial|Lokale Prüfung|Épreuve locale|Prueba local|Prova locale
District Trial|Bezirksprüfung|Épreuve de quartier|Prueba distrital|Prova distrettuale
Neon Trial|Neonprüfung|Épreuve néon|Prueba neón|Prova neon""")):
        row['label']=tr(*n);row['description']=tr('A bounded fictional arena simulation.','Eine begrenzte fiktive Arenasimulation.','Une simulation d’arène fictive limitée.','Una simulación ficticia de arena limitada.','Una simulazione d’arena fittizia limitata.')
    routes=[]
    for i,(scene,row) in enumerate(REG.items()):
        n=decorated(row['name'],(' District Operation',' – Bezirksoperation',' – opération de quartier',' – operación distrital',' – operazione distrettuale'))
        d=row['description'];rank=min(6,1+i//2);level=min(data['rarity'][rank-1]['max_level'],1+i*7)
        routes.append(dict(id='district_'+scene,name=n,description=d,background=scene,kind='district_'+scene,seconds=[600,900,1200,1800,2400,3600,5400,7200,10800,14400,21600,43200][i],rank=rank,level=level,size=min(3,1+i//4),reward={'promotion':3+i*2,'training':5+i*4,'materials':materials(i,2+i//3),'tokens':{'standard':1} if i>=6 and i%2==0 else {}}))
    contract_labels=rowlines("""arena|2|Arena simulations completed|Arenasimulationen absolviert|Simulations d’arène terminées|Simulaciones de arena completadas|Simulazioni d’arena completate
uses|8|Abilities used|Fähigkeiten eingesetzt|Capacités utilisées|Habilidades usadas|Abilità usate
loot|2|Equipment acquired|Ausrüstung erworben|Équipement acquis|Equipo adquirido|Attrezzatura acquisita
campaign|1|City chronicles completed|Stadtchroniken abgeschlossen|Chroniques urbaines terminées|Crónicas urbanas completas|Cronache cittadine completate
hard|1|Difficult simulations completed|Schwere Simulationen abgeschlossen|Simulations difficiles terminées|Simulaciones difíciles completas|Simulazioni difficili completate
boss|1|Restricted sectors resolved|Sperrsektoren abgeschlossen|Secteurs restreints terminés|Sectores restringidos completos|Settori riservati completati
wins|5|Encounters completed|Begegnungen abgeschlossen|Rencontres terminées|Encuentros completos|Incontri completati
healing|200|Readiness restored|Bereitschaft wiederhergestellt|Préparation restaurée|Preparación restaurada|Preparazione ripristinata
survival|1|Endurance trials completed|Ausdauerprüfungen absolviert|Épreuves d’endurance terminées|Pruebas de resistencia completas|Prove di resistenza completate
raid|1|Corporate operations completed|Konzernoperationen abgeschlossen|Opérations d’entreprise terminées|Operaciones corporativas completas|Operazioni aziendali completate
tower|3|Signal floors passed|Signalebenen absolviert|Étages du signal franchis|Pisos de señal superados|Piani del segnale superati
damage|200|Simulation impact scored|Simulationswirkung erzielt|Impact simulé obtenu|Impacto simulado obtenido|Impatto simulato ottenuto""")
    def make_contracts(prefix,groups):
        result=[]
        for i,row in enumerate(groups):
            group=[]
            for j,k in enumerate(row):
                metric,target,*label=contract_labels[k];target=int(target);lab=tr(*label)
                n=tr('Network Contract: '+lab,*[{'de':'Netzwerkauftrag: ','fr':'Contrat réseau : ','es':'Contrato de red: ','it':'Contratto di rete: '}[l]+loc[l][lab] for l in LANGS])
                group.append(dict(id=f'neon_{prefix}_{i}_{j}',name=n,metric=metric,target=target if prefix=='daily' else (target if metric=='raid' else target*3),label=lab,reward=reward((3 if prefix=='daily' else 25)+j*2,(8 if prefix=='daily' else 35)+i*4,i+j,'standard' if j==0 else None,1 if prefix=='daily' else 3)))
            result.append(group)
        return result
    achrows=rowlines("""roster|1|First Contact|Erster Kontakt|Premier contact|Primer contacto|Primo contatto
roster|10|A Growing Network|Wachsendes Netzwerk|Réseau grandissant|Red creciente|Rete crescente
classes|15|Many Specialisations|Viele Spezialisierungen|Nombreuses spécialisations|Muchas especializaciones|Molte specializzazioni
generated|10|Original Citizens|Originelle Bürger|Citoyens originaux|Ciudadanos originales|Cittadini originali
campaign_clear|50|Every Chronicle|Jede Chronik|Toutes les chroniques|Todas las crónicas|Ogni cronaca
boss_clear|8|Restricted Sector Specialist|Sperrsektorspezialist|Spécialiste des secteurs|Especialista de sectores|Specialista dei settori
raid_clear|8|Operations Veteran|Operationsveteran|Vétéran des opérations|Veterano de operaciones|Veterano delle operazioni
tower_floor|40|Signal Tower Veteran|Signalturm-Veteran|Vétéran de la tour|Veterano de la torre|Veterano della torre
expedition_claims|20|District Traveller|Bezirksreisender|Voyageur des quartiers|Viajero distrital|Viaggiatore distrettuale
max_level|75|Experienced Contact|Erfahrener Kontakt|Contact expérimenté|Contacto experimentado|Contatto esperto
max_rank|6|Mythic Contact|Mythischer Kontakt|Contact mythique|Contacto mítico|Contatto mitico
promotions|15|Network Luminary|Netzwerkgröße|Figure du réseau|Figura de la red|Figura della rete
talent_max|3|Personal Mastery|Persönliche Meisterschaft|Maîtrise personnelle|Maestría personal|Maestria personale
gear_upgrade|10|Equipment Specialist|Ausrüstungsspezialist|Spécialiste d’équipement|Especialista de equipo|Specialista attrezzature
set_pieces|3|Coordinated Equipment|Abgestimmte Ausrüstung|Équipement coordonné|Equipo coordinado|Attrezzatura coordinata
arena|20|Arena Veteran|Arenaveteran|Vétéran d’arène|Veterano de arena|Veterano d’arena""")
    ach=[]
    for i,(metric,target,*row) in enumerate(achrows):
        n=tr(*row);ach.append(dict(id=f'neon_achievement_{i}',name=n,metric=metric,target=int(target),label=n,category=['Collection','Progression','Endgame'][min(2,i//5)],reward=reward(10+5*i,10+4*i,i,'elite' if i>5 else 'standard',2+i//4)))
    quests=dict(daily_groups=make_contracts('daily',[(0,1,2),(3,4,5),(6,7,8)]),weekly_groups=make_contracts('weekly',[(0,9,10),(6,5,1),(3,7,11)]),achievements=ach,login_rewards=[reward(i*2,8+i*2,i,'elite' if i==6 else 'standard' if i%2==0 else None,2) for i in range(7)],rotation_salt='neon-divide')
    challenges=copy.deepcopy(old['challenges'])
    challenges.update(limited_name=tr('Cyberware Trials','Cyberware-Prüfungen','Épreuves cybernétiques','Pruebas cibernéticas','Prove cibernetiche'),limited_description=tr('Complete a fictional simulation under the stated roster conditions.','Absolviere eine fiktive Simulation unter den genannten Roster-Bedingungen.','Terminez une simulation fictive selon les conditions indiquées.','Completa una simulación ficticia bajo las condiciones indicadas.','Completa una simulazione fittizia secondo le condizioni indicate.'),allegiance_name=tr('Synthetic Challenges','Synthetische Prüfungen','Défis synthétiques','Desafíos sintéticos','Sfide sintetiche'),allegiance_description=tr('Bring the featured body forms or a diverse team.','Nutze ausgewählte Körperformen oder ein vielfältiges Team.','Amenez les formes choisies ou une équipe diverse.','Incluye las formas elegidas o un equipo diverso.','Porta le forme scelte o una squadra diversificata.'))
    challenges['daily']['reward']['materials']=materials(2,3);challenges['weekly']['reward']['materials']=materials(4,4)
    challenge_names=rowlines("""Cyberware Trials|Cyberware-Prüfungen|Épreuves cybernétiques|Pruebas cibernéticas|Prove cibernetiche
Implant Research Projects|Implantat-Forschungsprojekte|Projets de recherche sur les implants|Proyectos de investigación de implantes|Progetti di ricerca sugli impianti
Virtual Arena|Virtuelle Arena|Arène virtuelle|Arena virtual|Arena virtuale
Synthetic Challenges|Synthetische Prüfungen|Défis synthétiques|Desafíos sintéticos|Sfide sintetiche
Body Choice Trial|Körperwahlprüfung|Épreuve du choix corporel|Prueba de elección corporal|Prova di scelta corporea
Community Simulation|Gemeinschaftssimulation|Simulation communautaire|Simulación comunitaria|Simulazione comunitaria""")
    restrs=[{'max_rank':4},{'required_classes':['implant_engineer']},{'min_distinct_factions':3},{'min_faction':2,'featured_faction':True},{'min_faction':2,'featured_faction':True,'max_rank':5},{'min_distinct_factions':3}]
    rdesc=rowlines("""No character above four stars.|Keine Charaktere über vier Sternen.|Aucun personnage au-delà de quatre étoiles.|Ningún personaje por encima de cuatro estrellas.|Nessun personaggio oltre quattro stelle.
Include an Implant Engineer.|Nutze einen Implantat-Ingenieur.|Incluez un ingénieur d’implants.|Incluye un ingeniero de implantes.|Includi un ingegnere di impianti.
Include three distinct body forms.|Nutze drei unterschiedliche Körperformen.|Incluez trois formes corporelles distinctes.|Incluye tres formas corporales distintas.|Includi tre forme corporee diverse.
Use two characters of the featured form.|Nutze zwei Charaktere der vorgestellten Form.|Utilisez deux personnages de la forme vedette.|Usa dos personajes de la forma destacada.|Usa due personaggi della forma protagonista.
Include the featured form and use rank five or less.|Nutze die vorgestellte Form und höchstens Rang fünf.|Incluez la forme vedette, rang cinq au plus.|Incluye la forma destacada y rango cinco o menos.|Includi la forma protagonista e rango cinque o meno.
Use at least three different forms.|Nutze mindestens drei verschiedene Formen.|Utilisez au moins trois formes différentes.|Usa al menos tres formas distintas.|Usa almeno tre forme diverse.""")
    ro=[dict(name=tr(*n),description=tr(*d),restriction=r) for n,r,d in zip(challenge_names,restrs,rdesc)]
    challenges['weekly']['rotations']={'limited':ro[:3],'allegiance':ro[3:] }
    relrows=rowlines("""former_colleagues|Former Corporate Colleagues|Ehemalige Konzernkollegen|Anciens collègues|Antiguos colegas|Ex colleghi
street_partners|Street Partners|Straßenpartner|Partenaires de rue|Compañeros de calle|Compagni di strada
trusted_technician|Trusted Technician|Vertrauter Techniker|Technicien de confiance|Técnico de confianza|Tecnico di fiducia
specialist_client|Implant Specialist and Client|Implantatspezialist und Kunde|Spécialiste et client|Especialista y cliente|Specialista e cliente
synthetic_companions|Synthetic Companions|Synthetische Gefährten|Compagnons synthétiques|Compañeros sintéticos|Compagni sintetici
digital_history|Shared Digital History|Gemeinsame Digitalgeschichte|Histoire numérique commune|Historia digital compartida|Storia digitale condivisa
ideological_rivals|Ideological Rivals|Ideologische Rivalen|Rivaux idéologiques|Rivales ideológicos|Rivali ideologici
longtime_friends|Longtime Friends|Langjährige Freunde|Amis de longue date|Amigos de siempre|Amici di lunga data
former_squad|Former Squad Members|Ehemalige Teammitglieder|Anciens équipiers|Antiguos compañeros|Ex compagni di squadra
organic_synthetic|Organic and Synthetic Allies|Organische und synthetische Verbündete|Alliés organiques et synthétiques|Aliados orgánicos y sintéticos|Alleati organici e sintetici
mentor|Mentor and Apprentice|Mentor und Lehrling|Mentor et apprenti|Mentor y aprendiz|Mentore e apprendista""")
    rels=copy.deepcopy(old['relationships'])
    rels['labels']={k:tr(*v) for k,v in [('Acquaintances',('Fellow Citizens','Mitbürger','Concitoyens','Conciudadanos','Concittadini')),('Friends',('Close Friends','Enge Freunde','Amis proches','Amigos cercanos','Amici stretti')),('Rivals',('Rival Contacts','Rivalisierende Kontakte','Contacts rivaux','Contactos rivales','Contatti rivali')),('Teammates',('Network Partners','Netzwerkpartner','Partenaires réseau','Socios de red','Partner di rete'))]}
    rels['contexts']=[dict(id=id,name=tr(*v)) for id,*v in relrows]
    for k,j in [('travel',1),('friends',7),('rivals',6),('shared_lore',5),('expedition',1),('homeland',0),('old_treaty',9)]:rels['contexts'].append(dict(id=k,name=tr(*relrows[j][1:])))
    rels['training_routes']=['district_lower_city','district_signal_district','district_nomad_perimeter']
    nem=copy.deepcopy(old['nemesis']);nem.update(background='training_facility',alias_prefixes=bounty['adjectives'],alias_suffixes=bounty['nouns'],portrait_hint='An original fictional future city citizen; preserve explicitly specified anatomical form and materials and actual body modifications. No recognizable real person or schematic.',story_hint='A familiar fictional citizen returns in a bounded new simulated encounter. Competition does not define identity.')
    nem['reward']['materials']=materials(0,3)
    crises={'enabled':True,'max_active':3,'max_stages':4,'templates':[]}
    for i,(scene,row) in enumerate(REG.items()):
        name=decorated(row['name'],(': Community Challenge',': Gemeinschaftsprüfung',' : défi communautaire',': desafío comunitario',': sfida comunitaria'))
        rank=min(6,1+i//3);cap=data['rarity'][rank-1]['max_level']
        crises['templates'].append(dict(id='district_event_'+scene,name=name,description=row['description'],stages=[dict(id=scene+'_first',name=tr('First Simulation','Erste Simulation','Première simulation','Primera simulación','Prima simulazione'),description=row['description'],scenes=[scene],rank=rank,level=min(cap,2+i*4),size=2,difficulty='normal',round_limit=48),dict(id=scene+'_return',name=tr('Second Simulation','Zweite Simulation','Deuxième simulation','Segunda simulación','Seconda simulazione'),description=row['description'],scenes=[scene,list(REG)[(i+1)%12]],rank=rank,level=min(cap,5+i*4),size=3,difficulty='normal',round_limit=48)],reward={'promotion':15+i,'training':20+i*3,'xp':120+i*15,'materials':materials(i,3),'tokens':{'standard':1}}))
    return dict(default_scene='neon_hub',legacy_campaign_anchor=None,legacy_campaign_expansion=None,boss_tiers=tiers,raid_modifiers=mods,tower=tower,bounty=bounty,expeditions=routes,challenges=challenges,quests=quests,enabled_modes=['arena','roster','sandbox','training','campaign','survival','scenario','boss','raid','tower','bounty','daily_boss','weekly_challenge'],scene_conditions={},relationships=rels,time_states={'enabled':False},duels={'enabled':True,'bounty_slots':[],'weekly_slots':[]},nemesis=nem,crises=crises)
def market():
    m=base('market');m['supplies'].update(materials=materials(0,4),name=tr('Network Reserve','Netzwerkreserve','Réserve du réseau','Reserva de red','Riserva di rete'),description=tr('Original fictional future city equipment materials.','Originelle fiktive Ausrüstungsmaterialien der Zukunftsstadt.','Matériaux d’équipement fictifs de la ville future.','Materiales ficticios de equipo de la ciudad futura.','Materiali fittizi di attrezzatura della città futura.'))
    return m
def fame():
    rows=rowlines("""unknown_contact|0|Unknown Contact|Unbekannter Kontakt|Contact inconnu|Contacto desconocido|Contatto sconosciuto
local_contact|100|Local Contact|Lokaler Kontakt|Contact local|Contacto local|Contatto locale
network_specialist|500|Network Specialist|Netzwerkspezialist|Spécialiste réseau|Especialista de red|Specialista di rete
district_veteran|1500|District Veteran|Bezirksveteran|Vétéran du quartier|Veterano distrital|Veterano distrettuale
city_luminary|4000|City Luminary|Stadtgröße|Figure de la ville|Figura de la ciudad|Figura cittadina
neon_legend|10000|Neon Legend|Neonlegende|Légende néon|Leyenda neón|Leggenda neon""")
    desc=tr('A fictional milestone in the citizen’s reputation.','Ein fiktiver Meilenstein im Ansehen des Bürgers.','Une étape fictive dans la réputation du citoyen.','Un hito ficticio en la reputación del ciudadano.','Una tappa fittizia nella reputazione del cittadino.')
    return dict(enabled=True,label=tr('Network Recognition','Netzwerkbekanntheit','Notoriété réseau','Reconocimiento de red','Notorietà di rete'),maximum=10000,tiers=[dict(id=id,name=tr(*n),threshold=int(t),description=desc) for id,t,*n in rows],points={'win':6,'participation':1,'difficulty_cap':5,'performance_cap':4,'damage_divisor':500,'healing_divisor':350,'kill_cap':2})
def regional_data():
    cities=[];facilities=['underground_clinic','information_exchange','cyberware_workshop','cybernetics_research_department','medical_center','signal_control_center','biotech_laboratory','training_facility','robotics_laboratory','equipment_storage','residential_quarters','operations_center']
    tasktypes=rowlines("""archive|Archive a Testimony|Aussage archivieren|Archiver un témoignage|Archivar un testimonio|Archiviare una testimonianza|Compare fictional voluntary statements to complete a public record.|Vergleiche fiktive freiwillige Aussagen für einen öffentlichen Bericht.|Comparez des témoignages fictifs volontaires pour un registre public.|Compara testimonios ficticios voluntarios para un registro público.|Confronta testimonianze fittizie volontarie per un registro pubblico.
commons|Prepare the Commons|Gemeinschaftsraum vorbereiten|Préparer les communs|Preparar los comunes|Preparare i beni comuni|Use abstract community work to improve a shared fictional space.|Nutze abstrakte Gemeinschaftsarbeit für einen fiktiven Raum.|Utilisez un effort communautaire abstrait pour un espace fictif partagé.|Usa trabajo comunitario abstracto para un espacio ficticio compartido.|Usa lavoro comunitario astratto per uno spazio fittizio condiviso.
meeting|Neighbourhood Meeting|Nachbarschaftstreffen|Réunion de quartier|Reunión vecinal|Incontro di quartiere|Invite distinct citizens to a voluntarily agreed meeting.|Lade unterschiedliche Bürger zu einem freiwillig vereinbarten Treffen ein.|Invitez différents citoyens à une réunion volontaire.|Invita ciudadanos distintos a una reunión voluntaria.|Invita cittadini diversi a un incontro volontario.
exhibit|Shared Exhibition|Gemeinsame Ausstellung|Exposition partagée|Exposición compartida|Mostra condivisa|Complete a new fictional exhibition with local volunteers.|Vervollständige eine neue fiktive Ausstellung mit lokalen Freiwilligen.|Terminez une exposition fictive avec des bénévoles locaux.|Completa una exposición ficticia con voluntarios locales.|Completa una mostra fittizia con volontari locali.""")
    for i,(id,r) in enumerate(REG.items()):
        tasks=[]
        for j,row in enumerate(tasktypes):
            tail=row[0]; n=row[1:6];d=row[6:]
            nn=tr(r['name']+': '+n[0],*[loc[l][r['name']]+': '+n[x+1] for x,l in enumerate(LANGS)])
            facility=facilities[i] if j in (1,3) else ('information_exchange' if j==0 else 'operations_center')
            tasks.append(dict(id=f'{id}_{tail}',name=nn,description=tr(*d),facility=facility,level=1 if j<3 else 3,workers=1 if j<3 else 2,cost={MATS[(i+j)%12]:2+j},effect={'presence':22+int(j==1)*3,'support':24,'stability':24+int(j==2)*4,'network':22,'pressure':-26},humanitarian=True,reward={'training':4+j,'promotion':3+j,'xp':25+5*j,'reputation':3+j},requires=[tasks[-1]['id']] if j else []))
        cities.append(dict(id=id,name=r['name'],description=r['description'],scenes=[s for s in SCENES if SCENE_REG[s]==id],position=[round(.15+(i%4)*.23,2),round(.17+(i//4)*.32,2)],prerequisites=[] if i==0 else [list(REG)[i-1]],unlock_threshold=35,network=r['affiliation'],tasks=tasks,income={MATS[i]:2+i%3},income_threshold=46,recruit_threshold=75))
    return dict(enabled=True,name=tr('City Districts','Stadtbezirke','Quartiers urbains','Distritos urbanos','Distretti urbani'),regions=cities,campaign_effect={'presence':14,'support':10,'stability':16,'network':10,'pressure':-14},humanitarian_effect={'presence':12,'support':18,'stability':16,'network':16,'pressure':-12},income_interval_hours=24)
def paths():
    rows=[
('cyberware_trials',('Cyberware Trials','Cyberware-Prüfungen','Épreuves cybernétiques','Pruebas cibernéticas','Prove cibernetiche'),'chrome_quarter',['chrome_quarter','cyberware_workshop','training_facility'],'boss_chrome_architect'),
('virtual_arena',('Virtual Arena','Virtuelle Arena','Arène virtuelle','Arena virtual','Arena virtuale'),'signal_district',['signal_district','virtual_simulation_room'],'boss_neural_sovereign'),
('synthetic_challenges',('Synthetic Challenges','Synthetische Prüfungen','Défis synthétiques','Desafíos sintéticos','Sfide sintetiche'),'industrial_basin',['industrial_basin','robotics_laboratory','synthetic_gardens'],'boss_silent_core'),
('body_choice',('Body Choice Trial','Körperwahlprüfung','Épreuve du choix corporel','Prueba de elección corporal','Prova di scelta corporea'),'biosector',['biosector','biotech_laboratory'],'boss_helix_prototype'),
('research_exhibition',('Implant Research Projects','Implantat-Forschungsprojekte','Projets de recherche sur les implants','Proyectos de investigación de implantes','Progetti di ricerca sugli impianti'),'glass_district',['glass_district','cybernetics_research_department'],'boss_prism_director'),
('community_simulation',('Community Simulation','Gemeinschaftssimulation','Simulation communautaire','Simulación comunitaria','Simulazione comunitaria'),'lower_city',['lower_city','neon_market','nomad_perimeter'],None),
('null_journey',('Null Journey','Nullreise','Voyage nul','Viaje nulo','Viaggio nullo'),'null_zone',['null_zone','virtual_simulation_room'],'boss_divided_mind')]
    out=[]
    for i,(id,n,home,scenes,boss) in enumerate(rows):
        n=tr(*n);d=REG[SCENE_REG[home]]['description']
        out.append(dict(id=id,name=n,description=d,home=home,scenes=scenes,rank=min(6,1+i//2),level=5+i*7,size=min(5,2+i//2),phases=3 if i<4 else 4,stability=80-i*4,boss=boss,rules=[],difficulty='normal' if i<4 else 'hard',memento=n))
    return dict(enabled=True,regions=[dict(id=k,name=r['name'],description=r['description']) for k,r in REG.items()],paths=out)
def all_world():
    data,bs,rs=early_data();wr('world_rules',world_rules(data));wr('market',market());wr('fame',fame());wr('settlement',settlement_data(data));wr('regional_campaign',regional_data());wr('scenario_paths',paths())
    (ROOT/'scripts/neon-world-locales.json').write_text(json.dumps(loc,ensure_ascii=False,indent=2)+'\n')
    print('Authored 50 missions, 16 bosses, 8 raids, 104 ordinary & external items, 14 facilities, 12 districts, 7 optional paths.')
if __name__=='__main__' and '--early' not in sys.argv:all_world()
