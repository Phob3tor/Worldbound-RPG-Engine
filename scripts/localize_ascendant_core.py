"""Add original EN/DE display translations without changing authored English prompts."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/ascendant'
def read(p):return json.loads((OUT/p).read_text())
de=read('locales/de.json');en=read('locales/en.json')
appearance=read('content/appearance.json');species=read('content/species.json');groups=read('content/groupings.json')
def tr(a,b):de[a]=b;en[a]=a
appearance_de={
'origin':'Meridian-Stadt|Halcyon-Hafen|Vesper-Bezirk|Aurora-Arkologie|Cinderfall|Horizont-Höhen|Nulltal|Orchideenstation|Astralregion|Kobaltinsel',
'body_build':'schlank|athletisch|breite Schultern|kräftig|untersetzt|geschmeidig|groß|kompakt|kraftvoll gebaut',
'skin':'sehr helle Haut|helle Haut|olivfarbene Haut|warme braune Haut|dunkelbraune Haut|dunkle ebenholzfarbene Haut|helle sommersprossige Haut|kupferbraune Haut',
'face':'rundes Gesicht|kantiger Kiefer|breites Gesicht|ovales Gesicht|hohe Wangenknochen|langes Gesicht|eckiger Kiefer',
'eye_shape':'runde Augen|mandelförmige Augen|tiefliegende Augen|weit auseinanderstehende Augen',
'eye_color':'blau|grau|grün|haselnussbraun|braun|dunkelbraun|bernsteinfarben',
'hair_color':'schwarz|dunkelbraun|rotbraun|blond|silbergrau|kastanienbraun|hellbraun|leuchtendes Türkis|violett',
'hair_texture':'glatt|wellig|lockig|kraus|geflochten|natürliche Textur','hair_length':'kurz geschnitten|schulterlang|lang|mittellang|rasiert',
'hairstyle':'offenes windzerzaustes Haar|zurückgebundenes Haar|kurze Wellen|Zöpfe|kurzes natürliches Haar|zerzauste Locken|kahl geschorener Kopf',
'eyebrows':'dicke Augenbrauen|dünne Augenbrauen|geschwungene Augenbrauen|gerade Augenbrauen',
'facial_hair':'glatt rasiert|kurzer Bart|langer geflochtener Bart|Schnurrbart|Bartstoppeln|Vollbart|keine',
'freckles':'leichte Sommersprossen|starke Sommersprossen|keine','scar':'keine|keine|keine|feine verheilte Wangennarbe|verwitterte Augenbrauennarbe|kleine verheilte Kinnnarbe',
'tattoo':'keine|keine|individuelle abstrakte geometrische Tätowierung|kleine persönliche Siegel-Tätowierung',
'piercing':'keine|kleiner Ohrring|silberner Ring|keine',
'clothes':'individuelle mehrlagige taktische Schutzkleidung|originelles asymmetrisches Superheldenkostüm|moderne verstärkte Heldenjacke aus Textil|lockerer flexibler Trainingsanzug|sportliches Kostüm mit abstrakter Geometrie|kantiger mehrlagiger Schutzmantel|ornamentale kosmische oder rituelle Kleidung|funktionaler gepanzerter Anzug',
'accessory':'persönliches abstraktes Emblem|kleines tragbares Hologrammgerät|geometrischer Anhänger|farbiger Gürtelakzent|kompakte fiktive Ausrüstung|keine',
'personality':'neugierig|pragmatisch|zurückhaltend|hoffnungsvoll|loyal|nachdenklich|einfallsreich|skeptisch|geduldig|beschützend|geistreich|furchtlos|ruhig|diplomatisch|ehrgeizig|verschwiegen',
'headwear':'keine Maske oder Helm|originelle schlichte Halbmaske|schlanker offener Helm|originelle Kapuze mit sichtbarem Gesicht|barhäuptig|kleiner dekorativer Kopfschmuck',
'armor_style':'verstärkte flexible Textilplatten|geometrische leichte Schutzpanzerung|modulare Verbundplatten|keine',
'ornament':'originelle geometrische Anstecknadel|kleine silberne Ohrringe|abstrakte symbolische Halskette|farbiges Schärpenmotiv|keine',
'cultural_symbol':'unbeschriftetes originelles geometrisches Emblem|kleines sternförmiges abstraktes Symbol|originelles abstraktes Abzeichen|schlichte unbeschriftete Schnalle',
'facial_expression':'ruhiger Ausdruck|entschlossener Blick|warmes Lächeln|fokussierter Blick|neugieriger Ausdruck|trotziger Blick|nachdenklicher Ausdruck|grimmiger konzentrierter Ausdruck',
'training_background':'unabhängige Akademie|ehrenamtlicher Rettungsdienst|Technik-Forschungsinstitut|maskierter Mentor|eigenständiges Studium|Gemeinschaftsverteidigungskollektiv|außerirdische Abstammungstradition|mystisches Studium',
'motivation':'schutzbedürftige Menschen beschützen|die Wahrheit über ein seltsames Ereignis entdecken|eine freie Zukunft für Menschen mit Kräften aufbauen|eine verlorene Erinnerung wiederfinden|einen Platz in der Gesellschaft finden|ein unabhängiges Bündnis schließen|altes Unrecht aufdecken|eine unbekannte Kraft verstehen|eine gefährliche Rivalität lösen',
'ears':'runde Ohren','horns':'keine','wings':'keine','scales':'keine','body_material':'organische Haut','elemental_aura':'keine','faith':'weltliche Philosophie|alter mythischer Brauch|kosmische Betrachtung','magic_affinity':'keine','fangs':'keine','fur':'keine','earrings':'keine|einzelner Silberring|silberne Ohrringe|keine','eye_patch':'keine',
'power_manifestation':'individuelle sichtbare originelle Kraftmanifestation, passend zu Ursprung und Klasse'}
for key,values in appearance_de.items():
    text=values.split('|')
    assert len(text)==len(appearance[key]),(key,len(text),len(appearance[key]))
    for r,g in zip(appearance[key],text):tr(r['value'],g)
species_de={
'humans':'Organische menschliche Abstammung mit natürlicher humanoider Anatomie, sofern die separat gewählte Kraftmanifestation sie nicht sichtbar verändert; vielfältige Hauttöne, Gesichtsproportionen und Körperformen.',
'alien_humanoids':'Deutlich außerirdischer Humanoider mit länglicher Schädelkontur, großen leuchtenden oder reflektierenden Augen und nichtmenschlichen Gesichtskämmen; ursprüngliche Anatomie erhalten.',
'alien_xenotypes':'Sichtbar nichtmenschlicher biologischer Außerirdischer mit besonderen anatomischen Anhängen und eigenständiger Kopfform, kein gewöhnliches Menschengesicht.',
'artificial':'Vollständig künstliches biologisches oder mechanisches Wesen, dessen gewählte synthetische, holografische, mechanische oder nanotechnologische Anatomie sichtbar ist.',
'cosmic_entities':'Originelle kosmische Lebensform aus sichtbar nichtmenschlichem Himmelsmaterial, ungewöhnlicher leuchtender Struktur und gewählter Sternen-, Kristall-, Energie- oder Dimensionsmorphologie.',
'elemental_entities':'Lebende elementare Gestalt, deren Körper aus der gewählten Substanz besteht, mit sichtbaren Flammen, Eis, Wasser, Blitzen, Stein oder Wind anstelle menschlicher Haut.',
'divine_kin':'Originelle göttlich-mythologische Abstammung mit markanten leuchtenden Zeichen und Augen; gewählte natürliche und übernatürliche Anatomie bleibt erhalten.'}
for pid,p in species.items():
    tr(p['portrait_hint'],species_de[pid])
    tr(p['name']+' biological lineage',de[p['name']]+'-Abstammung')
    for s in p['subtypes']:
        tr(s['portrait_hint'],de[s['name']]+': charakteristische Gestalt und sichtbare Merkmale.')
for a,b in [('exact selected distinctive biological or artificial body material','genau gewähltes biologisches oder künstliches Körpermaterial'),('no obstructing headwear','keine die Anatomie verdeckende Kopfbedeckung')]:tr(a,b)
origin_forms_de={
'mutants':[
'Subtile Mutation: natürliche biologische Gesichtsform mit schwach leuchtenden Irisringen.',
'Sichtbare genetische Veränderungen: markante originelle Gesichtskämme oder organische Mutationsmuster.',
'Biolumineszente Mutation: helle organische Leuchtmuster und Zellen auf dem Körper.',
'Monströse Mutation: deutlich vergrößerte nichtmenschliche Skelettkämme und organische Panzerung, keine menschliche Tarnung.',
'Kristalline Mutation: sichtbare Mineralkristalle an Schulter und Kopf, Grundanatomie bleibt erhalten.'],
'technologists':[
'Sichtbares äußeres modulares Technikgeschirr mit geometrischen Schnittstellen.',
'Origineller fortschrittlicher Anzug mit leuchtenden künstlichen Platten und eigenem Helm oder Visier.',
'Deutliche kybernetische Gesichts- oder Gliedmaßennähte passend zur Spezies.',
'Sichtbare abstrakte Quantenknoten im originellen Kostüm.'],
'cosmic_beings':[
'Kosmische Manifestation: sichtbare sternenfeldartige Muster auf dem kompatiblen Körper.',
'Leuchtende kristalline Kraftsplitter und umlaufende geometrische Fragmente.',
'Reine Energiemanifestation, teilweise die Grundform überlagernd, mit transparenten Energieprojektionen.',
'Sternenhalo mit sichtbar strahlenden Filamentstrukturen.',
'Räumlich gebrochene dimensionale Kontur mit schwebenden unmöglichen geometrischen Fragmenten.'],
'vigilantes':[
'Praktische originelle taktische Kleidung und individuelles Abzeichen; keine angeborenen übernatürlichen Effekte.',
'Mehrlagige Vigilantenkleidung und kompakte fiktive Ausrüstung.',
'Athletische originelle Schutzkleidung mit Maske oder unbedecktem Gesicht wie gewählt.'],
'mystics':[
'Originelle leuchtende arkane Ringe an Händen und Kostüm, sichtbar magische Kraft.',
'Leuchtender antiker Reliktfokus und fließendes originelles Mystikergewand.',
'Leuchtende spektrale Ketten und originelle Siegelgeometrie ohne Franchise-Anleihen.'],
'artificial_lifeforms':[
'Sichtbare mechanische Nähte und markante optische Sensoren passend zum künstlichen Material.',
'Aktiv leuchtende synthetische Schnittstellen mit strukturierter Körpergeometrie.',
'Sichtbare modulare Fertigungsplatten oder projiziertes künstliches Gitter passend zum Körper.',
'Fließende gefertigte nanitenähnliche Partikelakzente am Körper.'],
'experiments':[
'Ungewöhnliche leuchtende veränderte biologische Muster und sichtbare Änderungen an Haut oder Schale.',
'Sichtbare künstliche Verstärkungsnähte oder veränderte organische Bereiche.',
'Markante veränderte Physiologie mit originellen Kraftmustern eines fiktiven Laborereignisses.',
'Sichtbar instabiles geometrisches Energieschimmern aus ungewöhnlichem Forschungsursprung.'],
'extraterrestrials':[
'Markante biologische Kraftzeichen und origineller außerirdischer Schmuck.',
'Sichtbare außerirdische Anpassungsstrukturen an Schulter oder Kopf, Grundanatomie bleibt.',
'Originelles außerirdisches Sensorfeld und ungewöhnliche leuchtende organische Muster.'],
'divine_descendants':[
'Strahlender geometrischer Halo und sichtbare leuchtende Ahnenzeichen.',
'Origineller mythischer Schutzschmuck und markante göttliche Energieadern.',
'Alte himmlische flügelartige Energieplume um den kompatiblen Körper.'],
'elemental_avatars':[
'Sichtbare kontrollierte Flammen- oder Glutmanifestation als leuchtende Panzerakzente oder Körpermaterial.',
'Deutliche Frostkristall- oder Eismanifestation am tatsächlichen Körper.',
'Sichtbar fließende wasserartige Lichtprojektionen und transparente Tropfen.',
'Verzweigte elektrische Lichtbögen um den Körper.',
'Schwebende Gesteinsfragmente und mineralische Konturen.',
'Sichtbar wirbelnde windartige Strömungen und atmosphärische Schwaden um die Gestalt.'],
'psionic_awakened':[
'Sichtbare mentale Resonanzwellen an den Schläfen oder kompatiblen Sinnesorganen.',
'Schwebende geometrische Fragmente reagieren auf psionische Resonanz, leuchtende violette Wellen.',
'Transparente psionische Nachbilder und leuchtende Fokusgeometrie.'],
'symbiotic_hosts':[
'Teilweise sichtbare symbiotische Verbindung: organische Filamente und lebendige Körpertexturen.',
'Vollständige organische Panzerung mit mehrlagigen biologischen Platten, ungewöhnlichen Texturen und leuchtenden Kanälen.',
'Sichtbar fremdartig veränderte Anatomie mit markanten organischen Anhängen; Grundspezies bleibt erhalten.',
'Vorübergehende symbiotische Projektion, sichtbar separate biolumineszente Organismuskonturen.']}
for origin in groups[0]['members']:
    localized=origin_forms_de[origin['id']]
    vals=origin['appearance']['power_manifestation'];assert len(localized)==len(vals)
    for row,text in zip(vals,localized):tr(row['value'],text+' Die sichtbare Kraft ergänzt die separat festgelegte biologische Gestalt.')
for t in read('content/talents.json')['trees']:
    if t['id'].startswith('aw_'):
        if 'name_de' in t:tr(t['name'],t['name_de'])
        if 'description_de' in t:tr(t['description'],t['description_de'])
        for n in t['nodes']:
            if 'name_de' in n:tr(n['name'],n['name_de'])
            if 'description_de' in n:tr(n['description'],n['description_de'])

# Political relationship lore remains information, not an automatic alignment
# restriction; localized for the organization dossier.
relation_de=[
'Kooperiert bei unabhängigen zivilen Rettungsaktionen.','Angespannte Aufsichtsverhandlungen zur Transparenz.','Widersetzt sich destabilisierender Machtkonzentration.',
'Teilt Notfallkoordination und bleibt unabhängig.','Tauscht widerwillig Informationen aus.','Uneins über Überwachung und persönliche Freiheit.',
'Fordert Verantwortung für verborgene Forschung.','Teilt Daten zu stellaren Anomalien.','Kooperiert bei Rettungsforschung.',
'Diskutiert rechtliche Vertretung und Kontrolle.','Innere Spannungen zwischen persönlichen Ambitionen und gesellschaftlicher Verantwortung.','Koordiniert gelegentlich öffentliche Diplomatie.',
'Rivalen um politischen Einfluss.','Handelt Entdeckungen über fragile Abkommen.','Ringt im Verborgenen um urbanen Einfluss.',
'Konfliktreiche Beziehung zwischen Reform und vergangener Geheimhaltung.','Uneins über staatliche Forschungsaufsicht.','Konkurrierendes Interesse an fiktiven Forschungsartefakten.',
'Verhandelt über Zuständigkeit bei Notfalleinsätzen.','Begrenzte Kooperation trotz Meinungsverschiedenheiten.','Politische Rivalen um Autonomie.',
'Teilt kosmische Beobachtungen.','Gemeinsame Untersuchung dimensionaler Phänomene.','Besorgt über Monopole auf kosmische Artefakte.',
'Kooperiert an dimensionalen Toren.','Berät Forschende zu arkanen Anomalien.','Warnt vor dem Missbrauch von Relikten.',
'Geschäftliches Bündnis mit unterschiedlichen Zielen.','Unzuverlässiger Informationsaustausch.','Konkurriert um ungewöhnliche Entdeckungen.']
relations=[v for org in read('content/factions.json')['reputation_factions'].values() for v in org.get('relations',{}).values()]
assert len(relations)==len(relation_de)
for a,b in zip(relations,relation_de):tr(a,b)
# Atomic writes so concurrent module discovery sees either complete locale.
for file,data in [('de.json',de),('en.json',en)]:
    path=OUT/'locales'/file;temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');temp.replace(path)
print('Localized Ascendant display fields:',len(de))
