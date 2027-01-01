# Worldbound RPG Engine 1.12.0 — Testbericht

## Prüfgegenstand

Midnight Society (14. Modul), optionale Informations-, Aufmerksamkeits-,
Identitäts-, Netzwerk- und Operationsmechaniken und Upgrade von der real
veröffentlichten Engine 1.11.0. Das Spiel behandelt Spionage und
Verhandlungen ausschließlich als abstrakte fiktionale RPG-Werte.

Alle Tests verwenden isolierte, künstliche Profile, Spielstände und
Modulordner; keine echten Benutzerdaten oder persönlichen Kontakte.

## Upgrade und Datensicherheit

Die Upgrade-Fixtures wurden aus dem tatsächlich ausgelieferten 1.11.0-
Vollpaket erzeugt, in zwei getrennten Python-Prozessen. Pro alter Welt
enthält die Testdatenbank ein Profil, ausgerüstete Charaktere, lokale und
geteilte JPEGs, KI-/Compact-Einstellungen, einen laufenden Kampf und ein
portables Profil. Zusätzlich wird die Kolonie/Siedlung abgeglichen; The
Dreaming enthält eine private Journalnotiz und eine eigene Komposition.
SQLite-Integrität und konsistente Sicherung vor der Migration werden geprüft.

## Reproduzierbare lokale Prüfungen

```bash
export PYTHONPATH=backend UD_DATA="$(mktemp -d)"
python scripts/validate_modules.py
pytest -q tests
python tests/balance_midnight.py --pairs 5000 --workers 7
```

Der Balance-Audit zählt ausschließlich tatsächlich abgeschlossene Engine-
Kämpfe, zwei gespiegelte Spiele pro Paar. Jede Klasse erhält gleich viele
gültige Testprofile in vier repräsentativen Rang-/Levelstufen. Separate
Stichproben vergleichen unterstützungslastige mit offensiven Teams und
Mischteams. Das gleiche Team erscheint auf beiden Seiten. Die reine
Cache-Optimierung wird vorab mit vollständigem Kampfzustandsvergleich
gegen die unoptimierte Engine geprüft. Ein separater Audit prüft die
besonderen Missions-/Verhandlungsziele, damit Siege dort nicht als
gewöhnliche Kampfsiege ausgegeben werden.

Die Rohdaten enthalten Seed, reproduzierbare Prüfsummen, Aktionen,
Runden, Sieger und Aufschlüsselung nach Klassen, Szenen, Rängen,
Teamgrößen und Rollenstrata. Die Profile sind repräsentativ und decken
nicht jede mögliche Ausrüstungskombination ab. Beobachtete Siegquoten
sind keine Aussage über universell optimale Builds.

## Verbleibende Umgebungseinschränkungen

- Kein Docker-Daemon und keine RTX-GPU in der Entwicklungsumgebung.
  Lokaler HTTP-/Browserbetrieb und ComfyUI-Mock ersetzen keinen Test
  tatsächlicher Docker-/CUDA-Installation oder Modell-Inferenz.
- Echte visuelle Qualität, Gesichtskonsistenz ohne Referenzworkflow und
  VRAM-Bedarf müssen auf der Zielhardware geprüft werden.
- Fünf unterstützte UI-Sprachen; nicht vollständig übersetzte, umfangreiche
  erzählerische Inhalte verwenden englischen Fallback.
- Kein realistischer Geheimdienst-, Waffen-, Sabotage- oder Verhandlungssimulator.
  Alle Aktionen und Geräte sind vollständig abstrakte RPG-Mechaniken.

## Bereits erfolgreich geprüfte Integrationsfälle

### Upgrade von der ausgelieferten 1.11.0

**13/13** echte Upgrade-Fälle bestanden: Underworld Dynasty, Modern Horror,
Arena of Empires, Arcane Realms, Legends of Olympus, Galactic Dominion,
Tides of Fortune, Ascendant, Ashes of Humanity, Wild Dominion, Microcosmos,
Dead Man’s Frontier und The Dreaming. Alle zuvor vorbereiteten Spielstände
blieben erhalten; je Welt bestand die portable Profil-Rückrunde. Geteilte
und private Medien, Ausrüstung, laufende Gefechte, Kontoeinstellungen,
Kolonien/Siedlungen sowie das private Journal und die eigene Komposition
wurden geprüft. Die globale Art-Konfiguration einschließlich
weltindividueller Overrides blieb erhalten. Konsistente
Migrationssicherung und SQLite-Integrität: bestanden.

### Midnight Society – Inhalt und Weltenbau

- Vollständige Modulvalidierung: 30 Klassen, 540 unterschiedliche
  Fähigkeitsnamen und mechanische Signaturen (406 mit Operationseffekt),
  zwölf Organisationen, 41 Zustände, 15 Slots, 120 Kataloggegenstände,
  42 Talentbäume, 45 Rezepte.
- Core-Suite: 2 Tests bestanden, darin 90 ausgeführte repräsentative
  Aktionen sämtlicher 30 Klassen mit geprüften Zustandsgrenzen.
- Welt-Suite: 4 Tests bestanden; 161 tatsächlich konstruierte
  Kampagnengegner, alle Boss-/Unterstützeridentitäten, 40 Tower-Ebenen,
  Raid-/Bounty-Konstruktoren, Kampagnenabschluss einschließlich
  Informationsziel mit unterstützungslastiger Gruppe,
  Crewzuweisung, Fahrzeugexpedition, Claim und Ablehnung doppelten Claims.
- 3 gekoppelte alte und neue Nemesis-Tests bestanden. Opt-in
  Rivalenentwicklung verändert ab Stufenaufstieg zulässige Organisation
  und Deckrolle, ohne den ursprünglichen Charakter umzuschreiben.

### Agentenoperationen und Netzwerk

Vier echte Modul-Integrationstests (inklusive kompletter mehrphasiger
Operation mit zwei taktischen Begegnungen sowie Verhandlung mit vier
nicht offensiven Spezialisten) bestanden. Erstabschluss-Punkte und die
zehn paarweisen Beziehungseinträge genau einmal, kein neuer Anspruch bei
Wiederholung. Stunden-Guthaben und Expertise begrenzt; Eigentümerschaft,
Kontakt-Cooldown, Vertrauensfreigabe, freiwillige Loyalität und Portabilität
geprüft.

Echter FastAPI-HTTP-Test bestanden: Sandbox-Registrierung, Session,
Rekrutierung, Abteilungszuweisung, Kontakt und Vertrauensfreigabe,
Operationsphasen bis zum echten Gefecht, Archiv und verweigerter
Zugriff nach Logout. Zwei finale gezielte Netzwerk-/HTTP-Tests
prüften zusätzlich den freiwilligen maximalen +1-Vorbereitungsbonus,
passende berufliche Expertise und den Verbrauch von zwei
Netzwerkguthaben bei Vorbereitung.

### Art, Bilder und lokale KI-Schnittstellen

3 neue Art-Tests, 13 gezielte alte/neue Regressionen und vollständiger
HTTP-Workflow gegen lokales Mock-ComfyUI bestanden. Unter anderem
installationsweite Vorschau und Bildinventar, gemeinsame JPEGs für
Gegner, Szene, Logo, Kontakt und Fahrzeugtyp, Fallback in einem zweiten
Profil, vollständiger Rekrutierungsauftrag mit Portrait/Biografie,
freiwillig gerendertes privates Deckrollenportrait ohne Ersatz des
primären Portraits, unveränderte Agentenidentität und Ablehnung des
Fremdzugriffs. Die exakten Compact-Zahlen aller vierzehn Welten wurden
geprüft. Midnight Society: 357 detaillierte bzw. 267 kompakte
Gegnerportraits (180/90 wiederverwendbar), weitere 1.518 kanonische
gemeinsame Bildziele.

### Taktische Regelprüfung

44 gezielte Tests bestanden (14 neue Operationsregeln, 13 Dreaming-Regeln
und weitere parallele/erweiterte Kampfregressionen). Regellimit,
Ressourcenverbrauch, Aufmerksamkeitsgrenzen und die HP-freie
Verhandlungsform sind durch echte Engine-Aktionen verifiziert worden.

## Zusätzlicher tatsächlicher Operations-Stresstest

`tests/midnight_operation_stress.py` / [JSON-Rohbericht](midnight-operation-stress.json):
300 abgeschlossene tatsächliche Begegnungen, 6.664 Aktionen, 1.634 Runden,
30 vollständige normalisierte JSON-Replays. 84 legale Beispielprofile.
Die folgenden Fälle sind zusätzlich zu den regulären Simulationen gelaufen:

| Fälle | Ergebnis |
| --- | --- |
| 100 HP-freie Verhandlungen, gleich große Gruppen | 58 Siege der Unterstützungsspezialisten, 42 Unentschieden; alle endeten ohne HP-Änderung |
| 100 strikte alternative Ziele, reine Support-Loadouts | 83 Siege bei noch lebenden Gegnern, 17 Niederlagen |
| 100 echte Kampagnenkonfigurationen aus 44 Zielmissionen | 97 Siege (78 Zielerfolge, 18 Verhandlungserfolge, ein regulärer Sieg), 3 Niederlagen |

Alle 14 alternativen Zieltypen zusätzlich einzeln mit echten Aktionen
oder definierten Schwellenwertprüfungen erfolgreich überprüft. Es wurden
56 Informationsfreischaltungen und 169 Exposure-Schwellenübertritte
gezählt. Alle Ressourcen- und Rundengrenzen wurden eingehalten. Nicht
jeder technische oder Item-Auftrag ist mit jeder Gruppenzusammenstellung
gleich einfach: Die strikten Support-Fälle gewannen 4/10 technische,
5/10 Item-, 8/10 Verknüpfungs- und 6/10 Reveal-Ziele. Für Intel,
Influence, Schutz, Überleben, Exposure und Assessment gewannen sie
jeweils 10/10. Die Stichprobe enthält bewusst speziell geeignete
Unterstützungsbuilds und ist keine allgemeine Sieggarantie.

Echter HTTP-Kampftest: Verhandlung ohne Lebenspunktänderung oder
Belohnung in Übung; Zugriffskontrolle auf manuelle Aktionen; belegbar
bezahlte Aufdeckung tatsächlich definierter Widerstände, Rohdaten
gegnerischer Fähigkeiten und Resistenzen bis zur Aufdeckung verborgen.
Zweite Kampagnenmission per reinem Informationsziel mit drei
nicht offensiven Spezialisten abgeschlossen, während Gegner am Leben
waren; wiederholte Auswertung vergab keine zweite Belohnung.

## Dossier, Deckidentität und Browserintegration

Vier isolierte Backend-Identitätstests bestanden: 60 repräsentative
kulturell/berufliche Rekrutierungskombinationen und alle 30 Klassen,
demografisch neutrale Spielwerte, gültige Deckrollen, freiwillige
Galerieillustration und unveränderte Legacy-Module. Zusätzlich tatsächlicher
authentifizierter API-/ZIP-Rundlauf bestanden: Freischalten/Wechseln,
Fremdzugriff verweigert, gesperrte/inkompatible Rollen verweigert,
Rosterfilter, privater Bild-Upload sowie importierte Deckrolle und Dossier
mit neu zugewiesener privater Mediendatei und eindeutigem Alias.

Echter Chromium-/Playwright-Browser gegen Uvicorn mit kompiliertem
1.12-Frontend und Mock-ComfyUI:
- Agentendossier: Registrierung, kulturelle/berufliche Daten, Deckrolle
  auf Level 5 freigeschaltet und gewechselt, optionales Deckrollenportrait
  erzeugt, primäres Portrait unverändert, Rollenfilter nach Reload erhalten.
- Netzwerk, Einsätze, Archiv: Abteilung zugewiesen, Kontaktvertrauen,
  Briefing, Vorbereitung, realer taktischer Sieg, Debrief und Erstabschluss,
  Suche im Archiv, Zustand nach Reload erhalten; mobile Breite 390 px ohne
  horizontales Überlaufen. Keine Seitenfehler.
- Taktischer Deckrollenwechsel mit realer klassengebundener Fähigkeit,
  bezahlter Aktion, aufgelöstem optionalem Portrait, gespeichertem
  Kampfsnapshot und unverändertem Originalcharakter.

Produktionsbuild (`npm run build`): TypeScript und Vite bestanden, 2170
transformierte Module. Bestehende nicht blockierende Chunkgrößenwarnung.

Modulvorlage: gültiger Registry-Eintrag, 5 Beispielklassen, 19 Fähigkeiten,
optionale Identität/Netzwerk/Operationen deaktiviert. Alle 943 Dateien der
13 vorherigen Modulordner sind gegenüber dem ausgelieferten 1.11.0-ZIP
byteidentisch.
- Zusätzlicher Chromium-Kampftest: Verhandlungsmodus auswählbar, keine
  HP-Anzeige in der Verhandlung, Team-Meter und reales Ergebnis;
  nach erneutem Laden Anzeige bezahlter und exakt aufgedeckter Resistenzen.
  Keine JavaScript-Fehler und keine externen Requests.

Nach Start des regulären Audits wurde ausschließlich die generische
Validierung zukünftiger benutzerdefinierter Verhandlungsziele verschärft
(unerreichbare Zieltypen/Obergrenzen, widersprüchliche Rundenanforderungen).
Der tatsächlich ausgeführte Kampfcode änderte sich nicht. Audit-Start
`operations.py` SHA256
`4b52c02b647de6413967bb94331c3fa96bcb9527ea02ef749798601ac7f1bae8`;
finale Datei nach Validierungsänderung
`9a9ee15185054741d5c7890e65e743745e1222585844bf593de7d79f17393fa7`.
Dazu bestanden erneuter echter Modulvalidator und gezielter synthetischer
Grenzfalltest. Die nicht kampfbezogenen Metadaten (freiwillige
Netzwerk-Vorbereitung, Übersetzung und Rivalenentwicklung) wurden
während des regulären Audits finalisiert; die reguläre Simulation
verwendet fest geladene Charakter-/Fähigkeitsdaten und keine
Rivalenprogression, Netzwerkaktionen oder alternative Zielkonfiguration.

## Regulärer Balance-Audit — vollständig abgeschlossen

**10.000/10.000** tatsächliche gewöhnliche Kampfsimulationen,
**1.101.241** Fähigkeitsaktivierungen, 960 legale Profile (30 Klassen,
12 Organisationen, vier repräsentative Rang-/Levelstufen), 30 Szenen,
5.000 gespiegelte Paarungen. Keine extrapolierten Zahlen.
Limit 45 Runden, Durchschnitt 24,94. Team A gewann 5.378, Team B 4.350,
272 Kämpfe endeten am Rundenlimit unentschieden. Sämtliche geprüften
HP-, Ressourcen-, Intel-, Influence-, Exposure- und Fortschrittswerte
blieben innerhalb der Grenzen. Vollständiger Vergleich einer
unoptimierten und cache-optimierten Referenzsimulation sowie
Reproduzierbarkeit: bestanden.

| Auswahl | Siege erster Aufbau | Siege Gegenaufbau | Unentschieden |
| --- | ---: | ---: | ---: |
| 8.000 zufällige Aufstellungen | 3.966 | 3.863 | 171 |
| 1.000 reine Support- gegen Offensivaufstellungen | 319 | 676 | 5 |
| 1.000 Support-lastige Mischteams gegen Zufallsteams | 472 | 432 | 96 |

Bestätigte Ereignisse: 1.045.183 Änderungen von Operationsressourcen,
39.052 Informationsaufdeckungen, 60.104 Exposure-Schwellenübertritte,
819.931 Schadensereignisse, 327.165 Heilereignisse, 380.762 Schildereignisse.

**Interpretation und Balancing-Restpunkte:** Die aufgebaute Gruppe mit
mehreren nicht offensiven Rollen plus einer Offensivrolle konnte in den
gewöhnlichen Gefechten mithalten; reine Support-Gruppen waren in
gewöhnlichen Eliminationskämpfen klar schwächer, aber nicht chancenlos.
Ihre besonderen Stärken zeigen die separaten objektivbasierten
Operationen (83 % Siege) und diplomatischen Begegnungen (58 % Siege bei
42 % Unentschieden). Die Auswahl der Rollenstichproben ist absichtlich
gezielt, kein Anspruch auf eine populationsrepräsentative Quote.
Klassensiegquoten (inkl. Unentschieden im Nenner) reichen von 35,69 %
(Diplomat) bis 69,04 % (Bodyguard); sie sind Teamresultate, nicht
isolierte kausale Klassenstärke. Team A gewinnt häufiger als B,
besonders bei der niedrigsten und höchsten getesteten Rang-/Levelstufe.
Die gespiegelten Paarungen gleichen diese Richtung für die
Aufbauvergleiche aus, beseitigen aber nicht sämtliche möglichen
Reihenfolge-/Initiativvorteile. Das verbleibt als dokumentierter
Balancing-Beobachtungspunkt; keine Behauptung perfekter Gleichheit.

Rohdaten: [midnight-society-balance.json](midnight-society-balance.json).
Seed 1122027; sieben Worker, gemessene Zeit 1.244,14 Sekunden
(nach Profilaufbau) unter paralleler Testlast. Bei zukünftigen Releases
die Klassen-, Seiten-, Rang- und Rollenstrata erneut vergleichend
prüfen. Alle regulären Simulationen wurden tatsächlich ausgeführt.

## Breite Regression und finale Paketprüfung

Die Regression umfasste 121 Testdateien mit **585 eindeutigen
Testfällen** in drei isolierten Datenverzeichnissen:

| Shard | Erster Durchlauf |
| --- | ---: |
| 0 | 163 bestanden |
| 1 | 205 bestanden |
| 2 | 215 bestanden, 2 fehlgeschlagen |

Zwei Registry-Prüfungen im bereits gestarteten Python-Prozess sahen in
ihrer später neu kopierten Fixture einen inzwischen finalisierten
Midnight-Katalog, während die bereits importierte frühere Version des
optionalen Netzwerkvalidators noch im Prozess geladen war. Die
Fehler betrafen die erwartete Anzahl gültiger Module (Midnight fehlte).
Der betroffene Registry-Testsatz wurde nach endgültigem Source-Freeze
in einem frischen Prozess mit finalem Katalog erneut vollständig
ausgeführt: **3/3 bestanden**, inklusive der beiden ursprünglichen
Fehler. Damit sind alle 585 eindeutigen Fälle erfolgreich geprüft
(583 im ersten Lauf, zwei in der frischen Wiederholung; ein weiterer
Test wurde ebenfalls erfolgreich wiederholt). Die finale unabhängige
Modulvalidierung ergab 14/14 gültige Welten plus separat gültige Vorlage.
Die gezielten finalen Tests für Agentendossiers, Deckrollenwechsel,
Netzwerk/Operationen, HTTP und Chromium wurden zusätzlich ausgeführt.
Die breit angelegte Suite enthält auch die 13 alten Welten; alle
vorherigen 943 Modulquelldateien sind byteidentisch erhalten.

Der erste Paket-Prüflauf bestätigte sieben fehlerfreie ZIP-Strukturen,
keine Laufzeitdaten, generierten Bilder, Modellgewichte oder privaten
Spielstände, unveränderte vorhandene Workflows und eine exakte
Rekonstruktion des neuen Vollpakets aus der ausgelieferten 1.11.0
plus Update-Overlay. Ein erneuter Paketlauf nach diesem abschließenden
Bericht stellt die endgültigen Archive bereit.
