# Gebäudeillustrationen (Engine 1.7)

Gebäudeillustrationen sind ein optionaler Bestandteil der Siedlungsverwaltung. Ein Modul, das `settlement.enabled` konfiguriert, kann für jeden Eintrag in `settlement.buildings` einen englischen, inhaltlichen `art_prompt` hinterlegen. Die Engine verwendet die eindeutige Gebäudekennung als Asset-Key `building:<id>`. Name, Gebäudefunktion und Ausbaufortschritt bleiben im Siedlungssystem; die Illustration hat keinen Einfluss auf Kosten, Produktion oder Boni. Eine Illustration zeigt den Gebäudetyp; man muss sie nicht pro Ausbaustufe erneut generieren.

Die Bilder nutzen dieselbe vorhandene FLUX-/ComfyUI-Pipeline wie alle anderen Modul-Assets. Der spezielle Art-Direction-/FLUX-Kategorie-Schlüssel ist `building_background`. Landschaftsauflösungen 512×288, 768×432 oder 1024×576, lokale Styles, LoRAs, Workflows und Bildkompression gelten unverändert. Das optionale Modul-Prompttemplate `building_art` darf die Platzhalter `$label` und `$description` verwenden. Wenn es fehlt, nutzt die Engine einen zentrierten, vollständig erkennbaren Einzelbau ohne Beschriftung. Die Style-Schicht wird weiterhin separat hinzugefügt.

## Verwendung

- Im Siedlungsbildschirm lassen sich fehlende Bilder erzeugen, fehlerhafte Jobs erneut versuchen und eigene Bilder hochladen. Im Bereich Generated art & icons sind die Gebäude außerdem gesondert filterbar.
- Die aufbewahrte generierte Illustration ist ein Modul-Asset unter `modules/<modul>/assets/generated/`, gemeinsam verwendbar durch die Profile dieses Moduls. Eine neue Generierung ersetzt die veröffentlichte Zuordnung erst nach erfolgreicher Fertigstellung; frühere Bild-IDs bleiben erhalten. Nicht eigens konfigurierte Profile können dasselbe Standardbild auch bei unterschiedlicher Auflösungseinstellung nutzen; eigene Style-/FLUX-Varianten folgen wie bisher der exakten Konfiguration. Gleichartige noch laufende Standardjobs werden profilübergreifend zusammengeführt.
- Ein manuell hochgeladenes Bild ist ein privater Override des angemeldeten Profils. Es verändert weder die gemeinsame Bilddatei noch die Zuordnung anderer Spieler. Der normale Bild-Upload validiert JPEG, PNG und WebP. Eine explizite Regenerierung kann den eigenen Override ersetzen; standardmäßig bleibt er geschützt.
- In der Asset Preview Gallery ist Settlement buildings nur bei Modulen mit Gebäuden sichtbar. Die Anzahl ist begrenzt, und Testbilder bleiben privat. Erst eine bestätigte, akzeptierte Vorschau, die exakt zur finalen Konfiguration passt, kann als kanonisches Modul-Asset wiederverwendet werden. Ansonsten wird sie nicht veröffentlicht.
- Der normale Generation-Worker sowie die bestehenden Warte-, Fehler-, Zeit- und Hauptgenerierungspläne gelten auch für Gebäude. Es gibt keinen zusätzlichen Worker und keine automatische Generierung bei Ausbau.
- Im Mock-Modus erscheint eine klar gekennzeichnete Platzhalterillustration einer Anlage. Echte Bilder entstehen in ComfyUI auf dem eigenen Rechner.

## HTTP / Modulentwicklung

- GET `/api/mission-backgrounds/buildings`: ausschließlich Gebäudestatus, aktuelle Medien-IDs, Fehler, manuell/geteilt und Erzeugungsstatus.
- POST `/api/mission-backgrounds/queue`: normale Queue mit `keys: ["building:command_center"]`, Bildmaßen und optionalem `retry_failed` / `regenerate` / `replace_manual`.
- POST `/api/media`: normaler Upload, anschließend PUT `/api/mission-backgrounds/image` mit Key und zurückgegebener media_id. Beide schreibenden Asset-Routen bieten `?compact=true` für die Siedlungsansicht, damit nur eine kurze Erfolgsantwort statt des gesamten Weltkatalogs übertragen wird.
- Die normalen `/api/asset-previews`-Routen akzeptieren zusätzlich den Count `building`. Ein vorhandenes Modul ohne Siedlung erzeugt keine Gebäudeeinträge. Private Content-Pack-Gebäude werden nie als gemeinsame Modulbilder veröffentlicht.
- Moduldefinitionen sind die einzige Quelle gültiger Building-IDs; der Portable-Import validiert den Key gegen die aktive Definition. Die Bilder verwenden das vorhandene übertragbare Medien-/Assetformat; es ist keine Save-Migration nötig.
