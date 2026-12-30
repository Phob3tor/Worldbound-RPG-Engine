# Worldbound RPG Engine 1.1.0 – Testbericht

## Entwicklungsphasen
1. Analyse der Modul-, Save- und UI-Verträge in Worldbound 1.0.0.
2. Generische Gruppierungen, Attribute, Ränge, Talentgraphen, Gegenstandskategorien, Slot-Belegung, Materialrollen und Validatoren.
3. Arena-Grundinhalte mit zwölf Nationen, vierzehn Klassen und strikt kulturellen Namenspools.
4. Kampagne, Trials, Championships, Endgame, Progression, Ruhm, Beziehungen und Szeneneffekte.
5. Arena-Portrait-, Gegner-, Biografie-, Gegenstands- und Asset-Prompts im Modul.
6. Eigenes Theme, Icons/Asset-Manager, Inventaransichten, Talentgraphen und historische VFX.
7. Registry, Gameplay, Datenmigration, ComfyUI-Mock, Browser, Balancing.
8. Dokumentation, Vorlage, Update- und vollständiges Release-Archiv.

## Tatsächliche Tests (isolierte SQLite-Dateien)

- Abgeschlossene Testläufe: 173 Fälle in der allgemeinen Regression; 20 neue Arena-spezifische Integrationstests; 10 Registry-/Skalierungs-/Talentgraph-Tests; 14 zusätzliche gezielte Regressionen nach der Optimierung der Fähigkeitenauswahl; der skalierte Drop-Tier-Vertrag separat erneut bestanden. Die Suiten überschneiden sich teilweise.

- Registry: alle drei Spielwelten gültig; temporäre Datenmodule mit 3 Nationen/5 Klassen sowie 25 Nationen/50 Klassen, zusätzlicher Gilde und 25 Herkunftsgruppen, sieben Charakterrängen und sieben Tokentypen. Kleine Welt mit deaktiviertem Talentgraphen, große mit funktionierenden Graphen. Beide können echte Kämpfe berechnen; Gruppensynergien geprüft.
- Nationen: 720 eindeutige Testnamen über 12 Nationen und beide Geschlechter, plus weitere 480 in den Charaktertests. Alle Vor-/Nachnamensbestandteile aus dem jeweiligen Pool. 336 Klasse/Nation/Geschlecht-Kombinationen mit legalem Start-Loadout. Keine inhärenten Attribut- oder Resistenzunterschiede bei identischem Seed und Klasse.
- 244 Fähigkeiten mit echten Kampfzuständen geprüft, einschließlich Passives und HP/AP-Grenzen. 16 Synergieregeln aktivierbar, Drop-Tabelle über 10.000 Ergebniswerte geprüft.
- 18 Talentgraphen/126 Knoten: Voraussetzungen, Klassen-/Gruppen-/Gear-Zugriff, Ausschlüsse, Punkteberechnung, Ablehnung ungültiger Graphen, echte stat-/fähigkeitswirksame Allokationen und Refunds. Realer Arena-HTTP-Test mit erkämpften Trainingspunkten und serverseitiger Rückerstattung.
- Ausrüstung: sieben Arena-Tests inklusive Slot-Konflikten, Dual Wield, Zweihandbelegung, Inventar, Presets, Auto-Equip, Werkstatt, ungültigen Kombinationen sowie portablem Alternativslot-Export/-Import. 600 reproduzierbare Gear-Würfe, alle gültig; 10 Slots, 22 Kategorien, 41 Sets. 32 gezielte alte Gear-/Markt-/Fraktions-/Workshop-/Export-Regressionen erfolgreich.
- Spielwelt: fünf Arena-Tests mit 117 festen Gegnern; echte simulierte/settled Kampfzustände in Kampagne, Arena, Survival, Trial, Championship (mehrstufig), Tower, Bounty, Daily/Weekly und belohnungsfreiem Training. Sechs Expeditionen, sieben rotierende Wochenregeln, Beziehungstraining, zeitgebundene Receipts, Ruhm und Szeneneffekte; 22 gezielte Legacy-Tests bestanden.
- ComfyUI: dreiteilige neue Arena-Unit-Suite und 23 vorherige Generierungstests bestanden. Zwei echte HTTP-Integrationen mit separatem Mock-Dienst: alte Module plus Arena, vier kulturtreue generierte Rekruten, zwölf erweiterte generierte Asset-Typen, drei Gegner-Portraits, geteilte Bildablage, Cross-Module-404, private Beziehungen, portable Asset-Referenzen. 774 generierbare kanonische Grafikeinträge und 798 Gegner-Portrait-Schlüssel in Arena vorhanden.
- Datenmigration: echter Checkout des Release-Tags `worldbound-v1.0.0`, nicht künstlich erzeugte Alt-SQLite-Datei. Sandbox/Progression-Profile, Kennwörter, Modellkonfiguration, Roster, Wallet und Pity, bestehender laufender Kampf, JPEG-Dateien, portable Profil-ZIP und Modulgrenzen erhalten. Zusätzlich ein echtes Modern-Horror-Altprofil mit investiertem Talent und ausgerüstetem Gear: Zustand, Stats, Allocation und Inventarbesitz stimmen nach 1.1-Migration überein. Automatische SQLite-Backups bestätigt.

- Browser: echter Chromium-Durchlauf über alle drei Module, einschließlich der Registrierung, festen Profilbindung, deutschen Lokalisierung, alten Lernbeschränkungen, Horror-Spezies-/Klassenwahl, Shared Assets und Account-Isolation; Arena-Theme, alle Nationen/Klassen, Ruhm, 27 Kampagnenmissionen, Talentgraph-Zoom und serverseitige Allokation, Gear-Kategorien und Asset-Manager. Zusätzlich echter Kampfsieg, Kauf und Ausrüstung eines Zweihandbogens, sichtbar belegte Nebenhand und Auto-Equip-Vorschau. Keine JavaScript-Fehler oder externen Netzwerkanfragen.
- Automatisierte Arena-Kampfserie: 362 Ausgangskämpfe (132 Nationspaarungen, 182 Klassenpaarungen, 48 kontrollierte Team-/Rang-/Gear-/Talent-Szenarien) mit gespiegelten Seeds bzw. je acht Wiederholungen. Alle Kämpfe beendeten sich innerhalb der vorgesehenen Grenzen; HP/AP, Wiederbelebungen und Gear-Belegung blieben gültig. Im kleinen Stichprobensatz gewannen nicht trainierte Rang-4-Teams gegen Rang 6 keinen von acht Kämpfen, mit Gear und Training drei von acht, mit zusätzlichen legalen Talenten sieben von acht (ein Unentschieden). Talent-Teams gewannen bei gleicher Seltenheit ebenfalls sieben von acht (ein Unentschieden). Die Erkenntnisse dienen der Kalibrierung, nicht als Garantie für jede Teamkombination oder eine allgemeine Gewinnquote.
- Der erste Nations-/Klassenvergleich führte zu moderaten Anpassungen der erlernten Formationssynergien und Klassenrollen (kein nationen- oder geschlechtsabhängiger Grundattributbonus). 224 gespiegelte Vergleichskämpfe überprüften die Änderungen erneut (76 Nations-, 22 Gallier- und 126 Klassenduelle); insgesamt 586 Läufe. Für die Gallier verbesserte sich der betrachtete Stichprobenwert von 2 Siegen/11 Niederlagen/9 Unentschieden auf 8/6/8. Defensive Klassen blieben in der konkreten Vergleichsaufstellung stark, ohne unbesiegbar zu sein; Ergebnisse sind auf diese kontrollierten Teams begrenzt. Die Vergleichsmethodik und Detailergebnisse sind im [Arena-Balancebericht](ARENA-BALANCE.de.md) und den zugehörigen [Rohdaten](arena-balance-results.json) nachvollziehbar.

## Grenzen

Echte Modellinferenz auf einer RTX 4090, der erstmalige Docker-Image-Build
und Langzeit-Progression über reale Spielwochen konnten in der Testumgebung
nicht ausgeführt werden. Die bestehenden ComfyUI-Workflows und Defaultnamen
sind unverändert; getestet wurden HTTP-Protokoll, Eingabe- und
Ausgabevalidierung, Warteschlangen, Bildkompression und Speicherung mit
simulierten KI-Antworten. Die SVG-Szenen sind originale lokale Illustrationen,
keine echten FLUX-Ausgaben. Es bleibt ein abstrahiertes fiktives RPG, keine
historische oder physikalische Arenasimulation. Die begrenzten KI-Prompts
verringern Stilabweichungen, garantieren jedoch keine pixelgenaue Komposition.

Die eingebauten Kampf-/Belohnungsprotokolle und semantischen Wallet-Rollen
sind stabile Engine-Schnittstellen; Datenmodule können beliebige validierte
Bibliotheken und zusätzliche Gruppierungen nutzen, aber keinen beliebigen
ausführbaren Code oder neue Mechaniktypen ohne Engine-Erweiterung einführen.
