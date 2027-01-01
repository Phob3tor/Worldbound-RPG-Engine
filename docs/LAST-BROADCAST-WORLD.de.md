# Last Broadcast — Spielwelten, Senderfortschritt und Requisiten

Last Broadcast ist die 19. Welt der Worldbound RPG Engine 1.17.0. Alle Sendungen, Figuren, Kultwelten, Studiorequisiten und Programmtitel sind eigens erfundene Spielinhalte. Es gibt keine echten Sendungen, Logos, Werbeeinblendungen oder kostenpflichtigen Ziehungen.

## Inhalt und Spielbereiche

- **Broadcast Schedule:** Zehn zusammenhängende Folgenblöcke mit je fünf individuell geschriebenen Missionen (50 insgesamt), 160 Autoren-Gegnern und 24 verschiedenen Kampagnenkulissen. Die 14 Existenzformen und zwölf Sender sind unter den Gegnern vertreten; die Kompatibilität der Form, Unterart, Klasse und Senderzugehörigkeit wird bereits durch die Engine geprüft. Das Programm beginnt komisch und nostalgisch und kippt erst allmählich in das mysteriöse Signalgeschehen.
- **Alternative Missionsziele:** 25 Missionen werden durch freiwillige Einigung, das Verknüpfen von Informationen, das Zurückholen von Archivmaterial oder ein abstraktes technisches Symbolrätsel abgeschlossen (LP bleiben unverändert). Fünf weitere Missionen haben verbindliche Zuschauerquotenziele; sieben verlangen, ein begrenztes Intervall durchzustehen. Die verbleibenden 13 sind herkömmliche RPG-Begegnungen. Programmbedingungen können wechseln; die Siegbedingung ist jeweils verbindlich und sichtbar.
- **Lost Episodes / Special Broadcasts:** 16 explizit definierte Bosse, darunter der Eternal Presenter, Captain Continuity, The Unskippable Commercial, Dead Air und Channel Zero. Drei bis vier absteigende LP-Schwellen aktivieren begrenzte Schilde, deren Gegenstücke, Reaktionen, Signalentzug, vorübergehende Statuswirkungen oder einen endlichen Wiederherstellungseffekt. Acht dreistufige Spezialsendungen haben acht eigene Set-Belohnungen. Die vorhandene Stufenlogik und die serverseitige Belohnungsabrechnung werden wiederverwendet.
- **Frequency Tower:** 40 Ebenen in acht Fünferbändern, drei Kopfgeld-/Ratingsprüfungsstufen sowie rotierende tägliche und wöchentliche Herausforderungen.
- **Archive Recovery:** Zwölf zeitbasierte Archivbergungspfade mit freiwilliger Besetzung, vom Nachrichtenrollen-Fund bis zu Testbildfragmenten. Sie sind unabhängig von der optionalen interaktiven Fernsehproduktion und dem visuellen VHS-Archiv.
- **Channel Progress:** Zwölf Kanalregionen mit beschrifteter Karte, 48 einmalig abrechenbaren Studioaufgaben, lokalem Materialeinkommen und freischaltbaren Folgeregionen. Kampagnenerfolge und die Studioaufgaben bringen Fortschritt; die Wiederholung eines bestätigten Auftrags bringt keine weiteren Belohnungen. Dieser Bereich ist optional und blockiert die normale Kampagne nicht.
- **Special Programmes / Programme Composer / Programme Log:** Sieben thematische, wiederholbare, mehrstufige Übungspfade über vorhandene Encounter Paths, u. a. Saturday Cartoon Special, Commercial Marathon, Retro Game Show und Lost Channel Exploration. Diese Pfade sind Übungsspiel; eigene Kompositionen gewähren keine erspielbaren Währungen, Ausrüstung oder XP. Erstmalige Siege in den vordefinierten Übungspfaden dokumentieren ein kosmetisches Andenken.
- **Production Contracts:** Drei tägliche und drei wöchentliche Auftragsrotationen, 16 Erfolge sowie sieben Tagesbelohnungen. Zehn gewöhnliche Casting Tickets stehen frischen Progression-Profilen zur Verfügung. Sandbox erlaubt weiterhin kostenlose Ziehungen. Rangabhängige Belohnungstabellen und Auto-Farm-Marken folgen dem vorhandenen Engine-System.

## Broadcast Station

15 Abteilungen können bis Stufe fünf wachsen: Produktionsbüro, Nachrichtenstudio, Zeichentrickstudio, Werbestudio, Actionfilmset, Horrorfilmstudio, Sportstudio, Musikstudio, Schnittraum, VHS-Archiv, Kostümabteilung, Spezialeffektwerkstatt, Signalregieraum, Sendeturm und Forschungsabteilung. Passende Klassen erhöhen den Nutzen einer freiwilligen Zuweisung. Offline-Erträge sind auf 24 Stunden begrenzt; Fehlzeiten werden nicht bestraft. Basisabteilungen (insbesondere Produktionsbüro und Nachrichtenstudio) sind von Anfang an verfügbar. Fortgeschrittene Abteilungen haben transparente, erreichbare Voraussetzungen.

## Ausrüstung und Modding

96 explizite Objektbasen und Kataloggegenstände verteilen sich auf zwölf Ausrüstungsplätze. Sechs Seltenheitsstufen, prozedurale Affixe, 59 Sets (davon 14 Form- und zwölf Sender-Sets), 36 Rezepte in drei Werkstätten, zwölf abstrakte Materialtypen, drei Sockeltypen, zwölf Komponenten und sechs Ressourcenverbesserungen erweitern die bestehenden Ausrüstungsmechaniken. Ein Objekt mit anatomisch unzulässigem Platz kann nicht angelegt werden; eine Rauschentität kann z. B. kein Paar Schuhe oder ein Handmikrofon ausrüsten, hat jedoch Plätze für Signalmodule, Einblendungen, Requisiten oder persönliche Andenken. Spezialobjekte können zusätzlich Klassen-, Form- oder Senderbindung aufweisen. Exklusive Sets werden nicht mit sich widersprechenden Basen kombiniert. Spielwerte und Belohnungen werden durch die Engine bestimmt, nicht durch LLM-Texte.

Moduldateien: `modules/last_broadcast/content/{campaign,bosses,raids,world_rules,gear_rules,equipment,crafting,settlement,regional_campaign,scenario_paths}.json`. In `world_rules` liegen Aufträge, zeitbasierte Archivpfade, Beziehungen, Wiedererscheinungen und Herausforderungsregeln. In `regional_campaign` befinden sich regionale Voraussetzungen, abstrakte Tätigkeiten und Belohnungen. In `scenario_paths` befinden sich nur die separat wiederholbaren Übungsprogramme. Art-Prompts im Modul sind natürliche Sätze und erfordern zum Erzeugen von Bildern die vom Spieler konfigurierte lokale ComfyUI-Instanz.

## Geprüfte Ergebnisse

`tests/test_last_broadcast_world.py`:

- Sieben automatisierte Tests erfolgreich (97,20 s für sechs Tests, separat 32,65 s für den siebten; eine Abhängigkeits-Deprecation-Warnung, keine Fehler).
- Alle World-, Economy-, Crafting-, Settlement-, Regional-Campaign- und Scenario-Paths-Validatoren bestanden.
- Alle 160 Autoren-Gegner sowie alle 16 Boss-/Begleiter-Paare über die tatsächlichen Encounter-Konstruktoren erzeugt.
- 14 Existenzformen × sechs Seltenheiten × zwei zielgerichtete Rollvarianten getestet, insgesamt 168 Ausrüstungsziehungen. Anatomisch unzulässige Haupthand für eine statische Entität abgelehnt.
- Alle 25 nichtkämpferischen Missionsaufgaben mit Rang-1-Fixtures tatsächlich simuliert und gewonnen; LP-Verläufe blieben unverändert. Alle fünf alternativen Zuschauerquotenmissionen wurden ebenfalls durch automatische echte Engine-Aktionen abgeschlossen.
- Echter Kampagnenabschluss mit serverseitiger Erstabschlussbelohnung und regionaler Fortschrittsquittung; für alle 40 Turmebenen die Gegner erzeugt. Eine vollständige dreistufige Spezialsendung abgeschlossen, ohne verfrühte Belohnung in Zwischenstufen, mit Boss-Sieg und korrektem exklusivem Set am Schluss.
- HTTP-Integration: Registrierung, Zuweisung von zwei Figuren an Produktionsbüro/Nachrichtenstudio, zwei regionale Aufgaben, idempotenter erneuter Anspruch, nachfolgende Kanalregion freigeschaltet, 15 Einrichtungen angezeigt und Anmeldung für fehlende Sitzung abgewiesen.

Der World-Textbestand umfasst je 742 Übersetzungseinträge für Deutsch, Französisch, Spanisch und Italienisch sowie englische Originaltitel und -beschreibungen. Diese Zahlen sind von anderen Teilkatalogen unabhängig. Prüfungen der realen GPU-Inferenz sind in der Entwicklungsumgebung nicht möglich; die Bildtests und Produktionssimulationen werden getrennt dokumentiert.
