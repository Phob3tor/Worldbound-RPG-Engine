# Globale Bildverwaltung vor dem Login

Die Bildverwaltung befindet sich direkt auf der Anmelde- und Registrierungsseite. Sie arbeitet unabhängig von Spielprofilen und benötigt kein Spielkonto. Der Standard ist **nur fehlende Bilder erzeugen**. Die Verwaltung regeneriert ausschließlich kanonische, gemeinsam genutzte Modulbilder; private Charakterporträts, individuelle Ausrüstung, manuelle Uploads und Spielstände bleiben unverändert.

## Installation absichern

Standardmäßig ist die globale Bildverwaltung vor dem Login für jeden erreichbar, ohne Profil und ohne Schlüssel. Jede Person mit Zugriff auf die Anwendung kann damit gemeinsam genutzte Bilder verwalten. Beschränke eine offene Installation auf ein vertrauenswürdiges lokales Netzwerk. Optional kann der Schutz mit `WB_ART_REQUIRE_OPERATOR_KEY=true` und einem starken `WB_ART_OPERATOR_KEY` (mindestens 12 Zeichen) in der lokalen `.env` aktiviert werden. Erstelle den Container danach neu (`docker compose up -d --force-recreate`). Ein bisher vorhandener Schlüssel allein aktiviert den Schutz nicht. Geschützte Operator-Sitzungen bleiben unabhängig von Spielprofilen. Der zusätzliche Request-Header für schreibende Anfragen bleibt in beiden Modi erhalten.

## Lokale ComfyUI-Verbindung

Wähle die passende Installationsverbindung: Docker-Host, verwalteter ComfyUI-Container, ComfyUI auf demselben Host oder eine vom Administrator festgelegte `WB_ART_COMFY_URL`. Der Mock-Modus ist ausschließlich für Integrationstests. Modellnamen, Workflow, Auflösung, Steps, Guidance, JPEG-Kompression, Artstyle pro Modul und optionale erweiterte FLUX/LoRA-Konfiguration werden separat gespeichert und überschreiben keine Spielerprofile. Speichere die Einstellungen, teste die Verbindung und starte dann die Warteschlange.

## Bilder auswählen und generieren

- Wähle eine, mehrere oder alle installierten Welten.
- Wähle Welt-Vorschaubilder, kanonische Gegnerporträts, Hintergründe und/oder gemeinsame Icons. Der Schnellknopf für alle Welt-Vorschaubilder erzeugt immer nur fehlende Cover.
- Optional kann vorhandene gemeinsam erzeugte Kunst für die gewählten Welten und Kategorien nach einer expliziten Bestätigung ersetzt werden. Das betrifft alle Spielerprofile dieser Welten; private Bilder bleiben unangetastet.
- Der persistente Plan zeigt den aktuellen Auftrag, abgeschlossene/fehlgeschlagene Bilder, verbleibende Aufgaben, Fortschritt pro Welt und Kategorie und eine aus tatsächlichen Bildzeiten berechnete Restzeit. Er bleibt aktiv, wenn du das Fenster schließt. Pausieren, Fortsetzen, Abbrechen und gezieltes Wiederholen fehlgeschlagener Aufgaben sind möglich.
- Unter „Gemeinsame Weltbilder durchsuchen“ kannst du die Bildbestände filtern, suchen und ansehen.

Die Weltwahl verwendet erzeugte Vorschaubilder, sobald diese vorhanden sind; ansonsten bleiben die mitgelieferten SVG-Vorschauen sichtbar. Die Weltcover bleiben öffentlich sichtbar; die gemeinsame Bildverwaltung und ihre Bestände sind standardmäßig ebenfalls erreichbar. Bei optional aktiviertem Schutz ist dafür eine Operator-Sitzung nötig. Private Bilder bleiben durch das jeweilige Spielprofil geschützt.

Bei vorhandenen Installationen ist keine neue Anmeldung oder Profilanlage für die globale Verwaltung notwendig. Ein erfolgreicher Mock-Test prüft die Kommunikation, Speicherung und Vorschau; er ist kein Nachweis echter GPU-Inferenz. Echte Bilder werden in der eigenen ComfyUI-Installation generiert.

## Umfang der zwölf Welten (1.10.0)

Ein frisches Quellpaket enthält **44.183 generierbare gemeinsame Assets**:
12 Weltcover, 28.714 Gegner-/Boss-Porträts, 3.516 Hintergründe und
11.941 quadratische Icons bzw. andere gemeinsam genutzte Assets. Die 12 Welten
sind unabhängig auswählbar. Ausgelieferte SVGs sind weiterhin verfügbar; diese
Zahl zählt die generierbaren kanonischen Bildziele, nicht individuelle
Rekrutenporträts oder beliebig viele generierte benutzereigene Items.
Die tatsächliche fehlende Menge sinkt, wenn gemeinsame Bilder bereits
existieren. Große Generierungen können mehrere Tage dauern. Auf der eigenen
GPU erst die zwölf Cover oder eine einzelne Kategorie testen; die Queue
berechnet die ETA anhand tatsächlich abgeschlossener Aufträge.
