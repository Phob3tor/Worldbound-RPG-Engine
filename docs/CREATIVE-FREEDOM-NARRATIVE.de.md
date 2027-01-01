# Creative Freedom 1.20 – lokale Erzähl-KI

Alle 21 Welten erhalten auf ihre eigene Spielwelt abgestimmte Text-Prompts. Rekrutierung und Regeneration übergeben die bereits festgelegte Figur: exakten Namen, Spezies beziehungsweise Daseinsform und Untertyp, Herkunft, Zuordnung, Klasse, charakteristische Anatomie sowie gewählte Eigenschaften. Zufällige Schreibimpulse dienen nur der Variation der Prosa und sind keine bereits geschehenen Ereignisse.

Das Lebensalter wird gesondert vom sichtbaren Alter angegeben, sofern diese Angaben sinnvoll und bekannt sind. Bei unsterblichen Gestalten, digitalen Entitäten oder körperlosen Formen darf das Modell kein menschliches Lebensalter erfinden. Wild Dominion benutzt die tatsächliche Tierart, natürliche Anatomie und Lebensphase; Microcosmos verwendet ausdrücklich fiktive mikroskopische Lebensformen ohne projektierte menschliche Gesichter oder Berufe. Der Spielername, die Zuordnung und Spielwerte bleiben serverseitig verbindlich.

## Ausgabe und Fehlerbehandlung

Die lokale ComfyUI-Anbindung bleibt erhalten. Systemtext, kurze strukturierte Fakten und Ausgabe-Schema sind getrennt. Die Ausgabe ist genau ein JSON-Objekt; das vollständige Biografie-Schema unterstützt weiterhin Mononyme, Aliase, Persönlichkeit, Biografie, Motivation und optionale Zitate und Spezialisierungstexte. Kurze Beschreibungstexte dürfen dagegen ein einfaches `description`-Objekt zurückgeben. Die vorhandenen Workflow- und Modelldateien, Sampling-Einstellungen und LoRA-Konfigurationen werden nicht ersetzt.

Der Server prüft das JSON-Schema und lehnt abgeschnittene, mehrdeutige oder doppelte JSON-Schlüssel sowie erkennbare Widersprüche zu Identitätsnamen, Alter oder Daseinsform ab. Bei Fehlern greift die konfigurierte Anzahl Wiederholungen mit zusätzlichem Ausgabehinweis und gegebenenfalls höherem Tokenbudget. Nur wenn ausdrücklich zugelassen, wird ein lokaler Ersatztext eingesetzt. Dieser ist in den fünf unterstützten UI-Sprachen erhältlich. Bei gesperrtem Ersatztext bleibt eine bereits vorhandene Biografie bei einem Regenerationsfehler erhalten. Eine konservative Textprüfung ist kein Beweis, dass beliebige Modellprosa semantisch fehlerfrei ist; erzeugte Texte ändern deshalb keine Spielwerte, Beziehungen, Gegenstände oder gespeicherten Errungenschaften.

Wer den bisherigen `comfy_custom_nodes/underworld_text`-Ordner manuell in seine ComfyUI-Installation kopiert hat, kann ihn mit der aktualisierten mitgelieferten Fassung ersetzen und ComfyUI neu starten. Es sind keine neuen Anschlüsse im bisherigen Standard-Graph nötig.

## Beziehungen, Chroniken und weitere Texte

Beziehungsgeschichten verwenden ausschließlich die eigenen Charaktere des angemeldeten Profils, tatsächlich gespeicherte Begegnungen und gemeinsame Ereignisse. Eine nicht aufgezeichnete Verwandtschaft, Romanze, Schlacht oder Beförderung ist kein verbindlicher Fakt. Chroniken und Reiseberichte unterscheiden dokumentierte Ereignisse von Reflexionen; mögliche Epiloge sind als hypothetische Zukunft zu kennzeichnen. Ausgaben übernehmen nicht selbst die Mechanik. Gegenstands-, Katalog-, Missionshintergrund-, Rivalitäts-, Artefakt- und Implantattexte verwenden die tatsächlichen verfügbaren Daten und die jeweilige Weltstimmung. Wo Inhalte bereits kuratiert oder deterministisch erzeugt werden (Gegnernamen, Missionswerte, Abenteuerereignisse, Belohnungen), bleiben sie erhalten: Die KI ist kein zusätzlicher Zufallsgenerator für Spielregeln.

## Überprüfung

Die Vorher-Nachher-Datei `freedom-narrative-examples.json` enthält synthetische Beispiele aus allen 21 Welten auf identischen gespeicherten Charakterzuständen und Seeds mit denselben Workflow-Einstellungen. Zeichenanzahlen sind keine Tokenmessung. Es handelt sich um Prompt-Vergleiche, nicht um eine Aussage zur tatsächlichen Qualität beliebiger lokaler Modelle.

Eine direkte HTTP-Integration mit separatem ComfyUI-Mock prüfte absichtlich beschädigtes erstes JSON und Wiederholung; lokalisierte Ersatztexte; den Erhalt der vorhandenen Figur und Biografie nach fehlgeschlagener Regeneration; eine tatsächlich ausgespielte gemeinsame Begegnung und daraus abgeleiteten französischen Beziehungstext; Tier-, Mikroform- und Digitalfiguren sowie eine italienische Chronik. Das ist keine echte GPU-/RTX4090-Inferenz. Die lokale Modellinstallation und GPU-Treiber müssen weiterhin auf dem Zielrechner überprüft werden.
