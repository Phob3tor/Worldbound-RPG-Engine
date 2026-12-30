"""Additional German character, culture and appearance display strings."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"modules/arena-of-empires/content"
out=P.parent/"locales/de.characters.json"
T=json.loads(out.read_text()) if out.exists() else {}
def load(k):return json.loads((P/(k+".json")).read_text())
def put(en,de):T[en]=de
class_de=[
 ("Schwerer Nahkämpfer","Schwerer Frontspezialist mit starker Deckung und anhaltendem Angriffsdruck.","Schwert im Hauptslot; breiter Schild; robuster Helm und Rüstung"),
 ("Agiler Duellant","Ein wendiger Duellant mit schnellen Wertungsaktionen, Ausweichbewegungen und Kontern.","Gebogenes Schwert; kleiner Schild; leichte Rüstung"),
 ("Kontrolle und Distanz","Ein beweglicher Arena-Kontrolleur, der Raum schafft und gegnerische Aktionen stört.","Dreizack und kompatibles Netz; leichte Schutzkleidung"),
 ("Defensiver Nahkämpfer","Ein ausdauernder Nahwettkämpfer, der Druck aushält und das Team schützt.","Einhändiges Schwert; Schild; schützender eng anliegender Helm"),
 ("Speerspezialist","Ein disziplinierter Speerwettkämpfer, der Reichweite, Präzision und Schutz verbindet.","Speer; Rundschild; mittlere Schutzkleidung"),
 ("Doppelwaffen-Spezialist","Ein schneller offensiver Duellant mit koordinierten paarweisen Wertungsaktionen.","Zwei kompatible Einhandwaffen; mittlere oder leichte Schutzkleidung"),
 ("Tank und Konter","Ein gefasster defensiver Wettkämpfer mit gut getimten Antworten auf gegnerischen Druck.","Schild und Schwert; verstärkter Brustschutz"),
 ("Bogenschütze","Ein Distanzspezialist mit präzisen abstrakten Projektilangriffen.","Bogen; passender Armschutz; leichte Rüstung"),
 ("Schwere Offensive","Ein offensiver schwer gepanzerter Wettkämpfer, der defensive Haltungen herausfordert.","Schwere Arenaklinge; verstärkter Arm- und Körperschutz"),
 ("Anhaltender Schaden","Ein erfahrener Ausstellungskämpfer mit Ausdauer, stetigen Angriffen und großer Entschlossenheit.","Speer oder Schwert; robuster Armschutz und Rüstung"),
 ("Teamunterstützung","Ein Schulstratege, der Formationen, Motivation und Schwung koordiniert.","Schutzkleidung; unterstützende Ausrüstung mit Standartenmotiven"),
 ("Heilung und Stabilisierung","Ein Arenabetreuer, der Verbündete durch abstrakte Erholung unterstützt und stabilisiert.","Leichte Schutzkleidung; Versorgungstasche und praktische Accessoires"),
 ("Unbewaffnete Ausdauer","Ein athletischer Wettkämpfer mit unbewaffneten Wertungsaktionen und Widerstandskraft.","Handbandagen; leichte oder flexible Schutzkleidung"),
 ("Bewegliche Störung","Ein wendiger Arenateilnehmer, der den Wettkampfrhythmus durch Druck und Bewegung verändert.","Leichte Waffen und Schutzteile; flexibles Schuhwerk"),
]
for row,(role,desc,gear) in zip(load("classes"),class_de):
    put(row["role_label"],role);put(row["description"],desc);put(row["gear_recommendation"],gear)
    put(row["id"],row["name"])
for en,de in {
 "tank":"Tank","burst_damage":"Explosiver Schaden","damage":"Schadensausteiler","controller":"Kontrolleur","support":"Unterstützung","healer":"Heiler","hybrid":"Hybrid","debuffer":"Störer","sustained_damage":"Anhaltender Schaden",
 "Frontline defender":"Frontverteidiger","Precision fighter":"Präzisionskämpfer","Disruptor":"Störer","Damage dealer":"Schadensausteiler","Counter defender":"Konterverteidiger","Coordinator":"Koordinator","Finisher":"Vollstrecker",
 "Nation":"Nation","Nations":"Nationen","Discipline":"Disziplin","discipline":"Disziplin","human":"Mensch","arena athlete":"Arenasportler","Local school athlete":"Lokaler Schulsportler","Travelling school athlete":"Reisender Schulsportler","Cosmopolitan athlete":"Kosmopolitischer Sportler","local_school":"Lokale Schule","travelled_school":"Reisende Schule","cosmopolitan":"Kosmopolitisch",
 "headwear":"Kopfbedeckung","armor_style":"Rüstungsstil","armor style":"Rüstungsstil","ornament":"Schmuck","cultural_symbol":"Kulturelles Symbol","cultural symbol":"Kulturelles Symbol","facial_expression":"Gesichtsausdruck","facial expression":"Gesichtsausdruck","training_background":"Trainingshintergrund","training background":"Trainingshintergrund",
 "Arena Action":"Arena-Grundaktion","Visitor":"Besucher","School Contact":"Schulkontakt","Recognized":"Anerkannt","Honored Athlete":"Geehrter Sportler","Laurel Bearer":"Lorbeerträger","National Champion":"Nationaler Champion",
 "A trained adult competitor familiar with the arena circuit of the home region.":"Ein erwachsener trainierter Wettkämpfer, der den Arenarundkurs seiner Heimatregion kennt.",
 "An adult arena athlete who has travelled and trained with several different schools.":"Ein erwachsener Arenasportler, der gereist ist und in mehreren Schulen trainiert hat.",
 "An adult arena athlete from a culturally diverse trade community, with a personal identity shaped by several traditions.":"Ein erwachsener Arenasportler aus einer kulturell vielfältigen Handelsgemeinschaft, dessen Identität von mehreren Traditionen geprägt ist.",
 "very fair skin":"Sehr helle Haut","light skin":"Helle Haut","light olive skin":"Helle olivfarbene Haut","medium olive skin":"Mittlere olivfarbene Haut","warm tan skin":"Warme gebräunte Haut","medium brown skin":"Mittelbraune Haut","deep brown skin":"Dunkelbraune Haut","rich dark brown skin":"Tief dunkelbraune Haut",
 "black":"Schwarz","dark brown":"Dunkelbraun","chestnut brown":"Kastanienbraun","light brown":"Hellbraun","dark blond":"Dunkelblond","red brown":"Rotbraun","silver grey":"Silbergrau","brown":"Braun","hazel":"Haselnussbraun","grey":"Grau","green":"Grün","blue":"Blau",
 "straight":"Glatt","wavy":"Wellig","curly":"Lockig","tightly curled":"Eng gekräuselt","shaved":"Rasiert","cropped":"Kurz geschnitten","short":"Kurz","medium":"Mittellang","shoulder-length":"Schulterlang","long":"Lang",
 "short natural hair":"Kurzes natürliches Haar","tied-back curls":"Zurückgebundene Locken","low braid":"Tiefer Zopf","coiled bun":"Gewundener Dutt","bald":"Kahl",
 "clean shaven":"Glatt rasiert","short natural beard":"Kurzer natürlicher Bart","neatly trimmed full beard":"Gepflegter Vollbart","short moustache":"Kurzer Schnurrbart","small chin beard":"Kleiner Kinnbart",
 "short linen training tunic":"Kurze Leinen-Trainingstunika","belted wool garment":"Gegürtetes Wollgewand","padded cloth arena clothing":"Gepolsterte Arenakleidung aus Stoff",
 "bronze clasp":"Bronzespange","plain leather belt":"Schlichter Ledergürtel","small fabric cord":"Kleine Stoffschnur","none":"Keine",
 "small bronze hoop earrings":"Kleine bronzene Creolen","small faded decorative mark":"Kleine verblasste Ziermarkierung","small healed scar on brow":"Kleine verheilte Brauennarbe","faint healed cheek scar":"Schwache verheilte Wangennarbe",
 "disciplined":"Diszipliniert","quietly determined":"Ruhig entschlossen","competitive":"Wettbewerbsorientiert","patient":"Geduldig","generous":"Großzügig","wry":"Trocken-humorvoll","reflective":"Nachdenklich","pragmatic":"Pragmatisch","resolute":"Entschlossen","playful":"Verspielt","steadfast":"Standhaft","curious":"Neugierig","reserved":"Zurückhaltend","considerate":"Rücksichtsvoll",
 "simple linen headband":"Schlichtes Leinenstirnband","bronze arena helmet":"Bronzener Arenahelm","no headwear":"Keine Kopfbedeckung","padded textile arena guard":"Gepolsterter textiler Arenaschutz","bronze and leather arena protection":"Arenaschutz aus Bronze und Leder","light practical arena protection":"Leichter praktischer Arenaschutz",
 "plain bronze pendant":"Schlichter Bronzeanhänger","colored glass beads":"Farbige Glasperlen","simple arm bracelet":"Schlichter Armreif","simple geometric trim":"Schlichter geometrischer Besatz","plain cloth":"Schlichter Stoff","bronze rosette":"Bronzero­sette",
 "composed expression":"Gefasster Ausdruck","gentle smile":"Sanftes Lächeln","focused expression":"Konzentrierter Ausdruck","calm confident gaze":"Ruhiger selbstbewusster Blick","thoughtful expression":"Nachdenklicher Ausdruck","competitive grin":"Wettkampflustiges Grinsen",
 "voluntary arena athlete":"Freiwilliger Arenasportler","travelling exhibition competitor":"Reisender Ausstellungsteilnehmer","former caravan attendant":"Ehemaliger Karawanenbegleiter","veteran school trainee":"Erfahrener Schulschüler","former city athlete":"Ehemaliger Stadtsportler","artisan seeking a new livelihood":"Handwerker auf der Suche nach einem neuen Lebensunterhalt","traditional festival competitor":"Traditioneller Festwettkämpfer","experienced school mentor":"Erfahrener Schulmentor","newly recruited adult athlete":"Neu rekrutierter erwachsener Sportler",
 "earn a respected reputation":"Sich einen guten Ruf verdienen","support family and chosen companions":"Familie und Wahlgefährten unterstützen","prove disciplined teamwork":"Diszipliniertes Teamwork beweisen","master a demanding athletic discipline":"Eine anspruchsvolle sportliche Disziplin meistern","represent a home community":"Eine Heimatgemeinschaft vertreten","earn a comfortable independent livelihood":"Einen angenehmen unabhängigen Lebensunterhalt verdienen","win an honest tournament":"Ein ehrliches Turnier gewinnen","mentor younger adult competitors":"Jüngere erwachsene Wettkämpfer betreuen","travel between celebrated arena schools":"Zwischen gefeierten Arenaschulen reisen","build a new life through training":"Durch Training ein neues Leben aufbauen",
}.items():put(en,de)

# Ordered equivalents for every nation-specific costume, jewelry, headwear,
# hairstyle, motif, armor and place label from the corresponding JSON lists.
R={
 "romans":[
 ["Rom","Ostia","Capua","Pompeji","Ravenna","Ariminum","Neapolis","Mediolanum"],
 ["Ungefärbte Leinentunika mit karmesinrotem gewebtem Besatz","Kurze gegürtete Wolltunika und gefalteter Mantel","Sandfarbene Trainingstunika mit dunkelroter Einfassung"],
 ["Kurze zur Seite gekämmte Locken","Zurückgebundene dunkle Locken","Tiefer geflochtener Dutt","Gepflegt gescheiteltes kurz geschnittenes Haar","Lockere schulterlange Wellen"],
 ["Bronzefibel","Glasperlenkette","Schlichter Bronzering","Kleines Lorbeermedaillon"],
 ["Karmesinrotes Lorbeermuster","Bronzenes Adlermotiv","Geometrischer rot-weißer Besatz"],
 ["Schlichtes Leinen-Trainingstirnband","Bronzehelm mit Kamm","Keine Kopfbedeckung"],"Römisch inspirierter Arenaschutz aus Bronze und Leder mit schlichtem gewebtem Besatz"],
 "greeks":[
 ["Athen","Korinth","Sparta","Rhodos","Thessaloniki","Ephesos","Smyrna","Pergamon","Delos"],
 ["Leichter Leinenchiton mit schlichtem Gürtel","Warme elfenbeinfarbene kurze Tunika mit blauem Mäanderbesatz","Wollenes Himation über Arenakleidung"],
 ["Zurückgebundenes lockiges Haar","Kurze strukturierte Locken","Tiefer gewundener Zopf","Gepflegt gekämmte Wellen","Schulterlange geraffte Wellen"],
 ["Kleine Olivenkranznadel","Gehämmerter Bronzearmreif","Schlichter Glasanhänger","Gravierte Bronzespange"],
 ["Olivenblattbordüre","Blauer Mäanderbesatz","Elfenbeinfarbene geometrische Stickerei"],
 ["Schlichtes Stoffband","Gerundeter bronzener Arenakopfschutz","Keine Kopfbedeckung"],"Bronze- und leineninspirierter Athletenschutz mit griechischem geometrischem Ornament"],
 "germanic_tribes":[
 ["Rheinischer Marktort","Elbtal","Weserübergang","Dorf an der Donaugrenze","Küstensiedlung an der Nordsee","Thüringische Waldsiedlung","Oberrheinische Hügel","Emstal"],
 ["Gewebte Wolltunika mit blaugrauem Besatz","Schlichter Wollmantel mit Bronzebrosche","Ungefärbte Hose und gegürtetes Woll-Trainingsgewand"],
 ["Schulterlanges gerafftes Haar","Seitlich gebundener praktischer Zopf","Kurzer natürlicher Schnitt","Tiefer geflochtener Zopf","Locker gebundene Wellen"],
 ["Bronzene Spiralbrosche","Bernsteinperlenkette","Schlichter Bronzearmreif","Schlichte Eisenspange"],
 ["Gewebte Eichenblattbordüre","Bernsteinperlenmotiv","Blaugraues gewebtes geometrisches Band"],
 ["Wollstirnband","Schlichte gepolsterte Stoffkappe","Keine Kopfbedeckung"],"Schutzkleidung aus Wolle und Leder mit Bronzebeschlägen"],
 "gauls":[
 ["Lugdunum","Bibracte","Arelate","Nemausus","Massalia","Avaricum","Rhônetal","Seinetal","Atlantischer Marktort"],
 ["Karierte Wolltunika mit Ledergürtel","Gefärbter gewebter Mantel und praktische Leinenschicht","Rostrotes gegürtetes Gewand mit Bronzespange"],
 ["Kurzer welliger Schnitt","Im Nacken gebundenes langes Haar","Schlichter geflochtener Zopf","Schulterlange Locken","Tiefer geflochtener Dutt"],
 ["Bronzetorc","Emailleeingelegte Brosche","Gehämmerter Armreif","Kleiner Spiralanhänger"],
 ["Spiralförmiges Emailleornament","Gewebtes Karo in Ocker und Grün","Fließendes Bronzeknotenmotiv"],
 ["Wollstoffband","Schlichter bronzener Arenahelm","Keine Kopfbedeckung"],"Arenaschutz aus Leder und Bronze mit dekorativen gebogenen Metallbeschlägen"],
 "thracians":[
 ["Philippopolis","Serdica","Odessos","Mesambria","Balkan-Bergdorf","Strymontal","Hebros-Flusstal","Schwarzmeerküste"],
 ["Gewebte Tunika mit roter ornamentaler Einfassung","Gegürtetes Leinen- und Wollgewand mit gemustertem Mantel","Kurze mehrlagige Arenakleidung mit Bronzespange"],
 ["Schulterlanges gebundenes welliges Haar","Kurze Locken","Tiefer geflochtener Knoten","Gepflegt geraffter Zopf","Kurze natürliche Wellen"],
 ["Pferdeförmige Bronzenadel","Gravierter Silberarmreif","Kleiner runder Rosettenanhänger","Farbige Glasperlen"],
 ["Silbernes Pferdemotiv","Tiefrote geometrische Fransen","Kleine Bronzero­sette"],
 ["Gewebtes Stirnband","Bronzener Arenaschutzhelm mit Kamm","Keine Kopfbedeckung"],"Bronze- und gepolsterter Textil-Arenaschutz mit geometrischer Verzierung"],
 "numidians":[
 ["Cirta","Hippo Regius","Theveste","Thugga","Bagradastal","Atlas-Vorgebirge","Mittelmeerhafen","Karawanensiedlung im Landesinneren"],
 ["Leichte Leinentunika mit indigoblauer gewebter Schärpe","Sandfarbenes gegürtetes Trainingsgewand und drapierter Wollmantel","Ockerfarbener Umhang über kurzer Schutztunika"],
 ["Eng geschnittene Locken","Kurzes natürlich strukturiertes Haar","Zurückgebundene Locken","Gepflegt geraffte Zöpfe","Tiefer gewundener Dutt"],
 ["Bronzene Rosettenspange","Indigofarbene Glasperlen","Kleiner Kupferarmreif","Gravierter Silberring"],
 ["Gewebter indigoblau-ockerfarbener Streifen","Bronzene Rosettenbordüre","Geometrischer Rautenbesatz"],
 ["Leinen-Trainingskopftuch","Schlichtes gewebtes Stirnband","Keine Kopfbedeckung"],"Leichter Arena­schutz aus Leinen und Leder mit indigoblauen oder ockerfarbenen Textilakzenten"],
 "egyptians":[
 ["Alexandria","Memphis","Theben","Fayum-Oase","Pelusium","Antinoopolis","Koptos","Nildelta-Dorf","Oberer Nilhandelshafen"],
 ["Weiße Leinentunika mit farbigen vertikalen Bändern","Kurze praktische Leinen-Trainingstunika und gewebte Schärpe","Mehrlagiges Leinengewand mit türkisfarbenen und ockerfarbenen Akzenten"],
 ["Kurze dunkle Locken","Tief gebundene Locken","Geraffte Korkenzieherlocken","Gepflegter geflochtener Dutt","Eng geschnittenes Haar"],
 ["Fayence-Perlenkragen","Halbmondförmiger Anhänger","Kleiner goldfarbener Armreif","Glasperlenkette"],
 ["Lotusbordüre","Türkis glasiertes Ornament","Gewebte vertikale Clavi"],
 ["Schlichtes Leinenstirnband","Leichtes Stoffkopftuch","Keine Kopfbedeckung"],"Gepolsterter Arena­schutz aus Leinen und Leder mit nilinspiriertem Zierbesatz"],
 "nubians":[
 ["Meroe","Napata","Faras","Siedlung an den Nilkatarakten","Nubisches Niltal","Kuschitische Handelssiedlung","Oberer Nilmarktort","Blaue-Nil-Route"],
 ["Farbenfrohe gewebte Schärpe über leichtem Leinengewand","Kurze Leinen-Trainingstunika mit geometrischem rot-ockerfarbenem Besatz","Mehrlagiger gefärbter Stoff mit schützenden Lederriemen"],
 ["Kurzes natürlich eng gelocktes Haar","Eng geschnittenes strukturiertes Haar","Geraffte kleine Zöpfe","Gewundenes zurückgebundenes Haar","Tiefer geflochtener Knoten"],
 ["Bronzearmreif","Widderförmiger Bronzeanhänger","Farbige Fayenceperlen","Armreif aus Kupferlegierung"],
 ["Goldfarbenes Widdermotiv","Rosette mit farbiger Einlage","Geometrisches rot-bronzefarbenes Webband"],
 ["Schlichtes Stoffstirnband","Leichtes gewebtes Kopftuch","Keine Kopfbedeckung"],"Gewebter Textil- und leichter Leder-Arenaschutz mit kleinem Bronzeornament"],
 "parthians":[
 ["Ktesiphon","Seleukeia","Nisa","Hatra","Rhagai","Ekbatana","Oberer Tigrismarkt","Zagros-Vorgebirge","Östliche Karawanensiedlung"],
 ["Gegürtete langärmlige Tunika mit geometrischem Besatz","Bestickte Tunika und weite Hose","Kurze Arenatunika mit pflaumenfarbenem Webstreifen"],
 ["Gepflegt gerafftes welliges Haar","Kurze dichte Locken","Schulterlange zurückgebundene Wellen","Gewundener Zopf","Kurzes gebürstetes Haar"],
 ["Goldfarbene Rosettenspange","Granatfarbener Perlenanhänger","Türkis eingelegter Bronzebeschlag","Kleine Creolen"],
 ["Goldene Rosettenbordüre","Türkis- und Granateinlagenmuster","Gestickter geometrischer Saum"],
 ["Gewebte Stoffkappe","Schlichtes Stirnband","Keine Kopfbedeckung"],"Gegürteter Textil- und schuppeninspirierter Arena­schutz mit östlichem geometrischem Ornament"],
 "iberians":[
 ["Tarraco","Emporion","Saguntum","Corduba","Carthago Nova","Ebrotal","Guadalquivir-Markt","Iberische Bergsiedlung","Atlantikküste"],
 ["Kurze gewebte Wolltunika und verzierter Gürtel","Terrakottafarbenes Leinengewand mit Bronzespange","Mehrlagige cremefarbene Trainingstunika mit gemustertem Mantel"],
 ["Kurzes welliges Haar","Gepflegt geraffter Zopf","Zurückgebundene dunkle Locken","Schulterlange Wellen","Tiefer gewundener Dutt"],
 ["Bronzeanhänger mit Sonnenscheibe","Kleine Silberfibel","Gehämmerter Bronzearmreif","Glasperlenstrang"],
 ["Bronzene Sonnenscheibe","Fließende geometrische Kurven","Terrakottaroter gewebter Besatz"],
 ["Leinenstirnband","Schlichte Stoffkappe","Keine Kopfbedeckung"],"Arenaschutz aus Bronze und Leder mit geschwungenen Ziermotiven"],
 "britons":[
 ["Londinium","Camulodunum","Verulamium","Silchester","Wessex-Hügelsiedlung","Themsetal","Westlicher Küstenmarkt","Nördlicher Flussübergang"],
 ["Gewebter Wollmantel und gegürtete Tunika","Kariertes Woll-Trainingsgewand mit Emaille-Spange","Kurzes Leinenuntergewand und praktischer grüner Wollmantel"],
 ["Kurze natürliche Wellen","Gebundenes schulterlanges Haar","Im Nacken geflochtenes Haar","Tiefer geflochtener Dutt","Kurze geschnittene Locken"],
 ["Bronzetorc","Brosche mit Emaillefeldern","Kupferarmreif","Kleiner bernsteinfarbener Glasanhänger"],
 ["Geschwungenes Emailleornament","Seegrünes Webkaro","Spiralförmiges Torcrelief"],
 ["Schlichtes Stoffstirnband","Gewebte Wollkappe","Keine Kopfbedeckung"],"Gepolsterter Woll- und Leder-Arenaschutz mit emailleverzierten Bronzebeschlägen"],
 "sarmatians":[
 ["Untere Don-Siedlung","Pontisches Steppenlager","Kaukasischer Handelsposten","Schwarzmeer-Karawanenhafen","Dnjepr-Route","Unterer Wolgamarkt","Östliche Donaugrenze","Asowsche Küste"],
 ["Gegürtete Wolltunika mit gemustertem Saum und weiter Hose","Kurzes Arenagewand über passenden gewebten Schichten","Leichter Mantel mit bronzener Tierformspange"],
 ["Zurückgebundenes schulterlanges Haar","Kurze praktische Wellen","Geflochtener Zopf","Tiefer gebundener Knoten","Kurze dichte Locken"],
 ["Türkis eingelegte Spange","Goldfarbener Tierformanhänger","Kleiner Bronzearmreif","Farbige Glasperlenkette"],
 ["Gewundenes Tierrelief","Türkis- und Rotsteineinlagen","Goldfarbener geometrischer Besatz"],
 ["Gewebte Stoffkappe","Schlichtes gepolstertes Stirnband","Keine Kopfbedeckung"],"Gegürteter Textil- und mehrlagiger Leder-Arenaschutz mit kleinen tierförmigen Beschlägen"],
}
profiles=load("species")
for fid,array in R.items():
    p=profiles[fid]["appearance"]
    for key,vals in zip(["origin","clothes","hairstyle","ornament","cultural_symbol","headwear","armor_style"],array):
        if isinstance(vals,str):vals=[vals]
        src=[x["value"] for x in p[key]]
        assert len(src)==len(vals),(fid,key,len(src),len(vals))
        for en,de in zip(src,vals):put(en,de)
# Nation background/descriptions need no literal artifact captions.
desc=[
 "Schulen italienischer und provinzialrömischer Gemeinden. Ihre Arenafahnen feiern geübte Formationen; alle Teilnehmer können jede Rolle lernen.",
 "Teilnehmer aus ägäischen und östlichen Mittelmeerstädten. Ihre Schulen lassen sich von Sportfesten und vielfältigen städtischen Wettkampftraditionen inspirieren.",
 "Ein fiktiver Verband von Teilnehmern aus nördlichen Flusstälern und Grenzmärkten. Die Fahnen feiern Eichenhandwerk und gemeinsame Übungen.",
 "Teilnehmer aus westlichen Städten und Flusshandelswegen mit vielfältigen lokalen und übernommenen Arenatraditionen.",
 "Gladiatoren aus Balkan- und Küstenschulen, deren Metallkunst und Pferdemotive ihre Arenafahnen inspirieren.",
 "Teilnehmer aus nordafrikanischen Binnen- und Küstengemeinden. Die Schultradition betont koordinierte Bewegung in der Arena.",
 "Gladiatoren aus Niltal und Mittelmeerhäfen, die verschiedene kulturelle Traditionen in den Arenen teilen.",
 "Ein fiktives Schulnetzwerk aus vielfältigen kuschitischen und nilnahen Handelsregionen, mit feinen Textilien und Ornamenten als Teil seiner Arena-Identität.",
 "Teilnehmer aus östlichen Handelswegen und kosmopolitischen Städten mit gegürteten Tuniken, Schmuck und kulturellem Austausch.",
 "Schulen, inspiriert von vielfältigen Völkern und Städten der Iberischen Halbinsel mit Webkunst und lokaler Metallkunst.",
 "Ein fiktiver Verband von Teilnehmern aus eisenzeitlichen und römisch geprägten britischen Handelsgemeinschaften, deren Ornamente geschwungene Muster und lokales Handwerk feiern.",
 "Arenaschulen, inspiriert von eurasischen Steppengemeinschaften und ihrem handwerklichen Austausch entlang Karawanen- und Flusswegen.",
]
for f,de in zip(load("factions")["factions"].values(),desc):put(f["description"],de)
for p in profiles.values():
    put(p["name"],T.get(p["name"].split(" (human)")[0],p["name"])+" (Mensch)")
out.write_text(json.dumps(T,ensure_ascii=False,indent=2)+"\n")
print(len(T),"German Arena character display strings")
