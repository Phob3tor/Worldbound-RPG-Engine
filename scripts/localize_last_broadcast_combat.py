"""Fill remaining module-combat translation entries without changing mechanics."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'scripts/broadcast-combat-locales.json';L=json.loads(p.read_text())
DATA=root/'modules/last_broadcast/content'
def read(k):return json.loads((DATA/(k+'.json')).read_text())
langs=('de','fr','es','it')
def tr(key,*vals):
 for l,v in zip(langs,vals):L[l][key]=v
def loc(key,l):return L[l].get(key,key)
stat={
'attack':('Angriff','Attaque','Ataque','Attacco'),'defense':('Verteidigung','Défense','Defensa','Difesa'),'initiative':('Initiative','Initiative','Iniciativa','Iniziativa'),'accuracy':('Genauigkeit','Précision','Precisión','Precisione'),'evasion':('Ausweichen','Évasion','Evasión','Evasione'),'crit':('Kritchance','Chance critique','Probabilidad crítica','Probabilità critica'),'status_accuracy':('Statusgenauigkeit','Précision des états','Precisión de estados','Precisione stati'),'status_resistance':('Statusresistenz','Résistance aux états','Resistencia a estados','Resistenza stati'),'damage_taken':('Erlittener Schaden','Dégâts reçus','Daño recibido','Danni subiti'),'healing':('Heilung','Soins','Curación','Cura'),'healing_power':('Heilkraft','Puissance de soin','Poder curativo','Potere curativo'),'shield_power':('Schildstärke','Puissance du bouclier','Potencia de escudo','Potenza scudo'),'resistance':('Resistenz','Résistance','Resistencia','Resistenza')}
for row in read('status_effects'):
 n,desc=row['name'],row['description'];trans=[]
 for i,l in enumerate(langs):
  parts=[f'{stat.get(k,(k,)*4)[i]} {v*100:+.0f}%' for k,v in row['mods'].items()]
  if row.get('dot'):parts.append(f'{row["dot"]*100:.1f}% '+('LP-Verlust pro Zug','PV perdus par tour','PV perdidos por turno','PV persi per turno')[i])
  if row.get('hot'):parts.append(f'{row["hot"]*100:.1f}% '+('LP-Heilung pro Zug','PV restaurés par tour','PV restaurados por turno','PV ripristinati per turno')[i])
  if row.get('stun'):parts.append(('Überspringt einen Zug','Saute un tour','Omite un turno','Salta un turno')[i])
  if row.get('silence'):parts.append(('Blockiert Spezialaktionen','Bloque les actions spéciales','Bloquea acciones especiales','Blocca azioni speciali')[i])
  if not parts:parts=[('Begrenzter temporärer Spieleffekt.','Effet temporaire limité.','Efecto de juego temporal limitado.','Effetto di gioco temporaneo limitato.')[i]]
  trans.append(loc(n,l)+': '+'; '.join(parts))
 tr(desc,*trans)
resource_desc={
'Spend signal strength on complex actions; damaged signals recover slowly.':('Signalstärke für komplexe Aktionen ausgeben; schwache Signale erholen sich langsam.','Dépensez la force du signal pour les actions complexes ; les signaux faibles se rétablissent lentement.','Gasta fuerza de señal en acciones complejas; las señales débiles se recuperan lentamente.','Spendi intensità del segnale per azioni complesse; i segnali deboli si riprendono lentamente.'),
'A precision pool refilled at each programme round.':('Präzisionsressource, die sich jede Programmrunde auffüllt.','Ressource de précision réapprovisionnée chaque tour.','Recurso de precisión que se repone cada ronda.','Risorsa di precisione ricaricata a ogni turno.'),
'Increase this through varied performances favored by the current audience; repetition loses impact.':('Abwechslungsreiche, vom Publikum bevorzugte Auftritte steigern die Quote; Wiederholung verliert an Wirkung.','Des performances variées appréciées du public augmentent l’audience ; la répétition perd son impact.','Las actuaciones variadas preferidas por el público aumentan la audiencia; la repetición pierde impacto.','Le esibizioni varie apprezzate dal pubblico aumentano gli ascolti; ripeterle riduce l’impatto.'),
'Build momentum by acting; spend it on high-impact dramatic actions.':('Dynamik durch Aktionen aufbauen und für dramatische Aktionen ausgeben.','Créez de l’élan par vos actions, puis dépensez-le pour les actions dramatiques.','Acumula impulso al actuar; gástalo en acciones dramáticas relevantes.','Accumula slancio agendo; spendilo per azioni drammatiche di forte impatto.'),
'Regenerating technical energy for effects and complex transmissions.':('Regenerierende technische Energie für Effekte und komplexe Übertragungen.','Énergie technique régénérante pour les effets et transmissions complexes.','Energía técnica regenerativa para efectos y transmisiones complejas.','Energia tecnica rigenerante per effetti e trasmissioni complesse.'),
'An undesirable disruption pool that Static specialists can deliberately spend.':('Unerwünschtes Störniveau, das Rauschspezialisten gezielt einsetzen können.','Niveau de perturbation indésirable que les spécialistes statiques peuvent dépenser.','Nivel de perturbación no deseado que los especialistas estáticos pueden gastar.','Livello di disturbo indesiderato che gli specialisti statici possono spendere.')}
for k,v in resource_desc.items():tr(k,*v)
tr('Characters trained for this format receive a small additional bonus.','Für dieses Format ausgebildete Figuren erhalten einen kleinen zusätzlichen Bonus.','Les personnages formés à ce format bénéficient d’un petit bonus supplémentaire.','Los personajes entrenados en este formato reciben una pequeña bonificación.','I personaggi addestrati a questo formato ricevono un piccolo bonus aggiuntivo.')
rule_desc=[
('Analytical coordination improves accuracy during the morning segment.','Analytische Koordination verbessert die Präzision im Morgensegment.','La coordination analytique améliore la précision matinale.','La coordinación analítica mejora la precisión matinal.','Il coordinamento analitico migliora la precisione mattutina.'),
('Drawn sequences benefit from a small agility advantage.','Gezeichnete Sequenzen erhalten einen kleinen Agilitätsvorteil.','Les séquences animées bénéficient d’un léger avantage d’agilité.','Las secuencias animadas reciben una pequeña ventaja de agilidad.','Le sequenze animate ottengono un piccolo vantaggio di agilità.'),
('Fake commercial interlude: recovery and defensive actions improve; muted effects are suspended.','Fiktive Werbepause: Erholung und Verteidigung verbessert; Stummeffekte pausiert.','Pause publicitaire fictive : récupération et défense améliorées ; effets de silence suspendus.','Pausa publicitaria ficticia: mejora la recuperación y defensa; efectos de silencio suspendidos.','Pausa pubblicitaria fittizia: recupero e difesa migliorati; silenzio sospeso.'),
('The action-film format increases offensive performance.','Das Actionfilmformat steigert offensive Aktionen.','Le format action améliore les actions offensives.','El formato de acción mejora las acciones ofensivas.','Il formato d’azione migliora le azioni offensive.'),
('Dark fictional sequences favor disruptive status effects.','Düstere fiktive Sequenzen begünstigen störende Statuseffekte.','Les séquences sombres favorisent les effets perturbateurs.','Las secuencias oscuras favorecen los efectos perturbadores.','Le sequenze cupe favoriscono gli effetti di disturbo.'),
('Fast-paced fictional sports coverage increases tempo.','Fiktive schnelle Sportübertragungen erhöhen das Tempo.','Les émissions sportives fictives accélèrent le rythme.','La retransmisión deportiva ficticia aumenta el ritmo.','Le trasmissioni sportive fittizie accelerano il ritmo.'),
('Technical demonstrations make controlled actions more precise.','Technische Vorführungen machen kontrollierte Aktionen präziser.','Les démonstrations techniques rendent les actions contrôlées plus précises.','Las demostraciones técnicas hacen más precisas las acciones controladas.','Le dimostrazioni tecniche rendono più precise le azioni controllate.'),
('Dramatic pacing supports team coordination and recovery.','Dramatisches Tempo unterstützt Koordination und Erholung.','Le rythme dramatique favorise coordination et récupération.','El ritmo dramático favorece coordinación y recuperación.','Il ritmo drammatico favorisce coordinamento e recupero.'),
('The shared performance cue improves reaction speed.','Der gemeinsame Auftritt verbessert die Reaktionsgeschwindigkeit.','Le repère collectif améliore la vitesse de réaction.','La señal colectiva mejora la velocidad de reacción.','Il segnale collettivo migliora la velocità di reazione.'),
('A brief stable transmission recovers signal strength.','Eine kurze stabile Übertragung stellt Signalstärke wieder her.','Une transmission stable rétablit brièvement la force du signal.','Una transmisión estable restaura fuerza de señal.','Una trasmissione stabile ripristina intensità di segnale.'),
('The signal becomes irregular and interference increases.','Das Signal wird unregelmäßig und Interferenzen steigen.','Le signal devient irrégulier et les interférences augmentent.','La señal se vuelve irregular y la interferencia aumenta.','Il segnale diventa irregolare e aumentano le interferenze.'),
('The pattern favors consistent actions, and the next programme starts after a known interval.','Das Testbild begünstigt beständige Aktionen; das nächste Programm beginnt nach bekanntem Intervall.','La mire favorise les actions cohérentes ; le prochain programme commence à un intervalle connu.','La carta favorece acciones consistentes; el programa siguiente empieza en un intervalo conocido.','Il monoscopio favorisce azioni coerenti; il programma seguente inizia dopo un intervallo noto.')]
for x in rule_desc:tr(*x)
for r in read('combat_rules')['encounter']['rules']:
 if ' · Genre Expertise' in r['name']:
  k=r['name'].split(' · ')[0];tr(r['name'],*[loc(k,l)+' · '+loc('Genre Expertise',l) for l in langs])
tr('A bounded specialization in fictional programme performance.','Begrenzte Spezialisierung für fiktive Fernsehauftritte.','Spécialisation limitée pour les performances fictives.','Especialización limitada de actuaciones ficticias.','Specializzazione limitata per esibizioni fittizie.')
tr('Select one advanced production discipline. Every class has four branching paths.','Wähle eine fortgeschrittene Produktionsdisziplin. Jede Klasse hat vier Zweige.','Choisissez une discipline avancée. Chaque classe possède quatre branches.','Elige una disciplina avanzada. Cada clase tiene cuatro ramas.','Scegli una disciplina avanzata. Ogni classe ha quattro rami.')
tr('A shared broadcast discipline.','Eine gemeinsame Sendedisziplin.','Une discipline de diffusion partagée.','Una disciplina de emisión compartida.','Una disciplina condivisa di trasmissione.')
parts={' Foundation':(' Grundlage',' fondation',' base',' fondamento'),' Mastery':(' Meisterschaft',' maîtrise',' maestría',' maestria'),' Reserve':(' Reserve',' réserve',' reserva',' riserva'),' · Performance':(' · Darbietung',' · Performance',' · Actuación',' · Esibizione'),' · Presentation':(' · Präsentation',' · Présentation',' · Presentación',' · Presentazione'),' · Rehearsal':(' · Probe',' · Répétition',' · Ensayo',' · Prova'),' · Continuity':(' · Kontinuität',' · Continuité',' · Continuidad',' · Continuità')}
group=json.loads((DATA/'groupings.json').read_text())
for tree in read('talents')['trees']:
 title=tree['name']
 if ' Studio Practice' in title:
  prefix=title.removesuffix(' Studio Practice');tr(title,*[loc(prefix,l)+' '+t for l,t in zip(langs,('Studiopraxis','pratique studio','práctica de estudio','pratica di studio'))])
 for n in tree['nodes']:
  title=n['name']
  if title in L['de']:continue
  for sfx,v in parts.items():
   if title.endswith(sfx):
    stem=title.removesuffix(sfx);stemloc=[loc(stem,l) for l in langs]
    if stemloc[0]==stem and ' · ' in stem:
     hook,branch=stem.split(' · ',1)
     branchpart=parts.get(' · '+branch,(' · '+branch,)*4);stemloc=[loc(hook+' Specialization',l).split(' – ')[0]+b for l,b in zip(langs,branchpart)]
    tr(title,*[base+suffix for base,suffix in zip(stemloc,v)]);break
 for n in tree['nodes']:
  for e in n['effects']:
   label=e['label'];key=e['stat']
   if key in stat:tr(label,*stat[key])
   if ':' in key and key.split(':',1)[1] in {r['id'] for r in read('combat_resources')['definitions']}:
    r=next(r for r in read('combat_resources')['definitions'] if r['id']==key.split(':',1)[1]);tr(label,*[loc(r['name'],l)+' '+v for l,v in zip(langs,('Ressource','ressource','recurso','risorsa'))])
tr('Two compatible members of this network receive a bounded team advantage.','Zwei kompatible Mitglieder dieses Senders erhalten einen begrenzten Teamvorteil.','Deux membres compatibles de ce réseau bénéficient d’un avantage d’équipe limité.','Dos miembros compatibles de esta cadena reciben una ventaja de equipo limitada.','Due membri compatibili di questa rete ricevono un vantaggio di squadra limitato.')
for row in read('synergies'):
 base=row['name'].removesuffix(' Team Cue');tr(row['name'],*[loc(base,l)+' · '+v for l,v in zip(langs,('Teameinsatz','repère d’équipe','señal de equipo','segnale di squadra'))])
summons=[
('Camera Bot','Kameraroboter','Robot caméra','Robot cámara','Robot telecamera'),('Cartoon Guest','Cartoongast','Invité animé','Invitado animado','Ospite animato'),('Puppet Guest','Puppengast','Invité marionnette','Invitado títere','Ospite marionetta'),('Static Sprite','Rauschgeist','Esprit statique','Espíritu estático','Spirito statico'),('Spotlight Sprite','Scheinwerfergeist','Esprit projecteur','Espíritu de foco','Spirito riflettore'),('Mascot Guest','Maskottchengast','Invité mascotte','Invitado mascota','Ospite mascotte')]
for n,*v in summons:
 tr(n,*v);tr(n+' Segment',*[x+' '+y for x,y in zip(v,('Auftritt','segment','segmento','segmento'))])
tr('A bounded temporary guest performance.','Begrenzter temporärer Gastauftritt.','Performance temporaire limitée d’un invité.','Actuación temporal limitada de invitado.','Esibizione temporanea limitata dell’ospite.')
hazard_names=[('Studio Feedback','Studiorückkopplung','Larsen studio','Acople de estudio','Feedback studio'),('Cel Shear','Cel-Versatz','Décalage cellulo','Desfase de cel','Scarto rodovetro'),('Lighting Bleed','Lichtausblutung','Bavure lumineuse','Sangrado de luz','Sbavatura luminosa'),('Midnight Echo','Mitternachtsecho','Écho de minuit','Eco de medianoche','Eco di mezzanotte'),('Continuity Jump','Kontinuitätssprung','Saut de continuité','Salto de continuidad','Salto di continuità'),('Static Ripple','Rauschwelle','Ondulation statique','Onda estática','Onda statica')]
for n,*v in hazard_names:tr(n,*v)
for k,n in [('Perform an original segment','Eigenes Segment aufführen'),('Interview a cast member','Besetzungsmitglied interviewen'),('Demonstrate a fictional prop','Fiktive Requisite vorführen')]:tr(k,n,k,k,k)
p.write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print('Combat locale entries', {l:len(v) for l,v in L.items()})
