"""Offline EN/DE primary module content + FR/ES/IT interface/mechanics dictionaries.
Fictional proper names remain stable; long artistic lore falls back to English.
No changes to gameplay data.
"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'modules/microcosmos'
def read(p):return json.loads((ROOT/p).read_text())
def write(p,x):(ROOT/p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
loc={l:(read('locales/'+l+'.json') if (ROOT/'locales'/f'{l}.json').exists() else {}) for l in ['en','de','fr','es','it']}
def tr(en,*vals):
 for lg,v in zip(('de','fr','es','it'),vals):loc[lg][en]=v
 loc['en'][en]=en
def multi(keys,fr,es,it):
 for k,a,b,c in zip(keys,fr.split('|'),es.split('|'),it.split('|')):
  loc['fr'][k]=a;loc['es'][k]=b;loc['it'][k]=c
 assert len(keys)==len(fr.split('|'))==len(es.split('|'))==len(it.split('|')),(len(keys),len(fr.split('|')),len(es.split('|')),len(it.split('|')))
classes=read('content/classes.json');groups=read('content/factions.json')['factions'];an=read('content/anatomy.json');status=read('content/status_effects.json');resources=read('content/combat_resources.json')['definitions'];abilities=read('content/abilities.json')
therapy=['fr','es','it']
multi([v['name'] for v in groups.values()],
'Bactéries|Archées|Particules virales fictives|Amiboïdes|Ciliés|Flagellés|Microchampignons|Microalgues|Formes siliceuses|Cyanobactéries|Cellules défensives fictives|Particules inspirées des phages|Formes dormantes|Microfaune|Organismes coloniaux|Collectifs symbiotiques',
'Bacterias|Arqueas|Partículas virales ficticias|Ameboides|Ciliados|Flagelados|Microhongos|Microalgas|Formas silíceas|Cianobacterias|Células defensivas ficticias|Partículas inspiradas en fagos|Formas latentes|Microfauna|Organismos coloniales|Colectivos simbióticos',
'Batteri|Archei|Particelle virali immaginarie|Ameboidi|Ciliati|Flagellati|Microfunghi|Microalghe|Forme silicee|Cianobatteri|Cellule difensive immaginarie|Particelle ispirate ai fagi|Forme dormienti|Microfauna|Organismi coloniali|Collettivi simbiotici')
multi([x['name'] for x in classes],
'Gardien de membrane|Colosse cellulaire|Collecteur d’énergie|Phagocyte fictif|Réplicateur de jetons|Symbionte|Gardien dormant|Collecteur de lumière|Collecteur alternatif|Architecte colonial|Éclaireur cellulaire|Briseur de membrane|Perturbateur de signaux|Survivant adaptatif|Gardien osmotique|Spécialiste des réserves|Défenseur structurel|Microprédateur|Trompeur cellulaire|Régénérateur|Gardien du collectif|Spécialiste du repos|Contrôleur de motifs|Spécialiste évolutif',
'Guardián de membrana|Coloso celular|Recolector de energía|Fagocito ficticio|Replicador de fichas|Simbionte|Guardián latente|Recolector de luz|Recolector alternativo|Arquitecto colonial|Explorador celular|Rompedor de membrana|Perturbador de señales|Superviviente adaptativo|Guardián osmótico|Especialista en reservas|Defensor estructural|Microdepredador|Embaucador celular|Regenerador|Guardián colectivo|Especialista en reposo|Controlador de patrones|Especialista evolutivo',
'Guardiano della membrana|Colosso cellulare|Raccoglitore di energia|Fagocita immaginario|Replicatore di gettoni|Simbionte|Guardiano dormiente|Raccoglitore di luce|Raccoglitore alternativo|Architetto coloniale|Esploratore cellulare|Frantumatore di membrana|Disturbatore di segnali|Sopravvissuto adattivo|Guardiano osmotico|Specialista delle riserve|Difensore strutturale|Micropredatore|Ingannatore cellulare|Rigeneratore|Guardiano collettivo|Specialista del riposo|Controllore di motivi|Specialista evolutivo')
multi([v['name'] for v in an['types'].values()],
'Forme en bâtonnet|Forme arrondie|Forme incurvée|Forme flexible|Forme frangée|Forme en ruban|Forme filamenteuse|Forme minérale|Forme vésiculaire|Particule fictive facettée|Particule décorative fictive|Forme au repos|Forme de microfaune|Mosaïque coloniale|Mosaïque collective',
'Forma de bastón|Forma redondeada|Forma curvada|Forma flexible|Forma con flecos|Forma de cinta|Forma filamentosa|Forma mineral|Forma vesicular|Partícula ficticia facetada|Partícula decorativa ficticia|Forma en reposo|Forma de microfauna|Mosaico colonial|Mosaico colectivo',
'Forma a bastoncello|Forma arrotondata|Forma curva|Forma flessibile|Forma frangiata|Forma a nastro|Forma filamentosa|Forma minerale|Forma vescicolare|Particella immaginaria sfaccettata|Particella decorativa immaginaria|Forma a riposo|Forma di microfauna|Mosaico coloniale|Mosaico collettivo')
multi([v['name'] for v in an['sizes'].values()],'Minuscule|Petite|Moyenne|Grande|Immense|Colossale','Minúscula|Pequeña|Mediana|Grande|Enorme|Colosal','Minuscola|Piccola|Media|Grande|Enorme|Colossale')
multi([v['name'] for v in an['movements'].values()],'Dérive|Glissement|Flexion|Mouvement de frange|Mouvement de ruban|Rampement|Ancrage|Mouvement collectif','Deriva|Deslizamiento|Flexión|Movimiento de flecos|Movimiento de cinta|Reptación|Anclaje|Movimiento colectivo','Deriva|Scivolamento|Flessione|Movimento frangiato|Movimento a nastro|Strisciamento|Ancoraggio|Movimento collettivo')
multi([v['name'] for v in an['habitats'].values()],'Goutte d’eau douce|Microzone océanique profonde|Étang ensoleillé|Réseau du sol|Habitat de mousse|Surface minérale|Débris organiques|Collectif flottant|Poche de cristal de glace|Microzone thermique|Bassin salin|Couche de sédiments','Gota de agua dulce|Microzona oceánica profunda|Estanque soleado|Red del suelo|Hábitat de musgo|Superficie mineral|Detritos orgánicos|Colectivo flotante|Bolsa de cristales de hielo|Microzona térmica|Cuenca salina|Capa de sedimentos','Goccia d’acqua dolce|Microzona oceanica profonda|Stagno soleggiato|Rete del suolo|Habitat di muschio|Superficie minerale|Detrito organico|Collettivo galleggiante|Tasca di cristalli di ghiaccio|Microzona termica|Bacino salino|Strato di sedimenti')
multi([v['name'] for v in resources],'Énergie cellulaire|Points de réserve|Intégrité structurelle','Energía celular|Puntos de reserva|Integridad estructural','Energia cellulare|Punti riserva|Integrità strutturale')
multi([v['name'] for v in status],
'Épuisé|Instable|Perturbé|Sous pression|Protégé|Adapté|Récupération|Condensé|Chargé|Lié|Dormant|Marque de signal|Fragmenté|Désorienté|Exposé|Ralenti|Régénération|Fortifié|Concentré|Ancré|Pause|Gardé|Accéléré|Marqué|Dissimulé|Abrité|Affaibli|Coordonné|Renforcé|Surmené|Stable|Garde réactive|Résolution|Signal partagé|Élan fluide|Brève adaptation|Interrompu|Déconcerté|Dérive thermique|Pression osmotique fictive|Écran énergétique|Écran d’intégrité|Concentration de réserve|Prisme prêt|Garde liée|Enveloppe prête|Repos équilibré|Écho du signal',
'Agotado|Inestable|Perturbado|Bajo presión|Protegido|Adaptado|Recuperación|Condensado|Cargado|Vinculado|Latente|Marca de señal|Fragmentado|Desorientado|Expuesto|Ralentizado|Regeneración|Fortificado|Concentrado|Anclado|Pausa|Guardado|Acelerado|Marcado|Oculto|Resguardado|Debilitado|Coordinado|Reforzado|Sobrecargado|Estable|Guardia reactiva|Resolución|Señal compartida|Impulso fluido|Adaptación breve|Interrumpido|Desconcertado|Deriva térmica|Presión osmótica ficticia|Escudo de energía|Escudo de integridad|Foco de reserva|Prisma listo|Guardia vinculada|Envoltura lista|Reposo equilibrado|Eco de señal',
'Esaurito|Instabile|Perturbato|Sotto pressione|Protetto|Adattato|Recupero|Condensato|Carico|Collegato|Dormiente|Marca di segnale|Frammentato|Disorientato|Esposto|Rallentato|Rigenerazione|Fortificato|Concentrato|Ancorato|Pausa|Difeso|Accelerato|Marcato|Nascosto|Riparato|Indebolito|Coordinato|Potenziato|Sovraccarico|Stabile|Guardia reattiva|Risoluzione|Segnale condiviso|Slancio fluido|Adattamento breve|Interrotto|Turbato|Deriva termica|Pressione osmotica immaginaria|Schermo energetico|Schermo di integrità|Concentrazione di riserva|Prisma pronto|Guardia collegata|Involucro pronto|Riposo equilibrato|Eco del segnale')
dmg=read('content/damage_types.json');multi([k.title() for k in dmg],'Impulsion|Pression|Signal|Abrasion|Structure|Osmose fictive|Thermique|Lumière|Perturbation','Impulso|Presión|Señal|Abrasión|Estructura|Ósmosis ficticia|Térmico|Luz|Perturbación','Impulso|Pressione|Segnale|Abrasione|Struttura|Osmosi immaginaria|Termico|Luce|Disturbo')
for k in dmg:
 for lg in therapy:loc[lg][k]=loc[lg][k.title()]
# Core UI aliases. Exact authored terms, not English placeholders.
terms={
'Headquarters':('Microhabitat','Microhábitat','Microhabitat'),
'Recruit':('Découverte','Descubrimiento','Scoperta'),
'Recruitment':('Découverte des formes','Descubrimiento de formas','Scoperta delle forme'),
'Recruits':('Formes','Formas','Forme'),
'Roster':('Collection de formes','Colección de formas','Collezione di forme'),
'Your recruits':('Vos formes','Tus formas','Le tue forme'),
'Select recruits':('Choisir les formes','Seleccionar formas','Seleziona forme'),
'Campaign':('Exploration microcosmique','Exploración microcósmica','Esplorazione microcosmica'),
'Factions':('Groupes biologiques','Grupos biológicos','Gruppi biologici'),
'Faction':('Groupe biologique','Grupo biológico','Gruppo biologico'),
'Faction reputation':('Familiarité du groupe','Familiaridad de grupo','Familiarità di gruppo'),
'Faction bonus':('Cohésion du groupe','Cohesión de grupo','Coesione di gruppo'),
'Faction shop':('Récompenses de groupe','Recompensas de grupo','Ricompense di gruppo'),
'Faction credits':('Marques de groupe','Marcas de grupo','Marchi di gruppo'),
'Faction contracts':('Défis de groupe','Desafíos de grupo','Sfide di gruppo'),
'Faction emblems':('Emblèmes de groupe','Emblemas de grupo','Emblemi di gruppo'),
'All factions':('Tous les groupes biologiques','Todos los grupos biológicos','Tutti i gruppi biologici'),
'Compatible factions':('Groupes compatibles','Grupos compatibles','Gruppi compatibili'),
'Inventory':('Adaptations cellulaires','Adaptaciones celulares','Adattamenti cellulari'),
'Equipment':('Adaptations cellulaires','Adaptaciones celulares','Adattamenti cellulari'),
'Training':('Entraînement évolutif','Entrenamiento evolutivo','Allenamento evolutivo'),
'Training arena':('Pratique évolutive','Práctica evolutiva','Pratica evolutiva'),
'Expeditions':('Exploration des habitats','Exploración de hábitats','Esplorazione degli habitat'),
'Tower':('Ascension évolutive','Ascenso evolutivo','Ascesa evolutiva'),
'Endgame Tower':('Ascension évolutive','Ascenso evolutivo','Ascesa evolutiva'),
'Workshop':('Chambre d’adaptation','Cámara de adaptación','Camera di adattamento'),
'Crafting':('Adaptation abstraite','Adaptación abstracta','Adattamento astratto'),
'Mastery':('Maîtrise cellulaire','Maestría celular','Maestria cellulare'),
'Talent trees':('Arbres de développement','Árboles de desarrollo','Alberi di sviluppo'),
'Talents':('Développement','Desarrollo','Sviluppo'),
'PERSONNEL DOSSIER':('PROFIL DE FORME FICTIVE','PERFIL DE FORMA FICTICIA','PROFILO FORMA IMMAGINARIA'),
'Collection':('Galerie de collection','Galería de colección','Galleria della collezione'),
'Bestiary':('Compendium microscopique','Compendio microscópico','Compendio microscopico'),
'Supernatural traits':('Morphologie visuelle','Morfología visual','Morfologia visiva'),
'Manifestation':('Présentation','Presentación','Presentazione'),
'Black Market':('Échange de réserves','Intercambio de reservas','Scambio di riserve'),
'Quartermaster':('Dépôt de réserves','Depósito de reservas','Deposito di riserve'),
'Dungeons':('Microhabitats','Microhábitats','Microhabitat'),
'Raids':('Rencontres d’équilibre','Encuentros de equilibrio','Incontri di equilibrio'),
'Contracts':('Défis microcosmiques','Desafíos microcósmicos','Sfide microcosmiche'),
'Achievements':('Étapes','Hitos','Traguardi'),
'Tokens':('Marques de découverte','Marcas de descubrimiento','Marchi della scoperta'),
'Species':('Groupe biologique','Grupo biológico','Gruppo biologico'),
'Subspecies':('Forme fictive','Forma ficticia','Forma immaginaria'),
'Defeated':('Inactif','Inactivo','Inattivo'),
'Gender':('Désignation','Designación','Denominazione'),
'Age':('Phase de développement','Fase de desarrollo','Fase di sviluppo'),
'WORLD':('MICROCOSMOS','MICROCOSMOS','MICROCOSMOS'),
'PERSONAL NETWORK // OFFLINE':('RÉSEAU MICROFORMES // HORS LIGNE','RED DE MICROFORMAS // SIN CONEXIÓN','RETE MICROFORME // OFFLINE'),
'YOUR HEADQUARTERS /':('VOTRE MICROHABITAT /','TU MICROHÁBITAT /','IL TUO MICROHABITAT /'),
'Your city. Your people. Your destiny.':('Un monde invisible. Une variété infinie.','Un mundo invisible. Variedad infinita.','Un mondo invisibile. Varietà infinita.')}
theme=read('config/theme.json');term=theme['terminology'];term['en']['Bestiary']='Microscopic Compendium';term['de']['Bestiary']='Mikroskopisches Kompendium'
for idx,lg in enumerate(therapy):
 term[lg]={k:v[idx] for k,v in terms.items()}
 for k,v in term[lg].items():
  loc[lg][term['en'].get(k,k)]=v
write('config/theme.json',theme)
for name,de,fr,es,it in [
('Early Form','Frühe Form','Forme initiale','Forma inicial','Forma iniziale'),('Stable Form','Stabile Form','Forme stable','Forma estable','Forma stabile'),('Developed Form','Entwickelte Form','Forme développée','Forma desarrollada','Forma sviluppata'),
('Fictional form (not a taxon)','Fiktionale Form (kein Taxon)','Forme fictive (pas un taxon)','Forma ficticia (no es un taxón)','Forma immaginaria (non un taxon)'),
('Decorative protective envelope','Dekorative Schutzhülle','Enveloppe décorative','Envoltura decorativa','Involucro decorativo'),('Translucent art boundary','Transparente Kunstkontur','Contour artistique translucide','Contorno artístico translúcido','Contorno artistico traslucido'),('Abstract game reserve only','Nur abstrakte Spielreserve','Réserve de jeu abstraite','Reserva de juego abstracta','Riserva di gioco astratta'),
('Clear artistic silhouette','Klare künstlerische Silhouette','Silhouette artistique claire','Silueta artística clara','Silhouette artistica nitida'),('Diffuse artistic silhouette','Diffuse künstlerische Silhouette','Silhouette artistique diffuse','Silueta artística difusa','Silhouette artistica diffusa'),
('Microscopic Compendium','Mikroskopisches Kompendium','Compendium microscopique','Compendio microscópico','Compendio microscopico')]:
 tr(name,de,fr,es,it)
# Every ability's mechanical effect is rendered in all three supplemental
# languages directly from structured RPG effects, rather than translating art
# or inventing properties. Names are fictional proper labels where not listed.
status_names={s['id']:s['name'] for s in status};res_names={r['id']:r['name'] for r in resources}
OPS={
'damage':('Dégâts','Daño','Danno'),'heal':('Récupération de PV','Recuperación de PS','Recupero PV'),'shield':('Bouclier de PV','Escudo de PS','Scudo PV'),
'status':('État','Estado','Stato'),'resource':('Restaure','Restaura','Ripristina'),'drain_resource':('Retire','Retira','Sottrae'),'transfer_resource':('Transfère','Transfiere','Trasferisce'),
'cleanse':('Retire les malus','Elimina penalizaciones','Rimuove penalità'),'dispel':('Retire les bonus','Elimina mejoras','Rimuove bonus'),'ap':('Points d’action','Puntos de acción','Punti azione'),'drain_ap':('Retire les points d’action','Retira puntos de acción','Sottrae punti azione'),
'passive_mod':('Bonus passif','Bonificación pasiva','Bonus passivo'),'passive_type':('Dégâts passifs','Daño pasivo','Danno passivo'),'counter':('Chance de réaction','Probabilidad de reacción','Probabilità di reazione'),'round_heal':('Récupération par manche','Recuperación por ronda','Recupero per turno'),
'survive':('Survie unique','Supervivencia única','Sopravvivenza singola'),'opening_shield':('Bouclier initial','Escudo inicial','Scudo iniziale'),'team_attack':('Attaque collective','Ataque de equipo','Attacco di squadra'),'passive_reflect':('Réflexion','Reflejo','Riflessione'),
'revive':('Retour en activité','Retorno a la actividad','Ritorno in attività'),'summon':('Jeton temporaire','Ficha temporal','Gettone temporaneo')}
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
 if e.get('resource_condition'):
  q=e['resource_condition'];txt+=f" ({val(l,res_names[q['resource']])} ≥ {q['min']})"
 if e.get('to')=='self':txt+=(' · soi',' · propio',' · sé')[i]
 return txt
ability_names={
'Membrane Reinforcement':('Renforcement de membrane','Refuerzo de membrana','Rinforzo della membrana'),
'Energy Transfer':('Transfert d’énergie','Transferencia de energía','Trasferimento di energia'),
'Cellular Division':('Jeton temporaire','Ficha temporal','Gettone temporaneo'),
'Osmotic Shock':('Impulsion osmotique fictive','Impulso osmótico ficticio','Impulso osmotico immaginario'),
'Photosynthetic Recovery':('Récupération lumineuse','Recuperación lumínica','Recupero luminoso'),
'Defensive Encapsulation':('Encapsulation défensive','Encapsulación defensiva','Incapsulamento difensivo'),
'Biofilm Formation':('Protection collective','Protección colectiva','Protezione collettiva'),
'Flagellar Burst':('Élan de ruban','Impulso de cinta','Slancio a nastro'),
'Symbiotic Link':('Lien symbiotique','Vínculo simbiótico','Legame simbiotico'),
'Dormant State':('État dormant','Estado latente','Stato dormiente'),
'Nutrient Absorption':('Réserve récupérée','Reserva recuperada','Riserva recuperata'),
'Silica Shield':('Bouclier siliceux','Escudo silíceo','Scudo siliceo'),
'Cellular Reorganization':('Réorganisation de forme','Reorganización de forma','Riorganizzazione della forma'),
'Colony Expansion':('Jeton collectif','Ficha colectiva','Gettone collettivo'),
'Adaptive Response':('Réponse adaptative','Respuesta adaptativa','Risposta adattiva'),
'Signal Interference':('Interférence du signal','Interferencia de señal','Interferenza del segnale'),
'Microscopic Camouflage':('Camouflage microscopique','Camuflaje microscópico','Camuffamento microscopico'),
'Structural Repair':('Récupération structurelle','Recuperación estructural','Recupero strutturale')}
for a in abilities:
 for i,lg in enumerate(therapy):
  title=ability_names.get(a['name'],(a['name'],)*3)[i];loc[lg][a['name']]=title
  loc[lg][a['description']]=title+' — '+'; '.join(effdesc(e,lg,i) for e in a['effects'])
for c in classes:
 for i,lg in enumerate(therapy):
  loc[lg][c['description']]=loc[lg][c['name']]+(' : spécialisation RPG abstraite, aucun processus biologique réel.',' : especialización RPG abstracta, ningún proceso biológico real.',' : specializzazione RPG astratta, nessun processo biologico reale.')[i]
for g,v in groups.items():
 for i,lg in enumerate(therapy):loc[lg][v['description']]=loc[lg][v['name']]+(' : groupe fictif de formes artistiques.',' : grupo ficticio de formas artísticas.',' : gruppo immaginario di forme artistiche.')[i]
for i,r in enumerate(resources):
 for j,lg in enumerate(therapy):loc[lg][r['description']]=loc[lg][r['name']]+(' : réserve RPG abstraite et limitée, sans valeur biologique réelle.',' : reserva RPG abstracta y limitada, sin valor biológico real.',' : riserva RPG astratta e limitata, senza valore biologico reale.')[j]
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
# Proper fictional form names are shared across languages intentionally.
for p in read('content/species.json').values():
 for v in p['subtypes']:
  for lg in therapy:loc[lg][v['name']]=v['name']
# Evolution roots and branch descriptions in all five languages, without
# altering the development data. Names are stable module authored strings.
dev=read('content/development.json')
pathlabels=[
('Defensiv · Widerstandshülle','Défense · Enveloppe résistante','Defensa · Envoltura resistente','Difesa · Involucro resistente'),
('Mobilität · Flinke Bewegung','Mobilité · Mouvement rapide','Movilidad · Movimiento veloz','Mobilità · Movimento rapido'),
('Ressourcen · Leuchtreserve','Réserve · Réserve lumineuse','Recursos · Reserva luminosa','Risorse · Riserva luminosa'),
('Kolonie · Verbundform','Colonie · Forme collective','Colonia · Forma colectiva','Colonia · Forma collettiva'),
('Offensiv · Adaptive Kraft','Offensive · Force adaptative','Ofensiva · Fuerza adaptativa','Offensiva · Forza adattiva'),
('Umwelt · Prismenhülle','Environnement · Coque prismatique','Entorno · Envoltura prismática','Ambiente · Involucro prismatico'),
('Unterstützung · Erneuerung','Soutien · Renouvellement','Apoyo · Renovación','Supporto · Rinnovamento')]
for p,labels in zip(dev['evolution']['paths'],pathlabels):
 tr(p['name'],*labels)
 tr(p['description'],'Wähle einen begrenzten verzweigten fiktionalen Entwicklungspfad.','Choisissez une voie de développement fictive ramifiée et limitée.','Elige una vía de desarrollo ficticia ramificada y limitada.','Scegli un percorso di sviluppo immaginario ramificato e limitato.')
 for j,node in enumerate(p['nodes']):
  parts=['Initiation','First Branch','Second Branch','Crest','Mastery'];tail=node['name'].split(' · ')[-1]
  labeltail={'Initiation':('Beginn','Initiation','Inicio','Inizio'),'First Branch':('Erster Zweig','Première branche','Primera rama','Primo ramo'),'Second Branch':('Zweiter Zweig','Seconde branche','Segunda rama','Secondo ramo'),'Crest':('Höhepunkt','Sommet','Cima','Apice'),'Mastery':('Meisterschaft','Maîtrise','Maestría','Maestria')}.get(tail,(tail,)*4)
  tr(node['name'],*(labels[k].split(' · ')[-1]+' · '+labeltail[k] for k in range(4)))
  bonuses=node.get('bonuses',{});parts=[f'{stat} {amt*100:.1f}%' for stat,amt in bonuses.items()]
  tr(node['description'],'Fiktionale RPG-Anpassung: '+', '.join(parts),'Adaptation RPG fictive : '+', '.join(parts),'Adaptación RPG ficticia: '+', '.join(parts),'Adattamento RPG immaginario: '+', '.join(parts))
for rule in dev['symbiosis']['rules']:
 tr(rule['description'],'Gemeinsame abgeschlossene Einsätze schalten begrenzte Team-Boni frei, wenn beide Partner anwesend sind.','Les sorties communes terminées déverrouillent des bonus limités lorsque les deux partenaires sont présents.','Las salidas conjuntas completadas desbloquean bonificaciones limitadas cuando ambos miembros están presentes.','Le esplorazioni congiunte concluse sbloccano bonus limitati quando entrambi sono presenti.')
for special in dev['colonies']['specializations']:
 tr(special['description'],'Eine persistente fiktionale Kolonie-Spezialisierung; sammle abstrakte Punkte ohne Abwesenheitsstrafen.','Spécialisation coloniale fictive persistante : collectez des points abstraits sans pénalité en cas d’absence.','Especialización colonial ficticia persistente: recoge puntos abstractos sin penalización por ausencia.','Specializzazione coloniale immaginaria persistente: raccogli punti astratti senza penalità per l’assenza.')
# Slots / morphology metadata.
slots=['Outer Membrane','Structural Envelope','Internal Structure','Mobility Apparatus','Sensory Structures','Energy System','Storage Structures','Surface Receptors','Protective Layer','Repair System','Colony Interface']
multi(slots,'Membrane externe|Enveloppe structurelle|Structure interne|Appareil de mobilité|Structures sensorielles|Système d’énergie|Structures de réserve|Structures de surface|Couche protectrice|Système de récupération|Interface collective','Membrana externa|Envoltura estructural|Estructura interna|Aparato de movilidad|Estructuras sensoriales|Sistema de energía|Estructuras de reserva|Estructuras de superficie|Capa protectora|Sistema de recuperación|Interfaz colectiva','Membrana esterna|Involucro strutturale|Struttura interna|Apparato di mobilità|Strutture sensoriali|Sistema energetico|Strutture di riserva|Strutture superficiali|Strato protettivo|Sistema di recupero|Interfaccia collettiva')
for lg,d in loc.items():write('locales/'+lg+'.json',d)
manifest=read('manifest.json');manifest['languages']=['en','de','fr','es','it'];write('manifest.json',manifest)
print('Microcosmos locale entries', {k:len(v) for k,v in loc.items()})
