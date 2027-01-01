# Embers of Resistance · Visuelle Gestaltung

Das voreingestellte Profil **1940s Colorized Historical Photography** beschreibt leicht entsättigte, natürlich beleuchtete, neu inszenierte fiktive historische Fotografie mit feinem analogem Filmkorn. Porträtprompts nutzen zeittypische zivile Wolle, Baumwolle, einfache Mäntel und reparierte Alltagskleidung. Die zwölf Widerstandsnetzwerke unterscheiden sich durch optionale Kleidungs- und Umgebungsmotive, ausdrücklich nicht durch angeblich nationale Gesichtszüge, Körpermerkmale oder angeborene Fähigkeiten. Alle Personen sind erfundene erwachsene Figuren. Gegenstände und Portraits werden nicht als neue authentische Archivdokumente ausgegeben.

Die Darstellung vermeidet reale extremistische Insignien, Propagandabilder, Gewaltdetails, Waffendarstellungen, konkrete Waffendaten, Eingriffs- und Verfahrensanweisungen und Kopien tatsächlicher Fotos. Fiktive Gegner werden nüchtern dargestellt. Bei abstrakt kampfbezogenen Ausrüstungsnamen fordert der Iconprompt ein symbolisches harmloses Motiv, beispielsweise eine geschlossene Vorratskiste. Historisch inspirierte Szenen sind generische Zivilarchitektur und keine nachprüfbaren Einsatzpläne. Realhistorische Opfergeschichten bleiben außerhalb der spielerischen Belohnungslogik.

Die optionalen vorhandenen Stil-, LoRA- und Workflow-Einstellungen bleiben unverändert. Das Archiv-Theme verwendet ausschließlich statisches, datengetriebenes CSS: dezente typografische Schreibmaschinen-Akzente, papierähnliche Fotofassungen, gedämpftes Messing und Olivgrün, kontrastreiche Inhaltsflächen sowie responsive Dossier- und Missionskarten. Es ist generisch mit `stylePreset: "archive"` aktivierbar, nicht an eine feste Modul-ID gebunden.

## Kompakte Assets

Je Netzwerk und visueller Geschlechtspräsentation werden höchstens zwei generische wiederverwendbare Porträts (Detailed) oder eines (Compact) erzeugt, unabhängig von Klasse und Herkunft. Im geprüften Modulstand sind dies 254 bzw. 218 Gegnerportraits insgesamt (72 bzw. 36 wiederverwendbar). Daneben stehen 1.526 gemeinsame Nicht-Gegner-Artworks einschließlich 50 Missionssymbolen zur Verfügung. Benannte fiktionale Gegner bleiben eigenständige Bilder; Übungsgegner sind keine historischen Militärpersonen. Der globale Asset Manager und lokale Settings zeigen zusätzlich kanonische Missionssymbole, in JPEG gespeicherte Hintergründe, Gebäude, Klassen-, Fähigkeits-, Status-, Ressourcen- und Netzwerkicons sowie Banner und Logo. Dreißig lokale, originale SVG-Szenen sowie Logo und Vorschau dienen nur als visuelle Offline-Fallbacks. Die Rasterbilder werden erst ausdrücklich über ComfyUI generiert.

## Historische Referenzen (nur visuelle Alltagskultur)

- [Imperial War Museums: Fashion on the Ration, Ausstellungsmaterial](https://www.iwm.org.uk/sites/default/files/press-release/Fashion%20on%20the%20Ration%20release%20FINAL.pdf#page=1). Dokumentiert unter anderem zivile Kleidung, wiederverwendete Textilien und schlichte Woll-/Baumwollstoffe im britischen Kontext. Das Modul stellt keine europaweit einheitliche Kleidungsordnung dar; diese Materialmerkmale dienen als allgemeine stilistische Orientierung.
- [Imperial War Museums: Artists & War, Teacher Notes](https://www.iwm.org.uk/sites/default/files/files/2025-01/Artists%20%26%20War%20Teacher%20Notes%20-%20Second%20World%20War.pdf#page=3). Hintergrund zu Alltagsleben, zivilen Berufen und der Bedeutung ziviler Dienstleistungen; keine Übernahme einzelner Lebensgeschichten.
- [Europeana: Scenes from Europe's Urban Past](https://www.europeana.eu/en/galleries/11952-scenes-from-europes-urban-past?view=list). Kuratierte städtische Architektur- und Alltagsansichten unterschiedlicher Epochen, als allgemeine Referenz für alte Straßenzüge, Stein-, Ziegel- und Putzfassaden. Keine exakte zeitliche oder örtliche Rekonstruktion einer Szene.

Kein Referenzbild, keine geschützte Fotografie und keine reale Persönlichkeit wurde in das Modul kopiert. Alle eingebauten Illustrationen sind neu erstellte Vektorgrafiken; sämtliche später generierten Fotos sind als fiktionale Spielbilder zu verstehen.

## Hardwareprüfung

HTTP-Mocktests prüfen den End-to-End-Auftragsweg, Auflösung, JPEG-Komprimierung, geteilte und private Medienzugriffe ohne GPU-Inferenz. Echte FLUX- und LLM-Generierung hängt vom lokalen ComfyUI-Setup ab und wurde hier nicht auf einer RTX 4090 ausgeführt.
