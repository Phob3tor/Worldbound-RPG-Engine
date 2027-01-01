# Worldbound RPG Engine 1.19.0 – Prüfbericht

**Neon Divide · 21. Modul · 1. Januar 2027**

## Prüfumfang und Grenzen

Die Ergebnisse beziehen sich auf die mitgelieferten Engine-/Moduldateien, deterministische Kampfsimulationen, SQLite-Migrationen, echte HTTP-Aufrufe, lokale ComfyUI-Mock-Aufrufe und Chromium. Der Mock führt tatsächliche HTTP-Anfragen, Warteschlangen, Bildkodierung und persistente Speicherung aus, aber keine Modellinferenz. Echte FLUX-/LLM-Inferenz auf einer RTX 4090, reale Bildqualität, die GPU-Treiber-/CUDA-Konfiguration und ein vollständiger Docker-Start auf Patricks Rechner bleiben gesonderte Hardwaretests. Die Spielelemente sind ausschließlich fiktive abstrakte RPG-Mechaniken. Statistische Auswertungen belegen keine vollständige Ausgewogenheit; die nächste Entwicklungsphase soll genau diese Unterschiede genauer berücksichtigen.

## Inhalt und Assets

- Alle 21 Module wurden mit dem Modulvalidator geladen; das neue Modul umfasst 12 Körperformen, 72 Unterarten, 12 unabhängige Fraktionen, 30 Klassen, 540 Klassenfähigkeiten, 50 Missionen, 166 Gegner, 16 Bosse und 8 Raids.
- 33 originale SVG-Fallbacks (31 Szenen, Logo und Vorschau) sind gültige XML-Dateien. Die konfigurierte Standard-Art Direction ist Cinematic Cyberpunk Photography. Alle 72 Körperunterarten und explizite Stilüberschreibungen wurden mit tatsächlich erzeugten Generierungsprompts geprüft. Der kanonische Katalog enthält genau 14 Implantat-Kategorieicons, keine vorab vervielfachten individuellen Komponentenbilder.
- Die isolierte globale Bildverwaltung meldete 502 detaillierte bzw. 342 kompakte Gegnerbildziele; davon 320 bzw. 160 wiederverwendbare Varianten. Die übrigen kanonischen Gegner-/Bossziele bleiben gleich.
- Browserprüfung: 332 Navigations-/Vertragselemente, minimaler gemessener Kontrast 8,85:1; Cyberware (11 Textstellen) und allgemeine Einstellungen (100 Textstellen) ebenfalls keine der geprüften Textstellen unter 4,5:1. Dieser Test wurde nochmals mit dem finalen Produktions-Build erfolgreich ausgeführt. Der 390px-Bildschirm blieb ohne horizontalen Seitenüberlauf.

## Rekrutierung

Die tatsächlich verwendete Integer-Ticket-Ziehung wurde für jedes der 21 Module und jede der sechs Tokenarten jeweils 100.000-mal aufgerufen: insgesamt **12.600.000 Ziehungen** ohne KI- oder Bildgenerierung. Jede Zeile wurde gegen die erlaubten Ranggrenzen geprüft; alle beobachteten Häufigkeiten lagen innerhalb von sechs Standardabweichungen. Standard-Token erzeugten bei 2.100.000 Ziehungen exakt 1.364.883 Ein-Sterne- (64,9944 %), 630.440 Zwei-Sterne- (30,0210 %) und 104.677 Drei-Sterne-Charaktere (4,9846 %), **null** Vier-/Fünf-/Sechs-Sterne-Charaktere. 2.100.000 Mythic-Ziehungen ergaben ausschließlich Rang 6. 105 separate deterministische Pity-Sequenzen und Grenzfälle der Ticket-Intervalle wurden ebenfalls geprüft. Zusätzlich wurden 600.000 mit separaten reproduzierbaren Seeds erzeugte Ziehungen geprüft (insgesamt 13,2 Millionen). Keine RNG-Nachziehung bei bereits bezahlten Aufträgen.

| Token | 1★ | 2★ | 3★ | 4★ | 5★ | 6★ |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 65% | 30% | 5% | 0% | 0% | 0% |
| Elite | 0% | 65% | 30% | 5% | 0% | 0% |
| Rare | 0% | 0% | 80% | 20% | 0% | 0% |
| Epic | 0% | 0% | 0% | 85% | 15% | 0% |
| Legendary | 0% | 0% | 0% | 0% | 90% | 10% |
| Mythic | 0% | 0% | 0% | 0% | 0% | 100% |

Die Engine erzwingt die exakten Ranggrenzen auch bei Pity und lehnt fehlerhafte Konfigurationen (fehlende Reihen, unzulässige Ränge, falsche Summe) ab. HTTP-Tests prüften Batch-Rekrutierung, tatsächlichen Mock-Fehler und Wiederholung ohne zweiten Verbrauch, Historie, Kontentrennung und Sandbox. Ein Chromium-Test zeigte eine eigens validierte abweichende 64,5/30,5/5-Konfiguration dynamisch aus der API, exakte 100-%-Garantie beim nächsten Pity-Zug, pausierte Pity und eine schmale mobile Ansicht ohne externe Anfragen.

## Migration und bisherige Module

Die 20 früheren offiziellen `progression.json`-Dateien ändern gezielt Tabelle und Pity-Zielrang; übrige Ökonomie ist semantisch gleich. Bestehende Standard-Ziehungen mit Rang 4/5/6 bleiben bestehen. 480 natürliche seed-basierte Charakter-Snapshots wurden zwischen der ausgelieferten 1.18-Version und 1.19 verglichen; 180 änderten erwartungsgemäß die Seltenheit, alle 480 blieben nach Ausschluss von Rang und Originalrang exakt identisch. Die originalen 1.18-Dateien dienen als Basis des Upgrade-Tests, nicht neu erzeugte 1.19-Konten. Die vollständige Update-ZIP wird byteweise gegen das Komplettpaket geprüft.

## Weitere durchgeführte Prüfungen

- 5 Identitätstests erfolgreich; unter anderem Originalform, kompatible Namen, Altersgewichtung, tatsächliche Installation/Entfernung und die unveränderte Identität im komponierten Portraitprompt.
- 8 Weltintegrationstests erfolgreich; 35 tatsächliche HP-freie Missionsziele ohne HP-Änderung, alle 166 Gegner, Bossmanifestationen, drei Raid-Stufen, 40 Turmebenen, wiederholbare Loot- und einmalige Abrechnungsmechanik, tatsächliche Distrikt-/Einrichtungs-HTTP-Aufrufe.
- 5 Implantat-Unit-Tests erfolgreich, darunter 5.000 deterministisch erzeugte Komponenten und 1.000 begrenzte Builds. Tatsächlicher HTTP-Ablauf: Erwerb, Slot-/Formprüfung, Kapazität, Preview/Apply, temporär gewährte Fähigkeit, Sperre, Upgrade, Wartung, Verschleiß bei realem Kampfabschluss, organische Alternativen, Archiv/Verkauf, LLM- und JPEG-Mock, Portraitkandidat mit expliziter Übernahme und Erhaltung des bisherigen Portraits, profilübergreifende Isolation und portable Remap-Prüfung. Der Chromium-Workflow bestätigte Klinik-Erwerb, Detailansicht, Körperplan-Vergleich/Installation, Preset, sichtbare Komponenten im Portrait und Entfernung; auch bei 390px ohne externe Anfragen oder JS-Fehler. Die Kapazitätsprüfung verhindert eine Reduktion der Charakterentwicklung, durch die ein bereits installierter Build ungültig würde.
- Tatsächlicher Mock-HTTP-Bildtest: globale Vorschau, kompakte Gegnerbilder, digitaler Gegner, Bezirks-Hintergrund, Implantat-Kategorieicon, Logo und Fraktionsicon, alle als JPEG, kontoübergreifende Wiederverwendung; private Rekrutierung mit LLM und JPEG; absichtliches Bildversagen erhält das bisherige Bild, Retry erfolgreich.

## Versionsübergreifende Prüfung mit echten Altprofilen

Als Ausgangspunkt kam das tatsächlich ausgelieferte Komplettpaket 1.18.0 zum Einsatz. 20 unabhängige SQLite-Spielstände wurden dort erzeugt, anschließend mit dem 1.19-Releasekandidaten geöffnet und portabel exportiert/importiert. **20/20** Migrationen und Rundläufe waren erfolgreich. 120 vollständige Charakter-Snapshots bei festem Rang und ihre 120 Portrait-/Biografie-Prompts, 60 vollständige Kämpfe sowie 100 lokale Prompt-/LoRA-/Workflow-Kontexte entsprechen exakt dem alten Ergebnis. Alle 112 früheren integrierten Artstyles blieben unverändert; ein optionaler neuer Stil kommt hinzu. 40 weitere tatsächlich migrierte Profil- und gemeinsame Bildkonfigurationen und 20 individuelle Charakter-Prompt-/LoRA-Konfigurationen wurden erfolgreich zurückgelesen. Auch das Carnival-Spezialsystem (laufende und abgeschlossene Show-/Tour-Daten, Programme, Maske und portable Preset-ID-Neuzuordnung) blieb erhalten. Auch die gespeicherten 4-, 5- und 6-Sterne-Standard-Rekrutierungen der alten Version einschließlich bereits bezahlter, fehlgeschlagener oder wartender Aufgaben wurden ohne erneute Abbuchung und ohne Neu-Auslosung wiederhergestellt.

Die Paket-Overlay-Prüfung verwendete den echten früheren Quellstand und separate Testinstallationen. Benutzerdefinierte Themes, eigene Workflows, `.env`, lokale DB-/Medien-Dateien, bereits erzeugte Bilder und Modelldateien blieben erhalten. Ein modifiziertes offizielles Progressionsschema mit denselben Token-IDs behielt seine eigenen Belohnungen, Starterwerte und Pity-Schwellen bei; die neue Raritätsverteilung wurde gezielt integriert. Das Update enthält keine Nutzerdaten und keine GPU-Modelle.

## Kampfsystem: fokussierte Prüfungen

- 8/8 finale gezielte Engine-Tests bestanden. Ressourcen- und Statusgrenzen, Anatomie, komponierte temporäre Fähigkeiten, Synergien, Drohnen, Überlastungszustände und deterministisches Replay wurden geprüft. 540/540 einzelne Fähigkeiten wurden geprüft (480 aktive und 60 passive/reaktive).
- 27 zusätzliche komplexe Zonenläufe mit tatsächlich installierten, kapazitätsgeprüften Komponenten zu je bis zu 45 Runden: 7.749 Aktionen, davon 3.709 Nutzungen von Implantatfähigkeiten, 813 bezahlte Overclock-Upkeeps, 3.329 beobachtete Überhitzungs- und 3.555 neuronale Überlastungsschwellen; 135 monotone Phasenwechsel und 108 zeitlich begrenzte Gefährten. Alle Ressourcen- und Phasengrenzen hielten.
- Im ersten (separaten) Diagnosevergleich waren Implantate deutlich überlegen. Nach gezielter Anpassung der organischen Entwicklung und begrenzter reiner organischer Erholung (maximal 4% Rundenheilung und 10% Startschutz) ergab ein legaler 12-Punkte-Pilot aus 16 tatsächlich gespielten, gepaarten Vergleichskämpfen 9 organische und 7 Implantat-Siege. Die Diagnosekämpfe vor der Korrektur werden nicht zu den finalen 10.000 gezählt.
- Der unabhängige finale Vergleich aus 96 legalen, gespiegelten Ausgangsprofil-Kämpfen bestätigte die Wahlfreiheit: **45 Implantat-Siege, 40 organische Siege, 11 Unentschieden**; 6.725 tatsächliche Fähigkeitenutzungen (430 installierte Komponentenaktionen). Organische Builds waren in Street Samurai, Urban Mercenary und Bodyguard stärker, Implantate insbesondere beim Neural Operative und mehreren technischen/Unterstützungsklassen. Dies beweist keine Gleichwertigkeit jedes einzelnen Builds, zeigt aber gegenüber dem ersten Diagnosestand eine deutliche Annäherung. Vollständige Resultate: `docs/neon-implant-matchups.json`.

### Gezielte Altversions-Regression

33 für die geänderten Enginepfade relevante Testsuiten mit 204 Testfällen wurden gegen den Releasekandidaten ausgeführt. 202 Fälle waren zunächst erfolgreich; zwei Fälle deckten einen Kompatibilitätsfehler bzw. eine veraltete Testannahme zur Anzahl der installierten Welten auf. Die Ressourcenvalidierung wurde so korrigiert, dass auch ungültige Altmodul-Eingaben weiterhin die erwartete Fehlermeldung liefern (5/5 gezielte Regressionstests bestanden). Die kompakte Bildpoolprüfung wurde auf alle 21 aktuell installierten Welten erweitert und bestand danach. Damit sind sämtliche 204 gezielten Prüfungen auf dem korrigierten Stand aufgelöst. Von einem zusätzlich angestoßenen breiten historischen Baseline-Lauf waren 258 Fälle erfolgreich; zwei parallele Worker wurden aufgrund von Ressourcenmangel beendet. Das ist kein vollständiger erfolgreicher Lauf der gesamten historischen Testsammlung und wird nicht als solcher gezählt.

Der abschließende TypeScript-/Vite-Produktionsbuild war erfolgreich. Vite weist auf die Größe eines JavaScript-Chunks hin; kein Buildfehler.
Der finale Chromium-Produktionsbuild bestätigte erneut das Cyberware-Frontend inklusive Erwerb, Lager, Vorschau/Einbau, Presets, sichtbare Portraitkomponenten und Ausbau bei 390px. Der tatsächliche Kampf-Renderer wechselte nach sechs ausgeführten Zügen von Neon Crossroads in Heat Haze; inverse Heat- und Neural-Load-Anzeigen, Ressourcenbalken sowie die mobile Darstellung wurden erfolgreich geprüft. In beiden Durchläufen traten keine externen Requests oder JavaScript-Fehler auf.

## Finaler Kampfaudit: 10.000 reguläre Kämpfe bestanden

Mit dem abschließend korrigierten Quellstand wurden **10.000 tatsächlich beendete Engine-Kämpfe** aus 5.000 gespiegelten Matchups ausgeführt (596,57 Sekunden, 540 legal komponierte Profile aus allen 30 Klassen und 12 Körperformen, sechs Rangstufen, davon 150 implantierte und 36 organisch trainierte Profile). 745.186 tatsächliche Fähigkeitenutzungen, darunter 12.669 installierte Implantatfähigkeiten, wurden gezählt. 9.797 Kämpfe endeten entschieden (97,97%); A gewann 5.165, B 4.632, 203 endeten am Rundenlimit unentschieden. Durchschnitt 22,97 Runden. Alle Kämpfe wurden beendet, sämtliche protokollierten Ressourcen, HP und Phasenzähler blieben in ihren Grenzen; Replay bei identischem Seed stimmte auch mit dem reinen Cache identisch überein. 248/248 Siege bei gemischten gegenüber einheitlichen Körperformen (4 Draws).

**Bekannte Balance-Ausreißer:** Street Samurai 65,68% Siege, Network Guardian 61,44%, Systems Technician 33,33%, Underground Journalist 37,79%. Reine Supportteams gewannen 198 von 500 entsprechenden Vergleichskämpfen; Support mit Offense führte in 107 von 1.000 Fällen zu einem Unentschieden. Das sind reale Audit-Stichproben mit gemischten Builds und keine allgemeingültigen Erfolgschancen; sie zeigen Raum für eine spätere separate Balancephase. Diese Raten wurden nicht nachträglich geglättet. Vollständige Ausgabe inklusive Themen, Größen, Rängen und Ereignissen: `docs/neon-balance.json`, `docs/neon-zone-stress.json`, `docs/neon-ability-probes.json` und `docs/neon-implant-matchups.json`.

## Abschließende Altprofil-Browserprüfung

20/20 echte migrierte Profile wurden zusätzlich in Chromium der 1.19-Zwischeninstallation vor den abschließenden Neon-spezifischen Änderungen geöffnet: Anmeldung, altes Theme, Roster, individuelle Portraits, Dossier und unveränderte Art-Regeln. Die vom Server gelieferten Standard-Wahrscheinlichkeiten waren bei allen zwanzig sichtbaren Rangtabellen exakt 65/30/5/0/0/0%; die Neon-Cyberware-Navigation erschien in keiner Altwelt. Kein externer Request und keine JavaScript-Exception; alle Shared-Asset-Hashes sowie der Jobbestand blieben unverändert. Tides of Fortune bestand die mobile Contracts-Ansicht (390px). Details, Reproduzierbarkeit und die Abgrenzung des Zwischenstands zum Paketkandidaten: [`docs/neon-regression-results.md`](neon-regression-results.md).
