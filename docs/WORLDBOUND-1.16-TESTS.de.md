# Worldbound RPG Engine 1.16.0 – Prüfbericht

## Modul und Datenintegrität

Great Expedition (`great_expedition`, Modulversion 1.0.0) ist die 18. eigenständige Welt. Alle 1.263 Quelldateien der zuvor veröffentlichten 17 Module sowie die vorhandenen Workflow-JSONs wurden bytegenau mit 1.15.0 verglichen und bleiben unverändert.

| Daten | Great Expedition | Gesamtengine |
|---|---:|---:|
| Klassen | 30 | 408 |
| Fähigkeiten | 540 | 7.814 |
| Kampagnenmissionen | 50 | 738 |
| Gesellschaften / Rufgruppen | 12 | – |
| Spezies / Unterarten / Formen | 12 / 72 / 138 | – |
| Ausrüstungsdefinitionen | 112 | – |
| Traits / Talentbäume | 84 / 42 | – |
| Namenspools | 45 | – |
| Regionale Entdeckungsreisen / Ereignisse / Phasen | 12 / 126 / 9 | – |
| Forschungs- und Museumskategorien / Abteilungen | 15 / 10 | – |
| Umweltgefahren / Einrichtungen / Fahrzeugtypen | 10 / 14 / 7 | – |
| Kanonische Gegner / Bosse / Raids | 166 / 16 / 8 | – |
| Lokale SVGs (inkl. Logo und Preview) | 32 | – |

Die Registrierung der neuen Welt, alle Querverweise und der zweiteilige Kompatibilitätsvertrag (Spezies und eigenständige Gesellschaftszugehörigkeit) sind tatsächlich geprüft. Die 45 Namenspools bilden die kulturelle Herkunft und fiktiven Speziesnamen unabhängig von Charakterklasse und Spielwert ab. Im Modul werden reale Kulturen nicht als übernatürliche Kreaturen dargestellt. Sämtliche entdeckten Relikte und Inschriften sind fiktional.

## Interaktive Reisen, Forschung und Chronik

1.000 tatsächliche automatisierte Expeditionsdurchläufe über den implementierten Zustandsautomaten (`docs/great-expedition-journey-simulations.json`): 9.000 Entscheidungen, 1.000 erfundene Symbolaufgaben, 898 Abschlüsse und 102 reguläre Misserfolge. Alle 126 Ereignisse wurden erreicht; 91 Läufe mit bewusst leerer Versorgung. 100 serialisierte Zustände wurden deterministisch erneut abgespielt. 4.886 echte Entdeckungsereignisse und 1.160 sichere Entscheidungen. Keine negativen Ressourcen oder unerreichbaren Stufen. Sichere Entscheidungen erlauben immer einen endlichen Abschluss; ein Forschungsziel kann dennoch verfehlt werden.

Authentifizierte HTTP-Prüfungen: manuelle Reise, verbrauchte Versorgung, Reservierung der Teilnehmer, Revisionskonflikte, persistierter Fortschritt, Freischaltung der Automatik, einmalige Belohnung, Fundstück, aktiver und abgeschlossener Zustand mitsamt Vorbereitungspreset im portablen Profil und remappte Bezüge. Keine fremden Datenzugriffe. Der Museumstest prüft zudem verborgene Eigenschaften, Wiederholungs- und Meilensteinbegrenzung, Wiederherstellung und Besitzertrennung. Eine fehlerhafte simulierte LLM-Antwort nach erfolgreicher Bildgenerierung bewahrte bereits bestehende Darstellung und kanonische Fakten. Eine erforschte Fluchbindung wirkte im echten Kampferstellungs-Code mit genau ± höchstens vier Prozent; Lösen stellte den Basiswert wieder her.

Identitätstests prüften alle 138 Formen und 99 Kombinationen menschlicher Herkunft × Geschlecht sowie 45 strikte Namenspools. Tatsächlicher Mock-Reisebericht aus eigener Entdeckungschronik, einmalige Beziehungen, Reise- und Forschungsereignisse und portabler Export/import bestanden. Beim LLM exportierte Spielereignisse enthalten keine freien privaten Notizen.

## Angewandte Art Direction und regionale Inhalte

15 Artefaktkategorien haben geteilte Icons; individuelle Fundstücke erzeugen Medien erst nach Entdeckung. 1.600 gemeinsame Nicht-Gegner-Ziele; Gegnerpool 722 detailliert oder 452 kompakt (540 bzw. 270 wiederverwendbare Varianten). Alle 30 Schauplatz-IDs besitzen lokale SVG-Fallbacks. Alle 12 Spezies und 138 Formen wurden auf anatomische Prompt-Zusammensetzung geprüft.

Tatsächlicher authentifizierter HTTP-Mock: Weltcover, kompakter Gegnerpool, Steinwächter-Portrait, Museums-Szene, Logo, Reliktkategorie, Gesellschaftslogo, Wissen-Icon und Fahrzeugtyp generiert; gemeinsame Dateien wurden in einem zweiten Profil abgerufen, ein privates Portrait war dort unzugänglich. Mock-Lore und Portrait für einen tatsächlich nichtmenschlichen Rekruten behielten seine vorgegebenen Merkmale.

Alle 25 strikt HP-freien Kampagnenziele wurden in echten Begegnungen vollständig ausgeführt (einschließlich sieben symbolischer Verknüpfungsziele, nach der eng begrenzten KI-Korrektur). Die übrigen Kampfarten bleiben reguläre abstrakte RPG-Begegnungen. 166 kanonische Gegner wurden konstruiert. Gezielte seltene Kombinationen: endliche Wächterform und temporärer Summon in Bossphase, Umweltbedingung in Kampagne. Alte Operationen und Midnight-Isolation: 15 Tests bestanden.

## Globale Bildverwaltung vor dem Login

15 gezielte Backend- und Deployment-Tests bestanden. Standardzugang ohne Profil und Schlüssel, alte Schlüssel ohne aktivierte Schutzoption, erforderlicher Schreib-Request-Header, anonyme persistente Einstellungen, Worker-Claim ohne Schlüssel, optionale Sperre, korrekter und falscher Schlüssel sowie Abmelden geprüft. Bei explizit aktiviertem Schutz und fehlendem Schlüssel antwortet die API mit HTTP 503. Die Schutzoption ist in Docker und Installer standardmäßig deaktiviert. Der finale Chromium-Test ohne Nutzerkonto und ohne Schlüssel hat die Einstellungen gespeichert und den Mock-Verbindungstest ausgeführt, zwei öffentliche Modulcover erzeugt, die fehlende-only-Regenerierung als No-op geprüft und die mobile Darstellung sowie die Vorschau im Modulwähler verifiziert. Die bereits vorhandenen privaten Bildregeln bleiben unverändert.

## Reguläre Kampfsimulationen

10.000 tatsächlich abgeschlossene reguläre Kampfsimulationen (5.000 gespiegelte Begegnungen) mit 540 legalen Profilen über alle sechs Ränge und 30 Klassen; **1.035.111 tatsächlich ausgeführte Fähigkeiten**, durchschnittlich 26,75 Runden. 9.322 entschiedene Kämpfe, 678 Rundenlimit-Unentschieden (6,78 %, Limit 45). Zufällige Teams: 3.858 / 3.873 Siege (links/rechts), 269 Unentschieden; reine Support-Teams gegen reine Offensive: 69 / 375 Siege, 56 Unentschieden. Gemischte Support-/Offensivteams sind wesentlich konkurrenzfähiger (359 / 384 Siege, 257 Unentschieden). Identische Seeds mit und ohne beschleunigten Lookup ergaben gleiche Zustände. 10.000 terminale Engine-Ereignisse. 4.022 Summons, 266 Formwechsel und 266 Formenden, 266.125 Umwelt-Expositionen, 147.688 Team-Support-Meilensteine wurden ausgeführt. Die Deckelung ist dokumentiert; dies beweist keinen universell optimalen PvP-Balancezustand. Vollständige Maschinenwerte: [great-expedition-balance.json](great-expedition-balance.json).

## Regression, Upgrade und Oberfläche

740 eindeutige Regressionstests in vier isolierten Testprozessen bestanden (179 + 207 + 221 + 133; 0 Fehler, 0 übersprungen). Nach der gewünschten Änderung der globalen Bildverwaltung wurden die 13 davon betroffenen Tests erneut sowie zwei zusätzliche Tests erfolgreich ausgeführt: insgesamt **742 eindeutige erfolgreiche Tests**. Der Produktionsbuild (TypeScript/Vite) und der nach Korrektur des mobilen Kartenlayouts wiederholte Vite-Build sind erfolgreich. Die finalen Chromium-Läufe prüften Vorbereitung, Teamwahl, persistierte Zwischenstufe, alle neun Phasen, Fundstück, Forschung und Entdeckungsjournal, Breite 390px ohne horizontalen Seitenüberlauf; weitere Browserprüfungen zeigten Museum, Identitätsdossier und nichtmenschliche Rekrutierung.

Beim Update von der tatsächlich ausgelieferten 1.15.0 wurden alle 17 alten Welten samt Profil-Roundtrips, vorhandenen Medien, Modulzuordnung, ausgewählten aktiven Zuständen, globalen Einstellungen und SQLite-Sicherung überprüft. Beim letzten Modul wurde ein hart kodierter Test-Erwartungswert (zwei statt tatsächlich drei bereits vorhandener Testrekruten) korrigiert; separat bestätigt wurden sämtliche drei Rekruten, der zugewiesene Arzt, Meilenstein, Portrait sowie die SQLite-Integrität und Revision 0019. Kein künstlich reduzierter Bestand. Die Hashes des endgültigen Kampfkatalogs und des tatsächlich simulierten Engine-Codes stimmen überein. Die bestehende Infrastruktur und alle 17 bisherigen Moduldefinitionen bleiben erhalten.

## Reproduzierbarkeit und bekannte Grenzen

- Installations- und Update-Archive enthalten keine privaten Laufzeitdaten, generierten persönlichen Bilder, Modellgewichte oder Zugangsdaten.
- Die Engine nutzt bestehende lokale ComfyUI-Workflows. CUDA, echte FLUX- und LLM-Inferenz sowie Docker-Start auf Patricks RTX 4090 wurden in dieser Umgebung **nicht real ausgeführt**. Stattdessen wurden tatsächliche lokale HTTP-, Mock-, Datenbank- und Browser-Laufzeittests durchgeführt.
- Die Balancing-Stichprobe prüft Korrektheit und Grenzen bestimmter Situationen; sie garantiert nicht perfekte Klassengleichheit oder ausgeglichene beliebige Kombinationen. Die Unterteilung von Hilfs- und offensiven Klassen ist bewusst asymmetrisch.
- Kulturelle/historische Plausibilität wird als fiktionale Atmosphäre behandelt; keine reale historische Fundort- oder Übersetzungsangabe. Quellen der Art Direction siehe [Great Expedition Art](GREAT-EXPEDITION-ART.de.md).
- Reproduzierbare Tests in `tests/`, Datenkonfiguration in `modules/great_expedition/`, technische Beschreibung in [MODDING.de.md](MODDING.de.md).
