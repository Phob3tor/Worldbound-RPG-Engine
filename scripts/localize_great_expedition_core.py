#!/usr/bin/env python3
"""Localize core requested gameplay entries without changing frozen combat data."""
import json,re
from pathlib import Path
M=Path(__file__).resolve().parents[1]/'modules/great_expedition'
def get(k):return json.loads((M/k).read_text())
L={l:get('locales/'+l+'.json') for l in ['en','de','fr','es','it']}
def tr(e,g,f,s,ii):
 for l,v in zip(L,[e,g,f,s,ii]):L[l][e]=v
def title(s):return s.replace('_',' ').title()
def name(l,k):return L[l].get(k,k)
# Resource, goal, stat and effect labels used in skill descriptions and UI.
T=[
('Coordination Cost','Koordinationskosten','Coût de coordination','Coste de coordinación','Costo coordinamento'),
('Supplies Cost','Vorratskosten','Coût de fournitures','Coste de suministros','Costo forniture'),
('Coordination Delta','Koordinationsänderung','Variation de coordination','Cambio de coordinación','Variazione coordinamento'),
('Supplies Delta','Vorratsänderung','Variation des fournitures','Cambio de suministros','Variazione forniture'),
('Morale Delta','Moraländerung','Variation du moral','Cambio de moral','Variazione morale'),
('Target Morale Delta','Moraländerung des Ziels','Variation du moral de la cible','Cambio de moral del objetivo','Variazione morale del bersaglio'),
('Resolve Delta','Entschlossenheitsänderung','Variation de détermination','Cambio de determinación','Variazione determinazione'),
('Morale Min','Mindestmoral (%)','Moral minimal (%)','Moral mínima (%)','Morale minimo (%)'),
('Cooldown Relief','Abklingzeitverkürzung','Réduction du temps de recharge','Reducción de recarga','Riduzione ricarica'),
('Affinity Morale','Beziehungsmoral','Moral par affinité','Moral por afinidad','Morale per affinità'),
('Progress','Fortschritt','Progression','Progreso','Progresso'),
('Aid','Hilfe','Aide','Ayuda','Aiuto'),
('Evacuation','Evakuierung','Évacuation','Evacuación','Evacuazione'),
('Withdrawal','Rückzug','Retrait','Retirada','Ritiro'),
('Protection','Schutz','Protection','Protección','Protezione'),
('Relay','Koordination','Relais','Enlace','Collegamento'),
('Links','Verbindungen','Liens','Vínculos','Collegamenti'),
('Technical','Technisch','Technique','Técnico','Tecnico'),
('Team Intel Delta','Kommunikationsänderung','Variation de communication','Cambio de comunicación','Variazione comunicazione'),
('Team Intel Cost','Kommunikationskosten','Coût de communication','Coste de comunicación','Costo comunicazione'),
('Team Influence Delta','Gesprächsbereitschaftsänderung','Variation de préparation au dialogue','Cambio de preparación al diálogo','Variazione preparazione al dialogo'),
('Negotiation Power','Verhandlungsstärke','Force de négociation','Poder de negociación','Potere negoziale'),
('Reveal','Aufdecken','Révéler','Revelar','Rivelare'),
('Resistances','Resistenzen','Résistances','Resistencias','Resistenze'),
('Intent','Absicht','Intention','Intención','Intenzione'),
('Passives','Passive Fähigkeiten','Compétences passives','Habilidades pasivas','Abilità passive'),
('Objective Progress','Zielfortschritt','Progression de l’objectif','Progreso del objetivo','Progresso dell’obiettivo'),
('Attack','Angriff','Attaque','Ataque','Attacco'),
('Defense','Verteidigung','Défense','Defensa','Difesa'),
('Hp','LP','PV','PV','PV'),
('Accuracy','Genauigkeit','Précision','Precisión','Precisione'),
('Evasion','Ausweichen','Esquive','Evasión','Evasione'),
('Initiative','Initiative','Initiative','Iniciativa','Iniziativa'),
('Status Accuracy','Statusgenauigkeit','Précision des états','Precisión de estados','Precisione stati'),
('Status Resistance','Statusresistenz','Résistance aux états','Resistencia a estados','Resistenza stati'),
('Healing','Heilung','Soins','Curación','Cura'),
('Resistance','Resistenz','Résistance','Resistencia','Resistenza'),
('Damage Taken','Erlittener Schaden','Dégâts reçus','Daño recibido','Danno subito'),
('Critical','Kritisch','Critique','Crítico','Critico'),
('Crit','Kritische Trefferchance','Chance critique','Probabilidad crítica','Probabilità critica'),
('XP','EP','XP','XP','PE'),
('PP','EP','PD','PD','PS'),
('Promotion points','Entdeckungspunkte','Points de découverte','Puntos de descubrimiento','Punti scoperta'),
('TRAINING POINTS','TRAININGSPUNKTE','POINTS DE FORMATION','PUNTOS DE FORMACIÓN','PUNTI ADDESTRAMENTO'),
('Training points','Trainingspunkte','Points de formation','Puntos de formación','Punti di addestramento'),
('Agent Operations','Forschungs- und Dialogaufgaben','Missions de recherche et de dialogue','Misiones de investigación y diálogo','Incarichi di ricerca e dialogo'),
('Medical Supplies','Medizinische Vorräte','Fournitures médicales','Suministros médicos','Forniture mediche'),
('Team Coordination','Teamkoordination','Coordination d’équipe','Coordinación de equipo','Coordinamento di squadra'),
('Morale','Moral','Moral','Moral','Morale'),
('Low','Niedrig','Faible','Bajo','Basso'),
('Steady','Stabil','Stable','Estable','Stabile'),
('Hopeful','Hoffnungsvoll','Plein d’espoir','Esperanzado','Fiducioso'),
('Strong','Stark','Fort','Fuerte','Forte'),
('Winter Strain','Winterbelastung','Épreuve hivernale','Esfuerzo invernal','Sforzo invernale'),
('Community Support','Gemeinschaftshilfe','Soutien communautaire','Apoyo comunitario','Sostegno comunitario'),
('Quiet Interval','Ruhige Phase','Intervalle calme','Intervalo tranquilo','Intervallo tranquillo'),
('Shared Readiness','Gemeinsame Bereitschaft','Préparation collective','Preparación colectiva','Preparazione collettiva'),
('Recovery Period','Erholungsphase','Période de rétablissement','Período de recuperación','Periodo di recupero'),
('Limited Resources','Begrenzte Ressourcen','Ressources limitées','Recursos limitados','Risorse limitate'),
('Harmonious Network','Harmonisches Netzwerk','Réseau harmonieux','Red armoniosa','Rete armoniosa'),
('Protected Space','Geschützter Raum','Espace protégé','Espacio protegido','Spazio protetto'),
('Distinguished Service','Besondere Verdienste','Service distingué','Servicio distinguido','Servizio distinto'),
('New Volunteer','Neuer Freiwilliger','Nouveau volontaire','Nuevo voluntario','Nuovo volontario'),
('Active Volunteer','Aktiver Freiwilliger','Volontaire actif','Voluntario activo','Volontario attivo'),
('Trusted Member','Vertrauensmitglied','Membre de confiance','Miembro de confianza','Membro fidato'),
('Experienced Member','Erfahrenes Mitglied','Membre expérimenté','Miembro experimentado','Membro esperto'),
('Network Specialist','Netzwerkspezialist','Spécialiste du réseau','Especialista de red','Specialista della rete'),
('New Contact','Neuer Kontakt','Nouveau contact','Nuevo contacto','Nuovo contatto'),
('Volunteer','Freiwilliger','Volontaire','Voluntario','Volontario'),
('Colleague','Kollege','Collègue','Colega','Collega'),
('Trusted','Vertraut','De confiance','De confianza','Fidato'),
('Recognized','Anerkannt','Reconnu','Reconocido','Riconosciuto'),
('Emergency Medicine','Notfallmedizin','Médecine d’urgence','Medicina de urgencia','Medicina d’urgenza'),
('Preventive Care','Vorsorge','Soins préventifs','Atención preventiva','Cura preventiva'),
('Field Support','Feldunterstützung','Soutien de terrain','Apoyo de campo','Supporto sul campo'),
('Supply Stewardship','Vorratsverwaltung','Gestion des fournitures','Gestión de suministros','Gestione scorte'),
('Measured Effort','Besonnene Anstrengung','Effort mesuré','Esfuerzo mesurado','Sforzo misurato'),
('Protective Support','Schutzunterstützung','Soutien protecteur','Apoyo protector','Supporto protettivo'),
('Steady Focus','Beständiger Fokus','Concentration stable','Concentración estable','Concentrazione costante'),
('Endurance','Ausdauer','Endurance','Resistencia','Resistenza'),
('Clear Assessment','Klare Einschätzung','Évaluation claire','Evaluación clara','Valutazione chiara'),
('Shared Records','Gemeinsame Berichte','Dossiers partagés','Registros compartidos','Documenti condivisi'),
('Patient Observation','Geduldige Beobachtung','Observation patiente','Observación paciente','Osservazione paziente'),
('Emergency Protection','Notfallschutz','Protection d’urgence','Protección de emergencia','Protezione d’emergenza'),
('Steady Resolve','Ruhige Entschlossenheit','Détermination calme','Determinación serena','Determinazione calma'),
('Mutual Support','Gegenseitige Hilfe','Soutien mutuel','Apoyo mutuo','Supporto reciproco'),
('Shared Resolve','Gemeinsame Entschlossenheit','Détermination collective','Determinación compartida','Determinazione condivisa'),
('Reserve Management','Reserveverwaltung','Gestion des réserves','Gestión de reservas','Gestione riserve'),
('Moral Support','Moralische Unterstützung','Soutien moral','Apoyo moral','Sostegno morale'),
('Information Review','Informationsprüfung','Révision des informations','Revisión de información','Revisione informazioni'),
('Community Dialogue','Gemeinschaftsdialog','Dialogue communautaire','Diálogo comunitario','Dialogo comunitario'),
('Workshop Expertise','Werkstatterfahrung','Expertise d’atelier','Experiencia de taller','Competenza d’officina'),
('Clear Observation','Klare Beobachtung','Observation claire','Observación clara','Osservazione chiara'),
('Mutual Aid','Gegenseitige Hilfe','Aide mutuelle','Ayuda mutua','Aiuto reciproco'),
('Relief and Recovery','Hilfe und Erholung','Secours et rétablissement','Ayuda y recuperación','Soccorso e recupero'),
('Network Management','Netzwerkverwaltung','Gestion du réseau','Gestión de redes','Gestione rete')]
for row in T:tr(*row)

for row in [
('Expedition Readiness','Expeditionsbereitschaft','Préparation de l’expédition','Preparación de expedición','Preparazione spedizione'),
('Courage','Mut','Courage','Valor','Coraggio'),
('Knowledge','Wissen','Connaissance','Conocimiento','Conoscenza'),
('Relic Energy','Reliktenergie','Énergie de relique','Energía de reliquia','Energia della reliquia'),
('Supplies','Vorräte','Fournitures','Suministros','Scorte'),
('Morale Delta','Mutänderung','Variation du courage','Cambio de valor','Variazione coraggio'),
('Target Morale Delta','Mutänderung des Ziels','Variation du courage de la cible','Cambio de valor del objetivo','Variazione coraggio del bersaglio'),
('Resolve Delta','Ausdaueränderung','Variation d’endurance','Cambio de resistencia','Variazione resistenza'),
('Morale Min','Mindestmut (%)','Courage minimal (%)','Valor mínimo (%)','Coraggio minimo (%)'),
('Team Intel Delta','Forschungsänderung','Variation de recherche','Cambio de investigación','Variazione ricerca'),
('Team Intel Cost','Forschungskosten','Coût de recherche','Coste de investigación','Costo ricerca'),
('Team Influence Delta','Gesprächsänderung','Variation du dialogue','Cambio de diálogo','Variazione dialogo'),
('Activate','Aktivieren','Activer','Activar','Attivare'),
('Counter','Kontern','Contrer','Contrarrestar','Contrastare'),
('Clear Statuses','Zustände entfernen','Retirer les états','Eliminar estados','Rimuovere stati'),
('Extreme Heat','Extreme Hitze','Chaleur extrême','Calor extremo','Caldo estremo'),
('Freezing Cold','Eiseskälte','Froid glacial','Frío glacial','Freddo gelido'),
('High Altitude','Große Höhe','Haute altitude','Gran altitud','Alta quota'),
('Heavy Rain','Starker Regen','Pluie forte','Lluvia intensa','Pioggia intensa'),
('Sandstorm','Sandsturm','Tempête de sable','Tormenta de arena','Tempesta di sabbia'),
('Darkness','Dunkelheit','Obscurité','Oscuridad','Oscurità'),
('Spectral Disturbance','Spektrale Störung','Perturbation spectrale','Perturbación espectral','Perturbazione spettrale'),
('Ancient Aura','Uralte Aura','Aura antique','Aura antigua','Aura antica'),
('Unstable Terrain','Instabiler Untergrund','Terrain instable','Terreno inestable','Terreno instabile'),
('Tropical Humidity','Tropische Feuchtigkeit','Humidité tropicale','Humedad tropical','Umidità tropicale'),
('Ordinary Form','Gewöhnliche Form','Forme ordinaire','Forma ordinaria','Forma ordinaria'),
('Awakened Guardian','Erwachter Wächter','Gardien éveillé','Guardián despierto','Guardiano risvegliato'),
('Radiant Statue','Strahlende Statue','Statue rayonnante','Estatua radiante','Statua radiante'),
('Spectral Form','Spektralform','Forme spectrale','Forma espectral','Forma spettrale'),
('Elemental Form','Elementarform','Forme élémentaire','Forma elemental','Forma elementale'),
('Sandstone Sentinel','Sandsteinwächter','Sentinelle de grès','Centinela de arenisca','Sentinella di arenaria'),
('Lantern Wisp','Laternenirrlicht','Feu follet-lanterne','Fuego fatuo de linterna','Fuoco fatuo lanterna'),
('Relic Echo','Reliktecho','Écho de relique','Eco de reliquia','Eco di reliquia'),
('Spirit Scribe','Geisterschreiber','Scribe spirituel','Escriba espiritual','Scriba spirituale'),
('Shaken Courage','Erschütterter Mut','Courage ébranlé','Valor conmocionado','Coraggio scosso'),
('Low Courage','Geringer Mut','Courage faible','Valor bajo','Coraggio basso'),
('Steady Courage','Beständiger Mut','Courage stable','Valor estable','Coraggio stabile'),
('High Courage','Hoher Mut','Courage élevé','Valor alto','Coraggio alto'),
('Exceptional Courage','Außergewöhnlicher Mut','Courage exceptionnel','Valor excepcional','Coraggio eccezionale'),
('Expedition Medicine','Expeditionsmedizin','Médecine d’expédition','Medicina de expedición','Medicina da spedizione'),
('Research Collaboration','Forschungszusammenarbeit','Collaboration scientifique','Colaboración de investigación','Collaborazione di ricerca'),
('Expedition Coordination','Expeditionskoordination','Coordination d’expédition','Coordinación de expedición','Coordinamento spedizione'),
('Ancient Research','Altertumsforschung','Recherche antique','Investigación antigua','Ricerca antica'),
('Artifact Analysis','Artefaktanalyse','Analyse d’artefacts','Análisis de artefactos','Analisi artefatti'),
('Curse Study','Fluchforschung','Étude des malédictions','Estudio de maldiciones','Studio delle maledizioni'),
('Relic Channeling','Reliktkanalisierung','Canalisation de relique','Canalización de reliquias','Canalizzazione reliquie'),
('Spectral Expertise','Spektralexpertise','Expertise spectrale','Experiencia espectral','Competenza spettrale'),
('Guardian Bond','Wächterbindung','Lien de gardien','Vínculo de guardián','Legame del guardiano'),
('Relic Reserves','Reliktreserven','Réserves de reliques','Reservas de reliquias','Riserve di reliquie'),
('Courage Support','Mutunterstützung','Soutien au courage','Apoyo al valor','Supporto al coraggio'),
('Scholarly Research','Gelehrtenforschung','Recherche savante','Investigación académica','Ricerca accademica'),
('Artifact Dialogue','Artefaktdialog','Dialogue sur les artefacts','Diálogo de artefactos','Dialogo sugli artefatti'),
('Expedition Management','Expeditionsverwaltung','Gestion d’expédition','Gestión de expedición','Gestione spedizione'),
('New Member','Neues Mitglied','Nouveau membre','Nuevo miembro','Nuovo membro'),
('Expedition Associate','Expeditionsmitarbeiter','Associé d’expédition','Colaborador de expedición','Collaboratore spedizione'),
('Experienced Explorer','Erfahrener Entdecker','Explorateur expérimenté','Explorador experimentado','Esploratore esperto'),
('Senior Explorer','Leitender Entdecker','Explorateur senior','Explorador sénior','Esploratore senior'),
('Discovery Specialist','Entdeckungsspezialist','Spécialiste des découvertes','Especialista en descubrimientos','Specialista delle scoperte'),
('Distinguished Explorer','Ausgezeichneter Entdecker','Explorateur distingué','Explorador distinguido','Esploratore distinto')
]:tr(*row)

# Actual generic UI resource slots map to the expedition setting.
for key,vals in {
 'PP':('DP','EP','PD','PD','PS'),
 'Promotion points':('Discovery Points','Entdeckungspunkte','Points de découverte','Puntos de descubrimiento','Punti scoperta'),
 'Promotion Points':('Discovery Points','Entdeckungspunkte','Points de découverte','Puntos de descubrimiento','Punti scoperta'),
 'TP':('TP','TP','PF','PF','PA'),
 'Team Intel':('Research Notes','Forschungsnotizen','Notes de recherche','Notas de investigación','Note di ricerca'),
 'Team Influence':('Dialogue Readiness','Gesprächsbereitschaft','Préparation au dialogue','Preparación al diálogo','Preparazione al dialogo'),
 'Coordination':('Coordination','Koordination','Coordination','Coordinación','Coordinamento'),
 'Morale':('Courage','Mut','Courage','Valor','Coraggio'),
 'Supplies':('Expedition Supplies','Expeditionsvorräte','Fournitures d’expédition','Suministros de expedición','Scorte di spedizione'),
 'Farm Marks':('Society Marks','Gesellschaftsmarken','Marques de société','Marcas de sociedad','Contrassegni della società'),
 'Faction Credits':('Expedition Credits','Expeditionsguthaben','Crédits d’expédition','Créditos de expedición','Crediti di spedizione'),
 'Materials':('Restoration Materials','Restaurierungsmaterialien','Matériaux de restauration','Materiales de restauración','Materiali da restauro')
}.items():
 for l,v in zip(L,vals):L[l][key]=v
# Exact raw IDs are used by several generic panels.
for row in get('content/combat_resources.json')['definitions']+get('content/gear_rules.json')['material_definitions']+get('content/status_effects.json')+get('content/classes.json'):
 for l in L:L[l][row['id']]=name(l,row['name'])
for id,n in get('content/gear_rules.json')['slot_labels'].items():
 for l in L:L[l][id]=name(l,n)
for id,n in get('content/factions.json')['factions'].items():
 for l in L:L[l][id]=name(l,n['name'])
# Translate actual status descriptions and faction descriptions, not invented history.
for a in get('content/status_effects.json'):
 for l in L:
  bits=[name(l,title(k))+f' {v*100:+.0f}%' for k,v in a['mods'].items()]
  if a['dot']:bits.append({'en':'Health loss','de':'LP-Verlust','fr':'Perte de PV','es':'Pérdida de PV','it':'Perdita di PV'}[l]+f' {a["dot"]:.1%}')
  if a['hot']:bits.append({'en':'Recovery','de':'Erholung','fr':'Rétablissement','es':'Recuperación','it':'Recupero'}[l]+f' {a["hot"]:.1%}')
  if not bits:bits.append({'en':'Temporary game effect','de':'Vorübergehender Spieleffekt','fr':'Effet de jeu temporaire','es':'Efecto temporal del juego','it':'Effetto di gioco temporaneo'}[l])
  L[l][a['description']]=name(l,a['name'])+': '+', '.join(bits)+'.'
for a in get('content/classes.json'):
 for l in L:
  L[l][a['description']]=name(l,a['name'])+{'en':' contributes to exploration, research and fictional challenges.','de':' trägt durch abstrakte RPG-Aktionen zu Entdeckung, Forschung und fiktionalen Herausforderungen bei.','fr':' contribue à l’exploration, à la recherche et aux défis fictifs par des actions RPG abstraites.','es':' contribuye a la exploración, investigación y desafíos ficticios mediante acciones RPG abstractas.','it':' contribuisce all’esplorazione, ricerca e sfide immaginarie attraverso azioni RPG astratte.'}[l]
# Independent societies are the actual reputation organizations.
faction_specials=[
('Archäologie und diplomatische Forschung','archéologie et recherche diplomatique','arqueología e investigación diplomática','archeologia e ricerca diplomatica'),
('Kartografie und Entdeckung','cartographie et découverte','cartografía y descubrimiento','cartografia e scoperta'),
('Forschung zu fiktionalen übernatürlichen Phänomenen','recherche sur les phénomènes surnaturels fictifs','investigación de fenómenos sobrenaturales ficticios','ricerca sui fenomeni soprannaturali immaginari'),
('Reisen und Flexibilität','voyage et flexibilité','viaje y flexibilidad','viaggio e flessibilità'),
('Konservierung und Kulturerbeschutz','conservation et protection du patrimoine','conservación y protección del patrimonio','conservazione e tutela del patrimonio'),
('Fiktionale Konkurrenz und Handel','rivalité fictive et commerce','rivalidad ficticia y comercio','rivalità immaginaria e commercio'),
('Wissenschaft und Medizin','recherche scientifique et médecine','investigación científica y medicina','ricerca scientifica e medicina'),
('Erforschung erfundener Schriften','recherche de scripts fictifs','investigación de escrituras ficticias','ricerca di scritture immaginarie'),
('Umweltwissen und Erkundung','expertise environnementale et exploration','experiencia ambiental y exploración','competenza ambientale ed esplorazione'),
('Schutz fiktionaler uralter Geheimnisse','protection de secrets anciens fictifs','protección de secretos antiguos ficticios','protezione di antichi segreti immaginari'),
('Debatte über verborgenes fiktionales Wissen','débat sur les connaissances fictives cachées','debate sobre conocimiento ficticio oculto','dibattito sulle conoscenze immaginarie nascoste'),
('Erneuertes fiktionales uraltes Wissen','connaissances anciennes fictives renouvelées','conocimiento antiguo ficticio renovado','conoscenze antiche immaginarie rinnovate')]
for a,ts in zip(get('content/factions.json')['reputation_factions'].values(),faction_specials):
 for l,special in zip(['de','fr','es','it'],ts):
  L[l][a['description']]={'de':'Fiktionale Expeditionsgesellschaft. Schwerpunkt: '+special+'. Mitgliedschaft bestimmt keine Moral.','fr':'Société d’expédition fictive. Spécialité : '+special+'. L’appartenance ne détermine pas la moralité.','es':'Sociedad de expedición ficticia. Especialidad: '+special+'. La pertenencia no determina la moralidad.','it':'Società di spedizione immaginaria. Specialità: '+special+'. L’appartenenza non determina la moralità.'}[l]
for a in get('content/species.json').values():
 for l in L:
  L[l][a['species']]=name(l,a['name'])
  for v in a['subtypes']:
   L[l][v['id']]=name(l,v['name'])
for a in get('content/factions.json')['reputation_factions'].values():
 for l in L:L[l][a['id']]=name(l,a['name'])
# Localize every numerical skill description directly from authoritative effects.
VERBS={
'damage':('Wirkung','Impact','Impacto','Impatto'),
'status':('Status','État','Estado','Stato'),
'heal':('Erholung','Rétablissement','Recuperación','Recupero'),
'shield':('Schutz','Protection','Protección','Protezione'),
'resource':('Ressource','Ressource','Recurso','Risorsa'),
'passive_mod':('Passiver Bonus','Bonus passif','Bono pasivo','Bonus passivo'),
'passive_type':('Typbonus','Bonus de type','Bono de tipo','Bonus di tipo'),
'cleanse':('Zustände entfernen','Retirer les états','Eliminar estados','Rimuovere stati'),
'dispel':('Vorteile entfernen','Retirer les avantages','Eliminar ventajas','Rimuovere vantaggi'),
'drain_ap':('Aktionspunkte','Points d’action','Puntos de acción','Punti azione'),
'survive':('Notreserve','Réserve d’urgence','Reserva de emergencia','Riserva di emergenza'),
'transfer_resource':('Ressource teilen','Partager ressource','Compartir recurso','Condividere risorsa'),
'summon':('Beschwören','Invoquer','Invocar','Evocare'),'shapeshift':('Manifestation','Manifestation','Manifestación','Manifestazione')}
statuses={a['id']:a['name'] for a in get('content/status_effects.json')}
for a in get('content/abilities.json'):
 for i,l in enumerate(['de','fr','es','it']):
  bits=[]
  for e in a['effects']:
   op=e['op'];pr=e.get('power',0);lbl=VERBS[op][i]
   if op=='summon':bits.append(f'{lbl}: {name(l,title(e["summon"]))}')
   elif op=='shapeshift':bits.append(f'{lbl}: {name(l,title(e["form"]))} ({e["duration"]})')
   elif op=='status':bits.append(f"{lbl}: {name(l,statuses[e['status']])} ({e['duration']}; {e['chance']:.0%})")
   elif op=='damage':bits.append(f"{lbl} {name(l,e['type'])} ×{pr:.3f}")
   elif op in ('heal','shield','survive','passive_type','passive_mod'):bits.append(f"{lbl} {pr:.1%} "+(name(l,title(e['stat'])) if 'stat'in e else name(l,e['type']) if 'type'in e else name(l,'Hp')))
   else:bits.append(f"{lbl} {pr} "+name(l,title(e.get('resource',''))))
  for dct in (a.get('support_effect'),a.get('operation_effect'),a.get('encounter_effect')):
   for k,v in (dct or {}).items():
    txt=', '.join(name(l,title(key))+f' +{z}' for key,z in v.items()) if isinstance(v,dict) else ', '.join(name(l,title(t)) for t in v) if isinstance(v,list) else name(l,title(v)) if isinstance(v,str) else str(v)
    bits.append(f"{name(l,title(k))}: {txt}")
  L[l][a['description']]=name(l,a['name'])+' — '+'; '.join(bits)

for a in get('content/abilities.json'):
 bits=[]
 for e in a['effects']:
  op=e['op'];pr=e.get('power',0)
  if op=='status':bits.append(f"{statuses[e['status']]} ({e['duration']} turns, {e['chance']:.0%})")
  elif op=='damage':bits.append(f"{title(e['type'])} impact ×{pr:.3f}")
  elif op in ('heal','shield','survive'):bits.append(f"{title(op)} {pr:.1%} max HP")
  elif op=='passive_mod':bits.append(f"{title(e['stat'])} passive {pr:+.1%}")
  elif op=='passive_type':bits.append(f"{title(e['type'])} passive {pr:+.1%}")
  elif op=='summon':bits.append("Summon "+title(e['summon']))
  elif op=='shapeshift':bits.append("Manifest "+title(e['form'])+f" ({e['duration']} turns)")
  else:bits.append(f"{title(op)} {pr} "+title(e.get('resource','')))
 for dct in (a.get('support_effect'),a.get('operation_effect'),a.get('encounter_effect')):
  for k,v in (dct or {}).items():
   txt=', '.join(title(key)+f' +{z}' for key,z in v.items()) if isinstance(v,dict) else ', '.join(title(t) for t in v) if isinstance(v,list) else title(v) if isinstance(v,str) else str(v)
   bits.append(f"{title(k)}: {txt}")
 L['en'][a['description']]=a['name']+' — '+'; '.join(bits)
# Translate compound names with actual class/item/slot terminology.
suf=[(' Specialization','-Spezialisierung',' — spécialisation',' — especialización',' — specializzazione'),(' Foundation',' — Grundlagen',' — fondements',' — fundamentos',' — fondamenti'),(' Mastery',' — Meisterschaft',' — maîtrise',' — maestría',' — maestria'),(' Reserve',' — Reserve',' — réserve',' — reserva',' — riserva'),(' Kit','-Set',' — ensemble',' — conjunto',' — completo'),(' Collection','-Sammlung',' — collection',' — colección',' — collezione'),(' Solidarity',' — Zusammenhalt',' — solidarité',' — solidaridad',' — solidarietà'),(' Exchange',' — Tausch',' — échange',' — intercambio',' — scambio')]
names=[]
for a in get('content/talents.json')['trees']:
 names.append(a['name']);names.extend(n['name'] for n in a['nodes'])
names.extend(a['name'] for a in get('content/gear_rules.json')['sets'].values())
names.extend(a['name'] for a in get('content/synergies.json'))
names.extend(a['name'] for a in get('content/crafting.json')['recipes'].values())
for n in names:
 for i,l in enumerate(['de','fr','es','it'],1):
  if n in L[l] and L[l][n]!=n:continue
  if ' & ' in n:L[l][n]=' & '.join(name(l,p) for p in n.split(' & '));continue
  for x in suf:
   if n.endswith(x[0]):
    base=n[:-len(x[0])]
    for p,translations in [('Standard',('Standard','Standard','Estándar','Standard')),('Refined',('Verfeinert','Raffiné','Refinado','Raffinato')),('Distinguished',('Ausgezeichnet','Distingué','Distinguido','Distinto'))]:
     if base.startswith(p+' '):base=translations[i-1]+' '+name(l,base[len(p)+1:]);break
    else:base=name(l,base)
    L[l][n]=base+x[i];break
# Refresh independent latest world, identity, regional UI overlays.
for l,d in L.items():
 for f in (M/'.world-locales.json',M/'.identity-locales.json',M/'.art-locales.json'):
  if f.exists():d.update(json.loads(f.read_text()).get(l,{}))
 mv=M.parent.parent/'scripts/great_expedition_museum_locales.tsv'
 if mv.exists():
  for line in mv.read_text().splitlines():
   cols=line.split('\t')
   if len(cols)==5:d[cols[0]]=cols[{'en':0,'de':1,'es':2,'fr':3,'it':4}[l]]
 (M/'locales'/f'{l}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print({l:len([k for k,v in d.items() if k!=v]) for l,d in L.items()})
