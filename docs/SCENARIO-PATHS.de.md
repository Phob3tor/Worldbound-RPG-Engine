# Begegnungspfade, Dream Composer und Dream Journal

Diese optionalen Funktionen verwenden die bestehende Worldbound-Kampfengine. Sie sind nicht an einen bestimmten Modultitel gebunden. Ein Modul aktiviert sie durch `scenario_paths` im Manifest (`content` und `mechanics`). Die Regeln, Gegner, Regionen und Bilder kommen aus den vorhandenen Moduldefinitionen. Das Sprachmodell entscheidet niemals über den Ablauf eines Kampfes.

## Wiederkehrende Träume

Im Menü **Recurring Dreams** zeigt jedes Szenario den vertrauten Ausgangsort, Gegnerstärke, Zahl der Phasen, bisherige Besuche, Siege und höchste erreichte Phase. Mit der Auswahl eines Weges und einer Team-Gruppe kann die Begegnung gestartet werden. Drei freiwillige Herangehensweisen verändern die anfängliche Stabilität und die aus einem festen Seed abgeleitete Route:

- dem vertrauten Wahrzeichen folgen,
- innehalten und beobachten (+12 Stabilität),
- dem Widerspruch folgen (−12 Stabilität).

Jeder Besuch hat einen reproduzierbaren Seed aus Pfad-ID, Besuchszähler und gewähltem Ansatz. Der Ausgangsort bleibt gleich; nachfolgende Szenen, Gegnerparameter und zusätzliche Regeln können sich ändern. Die maximale Zahl vorbereiteter Etappen ist fünf. Jede Etappe kann unabhängig davon die begrenzten, serverseitig definierten Begegnungsebenen enthalten. Ein optionaler Endboss verwendet seine normalen, Katalog-basierten Bossphasen. Die Figuren und ihre Synergien bleiben innerhalb einer Route als Start-Snapshot erhalten. Überlebende nehmen ihre HP mit und erhalten 12 % Erholung; keine unbegrenzte Wiederbelebung. Eine Niederlage, ein Unentschieden oder der letzte Sieg beendet den Pfad.

Laufende Pfade sind normale, gespeicherte Battle-Datensätze. **Resume encounter** setzt den gleichen Kampf fort, statt einen neuen Besuch zu zählen. Die erste vollständige Route hinterlegt ein einmaliges Andenken im Traumtagebuch. Wiederkehrende Träume sind im aktuellen Release bewusst von der üblichen Wirtschaftsprogression getrennt: Sie zahlen keine Währung, XP, Gegenstände, Tokens oder Affinität aus. Gemeinsame durchgespielte Träume sammeln kosmetische Erinnerungen im Tagebuch und verändern keine Kampfstatistik. Reguläre Kampagne, Arena, Dungeons, Raids und Expeditionen verwenden weiterhin ihre gewöhnlichen Belohnungs- und Beziehungssysteme.

## Eigene Traumkompositionen

In **Dream Composer** können bis zu 40 Begegnungen pro Profil gespeichert werden. Ein Szenario enthält:

- Name, Startregion und optional alternative Hintergründe für maximal fünf Etappen;
- optional eine eigene hochgeladene Hintergrundgrafik (nur für den Besitzer sichtbar);
- eine bereits definierte Start-Traumebene, Initialstabilität (0–100), maximal die konfigurierte Anzahl bekannter Regeln;
- Gegner-Rang, Gegner-Level, Teamgröße und Schwierigkeitsgrad;
- Seed, optional Endboss und bei Bedarf ausgewählte eigene Roster-Gegner;
- optionale Einschränkungen auf bekannte Transformationsformen und Startwerte deklarierter Sekundärressourcen.

Ein gewählter Start-Layer verwendet unmittelbar seine authentischen Katalogeffekte und lässt frühere Ebenen aus. Eine andere Region kann beim nächsten Etappenwechsel ein neues, authored Layer-Set verwenden. Der Unterschied zwischen einem Start-Layer und einer späteren Etappe ist im Kampfbildschirm sichtbar. Transformations- und Ressourcenwerte sind begrenzt, Regeln werden nicht durch Freitext definiert. Bei deaktivierten Begegnungsregeln sind die Sonder-Overrides nicht verfügbar. Ein leerer Formenfilter schaltet Gestaltwechsel ab, ein nicht gesetzter Filter nutzt alle regulär erlaubten Gestalten. Individuelle Ressourcenwerte sind initiale Vorgaben für beide Teams, gedeckelt durch deren reguläre Ressourcen-Maxima.

Alle eigenen Kompositionen laufen serverseitig als **Training**-Begegnungen. Auch wenn ein Boss enthalten ist, erhält der Besitzer weder regulären Bossfortschritt noch EP, PP, TP, Ausrüstung, Tokens, Vertrags- oder Affinitätsfortschritt. Die Option `free_progress` steht im Composer nicht zur Verfügung. Derselbe gespeicherte Seed und unveränderte Startdaten ergeben dieselbe Begegnung innerhalb der gleichen Inhalts-/Engine-Version.

## Persönliches Traumtagebuch

Das **Dream Journal** hat vier Bereiche: Entdeckungen, Begegnungschronik, gemeinsame Erinnerungen und private Notizen. Aus der eigenen Charakter-Sammlung und den tatsächlich gespeicherten Kämpfen werden Existenzformen, Unterarten, Gruppen (Symbole, Emotionen etc.), besuchte Regionen, ausgeführte Regeln, besiegte Bosse, Artefakte und wiederkehrende Begegnungen dargestellt. Die jüngste Chronik ist begrenzt; das bestehende Sammlungs- und Beziehungsinterface bleibt unabhängig verfügbar.

Die gemeinsamen Traumerinnerungen basieren auf autorisierten, im eigenen Profil gespeicherten Teams. Über die Beziehungskomponente kann der Spieler selbst eine Geschichte schreiben oder bewusst die eigene ComfyUI-Option zur Generierung einer gemeinsamen Geschichte auslösen. Private Tagebuchnotizen werden **nie** in die LLM-Kontexte übernommen. Sie bleiben im lokalen Profil, können editiert oder gelöscht werden, und werden in den ausdrücklich erstellten Profil-Backups übernommen. Auch in die internen Einstellungen von Bild-/Text-Generierungsjobs werden sie nicht kopiert. Bereits exportierte Backups bleiben selbstverständlich unverändert. Bis zu 80 Notizen mit je 3000 Zeichen Inhalt sind möglich.

## Modding: Inhaltsbeispiel

```json
{
  "enabled": true,
  "regions": [{"id":"garden", "name":"The Garden", "description":"A fictional garden."}],
  "paths": [{
    "id":"garden_return", "name":"Return to the Garden",
    "description":"A familiar starting point with varying later rooms.",
    "home":"garden", "scenes":["garden","hallway"],
    "rank":1, "level":1, "size":2, "phases":3, "stability":80,
    "rules":["authored_rule"], "difficulty":"normal", "memento":"A Garden Memory"
  }]
}
```

Alle Szenen müssen in `prompts.catalog.scenes` existieren; Regeln und Bosse müssen auf gültige IDs aus ihren jeweiligen Katalogen verweisen. `rules`, `boss`, `difficulty` und `memento` sind optionale Pfadfelder. `phases` liegt bei 2–5 für wiederkehrende Pfade und bei 1–5 für eigene Kompositionen. Die Starterregion `home` darf auch eine Dungeon-Szene sein. Definiere stabile eindeutige `id`-Werte innerhalb jedes Scene-Layer-Arrays, damit der Composer diese Ebenen auswählen kann. Module ohne aktive Encounter-Regeln können die Pfadfunktion ebenfalls verwenden; in ihnen gelten normale Kampfregeln.

Zusätzliche Daten sind im bestehenden JSON-Profilfeld `scenario_paths_state` gespeichert; keine zusätzliche DB-Tabelle oder Neuinstallation nötig. Portable Importe validieren sämtliche Katalogreferenzen, erhalten bestehende Notizen/Kompositionen bei ID-Konflikten, vereinigen Fortschritt monoton und übernehmen keine aktiven importierten Run-Handles. Die lokalen Original-Backups erhalten wie gewohnt die bestehenden Battle-Datensätze. Profil-Export ist eine Kopie; importierte aktive Kämpfe folgen der bestehenden Engine-Policy und werden nicht als aktiv fortgesetzt.
