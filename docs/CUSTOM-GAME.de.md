# Worldbound Engine 1.20 – Custom Game

Die Engine hat einen dauerhaft an das Profil gebundenen dritten Modus. Er
ist weder eine automatisierte Änderung eines vorhandenen Spielstands noch
eine zweite Kampfengine.

| Modus | Spielregeln |
|---|---|
| Sandbox | Bestehender unbegrenzter Experimentiermodus. Keine Änderung. |
| Progression | Bestehende verdiente Tokens und feste Modulregeln. Keine Änderung. |
| Custom Game | Verdiente Tokens und regulärer Spielverlauf; individuell konfigurierbare Regeln pro Profil. |

Modul und Spielmodus sind nach der Erstellung des Accounts unveränderlich.
Die Regeln eines Custom-Game-Profils können jederzeit in dessen Settings
angepasst werden. Alte Sandbox- und Progression-Accounts werden nicht
konvertiert und können die Custom-Regel-API nicht verwenden. Custom Game
erteilt keine unrestricted Sandbox-Rechte, keine manuellen Gratis-Rang-
Token-Ziehungen und keine Aktivierung beliebiger Sandbox-Content-Packs.

## Rekrutierung

Die ursprünglichen Modulverteilungen aus Version 1.19 dienen ausschließlich
als Ausgangswerte. In Custom Game lassen sich sämtliche Token-Zeilen frei
innerhalb der im Modul existierenden Ränge konfigurieren. Ein
Standard-Token kann zum Beispiel 100 % Wahrscheinlichkeit für Rang 6
besitzen; ein mythischer Token kann umgekehrt ausschließlich Rang 1 ergeben.
Die ursprünglichen Grenzen sind in Progression und Sandbox unverändert.

Jede Zeile enthält exakt die tatsächlichen Rang-IDs des Moduls und muss
insgesamt exakt 100 Prozent ergeben. Sowohl 0 als auch 100 sind zulässig,
einschließlich Dezimalzahlen mit bis zu neun Nachkommastellen. Die Engine
wandelt Prozentwerte in ganzzahlige Gewichte um und verwendet einen
serverseitigen, gleichverteilten Zufallsticket-Roll. Eine Auswahl mit
0-Prozent-Wahrscheinlichkeit ist strukturell unerreichbar. Die
Token-Bezeichnungen, Modulübersetzung, gewählte Spezies, Fraktion und Klasse
haben keinen Einfluss auf diesen Rangwurf. Modellspezifische KI- oder
Bildgenerierung wird erst nach der festgelegten Seltenheit ausgeführt.

Der Rekrutierungsbildschirm zeigt die tatsächlichen Basiswerte des Profils,
Minimum und Maximum, den aktuellen Schutz und die ggf. abweichenden Chancen
für die nächste garantierte Ziehung. Der Verlauf zeigt für Custom-Rekruten
zusätzlich die damals gültige Regelrevision. Spätere Änderungen schreiben
keine historischen Rekrutierungen oder Seltenheiten um.

### Individueller Rekrutierungsschutz

Jeder definierte Token besitzt seine eigene Regel:

- aktiviert/deaktiviert;
- Schwellenwert von 1 bis 10.000 Ziehungen;
- garantierter Mindestrang;
- Reset bei einem regulären Treffer (optional).

Ein aktiver Garantierang muss in der aktuellen Verteilung eine **positive**
Wahrscheinlichkeit haben. Ein ausgeschlossener Rang darf nicht als
Pity-Ergebnis erzeugt werden. Der Schutz erhöht nur zu niedrige Ziehungen
bis zum Zielrang und belässt höhere reguläre Ziehungen unverändert.

Bei aktiviertem Reset zählt die Engine erfolglose Ziehungen in Folge. Ein
echter Treffer mindestens auf dem Garantierang oder eine erzwungene Garantie
setzt den Zähler zurück. Bei deaktiviertem Reset werden auch natürliche
Treffer vor der Schwelle mitgezählt. Nach Erreichen der Schwelle wird das
Garantieintervall verbraucht und beginnt erneut (periodischer Schutz).
Dies ist bewusst **keine dauerhafte Garantie nach einem einmaligen
Schwellenwert**. Ein deaktivierter Token-Schutz oder die globale Pause
belässt seinen Zähler unverändert. Senkt der Spieler einen Schwellenwert
unter seinen bisherigen Fortschritt, wird der Zähler auf den höchsten
zulässigen Wert begrenzt, damit die nächste Ziehung geschützt sein kann.

## Startressourcen und spätere Regeln

Die Startanzahl jeder vorhandenen Token-ID sowie Start-Progressionspunkte
und Trainingspunkte lassen sich bei der Profilerstellung zwischen 0 und
1.000.000 ganzen Einheiten bestimmen. Die tatsächliche Startgutschrift wird
einmalig beim Anlegen des Accounts festgehalten. Ein späterer Regelwechsel
oder Reset kann keine erneute Startgutschrift auslösen. Bereits verdiente
Ressourcen bleiben bestehen.

Kampfbelohnungen, Aktivitätsregeln und Schwierigkeitsparameter verwenden die
vorhandene Kampfengine und ebenfalls ausschließlich die gespeicherten
Custom-Regeln des Profils. Sie sind getrennt von den
Charakter-Rekrutierungswahrscheinlichkeiten.

## Vorschau, Speicherung, Regelrevision und Presets

Die Regelverwaltung bietet die Modulstandards, eine lokale Eingabeprüfung
und die verbindliche serverseitige Vorschau. Ungültige Regeln lassen sich
nicht speichern. Eine tatsächliche Änderung oder ein Reset erhöht die
Regelrevision. Ein veralteter Browserentwurf muss vor dem Speichern
aktualisiert werden, damit keine neueren Einstellungen überschrieben werden.

Die Daten sind in der bestehenden Profil-Konfiguration gespeichert.
Die Versionsnummer des Schemas ist zunächst **1**; jede aktive Konfiguration
besitzt eine separate Revision. Ein Reset betrifft nur Regeln (einschließlich
späterer Pity-Schwellen), niemals Charaktere, Inventar, Spielwährungen,
Fortschritte oder Presets. Die ursprüngliche Startgutschrift bleibt erhalten.

Bis zu 40 persönliche Presets sind möglich. Ein Regel-Preset enthält
Modul-ID, Schema-Version, Name und die vollständigen Regeln. JSON-Exporte
enthalten keine Passwörter oder Sitzungsdaten. Der Import prüft die
Modulzugehörigkeit, Version und sämtliche Regeln. Er speichert lediglich ein
Preset; Laden, Vorschau und explizites Speichern sind erforderlich, um es
anzuwenden. Inkompatible Module und defekte Konfigurationen werden abgelehnt.

### Bereits gestartete Aufträge

Beim Beginn einer Rekrutierung werden der bezahlte Tokentyp, der
tatsächlich ausgewürfelte Charakter und der relevante Regelschnappschuss
festgeschrieben. Dieser enthält die Revision, die Wahrscheinlichkeitstabelle
dieses Tokens, die Pity-Regel sowie die Zählerstände vor/nach der Ziehung.
Bild- oder Biografiefehler und Wiederholungen ändern weder Rang noch
Regelschnappschuss, verbrauchen kein zweites Token und erhöhen den Zähler
nicht erneut. Auch laufende Kämpfe erhalten die zum Start ausgewählten
Regeln; eine spätere Änderung gilt erst für neue Kämpfe.

## Portabler Profilumzug

Ein vollständiges Custom-Game-Profil wird in ein **neues, leeres Profil
desselben Moduls und desselben Spielmodus** wiederhergestellt.
Die alte Währung, der Bestand an Token, bestehende Charaktere, Pity-Zähler,
Regelrevision und alle Presets werden übernommen. Die Startguthaben des
Zielaccounts werden dabei ersetzt und nicht zu den alten Ressourcen
hinzugerechnet. Ein übernommener fehlgeschlagener bezahlter Auftrag bleibt
erneut ausführbar und behält seinen ursprünglichen Regelschnappschuss.
Die bereits zuvor unterstützten Wiederherstellungsverfahren für Sandbox
und Progression bleiben erhalten. Ein Preset ist kein vollständiger
Spielstand und enthält keinen Spielerfortschritt.

## Implementierungsvertrag (Schema 1)

Die API liefert die tatsächlichen definierten Token-/Rang-IDs und aktuelle
Modulstandards, daher sind im Frontend keine Weltlisten oder
Wahrscheinlichkeiten fest codiert. Die Konfigurationsstruktur enthält:

- `recruitment.rarity_probabilities[token][rank]`: Prozentwerte;
- `recruitment.pity[token]`: `enabled`, `limit`, `rank`, `reset_on_success`;
- `starter`: `tokens`, `points`, `training`;
- `rewards`, `difficulty`, `progression`: Kampf-/Belohnungsregeln.

Public: `GET /api/custom-game/defaults?module_id=<id>`,
`POST /api/custom-game/preview-registration`. Die Registrierung akzeptiert
`game_mode: "custom"` und optional `custom_rules` (vollständiges,
validiertes Regelobjekt). Die Profilregelverwaltung verwendet
`GET /api/custom-game`, `POST /preview`, `PUT /api/custom-game`,
`POST /reset` und die Preset-Endpunkte unter diesem Präfix. Aktive
Änderungen verlangen die zuvor gelesene Revision.

## Prüfung

13 gezielte Unit-Tests (Custom-Regeln und die bewährten Prämissen aus 1.19)
prüfen unter anderem Extremwerte, Dezimalarithmetik, Fehlerfälle,
zusätzliche Tokentypen/Rankstufen und Pity-Varianten. In einer
reproduzierbaren statistischen Prüfung wurden **12.600.000 echte
Custom-Rangwürfe** ohne KI- oder Bildgenerierung ausgeführt
(100.000 je Token und je der 21 Module). Die bewusst abweichenden
Testverteilungen enthielten unter anderem 100 % Rang 6 über Standard,
100 % Rang 1 über Rare, weitere Dezimalverteilungen und ausgeschlossene
Ränge. Jeder gemessene zugelassene Anteil lag innerhalb einer konservativen
6-Sigma-Toleranz, verbotene Ergebnisse traten nie auf. Die periodischen
Pity-Garantieintervalle wurden zusätzlich deterministisch geprüft:
`docs/custom-recruitment-120-audit.json`.

Die separate HTTP-Prüfung mit ComfyUI-Mock demonstrierte eine zunächst
reservierte 6★-Standard-Ziehung unter Revision 1, einen absichtlich
verursachten KI-/Knotenfehler, die Änderung der Regeln auf 100 % Rang 1
(Revision 2) und danach die erfolgreiche Wiederholung exakt desselben
6★-Rekruten ohne weiteren Verbrauch. Die folgenden Ziehungen nutzten
dagegen Revision 2. Die Tests haben darüber hinaus Registrierungs-
und Vorschauvalidierung, Startguthaben, Revisionskonflikte, Preset-
JSON, Dezimal-Pity, ungültige Garantien, Reset ohne Guthabenänderung und
den unverändert geschützten Progression-Modus geprüft.

Mock-Tests verwenden keine echte GPU-Inferenz. Für Live-Bilder und
Biografien bleibt ein entsprechend installiertes lokales ComfyUI mit
den gewählten Modellen erforderlich.

Eine zusätzliche Prüfung in echtem Chromium bestätigte die exakten
Dezimalchancen und die gesonderten Chancen der geschützten nächsten
Ziehung, den Hinweis auf periodische Pity-Intervalle, die Auswahl
verdienter Token, eine tatsächlich ausgeführte Mock-Rekrutierung mit
ursprünglicher Regelrevision im Verlauf, pausierten Schutz sowie den
Hinweis zur Profilwiederherstellung. Bei 390 Pixel Bildschirmbreite
entstanden keine horizontalen Seitenüberläufe, externen Anfragen oder
JavaScript-Fehler.
