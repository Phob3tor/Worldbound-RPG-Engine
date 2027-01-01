#!/usr/bin/env python3
"""Localize core requested gameplay entries without changing frozen combat data."""
import json,re
from pathlib import Path
M=Path(__file__).resolve().parents[1]/'modules/embers_of_resistance'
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
('PP','WM','MR','MR','MR'),
('Promotion points','Widerstandsmarken','Marques de résistance','Marcas de resistencia','Contrassegni della resistenza'),
('TRAINING POINTS','TRAININGSPUNKTE','POINTS DE FORMATION','PUNTOS DE FORMACIÓN','PUNTI ADDESTRAMENTO'),
('Training points','Trainingspunkte','Points de formation','Puntos de formación','Punti di addestramento'),
('Agent Operations','Hilfs- und Verhandlungsaufgaben','Missions d’aide et de dialogue','Misiones de ayuda y diálogo','Incarichi di aiuto e dialogo'),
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
  L[l][a['description']]=name(l,a['name'])+{'en':' contributes through abstract RPG actions.','de':' trägt durch abstrakte RPG-Aktionen zu Zusammenhalt, Schutz und Versorgung bei.','fr':' contribue à la solidarité, à la protection et aux secours par des actions RPG abstraites.','es':' contribuye a la solidaridad, protección y socorro mediante acciones de RPG abstractas.','it':' contribuisce alla solidarietà, protezione e soccorso attraverso azioni RPG astratte.'}[l]
faction_specials=[
('Koordination und Unterstützung','coordination et soutien','coordinación y apoyo','coordinamento e supporto'),
('Entschlossenheit und Zusammenhalt','détermination et solidarité','determinación y solidaridad','determinazione e solidarietà'),
('Hilfsleistungen und zivile Fürsorge','secours et assistance civile','socorro y asistencia civil','soccorso e assistenza civile'),
('Informationsaustausch','partage d’informations','información compartida','informazioni condivise'),
('Ausdauer und schwierige Umgebung','endurance et environnement difficile','resistencia y entorno difícil','resistenza e ambiente difficile'),
('Zivilschutz und Hilfe','protection civile et secours','protección civil y socorro','protezione civile e soccorso'),
('Organisation und Kommunikation','organisation et communication','organización y comunicación','organizzazione e comunicazione'),
('Beharrlichkeit und Teamarbeit','persévérance et travail d’équipe','perseverancia y trabajo en equipo','perseveranza e lavoro di squadra'),
('Anpassung und Versorgung','adaptation et fournitures','adaptación y suministros','adattamento e forniture'),
('Flexibilität und regionale Kontakte','flexibilité et réseaux régionaux','flexibilidad y redes regionales','flessibilità e reti regionali'),
('Ziviler Widerstand und Information','résistance civile et information','resistencia civil e información','resistenza civile e informazione'),
('Netzwerkübergreifende Zusammenarbeit','coopération entre réseaux','cooperación entre redes','cooperazione tra reti')]
for a,ts in zip(get('content/factions.json')['factions'].values(),faction_specials):
 for l,special in zip(['de','fr','es','it'],ts):
  L[l][a['description']]={'de':'Fiktionales, historisch inspiriertes Netzwerk. Schwerpunkt: '+special+'. Der Bonus beruht auf Organisation und Training, nicht Nationalität oder Herkunft.','fr':'Réseau fictif inspiré de l’histoire. Spécialité : '+special+'. Les bonus découlent de l’organisation et de la formation, jamais de la nationalité ou de l’origine.','es':'Red ficticia inspirada en la historia. Especialidad: '+special+'. Los bonos proceden de la organización y la formación, no de la nacionalidad ni del origen.','it':'Rete immaginaria ispirata alla storia. Specialità: '+special+'. I bonus derivano dall’organizzazione e dalla formazione, non dalla nazionalità né dall’origine.'}[l]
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
'transfer_resource':('Ressource teilen','Partager ressource','Compartir recurso','Condividere risorsa')}
statuses={a['id']:a['name'] for a in get('content/status_effects.json')}
for a in get('content/abilities.json'):
 for i,l in enumerate(['de','fr','es','it']):
  bits=[]
  for e in a['effects']:
   op=e['op'];pr=e.get('power',0);lbl=VERBS[op][i]
   if op=='status':bits.append(f"{lbl}: {name(l,statuses[e['status']])} ({e['duration']}; {e['chance']:.0%})")
   elif op=='damage':bits.append(f"{lbl} {name(l,e['type'])} ×{pr:.3f}")
   elif op in ('heal','shield','survive','passive_type','passive_mod'):bits.append(f"{lbl} {pr:.1%} "+(name(l,title(e['stat'])) if 'stat'in e else name(l,e['type']) if 'type'in e else name(l,'Hp')))
   else:bits.append(f"{lbl} {pr} "+name(l,title(e.get('resource',''))))
  for dct in (a.get('support_effect'),a.get('operation_effect')):
   for k,v in (dct or {}).items():
    txt=', '.join(name(l,title(key))+f' +{z}' for key,z in v.items()) if isinstance(v,dict) else name(l,title(v)) if isinstance(v,str) else str(v)
    bits.append(f"{name(l,title(k))}: {txt}")
  L[l][a['description']]=name(l,a['name'])+' — '+'; '.join(bits)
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
 for f in (M/'.world-locales.json',M/'.identity-locales.json',Path('/tmp/regional-locales.json')):
  if f.exists():d.update(json.loads(f.read_text()).get(l,{}))
 (M/'locales'/f'{l}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print({l:len([k for k,v in d.items() if k!=v]) for l,d in L.items()})
