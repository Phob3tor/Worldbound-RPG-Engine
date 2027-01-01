"""Authored additional traits for the six shipped modules; no save modification."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
# (id, name, German name, English description, German description, kind, effects, restrictions)
data={
'underworld-dynasty':[
('streetwise','Streetwise','Straßenerfahren','Reads a tense room and catches small inconsistencies.','Erkennt Spannungen und kleine Widersprüche.','positive',{'accuracy':.02,'status_accuracy':.01},{}),
('cool_head','Cool Head','Kühler Kopf','Keeps composure when plans go wrong.','Bewahrt die Fassung, wenn Pläne scheitern.','positive',{'status_resistance':.035},{}),
('networker','Networker','Netzwerker','Turns trusted contacts into better assignments.','Macht verlässliche Kontakte für Aufträge nutzbar.','positive',{'expedition_reward':.07,'team_synergy':.025},{}),
('overconfident','Overconfident','Überheblich','Takes action before checking the odds.','Handelt, bevor die Lage geprüft ist.','mixed',{'attack':.055,'defense':-.045},{}),
('burned_out','Burned Out','Ausgebrannt','Needs longer to regain composure.','Benötigt länger, um wieder zur Ruhe zu kommen.','negative',{'initiative':-.045,'resource_regen':-.08},{}),
('watchful','Watchful','Wachsam','Keeps an eye on allies and changes in the room.','Achtet auf Verbündete und Veränderungen.','positive',{'evasion':.02,'support_healing':.035},{'classes':['bodyguard','medic','strategist']}),
('grudge','Grudge Holder','Nachtragend','Pushes harder when wounded, but loses perspective.','Wird verletzt offensiver, verliert aber den Überblick.','mixed',{'low_hp_damage':.09,'accuracy':-.015},{}),
('careless','Careless','Unachtsam','Frequently misses the small details.','Übersieht häufig kleine Details.','negative',{'accuracy':-.025},{}),
],
'modern-horror':[
('nightborn','Nightborn','Nachtgeboren','Feels most aware in the uneasy silence of night.','Ist in der unheimlichen Stille der Nacht besonders aufmerksam.','positive',{'initiative':.03,'accuracy':.015},{'species':['vampire','werewolf','spirit']}),
('haunted','Haunted','Heimgesucht','Familiar whispers sharpen resolve but disrupt concentration.','Vertraute Stimmen stärken den Willen, stören jedoch die Konzentration.','mixed',{'status_resistance':.03,'accuracy':-.02},{}),
('silver_sensitivity','Silver Sensitivity','Silberempfindlich','Silver wounds are harder to bear and disrupt recovery.','Silberwunden sind schwerer zu ertragen und erschweren die Erholung.','negative',{'resistance:silver':-.06,'low_hp_healing':-.04},{'species':['werewolf','vampire']}),
('supernatural_instinct','Supernatural Instinct','Übernatürlicher Instinkt','Senses distortions before others can perceive them.','Spürt Verzerrungen, bevor andere sie wahrnehmen.','positive',{'evasion':.03,'status_accuracy':.015},{}),
('unshakable_faith','Unshakable Faith','Unerschütterlicher Glaube','Spiritual resolution strengthens companions in dark moments.','Spirituelle Entschlossenheit ermutigt Gefährten in dunklen Stunden.','positive',{'team_synergy':.035,'status_resistance':.02},{'classes':['exorcist','guardian','channeler']}),
('hunger','Restless Hunger','Rastloser Hunger','A supernatural appetite lends strength at a cost.','Ein übernatürlicher Appetit verleiht Kraft, kostet aber Ausdauer.','mixed',{'attack':.045,'resource_regen':-.10},{'species':['vampire','undead','demon']}),
('fading_presence','Fading Presence','Verblassende Präsenz','A tenuous connection to the world weakens endurance.','Eine schwache Verbindung zur Welt mindert die Ausdauer.','negative',{'hp':-.055},{'species':['spirit']}),
('horror_survivor','Horror Survivor','Horrorüberlebender','Finds an extra reserve when badly hurt.','Findet bei schweren Verletzungen zusätzliche Kraft.','positive',{'low_hp_healing':.075},{}),
],
'arena-of-empires':[
('crowd_favorite','Crowd Favorite','Publikumsliebling','Responds confidently to the roar of the arena.','Reagiert selbstbewusst auf den Jubel der Arena.','positive',{'crit':.025,'team_synergy':.015},{}),
('veteran','Arena Veteran','Arenaveteran','Years of contests have honed discipline.','Jahrelange Wettkämpfe haben die Disziplin geschärft.','positive',{'defense':.04,'status_resistance':.015},{}),
('duelist','Duelling Pride','Duellstolz','Wins personal contests but neglects the group.','Glänzt im Duell, vernachlässigt aber die Gruppe.','mixed',{'crit':.03,'team_synergy':-.035},{}),
('heat_weary','Heat Weary','Hitzeerschöpft','Struggles to maintain a demanding pace.','Hat Mühe, ein anstrengendes Tempo zu halten.','negative',{'resource_regen':-.1,'initiative':-.025},{}),
('healers_eye','Healer’s Eye','Heilerblick','Notices injuries before they become disabling.','Erkennt Verletzungen frühzeitig.','positive',{'support_healing':.07},{'classes':['medicus']}),
('steady_foot','Steady Foot','Sicherer Stand','Stays balanced under pressure.','Bleibt unter Druck standfest.','positive',{'evasion':.025,'status_resistance':.015},{}),
('theatrical','Theatrical','Theatralisch','Takes dramatic risks to impress the audience.','Geht dramatische Risiken ein, um das Publikum zu beeindrucken.','mixed',{'attack':.04,'defense':-.04},{}),
('old_injury','Old Injury','Alte Verletzung','An old injury limits movement.','Eine alte Verletzung schränkt Beweglichkeit ein.','negative',{'initiative':-.04},{}),
],
'arcane-realms':[
('arcane_attunement','Arcane Attunement','Arkane Einstimmung','Recognizes the rhythm of magical energies.','Erkennt den Rhythmus magischer Energien.','positive',{'status_accuracy':.025,'resource_regen':.07},{'classes':['mage','sorcerer','warlock','runemaster','spellblade']}),
('rune_reader','Rune Reader','Runenleser','Notices obscure patterns on expeditions.','Erkennt verborgene Muster auf Expeditionen.','positive',{'expedition_reward':.07,'accuracy':.01},{}),
('wild_blessing','Wild Blessing','Segen der Wildnis','Familiar with the pulse of untamed places.','Vertraut mit dem Puls ungezähmter Orte.','positive',{'evasion':.025,'low_hp_healing':.04},{'classes':['druid','ranger','shaman']}),
('binding_scar','Binding Scar','Bannnarbe','A past binding gives resilience at a cost.','Ein früherer Bann stärkt die Widerstandskraft, hat aber einen Preis.','mixed',{'status_resistance':.04,'resource_regen':-.12},{}),
('brittle_runes','Brittle Runes','Brüchige Runen','Damaged runes destabilize its structure.','Beschädigte Runen destabilisieren seine Struktur.','negative',{'hp':-.04,'resistance':-.02},{'species':['construct']}),
('fey_whim','Fey Whim','Feenlaune','Unpredictable energy speeds action but distracts.','Wechselhafte Energie beschleunigt Aktionen, lenkt jedoch ab.','mixed',{'initiative':.05,'accuracy':-.025},{'species':['fae']}),
('oathkeeper','Oathkeeper','Eidwahrer','Draws strength from commitments to companions.','Schöpft Kraft aus den Verpflichtungen gegenüber Gefährten.','positive',{'team_synergy':.04,'defense':.025},{}),
('spell_fatigue','Spell Fatigue','Zaubermüdigkeit','Magical strain slows recovery.','Magische Anstrengung verlangsamt die Erholung.','negative',{'resource_regen':-.12},{}),
],
'legends-of-olympus':[
('favored_gods','Favored by the Gods','Von den Göttern begünstigt','Fortune sometimes smiles upon this hero.','Das Schicksal lächelt diesem Helden gelegentlich zu.','positive',{'crit':.025,'expedition_reward':.04},{}),
('prophetic_dreams','Prophetic Dreams','Prophetische Träume','Dreams hint at approaching difficulties.','Träume deuten auf nahende Schwierigkeiten hin.','positive',{'initiative':.03,'accuracy':.02},{}),
('titanic_strength','Titanic Strength','Titanische Stärke','An imposing figure bears a trace of primordial might.','Eine imposante Gestalt trägt eine Spur urzeitlicher Macht.','positive',{'attribute:strength':.05},{'species':['titanborn','cyclopes']}),
('divine_disfavor','Divine Disfavor','Göttliche Ungnade','A troubling omen weakens confidence.','Ein beunruhigendes Omen schwächt das Selbstvertrauen.','negative',{'status_resistance':-.035,'crit':-.015},{}),
('heroic_hubris','Heroic Hubris','Heroische Hybris','Audacity drives heroic feats and risky mistakes.','Kühnheit treibt zu Heldentaten und riskanten Fehlern.','mixed',{'attack':.055,'defense':-.045},{}),
('sacred_guest','Sacred Guest','Heiliger Gast','Honors the promises of hospitality.','Ehrt die Versprechen der Gastfreundschaft.','positive',{'team_synergy':.03,'support_healing':.05},{}),
('bronze_fatigue','Bronze Fatigue','Bronzeermüdung','Ancient protective metal has become brittle.','Uraltes schützendes Metall ist spröde geworden.','negative',{'defense':-.06},{'species':['divine_automata']}),
('last_epic','Last Epic','Letztes Epos','Fights most fiercely when songs seem about to end.','Kämpft am heftigsten, wenn die Lieder zu enden scheinen.','mixed',{'last_ally_damage':.10,'hp':-.025},{}),
],
'galactic-dominion':[
('enhanced_reflexes','Enhanced Reflexes','Verbesserte Reflexe','Rapid sensory feedback shortens reaction time.','Schnelle sensorische Rückkopplung verkürzt die Reaktionszeit.','positive',{'initiative':.04,'evasion':.015},{}),
('neural_interface','Neural Interface','Neuronale Schnittstelle','A calibrated interface improves coordination.','Eine kalibrierte Schnittstelle verbessert die Koordination.','positive',{'accuracy':.025,'team_synergy':.025},{'species':['augmented','synthari','replicants']}),
('radiation_adaptation','Radiation Adaptation','Strahlungsanpassung','Unusual cellular or structural resilience slows degradation.','Ungewöhnliche zelluläre oder strukturelle Widerstandskraft bremst Verfall.','positive',{'resistance':.025,'hp':.03},{}),
('efficient_processor','Efficient Processor','Effizienter Prozessor','Optimized processing helps manage energy.','Optimierte Verarbeitung hilft beim Energiemanagement.','positive',{'resource_regen':.12},{'species':['synthari','replicants']}),
('unstable_implant','Unstable Implant','Instabiles Implantat','A temperamental implant sacrifices reliability for power.','Ein launisches Implantat opfert Zuverlässigkeit zugunsten von Leistung.','mixed',{'attack':.045,'status_resistance':-.04},{'species':['augmented','synthari','replicants']}),
('spacefarer','Veteran Spacefarer','Erfahrener Raumfahrer','Familiar with the hardships of exploration.','Vertraut mit den Mühen der Erkundung.','positive',{'expedition_reward':.075},{}),
('signal_noise','Signal Noise','Signalrauschen','Unwanted sensory inputs cause missed opportunities.','Unerwünschte Sinneseindrücke lassen Möglichkeiten entgehen.','negative',{'accuracy':-.03,'initiative':-.025},{}),
('overclocked','Overclocked','Übertaktet','Prioritizes rapid action over efficient recovery.','Priorisiert schnelles Handeln gegenüber effizienter Erholung.','mixed',{'initiative':.055,'resource_regen':-.10},{}),
]}
for module,rows in data.items():
 p=ROOT/'modules'/module
 prefix={'underworld-dynasty':'ud','modern-horror':'mh','arena-of-empires':'ae','arcane-realms':'ar','legends-of-olympus':'lo','galactic-dominion':'gd'}[module]
 traits=[dict(id=f'{prefix}_{i}',name=n,name_de=nd,description=d,description_de=dd,kind=k,effects=e,weight=1,**r) for i,n,nd,d,dd,k,e,r in rows]
 opt={'traits_enabled':True,'potential_enabled':True,'traits':traits}
 (p/'content/individualization.json').write_text(json.dumps(opt,ensure_ascii=False,indent=2)+'\n')
 m=p/'manifest.json';man=json.loads(m.read_text());man['content']['individualization']='content/individualization.json';m.write_text(json.dumps(man,ensure_ascii=False,indent=2)+'\n')
 print(module,len(traits))
