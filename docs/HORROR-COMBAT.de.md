# Modern Horror: Charaktere, Effekte und Balance-Regeln

Alle spielrelevanten Inhalte liegen deklarativ in `modules/modern-horror/content/`.
Das optionale Autorenskript `scripts/author_modern_horror_characters.py` dient
nur zur Pflege der ausgelieferten JSON-Dateien. Die Engine führt es nicht aus.
Deutsche Namen und mechanische Beschreibungen aller 200 Fähigkeiten sind
in den Modullokalisierungen hinterlegt.

## Rassen und Fraktionen

Fraktion und biologische Spezies sind getrennte Felder: Jäger und Killer
sind in beiden Fällen Menschen, gehören aber unterschiedlichen Gruppen an.
Jede Fraktion besitzt eine Liste erlaubter Klassen, Unterarten mit Gewichtung
und optische Merkmale, die durch Erscheinungsform eingeschränkt werden.
Werwolf-Charaktere unterscheiden etwa zwischen menschlicher Tarnform, Hybrid-
und vollständig verwandelter Gestalt; ein Jäger erhält nicht versehentlich die
Flügel eines Engels. Die Unterart bestimmt zusätzlich Beschreibung und mögliche
Merkmale. Zivile und übernatürliche Namenspools werden gemischt; kombinierte
Vor-/Nachnamen bleiben eindeutig innerhalb des Roster-Kontexts. Das scheinbare
Alter eines Charakters ist eine erwachsene Erscheinung; Menschen haben
tatsächliches Alter gleich scheinbarem Alter, ältere Wesen können älter sein.

Die Fähigkeitendefinitionen geben sowohl erlaubte Klassen als auch Fraktionen
an. Die meisten Fähigkeiten sind bei passender Klasse breit zugänglich.
Einige besondere Kräfte, etwa Mondraserei, sind zusätzlich an ihren Ursprung
gebunden. Die Engine filtert serverseitig Lernpool, manuelle Lernen-/Loadout-
Anfragen und Kampffähigkeiten. Eine nachträgliche Änderung der Klasse ist nur
bei einer zur Fraktion passenden Klasse zulässig und deaktiviert unpassende
ausgerüstete Fähigkeiten.

Resistenzen besitzen eine reproduzierbare individuelle Grundstreuung
(-17 bis +23 Prozentpunkte) **plus** modulspezifische Affinitäten, mit
absoluten Grenzen von -50 bis +65 Prozentpunkten beim Generieren/Bearbeiten.
Sie wirken in der tatsächlichen Schadensberechnung, nicht nur in Tooltips.
Negative Statusresistenzen und Zutreffwahrscheinlichkeiten sind separat
begrenzt; bei Untoten ist besonders die Blutungswahrscheinlichkeit reduziert.
Gegenstände und Statuseffekte können die Lage verändern.

| Fraktion | Typische Affinitäten (auf individuelle Streuung addiert) |
| --- | --- |
| Jäger | Psychisch +3,5 Pp.; stärkere Furcht- und Stunresistenz |
| Vampire | Blut +11 Pp.; Heilig -10 Pp., Feuer -6 Pp. |
| Untote | Gift +17 Pp.; Heilig -8,5 Pp., Feuer -7,5 Pp.; 55 % reduzierte Blutungswahrscheinlichkeit |
| Werwölfe | Physisch +2,5 Pp., Gift +2,5 Pp.; Silber -22 Pp., Psychisch -5 Pp. |
| Dämonen | Unheilig +9 Pp., Feuer +9 Pp.; Heilig -22 Pp. |
| Engel | Heilig +10 Pp.; Unheilig -22 Pp. |
| Killer | Psychisch +4 Pp.; etwas höhere Furchtresistenz |
| Geister | Physisch +11 Pp., Ballistisch +6,5 Pp.; Heilig -17 Pp., Spektral -8 Pp. |

Eine Unterart kann moderate Zusätze besitzen. Keine Fraktion ist pauschal
immun gegen einen Schadenstyp. Die Affinität gegen Status wird bei Kampfbeginn
aus dem aktiven Modul ermittelt, nicht aus einem veränderbaren LLM-Textfeld.

## Neue generische Effektoptionen

Die Engine interpretiert weiterhin nur bekannte, numerisch begrenzte Effekte.

- Ein `damage`-Effekt kann mehrere einzelne Schadensoperationen, unterschiedliche
  Schadenstypen, `lifesteal` (0–0,45, nur tatsächlich abgezogene LP, nicht vor dem
  Schild oder gegen hypothetischen Schaden) und `status_bonus` (Status-ID +
  begrenzte Stärke) enthalten. Der Schaden wird serverseitig kalkuliert.
- `passive_reflect` oder ein Status mit `reflect` reflektieren einen Anteil
  des tatsächlich erhaltenen direkten Schadens. Die kombinierte Reflexion
  ist auf 25 % begrenzt, löst keine weitere Reflexion und keine rekursive
  Konterkette aus.
- Ein Statuseffekt kann `damage_type` für seinen DOT definieren: die individuelle
  Resistenz gegen diesen Typ wird bei jeder DOT-Auswertung berücksichtigt.
  Weitere deklarative Status-Flags: `stun`, `silence`, `disarm`, `immunity`,
  `counter`, `invulnerability`. Besessenheit ist ein abstrakter Stun-Effekt und
  teilt sich mit gewöhnlicher Betäubung den Kontrollschutz gegen Dauerketten.
- Wiederbelebungen werden pro Einheit und Gefecht limitiert (`revive_cap: 1`).
  Mehrere Wiederbelebungsfähigkeiten erlauben damit keine unendliche Schleife.
- Synergiegruppen können neben Klassen auch Fraktionen als Bedingung verwenden:
  z. B. Engel + Dämon; zwei Werwölfe müssen tatsächlich zwei unterschiedliche
  Einheiten sein. Der Effekt kann auf beteiligte Fraktionen eingeschränkt
  werden. Der normale Synergie-Cap und Combo-Cap bleiben in Kraft.
- Ab Runde 14 greift in Modern Horror der **Schleierbruch**: direkter Schaden
  steigt je Runde um 3,5 %, höchstens +65 %; Wiederherstellung und neue Schilde
  verlieren je Runde 4 %, höchstens -70 %. Die Modifier gelten symmetrisch:
  für Spieler und Gegner. Das Rundenlimit bleibt die letzte Sicherung.
- Die KI bewertet in diesem Modul auch die voraussichtlich nutzbaren DOT/HOT-
  Wirkungen abhängiger Statuseffekte, nicht nur den nominellen Debuff-Wert.
  Schilde, Heilung, AP und Zustandsstapel werden nach tatsächlich nutzbarem
  Bedarf bewertet.

Alle diese Regeln sind modular oder als additive Effektoptionen eingebaut.
Ein alter Underworld-Spielstand ohne diese Regeln erhält **keinen**
Schleierbruch und keinen neuen Schadenstyp. Die ausdrücklich für neue
Underworld-Fähigkeiten gewünschte Klassenzuordnung ist davon getrennt;
bereits erlernte alte Fähigkeiten bleiben berücksichtigt. Bereits gestartete Gefechte speichern ihre gültigen
Effektdefinitionen und gegebenenfalls das Regelobjekt im Kampfsnapshot.

## Erweiterung durch weitere Module

Für neue Klassen muss kein Python- oder TypeScript-Code geschrieben werden.
Die vorhandene Engine verarbeitet Klassentags, Attributaffinitäten,
Rolldefinitionen für Charakter-Mastery, deklarative Talentbäume, kompatible
Fraktionen, gewichtete Namenspools, Schadenstypen, Statusdefinitionen und
Fähigkeitseffekte. Das Feld `animation` verbindet die Fähigkeit mit einem
Engine-VFX-Thema; `icon_prompt` beschreibt ihr individuelles generierbares
Symbol. Beim Bearbeiten sollten stabile Inhalts-IDs nicht entfernt oder
umbenannt werden.
