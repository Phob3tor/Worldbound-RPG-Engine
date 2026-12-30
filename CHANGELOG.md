# 1.3.0 – Divine Ascension (2026-12-30)

- Legends of Olympus joins the four existing modules: 16 ancestries and patrons, 18 classes, 338 abilities, 35 missions, 12 bosses and 7 raids.
- Optional bounded patron affinity and favor, team synergies and unlocks.
- Profile-scoped Art Direction, default style for each world, asset-category overrides, non-destructive shared and private variants, and persistent master restyle with pause/resume/cancel.
- LoRA management, expanded mapped FLUX settings and test lab, configurable image formats.
- Optional expanded local LLM workflow, prompt templates, presets and structured text lab.
- Optional managed ComfyUI GPU service with Linux/Windows deployment, checked model downloads and migration backups.
- Live training and promotion point balances remain visible across the roster character detail tabs and update after upgrades.
- SQLite version 0006, old profiles and existing workflow filenames preserved; portable profile preferences extended.

# Changelog

## Worldbound RPG Engine 1.2.0

### Engine und Modding
- Deklarative Klassen-, Fähigkeits-, Ausrüstungs-, Talent- und Beschwörungskompatibilität mit Allow-/Deny-Schnittmengen, zusätzlichen Gruppierungsdimensionen und gewichteter legaler Zufallsauswahl. Serverseitige Kontrolle aller relevanten Änderungen und Bestandsschutz für vorgelernte bzw. bereits ausgerüstete Inhalte.
- Alle drei bisherigen Module behalten ihre IDs, Spielstände, AP-Kampflogik und bisherige Identität. Underworld Dynasty, Modern Horror und Arena of Empires besitzen neue thematische Kompatibilitätsregeln, Werkstätten, Materialien, Sockelkomponenten und Aufwertungen.
- Generische optionale Mechaniken, kein ausführbarer Modulcode. Runtime-Validierung, neue JSON-Schemas, Modding-Handbuch und Beispielmodul Lantern Frontier mit legalen Klassengewichten, Fokusressource, Irrlicht, Werkstatt und Kristallfassung.

### Handwerk und Charakterentwicklung
- Moduldefinierte Werkstätten, Rezeptgruppen, Materialien und Rezepte; feste oder zufallsgenerierte Outputs; Rezeptfilter, Materialbedarf, Favoriten, Vorschau, Stapel und persistente Herstellungsaufträge mit sicherer einmaliger Abholung und Storno.
- Gegenstandszerlegung mit Schutz ausgerüsteter und gesperrter Gegenstände sowie gedeckelter Materialrückgewinnung; keine unbegrenzten Ressourcen-Kreisläufe.
- Modulare Sockeltypen, Komponenten, Verzauberungsstufen und Revisionskontrolle bei Änderungen. Vergleich relevanter Werte und tatsächliche Berechnung der Boni im Kampfcode. Zusätzliche Werte, Ressourcen und Schadensresistenzen können durch Ausrüstung beeinflusst werden.
- Sandbox bleibt frei experimentierbar, Progression mit Kosten und Materialbelohnungen. Neue Materialerträge werden in Kampfhistorie, Auto-Farming, Expeditionen und weiteren Belohnungssystemen berücksichtigt.

### Kampfsystem
- Optionale parallele moduldefinierte Ressourcen mit Kosten, Regeneration, Übertragung und Begrenzung, neben den bisherigen Aktionspunkten. KI und Aktionsvalidierung berücksichtigen verfügbare Ressourcen.
- Beschwörungen sind temporäre eigenständige Einheiten mit eigenen Aktionen, Dauer und instanzbezogenen Limits. Keine dauerhafte Aufnahme in den Roster, kein zusätzliches Beutefarming und kein rekursives Beschwören. Erweitertes Rendering und Kampfberichte.
- Neue visuelle Effekte und Animationsprofile für alle 350 Fantasy-Fähigkeiten sowie Ressourcen- und Beschwörungsereignisse.

### Arcane Realms (Modul 1.0.0)
- Eldervale: eigenständige Fantasywelt mit 16 Völkern, 20 Klassen, 350 Fähigkeiten, 42 Statuseffekten, 14 Schadenstypen, 27 Talentbäumen mit 189 Knoten und 20 Synergien. 42 Kompatibilitätsregeln, 16 getrennte Namenspools und 311.328 mögliche Namenskombinationen.
- 12 Kapitel, 36 Missionen, 162 benannte Gegner, zwölf Dungeons, sieben mehrstufige Raids mit insgesamt 26 Stufen, 40 Turmebenen, sieben Expeditionen und die bisherigen Spielmodi. Fünf besondere Kampfschauplatzbedingungen.
- Zwölf Gegenstandsslots, 32 Kategorien, 77 Basistypen, 69 Kataloggegenstände, 57 Sets, 38 Materialien, 54 Rezepte und sechs Werkstätten; drei Sockeltypen, 14 Komponenten, zehn Verzauberungen, zwölf Ressourcendefinitionen und 16 Beschwörungsvorlagen.
- Eigenes Theme, 28 lokale Branding-/Szenenassets, deutsche Übersetzungen, Kompatibilitätsfilter, Ressourcen- und Beschwörungsansicht, erweiterte Crafting- und Ausrüstungsdialoge.
- Moduldefinierte Portrait-, Biografie-, Lore- und Asset-Prompts mit voneinander getrennten Kultur-/Speziesmerkmalen. Geteilte Modulassets, sprachgetrennte Asset-Lore, private individuelle Bilder, JPEG-Komprimierung. 1.269 kanonische Art- und 1.678 Gegnerportrait-Targets; tatsächliche Modelle bleiben lokal in ComfyUI.

### Spielstände, Abnahme und Verteilung
- Automatische konsistente SQLite-Sicherung vor Migration 0005; nichtdestruktive Aktualisierung der 1.1.0-Daten. Portable Archive berücksichtigen neue Materialien, Sockel, Verzauberungen, Craft-Aufträge und individuelle Talententscheidungen.
- 352 automatisierte Balancing-Kämpfe mit dokumentierten Ausreißern und Grenzen; reale Chromium-Abläufe aller vier Module, direkter Migrations- und Exporttest, reale HTTP-Integration mit Mock-ComfyUI. Siehe ausführlichen Testbericht und Balancetabellen. Echte GPU-Inferenz und Docker-Start müssen auf der Zielhardware geprüft werden.
- Sechs separate Archive: vollständiger Release, Overlay-Update, Arcane Realms, aktualisierte Altmodule, Beispielmodul und Dokumentation.


## Worldbound RPG Engine 1.1.0

### Engine
- Variable Primärattribute, deklarative abgeleitete Werte, Ränge, Levelcaps und Fähigkeitenslots; bestehende Module behalten ihre ursprünglichen Formeln.
- Primäre und zusätzliche unabhängige Gruppierungsdimensionen mit Gewichten, Darstellungsmerkmalen, Namenspools, Lern- und Ausrüstungsbedingungen sowie Team-Synergien.
- Rekrutierungstoken und Drop-Tiers aus dem Modul; unterschiedliche Rank- und Item-Raritätsanzahl; variable Materialdefinitionen und Zuordnung der Werkstattrollen.
- Deklarative Talentgraphen mit Layout, gerichteten Voraussetzungen, mehreren Bäumen, individuellen Zugangsbedingungen, Punktequellen, Ausschlussgruppen, Rückerstattung und begrenzten Effekten. Kompatibilitätsadapter für bisherige Bäume.
- Variable Gegenstandskategorien, alternative Ankerslots, Ein-/Zweihandbelegung, Slot-Ausschlüsse, Ausrüstungsanforderungen, Set-Boni und optionale passive Effekte; Presets, Auto-Equip, portable Archive und Gegnerausrüstung berücksichtigen Belegung.
- Optionaler kosmetischer Ruhm pro Charakter, serverseitig nach abgeschlossenen Kämpfen; optionale begrenzte Szeneneffekte für authentische, fest vorgegebene Begegnungen.
- Erweiterte serverseitige Manifest-, Schema-, Querverweis- und Kompatibilitätsprüfung.

### Arena of Empires
- Dritte vollständige Spielwelt: 12 Nationen, 14 Klassen, 244 Fähigkeiten, 40 Statusdefinitionen und 8 Schadenstypen, 18 Talentgraphen mit 126 Knoten.
- Kulturbezogene, strikt getrennte Namenspools und gewichtete Porträtdatensätze, weibliche und männliche Kämpfer mit denselben Regeln; keine modernen oder magischen Spielmechaniken.
- 10 Ausrüstungsslots, 22 Gegenstandskategorien, 64 Basisgegenstände, 57 Kataloggegenstände und 41 Sets; klassen-/nationsspezifische Anforderungen neben frei nutzbaren Gegenständen.
- 9 Kapitel, 27 Missionen, 117 benannte Gegner, 9 Trials, 6 Championships, 40 Tower-Etagen, 6 Expeditionen, Daily/Weekly, Markt, Werkstatt, Contracts, Login-Rewards und Achievements.
- Historisch inspiriertes Sandstein-, Bronze-, Lorbeer- und Weinrot-Theme, 22 lokale SVG-Szenen/Brandbilder, eigene Terminologie, deutsche Wörterbücher und Kampfeffekte.
- Eigenständige Biografie-, Gegenstands-, Portrait-, Icon- und Hintergrundprompts; neue Asset-Katalogtypen einschließlich Talentgraphen, Talenten, Schadentypen, Ruhm und Achievements.

### Kompatibilität, Deployment und Modding
- Keine neue Datenbank für vorhandene Benutzer erforderlich. Alembic markiert 1.1, erstellt vor der Migration eine SQLite-Sicherung und belässt bestehende Zustände unverändert.
- Unterworld Dynasty und Modern Horror bleiben installierte Datenmodule; ihre IDs und Bilder bleiben stabil. Profile und Shared Assets bleiben voneinander isoliert.
- Aktualisierte Modulvorlage, Modding-Handbuch, Engine-Formatbeschreibung und Talentgraph-Dokumentation; weiterhin Datenmodule ohne ausführbare Erweiterungen.
- Full-ZIP und Overlay-ZIP, Standalone-Arena-Modul. ComfyUI-Modell-Defaults bleiben unverändert, GPU-Modelle werden nicht mitgeliefert.

## Worldbound RPG Engine 1.0.0
- Neue modulare Daten- und Prompt-Architektur auf Basis von Underworld Dynasty 1.7.2.
- Zwei Spielwelten mit unterschiedlichen Klassen, Fähigkeiten, Fraktionen, Gegnern, Kampagnen, Design und Generierungsregeln.
- Modern Horror: Vesperbridge, die verborgene Welt hinter dem Schleier.
- Feste Account-Modulbindung, automatische Sicherung und Migration, kompatible portable Archive.
- Deklarative Lernvoraussetzungen für Klassen, Fraktionen, Spezies, Unterarten und Herkunft; Underworld-Altfähigkeiten bleiben nutzbar.
- Gelegentlich gebundene Ausrüstung mit moduldefinierten Voraussetzungen, validierten Kombinationen und Anzeige/Equip-Sperre.
- Gemeinsame World-Assets pro Modul, individuelle Account-Daten und -Bilder isoliert.
- Modulkatalog, Validierung, Modulvorlage und Modding-Dokumentation.
- Bewährte externe ComfyUI-Verbindung, bestehende Modell-Defaults, Mock-Modus.
- Keine Echtgeldkäufe/Mikrotransaktionen; kein neuer Installer oder mitgeliefertes GPU-Modell.

Underworld Dynasty bis 1.7.2: siehe `docs/UNDERWORLD-1.7.2.de.md`.
