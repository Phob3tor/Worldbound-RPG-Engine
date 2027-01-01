# 1.21.0 – Fluid Experience (2027-01-01)

- Packaging correction: release archives now explicitly store 0644 source/asset permissions and 0755 shell scripts; Docker also normalizes bundled source access before dropping root privileges. No gameplay or database changes.

- Performance: paginated equipment and loot gallery queries, compact character picker, bounded list media requests, owner-scoped thumbnail validation, conditional requests, two measured SQLite indexes, bounded statistics and in-flight API deduplication.
- Equipment: optional strategy-based recommendations with actual before/after comparison, guarded atomic application, locked/favorite protection, selectable suggestions and batch previews.
- Quality of life: saved filters, editable team presets, live synergies, consolidated rewards, personal statistics, global search, grouped navigation, profile preferences, configurable dashboard and combat presentation.
- Technical diagnostics: redacted bounded logs/timings, connection and queue status, per-world storage totals, safe temporary-file cleanup preview and explicit execution, individual retry/cancel where supported.
- All 21 worlds retained, no change to authored gameplay data or automatic image regeneration. Additive database revision `0024_engine1210`; local port 61984 unchanged. See [verification](docs/FLUID-TESTBERICHT.de.md).

# 1.20.0 – Creative Freedom (2027-01-01)

- Third permanent profile mode, Custom Game: dynamic exact rarity probabilities, individual pity, one-time starting resources, configurable reward chances/amounts, difficulty presets and custom bounds, profile-local versioned rules and presets.
- Account/module compatibility validation and immutable accepted recruitment and battle snapshots.
- All 21 worlds: visual identity and setting-aware natural-language prompts, age distributions, asset composition and local narrative prompts. Existing characters, artwork and settings remain intact.
- Prompt Inspector with actual composed graph, metadata, previous prompt comparison and explicit targeted regeneration.
- Additive migration marker, updated module template, preserved user workflow/custom module files, same local port 61984.

# 1.19.0 – Neon Divide (2027-01-01)

- Twenty-first world: original cyberpunk megacity, twelve body forms, 72 subtypes, twelve independent affiliations, thirty classes and 540 authored class abilities.
- Optional cyberware system with independently managed implants, anatomical slot and capacity restrictions, wear, bounded bonuses, reversible grants, presets and organic alternatives.
- Opt-in fictional digital encounters and resources, city districts, settlements and shared art, actual body morphology and installed exterior components in portrait prompts.
- Global data-driven recruitment odds and capped pity; preserve all existing recruits, paid queue jobs and profile data. Twenty prior progression files intentionally updated; existing workflows retained.
- 10,000 completed combat simulations, 13.2 million recruitment draws, 20 migrated legacy profiles, and production-browser checks.
- Database revision 0022. See [update guide](docs/UPDATE-1.19.de.md) and [detailed verification report](docs/WORLDBOUND-1.19-TESTS.de.md).

# 1.18.0 – Behind the Curtain (2027-01-01)

- Twentieth setting: **Carnival of Shadows**, an original Victorian gothic fantasy of performers and supernatural curiosities.
- Thirty classes, fourteen existence forms, twelve independent troupes and 540 class abilities.
- Grand Performances, Grand Tours, facilities, equipment and a cabinet for masks, relics and programmes.
- Global and personal art direction rule manager with scoped selectors and explicit previews and regeneration.
- New optional content contracts; unchanged existing module files and workflows.
- Database revision 0021.

# 1.17.0 – Please Stand By (2027-01-01)

## Last Broadcast

- Neunzehnte Welt: ein originäres, fiktives analoges Fernsehuniversum der 1980er-Jahre mit 30 Klassen, 540 Fähigkeiten, zwölf Senderfraktionen, 14 Existenzformen und 84 Unterarten; 50 Kampagnenmissionen, 16 Bosse und acht Raids.
- Programmwechsel, Signalstabilität, fiktive Werbepausen und Publikumseffekte ergänzen rundenbasierte Kämpfe. Reale Werbung oder Medieninhalte werden nicht verwendet.
- Eigene Sendestation mit 15 ausbaubaren Studios, zwölf Produktionsgenres, neun Stufen, 108 Ereignisvorlagen, acht Sendezeitfenstern und restaurierbaren TV-Archivobjekten in zehn Kategorien erweitern die optionalen RPG-Systeme.
- Rollen- und darstellungsformspezifische Art Direction, natürlich formulierte Prompts und bestehende ComfyUI-/LoRA-Konfiguration. Kein automatischer Ersatz bestehender Bilder.
- Korrigierter Kontrast in Tides of Fortune; übrige bereits ausgelieferte Moduldefinitionen unverändert.
- Revision 0020, Sicherungs- und Updatepfad; die bestehenden Konten und Spielstände bleiben ihren Welten zugeordnet.
- 10.000 tatsächliche Kampfsimulationen (733.362 Aktionen), 1.000 Produktionen, 28 Programm-Stresstests, alle 540 Fähigkeiten einzeln geprüft; Migration aller 18 vorherigen Welten und bisherige Spielstände geprüft. Details und Hardwaregrenzen im [Prüfbericht](docs/WORLDBOUND-1.17-TESTS.de.md).

# 1.16.0 – Age of Discovery (2026-12-31)

- Global image management is available before login without any key by default; installation operator protection remains an explicit opt-in.

## Great Expedition

- Achtzehnte eigenständige Welt: historisch inspirierte Abenteuer der Zwischenkriegszeit und originäre übernatürliche Wesen.
- Mehrstufige interaktive Expeditionen mit übersichtlicher Versorgung, optionaler Automatik, Entscheidungen, regionalen Freischaltungen und einem Entdeckungsjournal.
- Optionales Museumssystem mit prozeduralen, fiktionalen Fundstücken, Provenienz, unbekannten Eigenschaften, Forschung und Restaurierung. Bilder entstehen erst für tatsächlich entdeckte Objekte.
- Bestehende regionale Umweltbedingungen, Hauptquartierentwicklung, historische Fahrzeugflotte und klassenspezifische Ausrüstung.
- Engine-Erweiterungen sind optional; die SQLite-Revisionsmarke 0019 sichert zuerst den vorhandenen Datenbestand. Keine automatische Medienneugenerierung.

# 1.15.0 – Embers of Resistance (2026-12-31)

- Siebzehnte Welt mit 12 Widerstandsnetzwerken, 30 Klassen, 540 Fähigkeiten, 84 Traits, regionalen Namensregeln und unabhängiger Herkunft und Berufsgeschichte.
- 10 Kapitel mit 50 Missionen, gewaltfreie humanitäre Aufgaben, unterstützende Teamressourcen, Kooperation, Moral und abstrakte psychologische Effekte ohne HP-Schaden.
- Regionaler Kampagnenfortschritt, 12 Einrichtungen, 72 einmalige Meilensteine, fiktive Charakterchroniken, persönliche Erinnerungsstücke und zeitgenössisch inspirierte Bildsprache.
- Bulk-Bildaufträge laufen serverseitig automatisch über mehrere begrenzte Chargen weiter, auch ohne geöffnetes Browserfenster. Bestehende Warteschlangenlimits bleiben erhalten; Pause, Fortsetzung, Abbruch und einzelne Fehler bleiben kontrollierbar.
- Optional deklarative Engine-Mechaniken und SQLite-Revisionsmarke 0018, ohne automatische Neugenerierung vorhandener Medien.

- 10.000 echte Begegnungen (1.105.638 Aktionen), 706 eindeutige Regressionstests (eine korrigierte ältere Testfixture erneut bestanden), 16 reale Upgrade-/Portable-Rundläufe und vier Chromium-Prüfungen; Balancing-Unterschiede und Hardwaregrenzen im [Testbericht](docs/WORLDBOUND-1.15-TESTS.de.md).

# 1.14.0 – The Pursuit of Wisdom (2026-12-31)

## The Grand Debate

- Sechzehnte eigenständige Welt: zwölf historisch inspirierte philosophische Schulen, 30 Klassen, 540 Fähigkeiten, kulturelle Namenspools und unabhängig konfigurierte Herkunft und intellektuelle Interessen.
- Gewaltfreie Debatten mit Resolve, Evidence, Insight und Coherence; separater Publikumseinfluss. Mehrstufige Argumente, überprüfbare Fehlerbedingungen, sieben Begegnungsformate und gemeinsame Erkenntnis.
- Akademie, Mentoring, fiktive Werke mit begrenzten Boni, getrenntes quellenbasiertes historisches Kompendium. Klassisch inspirierte Ölmalerei, alternative Stile und kompakte geteilte Bildbibliothek.
- 50 Missionen in zehn Kapiteln, mehrstufige Symposien und philosophische Herausforderungen.
- Alle neuen Mechaniken sind optional und deklarativ. Revision 0017 aktualisiert nur die SQLite-Revisionsmarke nach einem geprüften Backup; keine automatische Regenerierung von Medien und keine Änderung bestehender Charaktere.
- Installations-, Modding-, Modul- und Testdokumentation aktualisiert.
- 10.000 echte Debatten (1.071.347 Aktionen, 140.044 vollständige Argumentationsketten), 180 zusätzliche fokussierte Simulationen, 665 eindeutige Regressionstests und 15 reale Upgrade-/Portable-Rundläufe; verbleibende Balancing-Unterschiede und Hardwaregrenzen im [Testbericht](docs/WORLDBOUND-1.14-TESTS.de.md).

# 1.13.0 – Pending Approval (2026-12-31)

## Celestial Bureaucracy

- Fünfzehnte eigenständige Welt: originäre, fiktive Jenseitsverwaltung mit 14 Existenzformen, 84 Unterarten/168 Gestalten, 12 unabhängigen Abteilungen, 30 Klassen, 540 unterschiedlichen Fähigkeiten, 12 Karrieregraden und kulturellen Namenslisten.
- Zwölf mehrstufige Antragstypen mit Approval, Paperwork, Karma, Zuständigkeiten, Unterschriften, Fristen, begrenzten Einsprüchen/Audits und beschränkter Ausschussbildung. Alternative Missionsziele und Verhandlungen nutzen dieselben Kampfzustände.
- 16 Regionen, zehn Kapitel/50 Missionen, acht Dungeons, 16 Bosse, acht Raids, 40 Tower-Ebenen, zwölf Expeditionen und sechs Verwaltungs-Herausforderungen.
- Zwölf Büroräume, 36 Arbeitsaufträge, Abteilungsruf, kollegiale Beziehungen und Regelhandbuch; 96 Kataloggegenstände, zwölf Ausrüstungsslots, 36 Rezepte, 43 Talentbäume, 24 Traits und acht bedingte Relikte.
- Neun Artstyle-Presets, 30 Offline-SVG-Hintergründe, geteilte Formulare, Zuständigkeitsicons und Siegel. Compact reduziert den Gegnerportrait-Pool von 853 auf 517. Anatomisch spezifische Promptregeln gelten auch für nicht-humanoide Wesen und geschlechtslose Darstellungen.
- Fünf Oberflächensprachen mit zentralen übersetzten Begriffen, englischem Fallback für nicht vollständig lokalisierte lange Inhalte.

## Engine und Upgrade

- Optionale deklarative Antragsprozesse, Karriereidentitäten und Verwaltungsaufträge. Module ohne diese Definitionen bleiben bei ihrer bisherigen Spielmechanik.
- Revision 0016 sichert die vorhandene SQLite-Datenbank vor dem Upgrade, ohne gespeicherte Spielzustände automatisch umzuschreiben. Bereits generierte Assets, lokale KI-Konfigurationen, frühere Hotfixes und Workflows werden beibehalten.
- 10.000 echte reguläre Kampfsimulationen (910.745 Fähigkeitsaktionen), weitere 300 komplexe Prozesse/Verhandlungen, 14 reale Upgrade-/Portable-Rundläufe und drei Chromium-Prüfungen bestanden; 620 eindeutige Regressionstests (fünf korrigierte Fälle erneut bestanden). Balancing-Ausreißer werden ausdrücklich dokumentiert.
- Aktualisierte modulare Vorlage, Upgrade- und Modding-Dokumentation. Reproduzierbare Ergebnisse und verbleibende Hardwareprüfungen stehen im [Testbericht](docs/WORLDBOUND-1.13-TESTS.de.md).

# 1.12.0 – Secrets Never Sleep (2026-12-31)

## Midnight Society

- Vierzehnte eigenständige Welt: fiktionaler Retro-Thriller der 1960er/1970er, 30 Berufs-/Charakterklassen, 540 originäre Fähigkeiten, zwölf Organisationen, 41 Zustände, 15 Ausrüstungsslots, 120 Kataloggegenstände, 42 Talentbäume, 24 Traits und 45 Handwerksrezepte.
- 16 internationale Schauplätze, zehn Kapitel/50 Missionen, 16 Bosse, acht Raids, zwölf klassifizierte Operationspfade, 40 Tower-Ebenen, zwölf Expeditionen und 16 wiederkehrende Krisen; zehn Fahrzeugtypen mit sieben Crewrollen.
- Modulare Agentendossiers, kulturelle Namenspools, berufliche Herkunft und Deckidentitäten, optionale Loyalität und eigene Portraitvarianten.
- Begrenzte Intel-, Exposure- und Influence-Werte, alternative Missionsziele, Verhandlungen, verzweigte mehrphasige Missionen und Vorbereitungseffekte. Die Mechaniken behandeln ausschließlich fiktionale abstrakte RPG-Werte.
- Persistentes Netzwerk mit 18 Kontakten und neun Abteilungen, bedingte Freischaltungen, einmalige Erstabschlussbelohnungen und klassifiziertes Archiv.
- Neun Artstyle-Presets, 30 neue Hintergrundmotive mit lokalen SVG-Fallbacks, gemeinsame Kontakt- und Fahrzeugbilder; professioneller Compact-Pool ohne kombinatorische Multiplikation.
- Deutsch, Englisch, Französisch, Spanisch und Italienisch; zentrale Begriffe übersetzt, nicht vollständig lokalisierte lange Inhalte mit englischem Fallback.

## Engine und Upgrade

- Optionale deklarative Ressourcen-, Identitäts-, Netzwerk-, Missions- und Verhandlungssysteme; bisherige Welten benötigen keine neuen Definitionen.
- Revision 0015 erstellt eine konsistente SQLite-Sicherung vor Upgrade, ohne vorhandene Zustände umzuschreiben. Workflows, Modell-Defaults, private Medien und vorherige Hotfixes bleiben erhalten.
- 10.000 tatsächliche reguläre Kampfsimulationen (1.101.241 Fähigkeitenaktionen), 300 zusätzliche Operations-/Verhandlungsbegegnungen, 14 Zieltypen geprüft; 13 echte Upgrade-/Portable-Rundläufe und drei Chromium-Prüfungen bestanden. 585 eindeutige Regressionstests erfolgreich (zwei zunächst fehlgeschlagene Registry-Fälle im frischen Finalstand erneut bestanden). Balancing-Ausreißer werden ausdrücklich dokumentiert.
- Aktualisierte modulare Vorlage, Installations- und Modding-Dokumentation. Details und reproduzierbare Prüfungen in [Testbericht](docs/WORLDBOUND-1.12-TESTS.de.md).

# 1.11.0 – Beyond the Waking World (2026-12-31)

## The Dreaming

- Dreizehnte eigenständige Welt: 16 Existenzformen mit 112 Unterarten und 224 visuellen Gestalten, 12 unabhängige Traumzirkel, 30 Klassen, 592 Fähigkeiten, 41 Zustände, 42 Talentbäume, 80 Ausrüstungsgrundtypen und 12 Handwerksmaterialien.
- 16 Traumregionen, 10 Kapitel mit 50 Missionen, 16 Bossbegegnungen, acht mehrphasige Raids, acht verlorene Traumorte, 40 Tower-Ebenen, 12 Expeditionen und 16 wiederkehrende Krisen.
- 12 Emotionen und 40 Symbole, primäre/sekundäre Resonanzen, kulturelle Einzelnamen, alternative Gestalten, eine fiktionale narrative Identität mit Ursprung und Erinnerungsfragment. Herkunft, bevorzugte Region, Fraktion und Spezies sind getrennte Achsen.
- Luzidität als Sekundärressource, globale und individuelle Stabilität, zwölf befristete Traumregeln, sechs benannte Ebenentypen sowie begrenzte False Awakenings. Zusätzliche Regelwirkungen besitzen feste Kosten und Limits.
- Neun wiederkehrende Traumpfade, drei Herangehensweisen, deterministische Abzweigungen und ein einmaliges symbolisches Erinnerungsstück. Dream Composer erstellt speicherbare, wiederholbare Trainingsbegegnungen (keine ökonomischen Vorteile).
- Lokales Traumtagebuch mit Entdeckungen, Begegnungschronik, gemeinsamen Erinnerungen und privaten Notizen. Notizen werden niemals an das LLM übergeben.
- Cinematic Surrealism als modulbezogener Standard, zehn alternative Stile, anatomisch priorisierte visuelle Prompts, geteilte Icons/Hintergründe und private optionale Alternativportraits. Detaillierte und kompakte visuelle Pools vermeiden Klassen-Kombinationsmultiplikatoren.
- Fünf Oberflächensprachen mit übersetzten zentralen Begriffen; nicht übersetzter umfangreicher Inhalt nutzt Englisch als Fallback.

## Engine und Upgrade

- Optionale deklarative Begegnungsregeln, deterministische Prioritäten, Konflikte, Aktivierungsgrenzen, Phasensnapshots und aufgelöste Kampfform-Portraitzuordnung.
- Erweiterte Gruppen/Synergien als kombinierbare, validierte Identitätsdimensionen, ohne hartcodierte Modulabhängigkeit.
- Persistente, validierte Szenario-Pfade mit Owner-Isolation, separaten privaten Entdeckungen und portablen Backups.
- Die ComfyUI-Textvalidierung unterstützt definierte Einzelnamen; Modell-, Workflow- und globale KI-Defaults bleiben unverändert.
- Revision 0014 mit konsistenter SQLite-Sicherung vor Upgrade, keine Änderung der bisherigen gespeicherten Zustände. Alle drei 1.10-Hotfixes bleiben enthalten.
- 10.000 vollständige reguläre Kampfsimulationen, 854.970 Fähigkeitsaktionen, 300 Schicht-/Regel-Stresstests und 32 Bosskämpfe; zwölf Upgrade-Szenarien und beide finalen Chromium-Prüfungen bestanden.
- Details und reproduzierbare Testresultate im separaten 1.11-Testbericht; reale CUDA/FLUX/LLM-Inferenz bleibt auf Zielhardware zu validieren.

# 1.10.0 – Beyond the Last Horizon (2026-12-31)

## Dead Man’s Frontier

- Zwölfte eigenständige Welt: 12 Spezies, 72 Unterarten/144 visuelle Formen, 12 unabhängige Fraktionen, 26 Klassen, 550 Fähigkeiten, 50 Statusdefinitionen und 38 Talentbäume.
- 10 Kapitel mit 50 Missionen, 20 Bosse, 10 Raids, 40 Tower-Ebenen, 12 Expeditionen und 10 Regionen mit 20 Ereignissen.
- Zwei unabhängige Ressourcen Resolve/Dread, acht zeitliche Umgebungsphasen, echte taktische Duelle, optionale Missionsziele einschließlich Mehrwellen, Schutz und Überleben.
- Sechs reversible Pakte mit drei Entwicklungsstufen, sieben verfluchte Relikte, fünf getrennte Rufachsen, regionale Händlerboni, dynamische Steckbriefe und wiederkehrende Rivalen.
- Eigene Art Direction, kulturelle Namen, Spezies- und Formprompts, echte Frontend-Texte statt generierter Schrift.

## Engine und Bildverwaltung

- Portrait-Pool-Hotfix: In allen zwölf Modulen wählbarer detaillierter oder kompakter Gegnerpool. Kompakte Pools behalten visuelle Identitäten (Spezies, Unterart, Form, Geschlecht) bei, reduzieren Varianten und verwenden passende vorhandene Portraits im Kampf. Einstellung im Spiel sowie global pro Modul; unveränderte Named/Campaign/Custom-Portraits.

- Rekrutierungs-Hotfix: Modul-Content-Reader für die Biografieauswertung importiert. Retry behält den bereits generierten Charakter und sein Bild sowie bezahlte Ziehungen.

- Frontend-Hotfix: Die linke Markenfläche beginnt im Anmelde- und Registrierungsbildschirm auf Viewport-Höhe oben und bleibt bei Scrollen sichtbar; mobile Einspaltenansicht bleibt normal scrollbar.

- Spielprofilunabhängige Operator-Einstellungen direkt am Login; mehrere oder alle Welten nach Asset-Kategorie auswählen. Gemeinsame kanonische Cover, Gegnerporträts, Hintergründe und Icons; fehlende Bilder als Standard.
- Persistente Queue mit Fortschritt, ETA, Pause, Resume, Abbruch, Retry und expliziter Ersetzung bereits generierter gemeinsamer Assets. Private Bilder bleiben unverändert.
- Neu eingeführte Mechaniken sind deklarativ und optional. SQLite-Revision 0013, weiter kompatible Workflows, Modulvorlage und Installer. Operator-Schlüssel wird vom Installer für neue Installationen erzeugt, sofern kein starker Schlüssel vorhanden ist.

# 1.9.0 – Invisible Frontiers (2026-12-31)

## Microcosmos

- Eigenständige abstrakte mikroskopische RPG-Welt mit 16 Gruppen, 256 Formen, 24 Klassen, 504 Fähigkeiten, 12 Lebensräumen, 8 Kapiteln/40 Missionen, 16 Bossen und 8 Raids. Keine biologischen Realweltverfahren, keine medizinische Simulation.
- Morphologiegebundene Anpassungsslots, sekundäre Ressourcen, zeitlich begrenzte Unterstützungseinheiten und mikroskopisches Kompendium mit Sammel-Achievements.
- Sieben verzweigte Evolutionspfade, über Kampfeinsätze erarbeitete Symbiose-Boni und sechs persistente Kolonie-Schwerpunkte mit Ressourcen, Forschung und geteilten Symbolassets.
- Acht Mikroskopie-Artstyles, nicht-menschliche Porträtprompts und freiwillige Mutation/Porträt-Neugenerierung über lokale ComfyUI.

## Optionale generische Engine-Systeme

- Konfigurierbare Sekundärressourcen, Ressourcenübertragung, passives Ressourcenmanagement und beschränkte temporäre Unterstützer.
- Moduldefinierte Evolutionspfade, Team-Symbiose und persistente Gruppen; begrenzte Boni, Account-Isolation, Import/Export und Vorlage.
- SQLite-Revision 0012: vorhandene JSON-Daten unverändert; globale KI-Einstellungen und Workflows bleiben erhalten.
- Profilimport: native PNG-/WebP-Formate und Kompatibilitätsprüfungen bleiben auch ab 1.9 und in nachfolgenden Engine-Versionen aktiv.

# 1.8.0 – Call of the Wild (2026-12-31)

## Wild Dominion

- Eigenständige Tierwelt ausschließlich mit natürlichen, nicht vermenschlichten Tieren. 311 reale Arten-, Unterarten- und Rassevarianten (273 Taxa), 16 Tiergruppen, 20 Klassen, 442 Fähigkeiten, 48 Zustände, 36 Instinktbäume, 40 Kampagnenmissionen, 16 Bossbegegnungen, 8 Raids, Persönlichkeiten und gruppenübergreifende Synergien.
- Natürliche Anpassungen mit anatomischen Slot- und Klassenbeschränkungen, frei entwickelbare sechs Seltenheitsränge und lokale Tiernamen.
- Artenbezogene FLUX-Prompts, Wildlife-Fotografie, naturbezogene Biografien und modulbezogene gemeinsame Assets.

- 10.000 vollständige Kampfsimulationen plus gesonderte Kontrolltests; umfangreicher Balancing-Bericht mit Ergebnissen und konkreten Empfehlungen.

## Optionale generische Engine-Erweiterungen

- Deklarative Anatomietypen, Taxonomie, Größenklassen, Bewegungsarten und Lebensraumvorteile sowie verlässliche Kompatibilitäts- und Importprüfung.
- Persistentes Artenkompendium mit Entdeckungen, Fortschritt, Rekorden, bekannten Fähigkeiten und Filtern.
- SQLite-Revision 0011 ohne Umschreiben alter Spielstände; keine automatische Regenerierung von Bildern, unveränderte globale Modell-/Workflow-Einstellungen.

# 1.7.0 – Ashes of Humanity (2026-12-31)

## Neues Modul

- Eigenständige düstere Postapokalypse mit zwölf politischen Gemeinschaften, acht biologischen bzw. synthetischen Abstammungen, unabhängiger Herkunft und Klassenkompatibilität.
- 20 Klassen und 380 unterschiedliche Fähigkeiten, 18 Mutations-/Entwicklungstraits, 48 Talentbäume, 40 Adaptionspfade, 8 Kapitel/40 Missionen, 15 Bosse, 8 Raids, 158 benannte Gegner, 65 Sets, 82 Katalog-Gegenstände, 54 Rezepte, 10 Fahrzeugtypen, 12 Expeditionen und 10 Siedlungskrisen.
- Originale Figuren, abwechslungsreiche Landschaften, Fraktionsreputation, Namenspools, Bild- und Biografieprompts; deutsche und englische Inhalte.

## Optionale generische Engine-Erweiterungen

- Umweltbedingungen mit Vorschau, beidseitigen begrenzten Effekten und Gegenmaßnahmen.
- Profilspezifische ausbaubare Zufluchten, Aufgaben für Charaktere, serverseitig kontrollierte Ressourcenproduktion, Stufen/Voraussetzungen, Claim und vorhandenes Materialsystem. Keine Pflichtversorgung, keine Inaktivitätsstrafe.
- Gebäudeillustrationen über bestehende gemeinsame Asset-, Vorschau- und FLUX-Pipeline, optional manuelle Bilder.
- SQLite-Revision 0010 mit überprüfbarem Pre-Upgrade-Backup; alte Profile und Workflows werden nicht umgeschrieben. Alle neun Module werden weiterhin deklarativ erkannt.

# 1.6.0 – Ascendant: Age of Superhumans (2026-12-31)

## Neues Modul

- Eigenständige Superheldenwelt mit biologischen Spezies, unabhängigen Kräfteursprüngen, Gesinnungen und Organisationen, eigenen Klassen und Fähigkeiten.
- Bürgerliche Namen, deterministische Helden- und Schurkenaliase, Kostüme, urbane Szenen, Kampagne, Endgame, Ausrüstung und Talentbäume.
- Eigenes Theme, englische/deutsche Inhalte, originelle Figuren und Comic-Artstyle ohne Abhängigkeit von bekannten Superheldenmarken.

## Optionale generische Systeme

- Deklarative Gruppenmerkmale mit begrenzten Attribut-, Wachstums- und Resistenzboni sowie angeborenen Passiven.
- Individuelle Identität, Kostümvarianten und Chronik; Modelle schreiben nur Erzähltexte und vergeben keine Gameplay-Werte.
- Power Awakening nutzt den bestehenden Talentgraph mit gemeinsamen Punktkosten, Freischaltungen, Voraussetzungen und Grenzen.
- Erweiterte Kampfeffekte für kombinierte Kräfte, Kopieren, Reaktionen und zusätzliche Aktionen mit expliziten Sicherheitsgrenzen.
- Persistente Nemesis-Rivalitäten und mehrstufige dynamische Krisen.
- SQLite-Revision 0009 ohne Umschreibung der bestehenden Profile; keine automatische Regenerierung von Bildern. Modding-Template, Registry und Dokumentation angepasst.

# 1.5.0 – Tides of Fortune (2026-12-31)

## Neues Modul

- Eigenständige Piraten- und Seefahrerwelt Tides of Fortune: zwölf politische Mächte, kulturelle Herkunft, vier Spezies mit eigenen Manifestationen, deterministische Namen und Piratenbeinamen, Klassen, Fähigkeiten, Kampagne, Dungeons und Endgame.
- Maritime Ausrüstung, Crafting, Talentbäume, Fraktionsreputation, Schiffsverwaltung, Mannschaftsrollen und erweiterte Expeditionen im gemeinsamen Charakterkampfsystem.
- Eigene englische und deutsche Inhalte, maritime Palette und cineastisch-malerische Promptdefinitionen; ausdrücklich authored creature composition für nicht humanoide Bossmotive.

## Generische Engine-Erweiterungen

- Optionale persönliche Traits mit positiven/negativen/zweischneidigen Effekten, Modulerweiterungen, Ausschlüssen und begrenzten kumulativen Boni. Deterministische Attributspotenziale F–SS unterstützen unterschiedliche langfristige Charakterentwicklung. Bestehende gespeicherte Werte bleiben neutral und unverändert, sofern nicht ausdrücklich individualisiert.
- Optionales, deklaratives Expeditionsmittel-System mit separatem Inventar, Aufgabenbesatzung, eigenen Bildern und begrenzten Boni. Alte Module nutzen weiterhin ihre bisherigen Expeditionen.
- Vorschau-Galerie für repräsentative Assets, Bildvarianten, exakte Prompts/Seeds und ausdrückliche Bestätigung der Massengenerierung. Die dynamische ETA wird wiederverwendet; direkte Bulk-Generierung bleibt erhalten.
- SQLite-Revision 0008 dient dem korrekten Pre-Upgrade-Backup; optionale JSON-Felder erfordern keine Umschreibung vorhandener Daten. Modul-Template und Modding-Dokumentation aktualisiert; bestehende Docker-/ComfyUI-Workflows unverändert.

# 1.4.0 – Galactic Dominion (2026-12-31)

## Neues Modul

- Eigenständige Space-Opera-Welt Galactic Dominion mit 16 Spezies, unabhängigen galaktischen Mächten, lokalen Namenslisten, neuen Klassen und modularer Spezies-/Klassenkompatibilität.
- Sci-Fi-Ausrüstung, Implantate, technische Status- und Ressourcenmechaniken, Drohnen, Missionsschauplätze, eigene Talentbäume, Kampagne und Endgame-Inhalte im vorhandenen rundenbasierten Charakterkampfsystem.
- Eigenes Theme, englische/deutsche Inhalte, realistisch-cineastischer Standardstil und modulbezogene Prompts mit neutralem grauem Gegenstandshintergrund.
- Optionale sekundäre Gruppierungsdimension für Fraktionsreputation, Credits, Contracts und Shops; ältere Welten verwenden unverändert die primäre Fraktion.

## Speziesdarstellung und Bildgenerierung

- Alle fünf bestehenden Welten: visuelle Artdefinitionen, Unterarten und Manifestationen mit konkreter Anatomie und passender Bildkomposition; vorhandene Gameplay-IDs bleiben unverändert.
- Nichtmenschliche Anatomie wird vor Artstyle und LoRA beschrieben. Unpassende zufällige menschliche Merkmale werden für die Bildgenerierung gefiltert, ohne gespeicherte Charakterdaten zu verändern.
- FLUX-Labor: vollständiger Prompt, Teile, Spezies-/Formdefinitionen, Stil und LoRA-Trigger, Workflow-Inputs, redigierter API-Workflow-Export, alte/neue Prompts und fixer Seed.
- Gezielte Portrait-Neugenerierung für Einzelcharaktere, Auswahl, Spezies, Fraktion/Gruppe und gesamten Roster sowie Reusable Opponents und Bosse. Alter Seed sofern bekannt oder neuer Seed; vorhandene Bilder bleiben bis zur erfolgreichen Generierung aktiv. Kein automatischer Austausch beim Upgrade.

## Warteschlange

- SQLite-Migration 0007 mit serverseitig beobachteten Laufzeiten. Rekrutierung trennt Bild- und Textphasen; Aufträge, Kategorien und tatsächliche Bildanzahl werden separat angezeigt.
- Vergleichbare Messwerte pro Kategorie, Auflösung, Modell, Workflow, Sampling-, Batch-, LoRA- und Serverkonfiguration; gewichteter robuster Mittelwert. Keine ETA ohne mindestens drei vergleichbare abgeschlossene Messwerte.
- Fortschritt, aktive und pausierte Zeiten, Durchsatz, Restzeit und ungefähre Fertigstellung; laufende Zeitmessung und Fortsetzung unabhängig vom Browser. Mock- und Live-Durchsätze getrennt.

## Kompatibilität und Modding

- Fehlerkorrektur der Auto-Battle-Bewertung für kombinierte Beschwörungs- und Schildeffekte: Ziel und Beschwörungsvorlage dürfen nicht dieselbe Variable überschreiben.
- Alle sechs Module werden weiterhin dynamisch über ihre Manifest-Dateien erkannt. Bestehende Konten behalten ihre Modulzuordnung, Spielstände, Bilder und Einstellungen. Keine neuen Modellgewichte oder geänderten GPU-Workflows erforderlich.
- Modul-Template, Morphologie-JSON-Schema, Modding-Dokumentation, Update- und Testanleitung erweitert. Deployment-Version aktualisiert, ComfyUI-Installation und Modellkonfiguration bleiben unverändert.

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
