# Asset-Vorschau-Galerie (Worldbound 1.5)

Die optionale Vorschau ist eine kleine, **private** Generierungsrunde vor der ersten umfangreichen Asset-Generierung. Die bisherige direkte Generierung bleibt unverändert verfügbar. Eine Vorschau allein erzeugt keine Rekruten, keine Gegenstände im Inventar und keine für andere Profile sichtbaren Modulbilder.

## Ablauf

1. Im Generation Studio die **Asset Preview Gallery** öffnen. Anzahl der Portraits pro vorhandener Spezies, Gegner- und Bossbilder, Schauplätze, Ausrüstung, Fähigkeitsicons, Token und Fraktionssymbole wählen. Standard: 2 pro Spezies, jeweils 2 für Gegner, Bosse, Hintergründe, Ausrüstung und Fähigkeiten sowie 1 Token und 1 Fraktionssymbol. Landschafts- und Icon-Größen übernehmen das gewählte Asset-Setup. Optional eine Stil-ID und FLUX-/LoRA-Parameter für den Versuch wählen. Es werden höchstens 180 Beispiele pro Sitzung angelegt.
2. Die Auswahl wird mit den vorhandenen Moduldefinitionen erstellt. Es gelten echte Klassen-/Spezieskompatibilitäten, Anatomie-, Manifestations- und Ausrüstungsprompts, Art Direction sowie dieselben API-Workflows wie bei regulären Bildern. Der optionale Startseed bestimmt die Auswahl und eine reproduzierbare Folge von Bildseeds; einzelne Varianten können ihren Seed behalten oder gezielt ändern.
3. Die Warteschlange nutzt denselben begrenzten, serverseitig beobachteten Generator wie alle übrigen Bilder. Vorschauaufträge werden in kleinen Gruppen nachgeladen und beeinflussen die reguläre Queue-Kapazität. Ist die Datenbasis für vergleichbare Generierungszeiten noch zu klein, wird statt einer erfundenen Restzeit „wird berechnet“ angezeigt. Pausieren, Fortsetzen und Abbrechen sind möglich; ein bereits laufender GPU-Auftrag darf sicher fertig werden. Ein normaler Prozess-/Browserneustart verliert keine geplanten Jobs. Bei einer vollständigen Backup-Wiederherstellung werden nicht abgeschlossene Aufträge aus Sicherheitsgründen nicht automatisch an einen möglicherweise anderen ComfyUI-Host geschickt.
4. Einzelbilder ansehen, tatsächlichen Prompt, Seed, Größe, Artstyle sowie Konfigurations-ID prüfen. **Accept** bestätigt dieses konkrete Bild, **Reject** markiert es als nicht geeignet. Eine neue Variante mit ursprünglichem oder neuem Seed nutzt aktuelle bzw. gewählte Artstyle-/FLUX-/LoRA-Einstellungen. Ältere fertige Varianten bleiben individuell auswählbar und werden nach erneuter Auswahl wieder ausdrücklich bestätigt. Historische Sitzungen sind lesbar, aber nicht mehr veränderbar.
5. Erst mit der ausdrücklichen Aktion **Continue with full generation** beginnt die reguläre Massengenerierung. Der Benutzer kann die zu verwendende Stil-ID, FLUX-Parameter/LoRA-Auswahl und Bildgrößen festlegen. Diese werden für den Auftrag eingefroren. Bereits vorhandene, mitgelieferte oder manuell hochgeladene Bilder werden nicht ersetzt. Bestehende direkte Regenerierungsfunktionen bleiben separat verfügbar.

## Wiederverwendung und Schutz bestehender Daten

- Vor der Bestätigung ist jedes Vorschau-Bild ein ausschließlich dem eigenen Account zugängliches privates Media-Objekt. Kein Vorschau-Job schreibt den gemeinsamen Modul-Asset-Index.
- Nach Bestätigung kann ein **akzeptiertes, erfolgreiches, kanonisches** Gegner-/Boss-/Hintergrund-/Icon-Beispiel unter seinem regulären Asset-Schlüssel in das Modul übernommen werden. Es muss noch fehlen und die **exakte** aufgelöste Bildkonfiguration muss übereinstimmen: endgültiger Prompt und alle Workflow-Node-Inputs, Seed, Modell-Dateinamen, Artstyle, LoRA-Kette, Workflow-Datei/Mapping sowie Ausgabeformat, Kompression, Qualität, Generierungsmodus und Host-Identität. Der zusammengefasste Hash enthält keine offen lesbaren Zugangsdaten. Die Konfigurations-ID sagt nicht aus, dass ein Ferndienst eine Modelldatei mit gleichem Namen nicht zwischenzeitlich ausgetauscht hat.
- Bei einer Abweichung wird das Bild nicht als reguläres Asset übernommen. Die Rückmeldung listet wiederverwendete und übersprungene Beispiele mit Grund. Ein weiterer regulärer Generierungsauftrag verwendet dann die aktuell bestätigte Konfiguration.
- Bestätigte Bilder werden ohne erneute KI-Generierung und ohne zweite JPEG-/WebP-Kompression aus einem verifizierten privaten Vorschau-Bild in den Modulordner kopiert. Ein anderes Profil desselben Moduls mit identischer Asset-Konfiguration kann das gemeinsame Bild wiederverwenden. Vorhandene Bilder und vorherige Varianten bleiben erhalten.
- Abgelehnte Bilder werden niemals direkt aktiviert. Für den entsprechenden noch fehlenden regulären Schlüssel wird bei anschließender Massengenerierung ein frischer Seed verwendet, sofern nicht ausdrücklich ein fester globaler/Kategorie-Seed eingestellt ist. Der Benutzer kann in der Vorschau ebenso den bisherigen Seed beibehalten, um reine Stiländerungen zu vergleichen.
- Synthetische Charakter- und zufällig gewürfelte Ausrüstungsbeispiele sind **Testmotive**, keine persistenten Spielcharaktere oder Gegenstände. Sie demonstrieren tatsächliche Portrait- und Gear-Prompts, können aber nicht automatisch einem späteren anderen Rekruten/Gegenstand zugeordnet werden. Die anschließende Massengenerierung erstellt nur fehlende reguläre Modulbilder (Gegner und/oder Hintergrund-/Icon-Katalog); persönliche Rekruten und Ausrüstung werden weiterhin über ihre bestehenden Spielmechaniken generiert. Angepasste private Inhalts-Packs werden nicht in fremdgenutzte Modul-Assets veröffentlicht.
- Vorschau-Sitzungen und rein temporäre Vorschau-Medien werden beim portablen Profilexport bewusst weggelassen; bestätigte kanonische Bilder sind reguläre Modul-Assets. Vollständige Instanz-Backups enthalten auch abgeschlossene Vorschau-Galerien und deren Medien. Falls ein Benutzer ein privates Vorschau-Bild ausdrücklich einer normalen Charakter-/Asset-/Einstellungsreferenz zuweist, bleibt diese reguläre Referenz beim Profilexport erhalten.

## Technische Schnittstelle

| Methode | Pfad | Zweck |
|---|---|---|
| GET | `/api/asset-previews` | Letzte Galerie und Statistik; optional `plan_id` für Historie |
| POST | `/api/asset-previews/start` | Konfigurierte Beispiele planen, noch keine Massengenerierung |
| POST | `/api/asset-previews/{item_id}/regenerate` | Neue Variante (`seed_mode: original/new`, optional `seed`, Stil/FLUX-Overrides) |
| POST | `/api/asset-previews/{item_id}/decision` | `accepted`, `rejected` oder `pending` |
| POST | `/api/asset-previews/{item_id}/select` | Frühere fertige Jobvariante auswählen |
| POST | `/api/asset-previews/control` | `pause`, `resume`, `cancel` |
| POST | `/api/asset-previews/confirm` | Erfordert `confirm: true`; akzeptierte exakte Assets übernehmen und fehlende Modulkatalog-Assets planen |
| GET | `/api/generation/timing?namespace=preview` | Gemessene Vorschau-Queue inklusive noch nicht nachgeladener Jobs |

Die Anwendung verwendet die vorhandene lokale Datenbank und die gemeinsame serielle Job-Queue. Zusätzliche Modelldownloads, Plugins oder Deployment-Dienste sind nicht notwendig. Prompt- und Workflow-Fingerprint-Tests sowie Mock-ComfyUI-Integration prüfen die technische Übergabe, ersetzen aber keine visuelle Prüfung echter FLUX-Bilder auf der Ziel-GPU.
