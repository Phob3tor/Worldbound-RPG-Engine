"""Five-language UI and mechanics dictionaries. Fictional proper names remain
stable; supplemental long authored lore uses the documented English fallback."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'modules/dead-mans-frontier'
def read(p):return json.loads((ROOT/p).read_text())
def write(p,x):(ROOT/p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
loc={l:(read('locales/'+l+'.json') if (ROOT/'locales'/f'{l}.json').exists() else {}) for l in ['en','de','fr','es','it']}
therapy=['fr','es','it']
def tr(en,*vals):
 for lg,v in zip(('de','fr','es','it'),vals):loc[lg][en]=v
 loc['en'][en]=en
def multi(keys,fr,es,it):
 for k,a,b,c in zip(keys,fr.split('|'),es.split('|'),it.split('|')):
  loc['fr'][k]=a;loc['es'][k]=b;loc['it'][k]=c
 assert len(keys)==len(fr.split('|'))==len(es.split('|'))==len(it.split('|')),(len(keys),len(fr.split('|')),len(es.split('|')),len(it.split('|')))
classes=read('content/classes.json');groups=read('content/factions.json');status=read('content/status_effects.json');resources=read('content/combat_resources.json')['definitions'];abilities=read('content/abilities.json')
multi([v['name'] for v in groups['factions'].values()],
'Humains|Revenants|Spectres|Vampires|Goules|Nés du vide|Maudits|Peuple nocturne|Métamorphes|Marcheurs de cendre|Liés aux os|Nés de la faille',
'Humanos|Revenidos|Espectros|Vampiros|Necrófagos|Nacidos del vacío|Malditos|Linaje nocturno|Cambiaformas|Caminantes de ceniza|Ligados al hueso|Nacidos de la grieta',
'Umani|Redivivi|Spettri|Vampiri|Ghoul|Nati del vuoto|Maledetti|Stirpe notturna|Mutapelle|Camminatori di cenere|Legati alle ossa|Nati dalla fenditura')
multi([v['name'] for v in groups['reputation_factions'].values()],
'Adjoints de fer|Nés de la poussière|Compagnie Blackrail|Alliance d’argent|Église du vide|Cercle carmin|Union des fossoyeurs|Lanternes errantes|Prospecteurs de cendre|Cour pâle|Les Oubliés|Les Libres',
'Diputados de hierro|Nacidos del polvo|Compañía Blackrail|Pacto de plata|Iglesia del vacío|Círculo carmesí|Unión de enterradores|Linternas errantes|Prospectores de ceniza|Corte pálida|Los Olvidados|Los Libres',
'Deputati di ferro|Nati della polvere|Compagnia Blackrail|Patto d’argento|Chiesa del vuoto|Circolo cremisi|Unione dei becchini|Lanterne erranti|Cercatori di cenere|Corte pallida|I Dimenticati|I Liberi')
multi([x['name'] for x in classes],
'Pistolero|Marshal|Hors-la-loi|Chasseur de primes|Tireur de précision|Médecin de frontière|Fossoyeur|Exorciste|Occultiste|Lieuse de malédictions|Médium|Gardien des tombes|Chasseur nocturne|Pisteur|Prédicateur|Errant|Joueur|Duelliste|Forgeron|Alchimiste|Saboteur|Garde ferroviaire|Prospecteur|Chevalier revenant|Collecteur d’âmes|Marcheur de faille',
'Pistolero|Marshal|Forajido|Cazarrecompensas|Tirador de precisión|Médico de frontera|Enterrador|Exorcista|Ocultista|Vinculador de maldiciones|Médium|Guardián de tumbas|Cazador nocturno|Rastreador|Predicador|Vagabundo|Jugador|Duelista|Herrero|Alquimista|Saboteador|Guardia ferroviario|Prospector|Caballero revenido|Coleccionista de almas|Caminante de grietas',
'Pistolero|Marshal|Fuorilegge|Cacciatore di taglie|Tiratore di precisione|Medico di frontiera|Becchino|Esorcista|Occultista|Legatore di maledizioni|Medium|Custode delle tombe|Cacciatore notturno|Segugio|Predicatore|Vagabondo|Giocatore|Duellante|Fabbro|Alchimista|Sabotatore|Guardia ferroviaria|Cercatore|Cavaliere redivivo|Collezionista di anime|Camminatore delle fenditure')
multi([v['name'] for v in resources],'Résolution|Effroi|Endurance|Concentration|Énergie spirituelle','Determinación|Pavor|Resistencia|Concentración|Energía espiritual','Determinazione|Terrore|Resistenza|Concentrazione|Energia spirituale')
multi([v['name'] for v in status],
'Frappé d’effroi|Résolution ébranlée|Marque nocturne|Hanté|Maudit|Marque d’argent|Temps emprunté|Reflet pâle|Brûlant|Marque de fatigue|Exposition toxique|Peur|Interrompu|Déconcerté|Ébranlé|Garde usée|Épuisement|Exposé|Ralenti|Hésitant|Pause désorientée|Marqué|Aveuglé par la poussière|Affaibli|Marque de faille|Récupération|Régénération|Protégé|Fortifié|Concentré|Gardé|Accéléré|Dissimulé|Béni|Abrité|Inspiré|Renforcé|Défiant|Chargé d’esprit|Ombragé|Garde réactive|Dernière résistance|Appel collectif|Élan de fortune|Brève protection|Protection de lanterne|Éclairé par la lune|Espoir|Garde de résolution|Écho d’effroi',
'Golpeado por pavor|Determinación sacudida|Marca nocturna|Embrujado|Maldito|Marca de plata|Tiempo prestado|Reflejo pálido|Ardiendo|Marca de fatiga|Exposición tóxica|Miedo|Interrumpido|Desconcertado|Sacudido|Guardia desgastada|Agotamiento|Expuesto|Ralentizado|Vacilante|Pausa desorientada|Marcado|Cegado por polvo|Debilitado|Marca de grieta|Recuperación|Regeneración|Resguardado|Fortificado|Concentrado|Guardado|Acelerado|Oculto|Bendecido|Protegido|Inspirado|Reforzado|Desafiante|Carga espiritual|Sombreado|Guardia reactiva|Última resistencia|Llamada colectiva|Impulso de fortuna|Protección breve|Protección de linterna|Iluminado por la luna|Esperanza|Guardia de voluntad|Eco de pavor',
'Colpito dal terrore|Determinazione scossa|Marca notturna|Infestato|Maledetto|Marca d’argento|Tempo preso in prestito|Riflesso pallido|In fiamme|Marca di fatica|Esposizione tossica|Paura|Interrotto|Turbato|Scosso|Guardia usurata|Esaurimento|Esposto|Rallentato|Esitante|Pausa disorientata|Marcato|Accecato dalla polvere|Indebolito|Marca della fenditura|Recupero|Rigenerazione|Riparato|Fortificato|Concentrato|Difeso|Accelerato|Nascosto|Benedetto|Protetto|Ispirato|Potenziato|Sfidante|Carico spirituale|Ombreggiato|Guardia reattiva|Ultima resistenza|Richiamo collettivo|Slancio della fortuna|Protezione breve|Protezione della lanterna|Illuminato dalla luna|Speranza|Guardia della determinazione|Eco del terrore')
dmg=read('content/damage_types.json');multi([k.title() for k in dmg],'Physique|Ballistique|Tranchant|Perforant|Contondant|Feu|Argent|Sacré|Profane|Spectral|Malédiction|Faille|Toxique','Físico|Balístico|Cortante|Perforante|Contundente|Fuego|Plata|Sagrado|Profano|Espectral|Maldición|Grieta|Tóxico','Fisico|Balistico|Taglio|Perforante|Contundente|Fuoco|Argento|Sacro|Profano|Spettrale|Maledizione|Fenditura|Tossico')
for k in dmg:
 for lg in therapy:loc[lg][k]=loc[lg][k.title()]
# Five-language module-specific navigation.
terms={
'Headquarters':('Repaire','Escondite','Rifugio'),'Recruit':('Bureau de recrutement','Oficina de reclutamiento','Ufficio di reclutamento'),'Recruitment':('Bureau de recrutement','Oficina de reclutamiento','Ufficio di reclutamento'),
'Recruits':('Habitants de frontière','Habitantes de frontera','Abitanti della frontiera'),'Roster':('Le Registre','El Registro','Il Registro'),'Your recruits':('Vos habitants','Tus habitantes','I tuoi abitanti'),'Select recruits':('Choisir les habitants','Seleccionar habitantes','Seleziona abitanti'),
'Campaign':('Les Territoires creux','Los Territorios Huecos','I Territori Vuoti'),'Arena':('La Confrontation','La Confrontación','Lo Scontro'),'Factions':('Allégeances de frontière','Afiliaciones de frontera','Alleanze di frontiera'),'Faction':('Lignée','Linaje','Stirpe'),
'Faction reputation':('Réputation d’allégeance','Reputación de afiliación','Reputazione di alleanza'),'Faction bonus':('Cohésion d’allégeance','Cohesión de afiliación','Coesione di alleanza'),'Faction shop':('Échange d’allégeance','Intercambio de afiliación','Scambio di alleanza'),'Faction credits':('Marques d’allégeance','Marcas de afiliación','Marchi di alleanza'),'Faction contracts':('Contrats d’allégeance','Contratos de afiliación','Contratti di alleanza'),'Faction emblems':('Emblèmes de lignée','Emblemas de linaje','Emblemi di stirpe'),'All factions':('Toutes les lignées','Todos los linajes','Tutte le stirpi'),'Compatible factions':('Lignées compatibles','Linajes compatibles','Stirpi compatibili'),
'Inventory':('Inventaire de la frontière','Inventario fronterizo','Inventario di frontiera'),'Equipment':('Équipement de la frontière','Equipo fronterizo','Equipaggiamento di frontiera'),'Training':('Entraînement de la frontière','Entrenamiento fronterizo','Allenamento di frontiera'),'Training arena':('Pratique de la frontière','Práctica fronteriza','Pratica di frontiera'),'Expeditions':('Expéditions des pistes','Expediciones por senderos','Spedizioni sui sentieri'),'Tower':('La Nuit sans fin','La Noche interminable','La Notte infinita'),'Endgame Tower':('La Nuit sans fin','La Noche interminable','La Notte infinita'),'Workshop':('Armurerie et reliques','Armería y reliquias','Armeria e reliquie'),'Crafting':('Atelier des reliques','Taller de reliquias','Officina delle reliquie'),'Mastery':('Actes infâmes','Hazañas infames','Gesta infami'),'Talent trees':('Spécialisations','Especializaciones','Specializzazioni'),'Talents':('Spécialisations','Especializaciones','Specializzazioni'),'PERSONNEL DOSSIER':('DOSSIER DE FRONTIÈRE','EXPEDIENTE FRONTERIZO','DOSSIER DI FRONTIERA'),
'Collection':('Galerie de collection','Galería de colección','Galleria della collezione'),'Bestiary':('Livre de l’Innaturel','Libro de lo Antinatural','Libro dell’Innaturale'),'Supernatural traits':('Morphologie héritée','Morfología heredada','Morfologia ereditata'),'Manifestation':('Manifestation','Manifestación','Manifestazione'),'Black Market':('Échange des Nés de la poussière','Intercambio de Nacidos del polvo','Scambio dei Nati della polvere'),'Quartermaster':('Intendance','Intendencia','Intendenza'),'Dungeons':('Lieux hantés','Lugares encantados','Luoghi infestati'),'Raids':('Calamités de frontière','Calamidades fronterizas','Calamità di frontiera'),'Contracts':('Tableau des primes','Tablón de recompensas','Bacheca delle taglie'),'Achievements':('Légendes de la frontière','Leyendas de la frontera','Leggende di frontiera'),'Tokens':('Marques de recrutement','Marcas de reclutamiento','Marchi di reclutamento'),'Species':('Espèce','Especie','Specie'),'Subspecies':('Variante de manifestation','Variante de manifestación','Variante di manifestazione'),'Affiliation':('Allégeance','Afiliación','Alleanza'),
'WORLD':("DEAD MAN'S FRONTIER","DEAD MAN'S FRONTIER","DEAD MAN'S FRONTIER"),'PERSONAL NETWORK // OFFLINE':('RÉSEAU FRONTIÈRE // HORS LIGNE','RED FRONTERIZA // SIN CONEXIÓN','RETE DI FRONTIERA // OFFLINE'),'YOUR HEADQUARTERS /':('VOTRE REPAIRE /','TU ESCONDITE /','IL TUO RIFUGIO /'),'Your city. Your people. Your destiny.':('Au-delà du dernier horizon.','Más allá del último horizonte.','Oltre l’ultimo orizzonte.')}
theme=read('config/theme.json');term=theme['terminology']
for idx,lg in enumerate(therapy):
 term[lg]={k:v[idx] for k,v in terms.items()}
 for k,v in term[lg].items():loc[lg][term['en'].get(k,k)]=v
write('config/theme.json',theme)
# Proper fictional character names intentionally shared. All 550 exact
# mechanical descriptions localized from effect metadata.
status_names={s['id']:s['name'] for s in status};res_names={r['id']:r['name'] for r in resources}
OPS={
'damage':('Dégâts','Daño','Danno'),'heal':('Récupération de PV','Recuperación de PS','Recupero PV'),'shield':('Bouclier de PV','Escudo de PS','Scudo PV'),
'status':('État','Estado','Stato'),'resource':('Restaure','Restaura','Ripristina'),'drain_resource':('Retire','Retira','Sottrae'),'transfer_resource':('Transfère','Transfiere','Trasferisce'),
'cleanse':('Retire les malus','Elimina penalizaciones','Rimuove penalità'),'dispel':('Retire les bonus','Elimina mejoras','Rimuove bonus'),'ap':('Points d’action','Puntos de acción','Punti azione'),'drain_ap':('Retire les points d’action','Retira puntos de acción','Sottrae punti azione'),
'passive_mod':('Bonus passif','Bonificación pasiva','Bonus passivo'),'passive_type':('Dégâts passifs','Daño pasivo','Danno passivo'),'counter':('Chance de réaction','Probabilidad de reacción','Probabilità di reazione'),'round_heal':('Récupération par manche','Recuperación por ronda','Recupero per turno'),
'survive':('Survie unique','Supervivencia única','Sopravvivenza singola'),'opening_shield':('Bouclier initial','Escudo inicial','Scudo iniziale'),'team_attack':('Attaque collective','Ataque de equipo','Attacco di squadra'),'passive_reflect':('Réflexion','Reflejo','Riflessione'),
'revive':('Retour en activité','Retorno a la actividad','Ritorno in attività'),'summon':('Apparition temporaire','Aparición temporal','Apparizione temporanea')}
stat_names=['hp','attack','defense','initiative','accuracy','evasion','crit','crit_damage','status_accuracy','status_resistance','resistance','healing','damage_taken','shield_power']
multi(stat_names,'PV|Attaque|Défense|Initiative|Précision|Esquive|Critique|Dégâts critiques|Précision des états|Résistance aux états|Résistance|Récupération|Dégâts subis|Puissance du bouclier','PS|Ataque|Defensa|Iniciativa|Precisión|Evasión|Crítico|Daño crítico|Precisión de estados|Resistencia a estados|Resistencia|Recuperación|Daño recibido|Potencia de escudo','PV|Attacco|Difesa|Iniziativa|Precisione|Schivata|Critico|Danno critico|Precisione stati|Resistenza stati|Resistenza|Recupero|Danno ricevuto|Potenza scudo')
def val(l,k):return loc[l].get(k,k)
def effdesc(e,l,i):
 op=e['op'];label=OPS.get(op,(op,op,op))[i];power=e.get('power',0)
 if op=='status':
  return f"{label} {val(l,status_names[e['status']])} ({e['duration']} {('tours','turnos','turni')[i]}, {e['chance']*100:.0f}%)"+((' · soi',' · propio',' · sé')[i] if e.get('to')=='self' else '')
 if op=='damage':
  txt=f"{label} {val(l,e['type'])} ×{power:.2f}"
  for k,trn in [('pierce',('perforation','perforación','perforazione')),('crit_bonus',('bonus critique','bono crítico','bonus critico')),('execute',('bonus faible PV','bono PS bajos','bonus PV bassi')),('hurt_bonus',('bonus PV manquants','bono PS perdidos','bonus PV mancanti')),('lifesteal',('récupération','recuperación','recupero'))]:
   if k in e:txt+=f", {e[k]*100:.0f}% {trn[i]}"
  if 'status_bonus' in e:
   q=e['status_bonus'];txt+=f", +{q['power']*100:.0f}% vs {val(l,status_names[q['status']])}"
 elif op=='summon':txt=f"{label} {e['summon'].replace('_',' ').title()}"
 elif op in ('resource','drain_resource','transfer_resource'):txt=f"{label} {power} {val(l,res_names[e['resource']])}"
 elif op in ('cleanse','dispel','ap','drain_ap'):txt=f"{label}: {power}"
 elif op in ('passive_mod','passive_type'):
  txt=f"{label} {val(l,e.get('stat',e.get('type','')))} {power*100:.1f}%"
 else:txt=f"{label} {power*100:.1f}%"
 if e.get('time_states'):
  txt+=' ('+', '.join(val(l,k) for k in e['time_states'])+')'
 if e.get('resource_condition'):
  q=e['resource_condition'];txt+=f" ({val(l,res_names[q['resource']])} ≥ {q['min']})"
 if e.get('to')=='self':txt+=(' · soi',' · propio',' · sé')[i]
 return txt
for k,de,fr,es,it in [('dawn','Dämmerung','Aube','Alba','Alba'),('daylight','Tageslicht','Jour','Luz del día','Luce del giorno'),('dusk','Abenddämmerung','Crépuscule','Crepúsculo','Crepuscolo'),('midnight','Mitternacht','Minuit','Medianoche','Mezzanotte'),('new_moon','Neumond','Nouvelle lune','Luna nueva','Luna nuova'),('full_moon','Vollmond','Pleine lune','Luna llena','Luna piena'),('blood_moon','Blutmond','Lune de sang','Luna de sangre','Luna di sangue'),('black_sundown','Schwarzer Sonnenuntergang','Coucher de soleil noir','Ocaso negro','Tramonto nero')]:
 tr(k,de,fr,es,it)
ability_names={
"Dead Man's Hand":('Main du mort','Mano del muerto','Mano del morto'),
'Last Stand':('Dernière résistance','Última resistencia','Ultima resistenza'),
'Silver Judgment':('Jugement d’argent','Juicio de plata','Giudizio d’argento'),
'Midnight Whisper':('Murmure de minuit','Susurro de medianoche','Sussurro di mezzanotte'),
'Grave Dust':('Poussière des tombes','Polvo de tumba','Polvere delle tombe'),
'Lantern of Hope':('Lanterne d’espoir','Linterna de esperanza','Lanterna della speranza'),
'Hollow Warning':('Avertissement du vide','Advertencia del vacío','Avvertimento del vuoto'),
'Unfinished Business':('Affaire inachevée','Asunto pendiente','Questione incompiuta'),
'Blackrail Ambush':('Surprise Blackrail','Sorpresa Blackrail','Sorpresa Blackrail'),
'Borrowed Time':('Temps emprunté','Tiempo prestado','Tempo preso in prestito'),
'Pale Reflection':('Reflet pâle','Reflejo pálido','Riflesso pallido'),
'Final Testament':('Dernier testament','Último testamento','Ultimo testamento'),
'Cursed Fortune':('Fortune maudite','Fortuna maldita','Fortuna maledetta'),
'Ghostlight':('Lueur fantôme','Luz fantasmal','Luce spettrale'),
'Dust Devil':('Diable de poussière','Remolino de polvo','Diavolo di polvere'),
'Unbroken Resolve':('Résolution intacte','Determinación intacta','Determinazione intatta'),
'Blood Moon':('Lune de sang','Luna de sangre','Luna di sangue'),
'Quick Draw':('Départ rapide','Inicio rápido','Avvio rapido')}
for a in abilities:
 for i,lg in enumerate(therapy):
  title=ability_names.get(a['name'],(a['name'],)*3)[i];loc[lg][a['name']]=title
  loc[lg][a['description']]=title+' — '+'; '.join(effdesc(e,lg,i) for e in a['effects'])
for c in classes:
 for i,lg in enumerate(therapy):loc[lg][c['description']]=loc[lg][c['name']]+(' : spécialisation RPG fictive de la frontière.',' : especialización RPG ficticia de la frontera.',' : specializzazione RPG immaginaria della frontiera.')[i]
for g,v in groups['factions'].items():
 for i,lg in enumerate(therapy):loc[lg][v['description']]=loc[lg][v['name']]+(' : lignée fictive de la frontière, avec une morphologie distinctive.',' : linaje ficticio de la frontera, con morfología distintiva.',' : stirpe immaginaria della frontiera con morfologia distintiva.')[i]
for r in resources:
 for j,lg in enumerate(therapy):loc[lg][r['description']]=loc[lg][r['name']]+(' : compteur RPG fictif et limité.',' : contador RPG ficticio y limitado.',' : contatore RPG immaginario e limitato.')[j]
for s in status:
 for i,lg in enumerate(therapy):
  vals=[f"{val(lg,k)} {v*100:+.0f}%" for k,v in s.get('mods',{}).items()]
  if s.get('dot'):vals.append(f"{s['dot']*100:.1f}% {('dégâts par manche','daño por ronda','danno per turno')[i]}")
  if s.get('hot'):vals.append(f"{s['hot']*100:.1f}% {('récupération','recuperación','recupero')[i]}")
  if s.get('resource_condition'):
   q=s['resource_condition'];vals.append(f"{val(lg,res_names[q['resource']])} ≥ {q['min']}")
  if s.get('resource_upkeep'):
   q=s['resource_upkeep'];vals.append(f"{('Coût','Coste','Costo')[i]} {q['amount']} {val(lg,res_names[q['resource']])}/{q['timing']}")
  loc[lg][s['description']]=loc[lg][s['name']]+((': '+'; '.join(vals)) if vals else (' : état temporaire de jeu.',' : estado temporal de juego.',' : stato temporaneo di gioco.')[i])
for p in read('content/species.json').values():
 for v in p['subtypes']:
  for lg in therapy:loc[lg][v['name']]=v['name']
frontier=read('content/frontier_systems.json')
pacts=[
('Der Bleiche Wächter','Le Veilleur pâle','El Vigilante Pálido','Il Custode Pallido'),
('Der Hohle Mond','La Lune creuse','La Luna Hueca','La Luna Vuota'),
('Der Vergessene Chor','Le Chœur oublié','El Coro Olvidado','Il Coro Dimenticato'),
('Der Ascherichter','Le Juge de cendre','El Juez de Ceniza','Il Giudice di Cenere'),
('Der Mitternachtspassagier','Le Passager de minuit','El Pasajero de Medianoche','Il Passeggero di Mezzanotte'),
('Das Lange Schweigen','Le Long Silence','El Largo Silencio','Il Lungo Silenzio')]
pactdesc=[
('Ein geduldiger Wächter bietet eine zweite Chance, aber verlangsamt Entschlüsse.','Un gardien patient offre une seconde chance, au prix d’une délibération lente.','Un guardián paciente ofrece una segunda oportunidad a cambio de deliberar más despacio.','Un custode paziente offre una seconda possibilità al prezzo di una lenta deliberazione.'),
('Mondlicht schärft den Fokus, macht aber den Willen im Tageslicht fragiler.','La clarté lunaire affine le porteur mais fragilise sa résolution le jour.','La claridad lunar agudiza al portador pero fragiliza su determinación de día.','La chiarezza lunare acuisce il portatore ma indebolisce la determinazione di giorno.'),
('Ein stiller Chor schützt den Träger und fordert einen Teil seines Fokus.','Un chœur silencieux protège le porteur et réclame une part de sa concentration.','Un coro silencioso protege al portador y reclama parte de su concentración.','Un coro silenzioso protegge il portatore e richiede parte della sua concentrazione.'),
('Ein strenger Beschützer begegnet Aggression auf Kosten der Ausdauer.','Un protecteur sévère répond à l’agression au prix de l’endurance.','Un protector severo responde a la agresión a costa de la resistencia.','Un protettore severo risponde all’aggressione al costo della resistenza.'),
('Ein mysteriöser Reisender schenkt unnatürliche Haltung auf Kosten der körperlichen Abwehr.','Un voyageur mystérieux offre une assurance surnaturelle au prix de la défense physique.','Un viajero misterioso ofrece aplomo sobrenatural a costa de la defensa física.','Un viaggiatore misterioso offre compostezza soprannaturale a costo della difesa fisica.'),
('Ein geduldiger Pakt gewährt Widerstand, dämpft aber Angriffsgelegenheiten.','Un pacte de patience confère de la résistance mais réduit les occasions d’attaque.','Un pacto de paciencia concede resistencia pero reduce las oportunidades de ataque.','Un patto di pazienza concede resistenza ma riduce le occasioni d’attacco.')]
for r,n,d in zip(frontier['bindings'],pacts,pactdesc):
 tr(r['name'],*n);tr(r['description'],*d)
standing=[('Gesetzestreue','Légalité','Legalidad','Legalità'),('Berüchtigtheit','Infamie','Infamia','Infamia'),('Jägerruf','Réputation de chasseur','Reputación de cazador','Reputazione del cacciatore'),('Übernatürlicher Ruf','Réputation surnaturelle','Reputación sobrenatural','Reputazione soprannaturale'),('Örtliches Ansehen','Réputation locale','Reputación local','Reputazione locale')]
for r,v in zip(frontier['standing'],standing):tr(r['name'],*v)
for en,de,fr,es,it in [('Book of the Unnatural','Buch des Unnatürlichen','Livre de l’Innaturel','Libro de lo Antinatural','Libro dell’Innaturale'),('Resolve','Entschlossenheit','Résolution','Determinación','Determinazione'),('Dread','Schrecken','Effroi','Pavor','Terrore'),('Pacts','Pakte','Pactes','Pactos','Patti'),('Duel','Duell','Duel','Duelo','Duello'),('Cursed Relics','Verfluchte Relikte','Reliques maudites','Reliquias malditas','Reliquie maledette')]:tr(en,de,fr,es,it)
for lg,d in loc.items():write('locales/'+lg+'.json',d)
manifest=read('manifest.json');manifest['languages']=['en','de','fr','es','it'];write('manifest.json',manifest)
print('Frontier dictionaries', {k:len(v) for k,v in loc.items()})
