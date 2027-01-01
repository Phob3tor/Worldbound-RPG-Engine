# Worldbound RPG Engine 1.21.0 – Fluid Experience

**Neu in 1.21:** Performance, Bedienkomfort und technische Diagnose für große Sammlungen. [Update](UPDATE-1.21.de.md) · [Testbericht](FLUID-TESTBERICHT.de.md). Alle 21 Welten, bisherigen Spielstände und Bilder bleiben erhalten.

**Seit 1.20:** Creative Freedom erweitert die bestehenden 21 Welten um den profilgebundenen Custom-Game-Modus, ein überarbeitetes Bild- und Text-Promptsystem, modulspezifische Altersverteilungen und einen Prompt Inspector. Keine weitere Welt, keine automatische Bilderneuerung. [Custom Game](CUSTOM-GAME.de.md) · [Prompt-Aufbau](CREATIVE-FREEDOM.de.md) · [Update-Anleitung](UPDATE-1.20.de.md) · [Testbericht](CREATIVE-FREEDOM-TESTBERICHT.de.md).

Eine lokale, offline spielbare Collectible-RPG-Engine ohne Werbung, Echtgeldkäufe oder externe Spielserver.
Aus Underworld Dynasty 1.7.2 entstanden: ein gemeinsamer Spielkern, einundzwanzig vollständig installierte Welten,
separat verwaltete Profile und ein deklaratives, lokal editierbares Modulformat.

- **Legends of Olympus:** eine eigene mythische Welt mit 16 Abstammungen, 18 Klassen, 338 Fähigkeiten, 16 göttlichen Schutzpatronen und Divine Favor, sieben Kampagnenkapiteln / 35 Missionen, zwölf Bossen, sieben Raids und Artefakten.
- **Arcane Realms:** eigenständige High-Fantasy-Welt Eldervale, 16 Völker, 20 Klassen, 350 Fähigkeiten, 12 Kapitel und 36 Missionen, zwölf Dungeons, sieben Raids, Beschwörungen, magische Ressourcen, Handwerk und Verzauberungen.
- **Underworld Dynasty:** bewährte Urban-Noir-Welt, 12 Klassen, 200 Fähigkeiten, 8 Fraktionen, 7 Kapitel/23 Missionen.
- **Arena of Empires:** zwölf antike Nationen, 14 Klassen, neun Kampagnenkapitel, variable Ausrüstung mit Handbelegung, verzweigte Talentgraphen, Ruhm und ein eigenes Bronze-/Sandstein-Theme.
- **Modern Horror:** Vesperbridge und die Welt hinter dem Schleier, 8 Gruppierungen mit unterschiedlichen Spezies und Unterarten, 12 Klassen, 200 neue Fähigkeiten, 9 Kapitel/27 Missionen, eigene Dungeons, Raids, Endgame- und Belohnungsinhalte.
- Fähigkeiten besitzen abhängig von der Welt Klassen-, Fraktions-, Spezies-, Unterart- und/oder Herkunftsvoraussetzungen. In Underworld bleiben 45 allgemein zugänglich, 147 sind klassengebunden, 16 besitzen Fraktionsvoraussetzungen (8 überschneiden sich). Bereits gelernte Altfähigkeiten bleiben nutzbar.
- Ausrüstung kann gelegentlich Klassen-, Fraktions- bzw. Speziesvoraussetzungen besitzen; die meisten Drops bleiben offen. Die Voraussetzungen werden serverseitig geprüft und in der Oberfläche angezeigt.
- Spielsysteme: Rekrutierung, Progression/Sandbox/Custom Game, Ausrüstung und Sets, Team- und Fraktionssynergien, Talente, Mastery, Beziehungen, Kampagne, Arena, Survival, Training, Dungeons/Bosse, mehrstufige Raids, Tower, Bounties, Daily/Weekly Challenges, Expeditionen, Contracts, Achievements, Login-Rewards, Markt, Werkstatt, Auto-Battle, Auto-Farming, Statistiken und portables Profil-Backup.

- **Tides of Fortune:** maritime Welt mit zwölf eigenständigen Mächten, vier Spezies, Piratenklassen, Schiffen, Mannschaften und Expeditionen.
- **Ascendant:** Supermenschen, unabhängige Kräfteursprünge, Gesinnungen und Organisationen, Aliasse, Kostüme, Awakening, Nemesis und Krisen.
- **Ashes of Humanity:** zwölf politische Gemeinschaften, acht Abstammungen, 20 Klassen, 380 Fähigkeiten, 40 Missionen, eigene Zuflucht mit 14 Gebäuden, begrenzter Ressourcenproduktion und Charakterzuweisungen, Umweltbedingungen, Mutationen, Fahrzeuge und Konvoiexpeditionen.
- **Embers of Resistance:** historisch inspirierte fiktive europäische Widerstandsnetzwerke von 1939–1945; Hilfe, zivile Solidarität, Moral, regionale Fortschritte und Charakterbiografien. Das Spiel ist keine historische Rekonstruktion oder praktische Anleitung.
- **The Grand Debate:** gewaltfreie philosophische Debatten, zwölf antik inspirierte Schulen, strukturierte Argumente, Evidenz, Erkenntnis, Kohärenz, Publikumseinfluss, gemeinsame Erkenntnis, Akademie und Mentoring. Historische Referenz und fiktive Spielmechanik sind getrennt.
- **Celestial Bureaucracy:** satirische, vollständig fiktive Jenseitsverwaltung mit unabhängigen Existenzformen und Abteilungen, Genehmigungsprozessen, Berufskarrieren und Verwaltungsbegegnungen.
- **Midnight Society:** eigenständige Retro-Agentenwelt mit zwölf Organisationen, 30 Klassen, 540 Fähigkeiten, 50 Missionen, zwölf mehrstufigen Pfaden, 16 Bossen und acht Raids. Agentendossiers, Intel, Exposure, Influence, 18 Kontakte und alternative Missionsziele.
- **The Dreaming:** surreale Traumwelt mit eigenständigen Existenzformen, Emotions- und Symbolaffinitäten, Luzidität, befristeten Regeln und verschachtelten Begegnungen. Fiktionale Spielmechaniken, keine Aussagen über wirkliche Träume.
- **Dead Man’s Frontier:** 12 Spezies, 72 Unterarten, 12 unabhängige Fraktionen, 26 Klassen, 550 Fähigkeiten, 50 Missionen, taktische Duelle, Resolve/Dread, acht Zeitphasen, reversible Pakte, verfluchte Relikte, Ruf und regionale Ereignisse.
- **Globale Bildverwaltung:** vor dem Login für alle einundzwanzig Welten, fehlende Cover, Gegnerbilder, Hintergründe und Icons in einer persistenten Queue. Standardmäßig ohne Profil und Schlüssel; optionaler Schutz über `WB_ART_REQUIRE_OPERATOR_KEY=true` in `.env`. Keine privaten Bilder werden verändert.
- **Microcosmos:** 16 fiktionale mikroskopische Gruppen, 256 Formen, 24 Klassen, Evolution, Sekundärressourcen, zeitlich begrenzte Unterstützungseinheiten, Symbiose, Kolonien und mikroskopisches Kompendium.
- **Wild Dominion:** ausschließlich nicht vermenschlichte Tiere, 16 Tiergruppen, Arten und Rassen, natürliche Anpassungen statt konventioneller Ausrüstung, Instinkttraining, Lebensräume, Bewegungsarten und ein eigenes Bestiarium.
- **Individualisierung:** neue Charaktere erhalten optional Traits und Attributspotenzial; bestehende Charakterwerte bleiben unverändert.
- **Asset-Vorschau:** repräsentative Pilotbilder vor einer ausdrücklich bestätigten Massengenerierung.
- **Galactic Dominion:** eigene Space Opera, 16 Spezies, 12 unabhängige galaktische Mächte, neue Klassen, Ressourcen, Fähigkeiten, Drohnen, Implantate, Kampagne und Endgame.
- **Portraits und Generierung:** überarbeitete Speziesanatomie, Diagnose im FLUX-Labor, selektive Neugenerierung und serverseitige Zeitabschätzung. Keine automatische Bildersetzung.

## Last Broadcast

Die neunzehnte Welt ist ein eigenständiges, analoges Fernsehuniversum der 1980er-Jahre. Nachrichtensprecher, Zeichentrickfiguren, Puppen und fiktive Filmmonster begegnen sich in Programmwechseln, Signalstörungen und Genres. Ein eigener Sender, mehrstufige fiktive Produktionen, ein optionaler Programmplan und ein restaurierbares VHS-Archiv ergänzen die regulären RPG-Systeme. Das Bildkonzept berücksichtigt die Existenzform, sodass Zeichentrickfiguren und Puppen nicht versehentlich als fotografierte Menschen erscheinen. Es gibt keine realen Werbeeinblendungen oder echte Sendungsmitschnitte.

## Great Expedition

Die achtzehnte Welt spielt in einem eigenständigen fiktionalen Abenteueruniversum der Zwischenkriegszeit. Mehrstufige Reisen, Versorgung, Entdeckungsjournal, Fundstückforschung und eigene Museumssammlungen ergänzen die regulären RPG-Systeme. Kulturelles Erbe kann als dokumentierter Fund, Replik oder Leihgabe erfasst werden. Übernatürliche Funde sind eindeutig fiktional.

## Start mit Docker (Linux/Windows mit Docker Compose)

ZIP in einen **eigenen Ordner** entpacken. Docker muss installiert und gestartet sein.

```bash
cp .env.example .env
docker compose up -d --build
```

Aufrufen: **http://localhost:61984**. Bei einer parallelen Underworld-Installation einen anderen freien Port in `.env` setzen (`UD_PORT`). Standardmäßig nur lokal gebunden. Keine Internetverbindung für das laufende Spiel erforderlich. Der erstmalige Build lädt Docker-Images und Paketabhängigkeiten, falls diese nicht bereits lokal vorliegen.

Registrierung: Spielwelt dauerhaft auswählen, Sandbox oder Progression wählen, Account erstellen.
Andere Spielwelt = neuer Account. Progression startet standardmäßig mit zehn Standard-Rekrutierungen; Sandbox bleibt frei. Die Oberfläche zeigt das gewählte Modul und dessen Darstellungsregeln an.

### Bestehende Underworld-Dynasty-Installation
**Nicht das alte Volume löschen.** Siehe [Migration](MIGRATION.de.md). Am sichersten zunächst separater Start plus Profilexport/-import in ein neues passendes Underworld-Profil. Alternativ wird auf einer Kopie der bisherigen SQLite-Datenbank die bestehende Installation automatisch migriert; ein SQLite-Sicherungsstand wird vor der Schemaänderung erstellt. Die alte Welt und die IDs bleiben bestehen.

### Update von Worldbound 1.15.x

Vor dem Update Profil und Datenverzeichnis sichern. Das Update-Archiv in den vorhandenen Projektordner entpacken (keine eigenen Daten, generierten Bilder oder .env löschen); anschließend `docker compose up -d --build`. Die Datenbankmigration legt bei Bedarf automatisch eine SQLite-Kopie an. Details in [Update-Anleitung 1.17](UPDATE-1.17.de.md) und [Migration](MIGRATION.de.md).

## Optionaler automatischer Installer
Linux: `./install.sh`. Windows: `.\install.ps1` in PowerShell. Optionen für vollständige Installation mit GPU und ComfyUI, bereits vorhandene Modelle, externe ComfyUI-Instanz oder Mock. Python 3 auf dem Host und Docker werden vorausgesetzt; fehlende System- oder Treibervoraussetzungen werden erklärt, nicht ungefragt geändert. Modelle werden separat geladen und geprüft. Es gibt keine Modellgewichte in den Release-ZIPs.

## Lokale KI
Wie bisher: externe ComfyUI-Installation auf dem Haupt-PC, z. B. RTX 4090, erreichbar über `http://host.docker.internal:8188`. In ComfyUI-Portzugriff nur für dein lokales vertrauenswürdiges Netz freigeben. Die Engine nutzt weiterhin die extern editierbaren Workflow-JSONs und den vorhandenen optionalen Custom Node `comfy_custom_nodes/underworld_text`. GPU-Modelle liegen entweder in deiner externen ComfyUI-Installation oder im optionalen, separaten ComfyUI-Docker-Container.

Bei einer herkömmlichen Installation bleiben Patricks bewährte Live-Defaults erhalten: FLUX Schnell Q6_K / FP8-T5, 256 × 256, 4 Steps, CFG 1, Qwen2.5 3B; vorhandene Profile behalten ihre Einstellungen. In Settings Verbindung prüfen und Testgenerierung starten. Bei Bedarf `Mock` wählen (keine echte KI-Inferenz, nützlich für Offline-Tests ohne GPU). Aktuelle GGUF-, Safetensors- und FP8-Workflows bleiben erhalten; ein LLM-Server ist nicht erforderlich.

Managed installations recommend the quantized Qwen2.5 7B model for suitable GPUs (e.g. the 24 GB profile). Art Direction offers per-world defaults and custom style/category overrides, LoRA chains/presets, workflow-based FLUX parameters and LLM presets/prompt templates; the labs preview and test exact configurations. The worker serializes expensive generation. Shared variants are retained; legacy images and manual uploads are not erased by style changes. In Art Direction, **Regenerate all** optionally includes reusable module images and personal roster portraits, equipment and the profile avatar. A persistent plan gradually fills the queue and activates new variants only on success. Existing manually uploaded images are skipped by default.

Shared Assets: automatisch generierte **weltweite Icons, feste Gegnerportraits und Schauplatzbilder** im jeweiligen Modulordner; eigene Charaktere, Inventargegenstände, Profilbilder und benutzerspezifische Uploads bleiben im Profil. Eigene Bild-Uploads haben Vorrang. Kleine Bildgrößen und JPEG-Komprimierung bleiben erhalten. Vollständiges Backup des Modulordners mitnehmen, wenn generierte Modulbilder zwischen Rechnern übertragen werden sollen.

## Dokumentation
- [Update 1.17](UPDATE-1.17.de.md)
- [Prüfbericht 1.17](WORLDBOUND-1.17-TESTS.de.md)
- [Last Broadcast: Art Direction](LAST-BROADCAST-ART.de.md)
- [Update 1.16](UPDATE-1.16.de.md)
- [Museum, Forschung und Fundstücke](DISCOVERY-MUSEUM.de.md)
- [Great Expedition – Art Direction](GREAT-EXPEDITION-ART.de.md)
- [Expedition journeys](EXPEDITION-JOURNEYS.de.md)
- [Expedition identities](EXPEDITION-IDENTITIES.md)
- [Prüfbericht 1.16](WORLDBOUND-1.16-TESTS.de.md)
- [Installation in English](INSTALLATION.en.md)
- [Traits und Attributspotenzial](INDIVIDUALIZATION.de.md)
- [Expeditionsmittel, Schiffe und Mannschaften](EXPEDITION-VEHICLES.de.md)
- [Asset-Vorschau-Galerie](ASSET_PREVIEWS.de.md)
- [Update 1.7](UPDATE-1.7.de.md)
- [Zuflucht, Ressourcen und Charakterzuweisungen](SETTLEMENT.md)
- [Umweltbedingungen](ENVIRONMENT-HAZARDS.md)
- [Gebäudebilder](SETTLEMENT-ART.de.md)
- [Testbericht 1.7](WORLDBOUND-1.7-TESTS.de.md)
- [Identität und Kostüme](IDENTITY_COSTUMES.de.md)
- [Awakening und Chroniken](AWAKENING-CHRONICLE.de.md)
- [Nemesis und Stadtkrisen](NEMESIS-CRISES.md)
- [Kombinierte Kampfeffekte](COMBAT-COMBINATIONS.md)
- [Release-/Testbericht 1.6](WORLDBOUND-1.6-TESTS.de.md)
- [Update 1.4](UPDATE-1.4.de.md)
- [Release-/Testbericht 1.4](WORLDBOUND-1.4-TESTS.de.md)
- [Generische Schutzpatrone und Gunst](PATRONS.md)
- [LLM-Einstellungen](LLM-SETTINGS.de.md) / [English](LLM-SETTINGS.md)
- [Art Direction und Bildvarianten](ART-DIRECTION.de.md) / [English](ART-DIRECTION.md)
- [FLUX und LoRA](FLUX-LORA.md)
- [Automatische Installation und Diagnose](DEPLOYMENT.de.md) / [English](DEPLOYMENT.en.md)
- [Third-party components and licenses](THIRD-PARTY.md)
- [Contributing](../CONTRIBUTING.md)
- [Installation](INSTALLATION.de.md)
- [Migration und Backups](MIGRATION.de.md)
- [Neue modulare Systeme 1.2.0](ENGINE-1.2.de.md)
- [Crafting, Sockel und Verzauberungen](CRAFTING.de.md)
- [Arcane Realms: Völker, Klassen, Fähigkeiten und Talente](ARCANE-CHARACTERS.de.md)
- [Arcane Realms: Balancing und Stichproben](ARCANE-BALANCE.de.md)
- [Ressourcen und Beschwörungen](combat-resources-summons.md)
- [Release-/Testbericht 1.2](WORLDBOUND-1.2-TESTS.de.md)
- [Neue modulare Systeme 1.1.0](ENGINE-1.1.de.md)
- [Ausrüstung, Kategorien und Werkstatt](EQUIPMENT.de.md)
- [Talentgraphen und Effektdefinitionen](talent-graphs.md)
- [Modding-Handbuch](MODDING.de.md)
- [Engine-Architektur](WORLDBOUND-ARCHITECTURE.de.md)
- [Modul-Weltinhalte](WORLD-CONTENT.de.md)
- [Modern-Horror-Kampfregeln](HORROR-COMBAT.de.md) und [Balance-Audit](HORROR-BALANCE.de.md)
- [Theme-Format](THEMES.md)
- [KI-Generierung und gemeinsame Assets](GENERATION.de.md)
- [Release-/Testbericht 1.1](WORLDBOUND-1.1-TESTS.de.md)
- [Namenskonventionen und historische Gestaltung](ARENA-CHARACTERS.de.md) sowie [Arena-Balancebericht](ARENA-BALANCE.de.md)
- [Release-/Testbericht 1.0](WORLDBOUND-TESTS.de.md)
- [Vorherige Underworld-Anleitung mit allen bestehenden Systemen](UNDERWORLD-1.7.2.de.md)
- [Changelog](../CHANGELOG.md)

`module-template/` enthält eine kommentierte, installierbare Vorlage. Sie wird außerhalb von `modules/` nicht erkannt. Der Modulkatalog akzeptiert nur validierte, kompatible Datenmodule; unbekannte Effektoperationen werden abgelehnt. Neue Module per Hostordner hinzufügen und Dienst neu starten, ohne Image-Neubau.

Die Engine simuliert ein vollständig fiktives Rollenspiel. Die KI erzeugt Darstellung und erzählerische Inhalte, nicht frei erfundene Spielregeln oder numerische Kampfeffekte.


## Celestial Bureaucracy

- [Modul](../modules/celestial-bureaucracy/README.md)
- [Testbericht 1.13](WORLDBOUND-1.13-TESTS.de.md)
- [Karriereidentitäten](CAREER-IDENTITIES.md)
- [Abteilungsbüro](DEPARTMENT-BUREAU.de.md)
- [KI-Bilder](CELESTIAL-ART.de.md)

## The Grand Debate

- [Moduldokumentation](../modules/the-grand-debate/README.md)
- [Testbericht 1.15](WORLDBOUND-1.15-TESTS.de.md)
- [Embers: historische Einordnung](EMBERS-HISTORICAL-CONTEXT.de.md)
- [Embers: Art Direction](EMBERS-ART.de.md)
- [Teamunterstützung](TEAM-SUPPORT-RULES.de.md)
- [Regionale Kampagne](REGIONAL-CAMPAIGN.de.md)
- [Persönliche Hintergründe](PERSONAL-BACKGROUNDS.md)
- [Testbericht 1.14](WORLDBOUND-1.14-TESTS.de.md)

- [Argumentationsregeln](DEBATE-RULES.de.md)
- [Intellektuelle Identitäten](INTELLECTUAL-IDENTITIES.md)
- [Akademie und historische Referenz](SCHOLARLY-ACADEMY.de.md)
- [Art Direction](GRAND-DEBATE-ART.de.md)
