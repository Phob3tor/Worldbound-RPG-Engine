"""Fill remaining module-combat translation entries without changing mechanics."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'scripts/carnival-combat-locales.json';L=json.loads(p.read_text())
DATA=root/'modules/carnival_of_shadows/content'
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
  if row.get('counter'):parts.append(('Ermöglicht eine begrenzte Gegenaktion','Permet une contre-attaque limitée','Permite un contraataque limitado','Consente un contrattacco limitato')[i])
  if row.get('disarm'):parts.append(('Blockiert ausgewählte physische Aktionen','Bloque certaines actions physiques','Bloquea acciones físicas seleccionadas','Blocca alcune azioni fisiche')[i])
  if row.get('immunity'):parts.append(('Schützt vor negativen Statusanwendungen','Protège des effets négatifs','Protege de estados negativos','Protegge dagli stati negativi')[i])
  if row.get('suppress_tags'):parts.append(('Unterdrückt komplexe Bühnenaktionen','Supprime les actions scéniques complexes','Suprime acciones escénicas complejas','Sopprime azioni sceniche complesse')[i])
  if row.get('resource_condition'):
   c=row['resource_condition'];r=next(x for x in read('combat_resources')['definitions'] if x['id']==c['resource']);parts.append(loc(r['name'],l)+': '+str(c.get('min',0))+'–'+str(c.get('max',20)))
  if not parts:parts=[('Begrenzter temporärer Spieleffekt.','Effet temporaire limité.','Efecto de juego temporal limitado.','Effetto di gioco temporaneo limitato.')[i]]
  trans.append(loc(n,l)+': '+'; '.join(parts))
 tr(desc,*trans)
resource_desc=[
('Physical energy renewed each round.','Körperliche Energie, die sich jede Runde erneuert.','Énergie physique renouvelée à chaque tour.','Energía física renovada cada ronda.','Energia fisica rinnovata a ogni turno.'),
('A precision pool refilled at each stage round.','Präzisionsressource, die sich jede Bühnenrunde auffüllt.','Ressource de précision réapprovisionnée à chaque tour.','Recurso de precisión que se repone cada ronda.','Risorsa di precisione ricaricata a ogni turno.'),
('Varied successful acts earn applause; repeated acts lose impact.','Abwechslungsreiche erfolgreiche Darbietungen bringen Applaus; Wiederholungen verlieren an Wirkung.','Des numéros variés et réussis gagnent des applaudissements ; les répétitions perdent de l’impact.','Los actos variados y exitosos ganan aplausos; las repeticiones pierden impacto.','I numeri vari e riusciti ottengono applausi; le ripetizioni perdono efficacia.'),
('Build suspense by acting or deliberately rehearsing; spend it to reveal a finale.','Spannung durch Aktionen oder gezielte Proben aufbauen und für ein Finale verbrauchen.','Créez du suspense en jouant ou en répétant ; dépensez-le pour révéler un final.','Acumula suspense actuando o ensayando; gástalo para revelar un final.','Accumula suspense esibendoti o provando; spendilo per rivelare un finale.'),
('Stage presence strengthens precision and control resistance; advanced tricks consume it.','Bühnenpräsenz verbessert Präzision und Kontrollresistenz; fortgeschrittene Tricks verbrauchen sie.','La présence scénique renforce la précision et la résistance au contrôle ; les tours avancés la consomment.','La presencia escénica refuerza la precisión y resistencia al control; los trucos avanzados la consumen.','La presenza scenica rafforza precisione e resistenza; i trucchi avanzati la consumano.'),
('Regenerating arcane energy used by supernatural specialists.','Regenerierende arkane Energie für übernatürliche Spezialisten.','Énergie arcanique régénérante des spécialistes surnaturels.','Energía arcana regenerativa para especialistas sobrenaturales.','Energia arcana rigenerante per specialisti soprannaturali.'),
('Regenerating mechanical energy for clockwork specialists.','Regenerierende mechanische Energie für Uhrwerkspezialisten.','Énergie mécanique régénérante des spécialistes mécaniques.','Energía mecánica regenerativa para especialistas mecánicos.','Energia meccanica rigenerante per specialisti meccanici.')]
for x in resource_desc:tr(*x)
tr('Performers trained for this stage receive a small additional bonus.','Für diese Bühne ausgebildete Artisten erhalten einen kleinen zusätzlichen Bonus.','Les artistes formés pour cette scène bénéficient d’un petit bonus supplémentaire.','Los artistas entrenados para este escenario reciben una pequeña bonificación.','Gli artisti addestrati per questo palco ricevono un piccolo bonus aggiuntivo.')
rule_desc=[
('All performers gain confident presence.','Alle Artisten gewinnen sichere Bühnenpräsenz.','Tous les artistes gagnent en assurance.','Todos los artistas ganan presencia segura.','Tutti gli artisti acquisiscono sicurezza.'),
('Spectacular acts gain precision and initiative.','Spektakuläre Nummern erhalten Präzision und Initiative.','Les numéros spectaculaires gagnent précision et initiative.','Los actos espectaculares ganan precisión e iniciativa.','I numeri spettacolari guadagnano precisione e iniziativa.'),
('Perfect darkness reduces visibility for both teams.','Völlige Dunkelheit reduziert die Sicht beider Teams.','L’obscurité totale réduit la visibilité des deux équipes.','La oscuridad total reduce la visibilidad de ambos equipos.','L’oscurità totale riduce la visibilità di entrambe le squadre.'),
('Reflections reward a small defensive advantage.','Spiegelungen gewähren einen kleinen Verteidigungsvorteil.','Les reflets offrent un léger avantage défensif.','Los reflejos otorgan una pequeña ventaja defensiva.','I riflessi offrono un piccolo vantaggio difensivo.'),
('Audience enthusiasm is harder to build in silence.','In der Stille lässt sich Publikumsbegeisterung schwerer aufbauen.','L’enthousiasme du public est plus difficile à créer dans le silence.','Es más difícil entusiasmar al público en silencio.','È più difficile suscitare entusiasmo nel silenzio.'),
('The audience rewards team support and recovery.','Das Publikum belohnt Teamunterstützung und Erholung.','Le public récompense soutien et récupération.','El público recompensa el apoyo y la recuperación.','Il pubblico premia il sostegno e il recupero.'),
('Mechanical equipment makes precision and preparation easier.','Mechanische Ausstattung erleichtert Präzision und Vorbereitung.','Le matériel mécanique facilite précision et préparation.','El equipo mecánico facilita precisión y preparación.','L’attrezzatura meccanica facilita precisione e preparazione.'),
('Uncertain outlines reward careful control.','Unsichere Umrisse begünstigen sorgfältige Kontrolle.','Les contours incertains favorisent un contrôle prudent.','Los contornos inciertos favorecen el control cuidadoso.','I contorni incerti favoriscono un controllo accurato.'),
('A lighter act restores confidence and agility.','Eine heitere Nummer stärkt Zuversicht und Beweglichkeit.','Un numéro léger restaure confiance et agilité.','Un acto ligero restaura confianza y agilidad.','Un numero leggero ripristina fiducia e agilità.'),
('The finishing sequence rewards committed performances.','Die Schlusssequenz belohnt engagierte Vorstellungen.','La séquence finale récompense les performances engagées.','La secuencia final recompensa las actuaciones comprometidas.','La sequenza finale premia le esibizioni impegnate.'),
('A measured rehearsal improves precision and focus.','Eine besonnene Probe verbessert Präzision und Fokus.','Une répétition mesurée améliore précision et concentration.','Un ensayo medido mejora precisión y concentración.','Una prova misurata migliora precisione e concentrazione.'),
('A gentle lantern scene rewards supernatural support.','Eine sanfte Laternenszene begünstigt übernatürliche Unterstützung.','Une douce scène aux lanternes favorise le soutien surnaturel.','Una suave escena de faroles favorece el apoyo sobrenatural.','Una delicata scena di lanterne favorisce il sostegno soprannaturale.')]
for x in rule_desc:tr(*x)
for r in read('combat_rules')['encounter']['rules']:
 if ' · Stage Expertise' in r['name']:
  k=r['name'].split(' · ')[0];tr(r['name'],*[loc(k,l)+' · '+loc('Stage Expertise',l) for l in langs])
tr('A bounded specialization in circus stagecraft.','Begrenzte Spezialisierung für Zirkusbühnenkunst.','Spécialisation limitée pour les performances fictives.','Especialización limitada de actuaciones ficticias.','Specializzazione limitata per esibizioni fittizie.')
tr('Select one advanced stage discipline. Every class has four branching paths.','Wähle eine fortgeschrittene Bühnendisziplin. Jede Klasse hat vier Zweige.','Choisissez une discipline avancée. Chaque classe possède quatre branches.','Elige una disciplina avanzada. Cada clase tiene cuatro ramas.','Scegli una disciplina avanzata. Ogni classe ha quattro rami.')
tr('A shared troupe discipline.','Eine gemeinsame Zirkusdisziplin.','Une discipline de diffusion partagée.','Una disciplina de emisión compartida.','Una disciplina condivisa di trasmissione.')
parts={' Foundation':(' Grundlage',' fondation',' base',' fondamento'),' Mastery':(' Meisterschaft',' maîtrise',' maestría',' maestria'),' Reserve':(' Reserve',' réserve',' reserva',' riserva'),' · Performance':(' · Darbietung',' · Performance',' · Actuación',' · Esibizione'),' · Presentation':(' · Präsentation',' · Présentation',' · Presentación',' · Presentazione'),' · Rehearsal':(' · Probe',' · Répétition',' · Ensayo',' · Prova'),' · Continuity':(' · Kontinuität',' · Continuité',' · Continuidad',' · Continuità')}
group=json.loads((DATA/'groupings.json').read_text())
for tree in read('talents')['trees']:
 title=tree['name']
 if ' Troupe Practice' in title:
  prefix=title.removesuffix(' Troupe Practice');tr(title,*[loc(prefix,l)+' '+t for l,t in zip(langs,('Ensemblepraxis','pratique studio','práctica de estudio','pratica di studio'))])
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
tr('Two compatible members of this troupe receive a bounded team advantage.','Zwei kompatible Mitglieder dieser Zirkusgesellschaft erhalten einen begrenzten Teamvorteil.','Deux membres compatibles de cette troupe bénéficient d’un avantage d’équipe limité.','Dos miembros compatibles de esta troupe reciben una ventaja de equipo limitada.','Due membri compatibili di questa compagnia ricevono un vantaggio di squadra limitato.')
for row in read('synergies'):
 base=row['name'].removesuffix(' Ensemble Cue');tr(row['name'],*[loc(base,l)+' · '+v for l,v in zip(langs,('Teameinsatz','repère d’équipe','señal de equipo','segnale di squadra'))])
summons=[('Mirror Reflection','Spiegelbild','Reflet du miroir','Reflejo del espejo','Riflesso dello specchio'),('Stringbound Marionette','Fadengebundene Marionette','Marionnette à fils','Marioneta de hilos','Marionetta a fili'),('Clockwork Assistant','Uhrwerkassistent','Assistant mécanique','Asistente mecánico','Assistente meccanico'),('Shadow Double','Schattendoppelgänger','Double d’ombre','Doble de sombra','Doppio d’ombra'),('Living Mask','Lebendige Maske','Masque vivant','Máscara viviente','Maschera vivente'),('Lantern Spirit','Laternengeist','Esprit de lanterne','Espíritu de farol','Spirito della lanterna')]
for n,*v in summons:
 tr(n,*v);tr(n+' Act',*[x+' '+y for x,y in zip(v,('Auftritt','numéro','acto','numero'))])
tr('A bounded temporary stage performance.','Begrenzter temporärer Bühnenauftritt.','Performance scénique temporaire limitée.','Actuación escénica temporal limitada.','Esibizione scenica temporanea limitata.')
for n,*v in [('Mirror Shard','Spiegelscherbe','Éclat de miroir','Fragmento de espejo','Scheggia di specchio'),('Shadow Drift','Schattendrift','Dérive d’ombre','Deriva de sombra','Deriva d’ombra'),('Lantern Haze','Laternendunst','Brume des lanternes','Bruma de faroles','Foschia di lanterne'),('Gear Stutter','Getriebestottern','À-coup d’engrenage','Tartamudeo de engranaje','Scatto d’ingranaggio'),('String Snag','Verfangener Faden','Fil accroché','Hilo enganchado','Filo impigliato'),('Footlight Glare','Fußlichtblendung','Éblouissement des feux','Deslumbramiento de candilejas','Bagliore della ribalta')]:tr(n,*v)
p.write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print('Combat locale entries', {l:len(v) for l,v in L.items()})
