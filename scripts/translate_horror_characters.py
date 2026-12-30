"""German display translations for the declarative Modern Horror character catalog."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"modules/modern-horror/content"
def load(k):return json.loads((P/(k+".json")).read_text())
T={}
def put(en,de):T[en]=de
c_names=[
 ("Vollstrecker","Gezielte finale Schläge; ein gefürchteter Einzelziel-Angreifer."),
 ("Beschützer","Frontverteidigung, Konter und Schutz verwundbarer Verbündeter."),
 ("Okkultist","Unsichtbare Kräfte, psychische Siegel und Kontrolle des Schlachtfelds."),
 ("Exorzist","Löst finstere Kräfte auf und bannt feindliche Geister mit strahlender Energie."),
 ("Seelenschnitter","Schnelle kritische Angriffe und übernatürliche finale Schläge."),
 ("Blutmagier","Nutzt Blutenergie, um sich zu stärken und Wunden in Kraft umzuwandeln."),
 ("Fluchweber","Flüche, giftige Siegel und Effekte, die feindliche Schwächen offenbaren."),
 ("Siegelwächter","Mächtige Schutzzeichen, Barrieren und koordinierte Verteidigung gegen übernatürliche Angriffe."),
 ("Wiedergänger","Unnachgiebiger physischer Druck, regenerative Ausdauer und Überleben nach Rückschlägen."),
 ("Nachtpirscher","Wendiger Überraschungsangreifer mit Täuschungsmanövern und schnellen, präzisen Angriffen."),
 ("Seelenkanalisierer","Unterstützt durch Heilung, geteilte Energie und seltene Wiederbelebung."),
 ("Unheilsbote","Flächenschaden, Furcht und verstörende Machtdemonstrationen."),
]
cs=load("classes")
for x,(name,desc) in zip(cs,c_names):put(x["name"],name);put(x["description"],desc)
for x in load("rarity"):put(x["name"],{"Unawakened":"Unerwacht","Marked":"Gezeichnet","Veiled":"Verschleiert","Ascendant":"Aufgestiegen","Exalted":"Erhaben","Eldritch":"Jenseitig"}[x["name"]])
stat_names={
 "hp":"LP","attack":"Angriff","defense":"Verteidigung","initiative":"Initiative","accuracy":"Treffsicherheit",
 "evasion":"Ausweichen","crit":"Kritische Trefferchance","crit_damage":"Kritischer Schaden","status_accuracy":"Statustrefferchance",
 "status_resistance":"Statusresistenz","resistance":"Resistenz","damage_taken":"Erlittener Schaden","healing":"Heilung",
 "ap":"Aktionspunkte","healing_power":"Heilkraft","shield_power":"Schildkraft"}
types={"physical":"Physisch","ballistic":"Ballistisch","silver":"Silber","fire":"Feuer","toxic":"Gift","blood":"Blut","holy":"Heilig","unholy":"Unheilig","spectral":"Spektral","psychic":"Psychisch"}
for id,n in types.items():put(id,n);put(id.title(),n)
sts={
 "bleeding":"Blutung","burning":"Brennen","poisoned":"Vergiftet","stunned":"Betäubt","silenced":"Verstummt","disarmed":"Entwaffnet",
 "weakened":"Geschwächt","exposed":"Entblößt","exhausted":"Erschöpft","slowed":"Verlangsamt","intimidated":"Verunsichert",
 "suppressed":"Druck des Schreckens","reduced_accuracy":"Verringerte Treffsicherheit","reduced_defense":"Verringerte Verteidigung",
 "healing_reduction":"Verringerte Heilung","regeneration":"Regeneration","increased_attack":"Erhöhter Angriff",
 "increased_defense":"Erhöhte Verteidigung","increased_accuracy":"Erhöhte Treffsicherheit","increased_evasion":"Erhöhtes Ausweichen",
 "increased_initiative":"Erhöhte Initiative","critical_bonus":"Erhöhte kritische Trefferchance","resistance_bonus":"Erhöhte Resistenz",
 "protected":"Geschützt","focused":"Fokussiert","inspired":"Übernatürliche Entschlossenheit","shielded":"Schild","counterattack":"Konter",
 "temporary_immunity":"Vorübergehende Immunität","fear":"Furcht","cursed":"Verflucht","haunted":"Heimgesucht","possessed":"Besessen",
 "silver_burn":"Silberbrand","bloodbound":"Blutgebunden","grave_rot":"Grabfäule","lunar_rage":"Mondraserei","blessed":"Gesegnet",
 "ethereal":"Ätherisch","dread_aura":"Aura des Schreckens","veilwalk":"Schleiertritt","sanctified":"Geweiht",
 "blood_frenzy":"Blutrausch","mirror_ward":"Spiegelsiegel"}
for x in load("status_effects"):
    id=x["id"];put(x["name"],sts[id])
    desc=[]
    for k,v in x["mods"].items():desc.append(f"{stat_names.get(k,k)} {v:+g}" if k=="ap" else f"{stat_names.get(k,k)} {v:+.0%}")
    if x["dot"]:desc.append(f"Je Zug {x['dot']:.1%} maximale LP als {types.get(x.get('damage_type'),'anhaltender')}schaden")
    if x["hot"]:desc.append(f"Je Zug Wiederherstellung von {x['hot']:.1%} maximalen LP")
    for flag,txt in {"stun":"Der nächste Zug fällt aus (Kontrollschutz verhindert Dauerketten).","silence":"Nur Grundaktion und Warten sind möglich.","disarm":"Ballistische und silberne Angriffe sind blockiert.","immunity":"Immun gegen negative Statuseffekte.","shield":"Kennzeichnet einen Schild.","counter":"Chance auf Gegenangriff.","invulnerability":"Zeitweilig immun gegen Schaden."}.items():
        if x.get(flag):desc.append(txt)
    if x.get("reflect"):desc.append(f"Reflektiert {x['reflect']:.0%} erlittenen direkten Schaden (begrenzt).")
    if x.get("stack",1)>1:desc.append(f"Maximal {x['stack']} Stapel")
    put(x["description"],sts[id]+": "+("; ".join(desc) if desc else "Besondere Zustandswirkung"))

ability_names={
 "executioner":["Silbernes Urteil","Spaltendes Brandmal","Unerbittliche Absicht","Eisernes Urteil","Strahlende Klausel","Aschenspalter","Unfehlbarer Spruch","Zweifaches Schicksal","Letztes Siegel","Letzte Schwelle","Eiserner Spruch","Verdammnis der Gezeichneten","Nächtliche Überzeugung","Ende des Kelchs","Letzte Tür","Letzter Richter"],
 "guardian":["Steinernes Gelöbnis","Schutzschlag","Standhafte Wacht","Eiserner Heiligenschein","Ritus der Zuflucht","Echo des Steins","Behütetes Herz","Laternenwacht","Spiegelbastion","Tadel des Schattens","Obsidianwall","Anspruch des Wächters","Schwellenmauer","Zitadelle der Morgenröte","Gelöbnis jenseits des Todes","Ewiger Wächter"],
 "occultist":["Geflüsterte Fessel","Funke der Finsternis","Verbotene Einsicht","Bindendes Wort","Blasse Weissagung","Hexenstunde","Tinte des Jenseits","Astralfessel","Schwellengeometrie","Umstrittene Wirklichkeit","Arkane Gedächtniskunst","Grausame Entsprechung","Schrift der Leere","Rätsel der neun Türen","Pakt der Stille","Architekt des Paradoxons"],
 "exorcist":["Blasse Glocke","Salz der Morgenröte","Gebrochener Fluch","Stiller Segen","Heiliger Stoß","Siegel des Exorzisten","Silberhymne","Leuchtende Rast","Zerreißen der Fesseln","Heiligtumsglocke","Hüter des Ritus","Entlarvung der Leere","Wiederherstellender Psalm","Letzte Absolution","Erneuerte letzte Riten","Weihrauch und Eisen"],
 "reaper":["Sichelschwung","Verlöschende Klinge","Blasse Präzision","Ernteschritt","Getrenntes Leuchten","Fallende Sichel","Seelensammler","Wankender Schleier","Zehnt des Zwielichts","Grinsen des Schnitters","Beschleunigte Ernte","Ernte der Verlassenen","Mitternachtssichel","Seelenernte","Bruch des letzten Lichts","Ernter der Echos"],
 "bloodmancer":["Purpurner Durst","Blutdorn","Vitae-Reserve","Ader des Morgens","Roter Bund","Scharlachregen","Scharlacherinnerung","Blutlinienpuls","Verfluchtes Blut","Purpurner Spiegel","Eiserne Adern","Mahl der Echos","Scharlachkreis","Herz des Bundes","Blut der Finsternis","Endloser Kelch"],
 "hexbinder":["Entweihtes Mal","Siegel der Fäulnis","Verkrümmte Zunge","Grabfaden","Bruch des Hexenglases","Dornenkapelle","Siegelleser","Trügerischer Segen","Schwarzer Knoten","Aschenfluch","Dornensiegel","Entfesselter Fluch","Schwarzer Hain","Trauerglocke","Fluch der vier Schatten","Grenzenloses Siegel"],
 "warden":["Elfenbeinsiegel","Siegelsteinpuls","Stille Befestigung","Glasheiligtum","Violette Bastion","Gemeinsames Siegel","Meister der Schutzzeichen","Hallende Abwehr","Spiegel der Stille","Torwachtgelöbnis","Siegelsteinkern","Gegenklang","Prismenbund","Göttliches Heiligtum","Geschlossenes Schleiertor","Hüter des Siegels"],
 "revenant":["Grabgeborener Schlag","Moorpuls","Grabgeborene Widerstandskraft","Ruhelose Wut","Atem des Zurückgekehrten","Erde darunter","Knochen der Nacht","Wiederkehrendes Echo","Brachland-Wiedergeburt","Grabwindsog","Zweites Versprechen","Klaue der Erinnerten","Kryptenflut","Asche zur Morgenröte","Der Unbegrabene","Unvollendeter Übergang"],
 "nightstalker":["Mitternachtsüberfall","Mondlichtblitz","Leiser Schritt","Ätherischer Schritt","Blendwerk der Motte","Mondjagd","Schatten der Schlafenden","Entschwindende Sichel","Mondraserei","Hinter dem Schleier","Jagd der Nacht","Zwei Schimmer","Dämmerungswalzer","Verdunkelungsimpuls","Letztes Verschwinden","Nächtlicher Instinkt"],
 "channeler":["Seelenlaterne","Heilendes Echo","Beruhigende Gegenwart","Violette Erneuerung","Geisterklang","Geteilter Atem","Hüter der Flamme","Leuchtfeuer der Entschlossenheit","Englisches Eingreifen","Leuchtende Kaskade","Sanfter Übergang","Zuflucht der Glut","Gebet der Klarheit","Chor jenseits des Schleiers","Erinnerte Morgenröte","Anker des Lebens"],
 "harbinger":["Aschenomen","Aura des Schreckens","Echo des Unheilsboten","Chor der Glut","Herrschaft des Höllenfeuers","Spektralketten","Roter Himmel","Fallendes Omen","Schattenmanifestation","Kathedrale des Rauchs","Herold des Ruins","Unheiliger Pakt","Mitternachtsfeuersturm","Horizont des Schreckens","Purpurne Finsternis","Stimme des Endes"],
 "":["Wille des Wanderers","Schimmer der Hoffnung","Mal des Fremden","Spiegelsigil","Umarmung des Unbekannten","Konvergenz","Memento Mori","Schlussstein des Schleiers"],
}
ability_names["channeler"][8]="Engelhaftes Eingreifen"
def pct(v):return f"{v:.0%}".replace(".",",")
def effect(e):
    op=e["op"];to=" (selbst)" if e.get("to")=="self" else ""
    if op=="damage":
        x=f"{types[e['type']]}schaden ×{e['power']:g}".replace(".",",")
        extras=[]
        for key,lab in [("pierce","Verteidigung ignoriert"),("crit_bonus","zusätzliche Krit.-Chance"),("execute","Bonus unter 30% Ziel-LP"),("hurt_bonus","Bonus durch fehlende eigene LP"),("lifesteal","Schaden als eigene LP")]:
            if key in e:extras.append(f"{pct(e[key])} {lab}")
        if e.get("status_bonus"):extras.append(f"+{pct(e['status_bonus']['power'])} bei {sts[e['status_bonus']['status']]}")
        return x+(" ("+", ".join(extras)+")" if extras else "")+to
    if op=="status":return f"{sts[e['status']]} für {e['duration']} Züge ({pct(e.get('chance',1))} Grundchance)"+to
    if op in ("heal","shield","revive","survive","round_heal","opening_shield"):
        words={"heal":"Heilt","shield":"Schild von","revive":"Belebt wieder mit","survive":"Überlebt einen tödlichen Treffer mit","round_heal":"Heilt je Zug","opening_shield":"Startet mit Schild von"}
        return f"{words[op]} {pct(e['power'])} max. LP"+to
    if op=="passive_mod":return f"{e['power']:+.0%} {stat_names[e['stat']]}"
    if op=="passive_type":return f"+{pct(e['power'])} {types[e['type']]}schaden"
    if op in ("counter","passive_reflect","team_attack"):return f"{pct(e['power'])} "+{"counter":"Konterchance","passive_reflect":"Schadensreflexion","team_attack":"Teamangriffsbonus"}[op]
    return {"cleanse":"Entfernt negative Effekte","dispel":"Entfernt positive Effekte","ap":"Gewährt Aktionspunkte","drain_ap":"Entzieht Aktionspunkte","kill_ap":"Aktionspunkte bei Besiegen eines Gegners"}.get(op,op)+f" ×{e['power']:g}"+to
indices={k:0 for k in ability_names}
for a in load("abilities"):
    cl=(a["classes"] or [""])[0];name=ability_names[cl][indices[cl]];indices[cl]+=1
    put(a["name"],name);put(a["description"],name+": "+"; ".join(effect(e) for e in a["effects"])+".")
assert sum(indices.values())==200 and all(indices[k]==len(v) for k,v in ability_names.items())
for en,de in {
 "Hunters":"Jäger","Vampires":"Vampire","Undead":"Untote","Werewolves":"Werwölfe","Demons":"Dämonen","Angels":"Engel","Killers":"Killer","Spirits":"Geister",
 "human":"Mensch","vampire":"Vampir","undead":"Untoter","werewolf":"Werwolf","demon":"Dämon","angel":"Engel","spirit":"Geist",
 "Vigilant":"Wachsamer","Sealkeeper":"Siegelträger","Wayfarer":"Wanderer","Courtborn":"Hofgeborener","Feral":"Wilder Vampir","Dayveil":"Tagesschleier",
 "Zombie":"Zombie","Ghoul":"Ghul","Returner":"Zurückgekehrter","Remembered":"Erinnerter","Moonbound":"Mondgebundener","Silverfang":"Silberfang","Duskkin":"Dämmerkind",
 "Cinderborn":"Aschengeborener","Contractor":"Paktträger","Abyssal":"Abgrundgeborener","Radiant":"Strahlender","Fallen":"Gefallener","Watcher":"Beobachter",
 "Masked":"Maskierter","Phantom":"Phantom","Obsessed":"Besessener","Poltergeist":"Poltergeist","Restless Soul":"Ruhelose Seele","Shadow":"Schatten",
 "Apparition":"Erscheinung","Cursed Spirit":"Verfluchter Geist",
 "human disguise":"Menschliche Tarnform","hybrid lupine form":"Werwolf-Hybridform","fully transformed wolf-like humanoid":"Vollständig verwandelte Wolfsform",
 "elegant humanoid":"Elegante humanoide Erscheinung","near-human with exposed fangs":"Menschenähnlich mit sichtbaren Fangzähnen","monstrous humanoid":"Monströse humanoide Gestalt","predatory nocturnal form":"Nächtliche Raubgestalt","near-human":"Menschenähnlich",
 "reanimated humanoid":"Wiederbelebter Humanoider","gaunt humanoid":"Hager Humanoider","grave-adapted creature":"Grabadaptierte Kreatur","restored humanlike form":"Wiederhergestellte menschliche Gestalt","intelligent undead humanoid":"Intelligenter untoter Humanoider",
 "horned humanoid":"Gehörnter Humanoider","ember-lit otherworldly manifestation":"Glutbeleuchtete jenseitige Manifestation","humanlike guise":"Menschenähnliche Tarnform","shadow-bound humanoid":"Schattengebundener Humanoider","otherworldly horned manifestation":"Jenseitige gehörnte Manifestation",
 "winged celestial humanoid":"Geflügelter himmlischer Humanoider","concealed celestial form":"Verborgene himmlische Gestalt","winged fallen celestial":"Geflügelter Gefallener","weathered humanlike guise":"Verwitterte menschenähnliche Tarnform","luminous celestial manifestation":"Leuchtende himmlische Manifestation",
 "human in mysterious mask":"Mensch mit geheimnisvoller Maske","unassuming human":"Unauffälliger Mensch","semi-materialized humanoid":"Teilmaterialisierter Humanoider","floating silhouette":"Schwebende Silhouette","translucent humanlike form":"Durchscheinende menschenähnliche Gestalt","dark spectral silhouette":"Dunkle spektrale Silhouette","semi-materialized humanlike form":"Teilmaterialisierte menschenähnliche Gestalt","spectral humanoid":"Spektraler Humanoider","luminous silhouette":"Leuchtende Silhouette",
 "altruistic":"Altruistisch","principled":"Prinzipientreu","pragmatic neutral":"Pragmatisch-neutral","morally ambivalent":"Moralisch ambivalent","self-interested":"Eigennützig","antagonistic":"Antagonistisch",
 "Damage dealer":"Schadensausteiler","Frontline defender":"Frontverteidiger","Disruptor":"Störer","Purifier":"Reiniger","Finisher":"Vollstrecker","Siphoner":"Lebensentzieher","Wardkeeper":"Siegelwächter","Survivor":"Überlebender","Ambusher":"Hinterhalt-Spezialist","Restorer":"Heiler","Catastrophe":"Katastrophenbote",
 "Guarded Hunt":"Behütete Jagd","Shared Sanctuary":"Gemeinsames Heiligtum","Harvested Curse":"Geernteter Fluch","Crimson Echo":"Purpurnes Echo","Nightfall Order":"Orden des Einbruchs der Nacht","Many Paths":"Viele Wege","Contrary Heaven":"Zwiespältiger Himmel","Blood Chorus":"Blutchor","Lunar Pack":"Mondrudel","Divine Chorus":"Göttlicher Chor","Ghostly Conclave":"Geisterkonklave","Watchful Circle":"Wachsamer Zirkel",
 "Guardian/Warden + Executioner/Reaper: defenders gain 4% defense, attackers 5% attack.":"Beschützer/Siegelwächter + Vollstrecker/Seelenschnitter: Verteidiger erhalten 4% Verteidigung, Angreifer 5% Angriff.",
 "Channeler/Exorcist + Warden: all gain 4% defense.":"Seelenkanalisierer/Exorzist + Siegelwächter: Alle erhalten 4% Verteidigung.",
 "Hexbinder/Occultist + Reaper/Executioner: 12% additional damage on a curse laid by their partner.":"Fluchweber/Okkultist + Seelenschnitter/Vollstrecker: 12% mehr Schaden gegen ein vom Partner verfluchtes Ziel.",
 "Bloodmancer + Revenant: 10% additional damage when a partner marked the target with bleeding or bloodbinding.":"Blutmagier + Wiedergänger: 10% mehr Schaden bei vom Partner verursachter Blutung oder Blutbindung am Ziel.",
 "Nightstalker + Harbinger: 5% initiative to the party.":"Nachtpirscher + Unheilsbote: 5% Initiative für das Team.",
 "Four distinct classes: all gain 3% initiative.":"Vier verschiedene Klassen: Alle erhalten 3% Initiative.",
 "Angel and Demon: all gain 3% status resistance and 3 percentage points of status accuracy.":"Engel und Dämon: Alle erhalten 3% Statusresistenz und 3 Prozentpunkte Statustrefferchance.",
 "Two Vampires: they recover 8% more HP from healing and lifesteal.":"Zwei Vampire: Sie erhalten 8% mehr LP durch Heilung und Lebensentzug.",
 "Two Werewolves: they gain 1.5% initiative.":"Zwei Werwölfe: Sie erhalten 1,5% Initiative.",
 "Two Angels: they receive 5% greater healing.":"Zwei Engel: Sie erhalten 5% mehr Heilung.",
 "Two Spirits: they gain 3 percentage points of status accuracy.":"Zwei Geister: Sie erhalten 3 Prozentpunkte Statustrefferchance.",
 "Two Hunters: coordinated focus grants them 4% attack.":"Zwei Jäger: Taktische Koordination gewährt ihnen 4% Angriff.",
 "Manifest Force":"Kraftmanifestation","Veil Fracture":"Schleierbruch",
 "species":"Spezies","subtype":"Unterart","form":"Erscheinungsform","actual_age":"Tatsächliches Alter","moral_alignment":"Moralische Ausrichtung","supernatural_traits":"Übernatürliche Merkmale","occult_marks":"Okkulte Zeichen","horns":"Hörner","wings":"Flügel","fangs":"Fangzähne","spectral_presence":"Spektrale Präsenz",
 "none":"Keine",
}.items():put(en,de)
# IDs are also accepted by controls showing fallback textual labels.
for profile in load("species").values():
    for sub in profile["subtypes"]:
        put(sub["id"],T.get(sub["name"],sub["name"]))
for cl in cs:put(cl["id"],T[cl["name"]])
# Module-specific appearance traits and the exact combinations displayed
# in German dossiers. Proper names of places and people are not translated.
traits="""abstract amulet|Abstraktes Amulett
abstract infernal sigils|Abstrakte infernale Siegel
aged locket|Gealtertes Medaillon
aged wool coat|Alter Wollmantel
alert predatory senses|Wachsame Raubtiersinne
alert predatory senses and hidden lunar affinity|Wachsame Raubtiersinne und verborgene Mondaffinität
altruistic|Altruistisch
amber flame|Bernsteinfarbene Flamme
amber glow|Bernsteinfarbenes Leuchten
antagonistic|Antagonistisch
antique brooch|Antike Brosche
ashen brown skin|Aschbraune Haut
ashen desaturated skin|Aschfahle Haut
black vapor with faint glimmering eyes|Schwarzer Dunst mit schwach glimmenden Augen
blank porcelain mask|Ausdruckslose Porzellanmaske
bright grey|Helles Grau
broad luminous white wings|Breite leuchtend weiße Flügel
broken luminous sigil|Gebrochenes leuchtendes Siegel
calculating|Berechnend
charcoal coat with luminous embroidery|Anthrazitmantel mit leuchtender Stickerei
clay-like pallor|Tonartige Blässe
clouded grey|Trübes Grau
coal-dark skin with ember highlights|Kohledunkle Haut mit Glutreflexen
cold, motionless breath|Kalter, regloser Atem
concealed fangs|Verborgene Fangzähne
concealed horns|Verborgene Hörner
concealed luminous wings|Verborgene leuchtende Flügel
concealed wings|Verborgene Flügel
conflicted|Innerlich zerrissen
cool natural complexion|Kühler natürlicher Teint
cool pale complexion|Kühler blasser Teint
curious|Neugierig
curling black vapor|Sich kräuselnder schwarzer Dunst
dark anonymous city clothes|Dunkle unauffällige Stadtkleidung
dark contemporary ceremonial attire|Dunkle moderne Zeremonialkleidung
dark formal attire|Dunkle festliche Kleidung
dark high-collared evening attire|Dunkle Abendkleidung mit hohem Kragen
dark modern clothes|Dunkle moderne Kleidung
dark opalescent wings|Dunkle opalisierende Flügel
deep bronze complexion|Tiefbronzefarbener Teint
deep ruby irises|Tief rubinrote Iris
defiant|Trotzig
delicate visible fangs|Feine sichtbare Fangzähne
dim silver glow|Schwaches silbernes Leuchten
dim white|Mattes Weiß
drab long coat|Schlichter langer Mantel
dusty layered clothing|Staubige mehrlagige Kleidung
earth-grey skin|Erdegraue Haut
elegant black layered robes|Elegante schwarze mehrlagige Roben
elegant midnight coat|Eleganter mitternachtsfarbener Mantel
ember-red|Glutrot
enigmatic|Rätselhaft
escape an ancient obligation|Einer uralten Verpflichtung entkommen
expressionless rounded face|Ausdrucksloses rundliches Gesicht
faded symbolic tattoo|Verblasste symbolische Tätowierung
faded translucent period coat|Verblasster durchscheinender historischer Mantel
faint alabaster complexion|Schwach alabasterfarbener Teint
faint ash sigils on knuckles|Blasse Aschesiegel auf den Fingerknöcheln
faint binding glyphs|Schwache Bindungsglyphen
faint circular glyphs|Schwache kreisförmige Glyphen
faint heat shimmer and unnatural voice|Schwaches Hitzeflimmern und unnatürliche Stimme
faint pale script|Schwach blasse Schrift
faintly luminous human complexion|Schwach leuchtender menschlicher Teint
fiercely loyal|Unerschütterlich loyal
flickering translucent outline|Flackernder durchscheinender Umriss
floating spectral robes|Schwebende spektrale Roben
formal charcoal attire|Festliche anthrazitfarbene Kleidung
fragmented floating silhouette|Fragmentierte schwebende Silhouette
fully lupine head and long muzzle|Vollständig wolfsartiger Kopf mit langer Schnauze
gaunt|Ausgemergelt
gentle pale haze|Sanfter blasser Dunst
ghostly translucent silhouette|Geisterhafte durchscheinende Silhouette
grey|Grau
guarded|Verschlossen
half-face fabric mask|Halbgesichts-Stoffmaske
heavy travel jacket and natural fiber layers|Schwere Reisejacke und Naturfaserschichten
hidden horns|Versteckte Hörner
human complexion with patches of grey fur|Menschlicher Teint mit grauen Fellpartien
human-wolf hybrid face with pronounced muzzle|Mensch-Wolf-Hybridgesicht mit ausgeprägter Schnauze
ink-like vow sigils|Tintenartige Gelöbnissiegel
introverted and observant|Introvertiert und aufmerksam
lean muscular|Schlank und muskulös
long charcoal overcoat|Langer anthrazitfarbener Übermantel
long protective overcoat|Langer schützender Übermantel
luminous amber|Leuchtender Bernstein
luminous ectoplasmic haze|Leuchtender ektoplasmatischer Dunst
luminous halo-like outline|Leuchtender heiligenscheinartiger Umriss
lunar aura and canine instincts|Mondaura und hundeartige Instinkte
melancholy|Melancholisch
modern ivory coat with silver trim|Moderner elfenbeinfarbener Mantel mit Silberbesatz
morally ambivalent|Moralisch ambivalent
natural complexion with cool undertone|Natürlicher Teint mit kühlem Unterton
natural human complexion|Natürlicher menschlicher Teint
natural lupine mane|Natürliche Wolfsmähne
natural skin|Natürliche Haut
nocturnal aura|Nächtliche Aura
obsidian-dark skin|Obsidiandunkle Haut
old-fashioned mourning clothes|Altmodische Trauerkleidung
opaque white|Undurchsichtiges Weiß
ornate charred mantle|Verzierter verkohlter Mantel
ornate wool robe|Verzierte Wollrobe
pale gold|Blasses Gold
pale human skin|Blasse menschliche Haut
pale lavender|Blasser Lavendelton
pale luminous complexion|Blasser leuchtender Teint
partial immateriality|Teilweise Körperlosigkeit
partially visible translucent wings|Teilweise sichtbare durchscheinende Flügel
personal protective charm|Persönlicher Schutzanhänger
plain ring|Schlichter Ring
plain wool coat|Schlichter Wollmantel
plain wool jacket with occult charms|Schlichte Wolljacke mit okkulten Anhängern
powerful athletic|Kräftig und athletisch
pragmatic neutral|Pragmatisch-neutral
preserve hidden traditions|Verborgene Traditionen bewahren
principled|Prinzipientreu
prominent canine fangs|Ausgeprägte hundeartige Fangzähne
prominent elongated fangs|Ausgeprägte verlängerte Fangzähne
protect a chosen family|Eine Wahlfamilie beschützen
protect a fragile sanctuary|Ein gefährdetes Heiligtum schützen
pursue personal redemption|Persönliche Erlösung suchen
quiet celestial resonance|Stille himmlische Resonanz
quiet grave-bound aura|Stille grabgebundene Aura
quietly compassionate|Still mitfühlend
reclaim a lost memory|Eine verlorene Erinnerung zurückgewinnen
refined modern streetwear|Gepflegte moderne Straßenkleidung
resolute|Entschlossen
resolve a past promise|Ein altes Versprechen einlösen
restless|Ruhelos
restore the balance between realms|Das Gleichgewicht zwischen den Reichen wiederherstellen
rough dark wool clothes|Raue dunkle Wollkleidung
russet fur|Rotbraunes Fell
sardonic|Sardonisch
self-interested|Eigennützig
semi-materialized modern clothes|Teilmaterialisierte moderne Kleidung
shadow-like outline|Schattenartiger Umriss
shadowed aura of alien geometry|Schattenaura mit fremdartiger Geometrie
silver feathered wings|Silberne gefiederte Flügel
silver glow|Silbernes Leuchten
silver pendant|Silberanhänger
silver-grey fur|Silbergraues Fell
silvery blue|Silberblau
simple city jacket|Schlichte Stadtjacke
sinewy athletic|Sehnig-athletisch
sinewy compact|Sehnig und kompakt
small angular horns|Kleine kantige Hörner
small fangs|Kleine Fangzähne
small swept-back horns|Kleine nach hinten geschwungene Hörner
smoke-black curved horns|Rauchschwarze gebogene Hörner
spectral aura|Spektrale Aura
spiraling obsidian horns|Spiralförmige Obsidianhörner
subdued grey formal robes|Dezente graue Zeremonialroben
subtle burial glyphs|Dezente Bestattungsglyphen
subtle sharp fangs|Dezente spitze Fangzähne
sunset gold|Sonnenuntergangsgold
survive without sacrificing freedom|Überleben, ohne die Freiheit preiszugeben
swirling translucent bands|Wirbelnde durchscheinende Bänder
tattered long coat|Zerschlissener langer Mantel
thick charcoal fur|Dichtes anthrazitfarbenes Fell
thin|Dünn
translucent pale blue|Durchscheinendes blasses Blau
transparent smoky grey|Transparentes Rauchgrau
umber fur|Umbrabraunes Fell
uncanny presence|Unheimliche Präsenz
uncover the truth about a forgotten night|Die Wahrheit einer vergessenen Nacht enthüllen
unearthly poise and unnatural stillness|Überirdische Haltung und unnatürliche Ruhe
uneven pointed teeth|Unregelmäßige spitze Zähne
unravel the mystery of a cursed relic|Das Geheimnis eines verfluchten Relikts enträtseln
violet spectral ribbons|Violette spektrale Bänder
violet-grey skin|Violettgraue Haut
warm brown complexion|Warmer brauner Teint
warm copper skin|Warme kupferfarbene Haut
warm human complexion with luminous undertone|Warmer menschlicher Teint mit leuchtendem Unterton
warm russet complexion|Warmer rotbrauner Teint
weathered ash-grey feathered wings|Verwitterte aschgraue gefiederte Flügel
weathered coat and durable layered clothes|Verwitterter Mantel und strapazierfähige mehrlagige Kleidung
weathered dark streetwear|Verwitterte dunkle Straßenkleidung
weathered features with faint cracks|Verwitterte Gesichtszüge mit feinen Rissen
weathered grey coat|Verwitterter grauer Mantel
weathered stage mask|Verwitterte Bühnenmaske
worn satchel|Abgenutzte Umhängetasche
body build|Körperbau
eye shape|Augenform
eye color|Augenfarbe
hair color|Haarfarbe
hair length|Haarlänge
hair texture|Haarstruktur
facial hair|Bart
hairstyle|Frisur
eyebrows|Augenbrauen
freckles|Sommersprossen
scar|Narbe
tattoo|Tätowierung
piercing|Piercing
clothes|Kleidung
accessory|Accessoire
actual age|Tatsächliches Alter
moral alignment|Moralische Ausrichtung
supernatural traits|Übernatürliche Merkmale
occult marks|Okkulte Zeichen
spectral presence|Spektrale Präsenz
Manifestation|Erscheinungsform"""
for line in traits.splitlines():
    en,de=line.split("|",1);put(en,de)
sub_desc={
 "vigilant":"Ein aufmerksamer Ermittler, der Anzeichen von Rissen im Schleier erkennen kann.",
 "sealkeeper":"Ein unabhängiger Hüter uralter Schutzsiegel.",
 "wanderer":"Ein Reisender, der gewöhnliche Menschen schützt und verfluchte Orte erforscht.",
 "courtborn":"Ein uraltes oder neu aufgenommenes Mitglied der nächtlichen Höfe.",
 "feral":"Ein Vampir mit ausgeprägt nächtlichen Merkmalen.",
 "dayveil":"Ein Vampir, der sich unter die gewöhnliche Gesellschaft mischt.",
 "zombie":"Ein zurückgekehrter Sterblicher mit unvollständig wiederhergestellten Erinnerungen und Körper.",
 "ghoul":"Ein Wesen, das an die stillen Tiefen unter Friedhöfen angepasst ist.",
 "returner":"Eine wortgewandte Seele, die durch einen geheimnisvollen Ritus in ihren Körper zurückkehrte.",
 "remembered":"Ein klar denkender Wiedergänger, der an einer längst vergessenen Identität festhält.",
 "moonbound":"Ein ruheloser Gestaltwandler, dessen Weg dem Mondzyklus folgt.",
 "silverfang":"Ein eindrucksvoller Rudelwanderer mit ausgeprägten Wolfsinstinkten.",
 "duskkin":"Ein Gestaltwandler, der sich in unauffälliger Menschengestalt wohler fühlt.",
 "cinderborn":"Ein Verbannter aus dem Reich der Glut.",
 "contractor":"Ein berechnender Reisender, der die unsichtbaren Gesetze der Versprechen erforscht.",
 "abyssal":"Ein Wesen aus einem Ort jenseits gewöhnlichen Lichts.",
 "radiant":"Ein Bote kalter, leuchtender Ordnung.",
 "fallen":"Ein Engel, der eine himmlische Anordnung aus persönlicher Überzeugung aufgab.",
 "watcher":"Ein stiller Beobachter der Prüfungen zwischen den Reichen.",
 "masked":"Ein fiktiver maskierter Antagonist der verborgenen Welt.",
 "phantom":"Eine geheimnisvolle fiktive Gestalt mit beunruhigendem Ruf.",
 "obsessed":"Ein innerlich zerrissener Mensch, den eine private Obsession in den Schleier führte.",
 "poltergeist":"Ein unruhiger Geist, der den umliegenden Raum verzerrt.",
 "restless":"Eine Seele auf der Suche nach einer verlorenen Erinnerung.",
 "shadow":"Ein Geist, dem man an lichtlosen Orten begegnet.",
 "apparition":"Eine wiederkehrende Vision, die an einen vergessenen Ort gebunden ist.",
 "cursed":"Ein Geist, den ein uraltes gebrochenes Versprechen bindet.",
}
for profile in load("species").values():
    for sub in profile["subtypes"]:
        en=sub["traits"];de=sub_desc[sub["id"]];put(en,de)
        for form in sub["forms"]:
            choices={**profile.get("appearance",{}),**sub.get("appearance",{}),**profile.get("form_overrides",{}).get(form["value"],{})}
            for opt in choices.get("supernatural_traits",[]):
                value=opt["value"]
                put(en+" "+value,de+" "+T.get(value,value))
out=ROOT/"modules/modern-horror/locales/de.characters.json"
out.write_text(json.dumps(T,ensure_ascii=False,indent=2)+"\n")
print(len(T),"German display translations")
