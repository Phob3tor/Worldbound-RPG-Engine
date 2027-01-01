# Worldbound RPG Engine 1.10.0 – Portrait-Pool-Hotfix

## Auswahl im Spiel

1. Warte, bis gerade laufende Bilder fertig sind; brich bei Bedarf **Cancel waiting portraits** ab.
2. **Settings → Enemy portraits → Reusable portrait pool**.
3. **Compact – fewer images** auswählen (wird sofort im Spielprofil gespeichert).
4. **Generate all missing enemy portraits** startet die kleinere Auswahl.
5. Mit **Detailed – many variants** lässt sich jederzeit nach Beenden der Warteschlange zum ursprünglichen Katalog zurückkehren.

Der kompakte Pool verwendet je visueller Identität ein bereits definiertes kanonisches Portrait statt mehrerer Varianten und Klassen-Kombinationen. Nationen/Fraktionen, Spezies, ausdrücklich definierte Unterarten, physische Formen und Geschlechter bleiben getrennt. Bei Welten ohne solche Identitäten bleibt die Klasse getrennt. Tiere und Mikroformen behalten ihre natürliche Morphologie. Kampagnengegner, benannte Bosse und individuell gespeicherte Gegner behalten eigenständige Portraits. Bereits generierte Dateien und persönliche Uploads werden **nicht gelöscht**. Ein vorhandenes exakt passendes Bild wird im Kampf bevorzugt; ein passendes Bild aus dem kompakten Pool dient als Fallback.

## Vor dem Login

**Global image management → Global generation settings → Reusable portrait pool**. Der globale Standard kann unter **Portrait pool overrides by world** pro Modul überschrieben werden. **Save global settings** speichert die Auswahl; der globale Asset-Katalog und neue globale Generierungspläne verwenden sie. Die lokale Auswahl und die globale Auswahl sind unabhängig. Beide Modi teilen dieselben kanonischen Dateischlüssel. Es ist nicht erforderlich, von der globalen Generation erzeugte kompakte Bilder im Profil erneut zu generieren, sofern dort ebenfalls Compact ausgewählt ist. Laufende Pläne beibehalten oder explizit abbrechen, bevor man einen neuen startet.

## Geplante wiederverwendbare Gegnerportraits (ohne feste Gegner)

| Modul | Detailed | Compact |
| --- | ---: | ---: |
| Arcane Realms | 3.210 | 123 |
| Arena of Empires | 672 | 24 |
| Ascendant | 2.040 | 43 |
| Ashes of Humanity | 2.892 | 77 |
| Dead Man's Frontier | 7.848 | 216 |
| Galactic Dominion | 2.358 | 84 |
| Legends of Olympus | 816 | 54 |
| Microcosmos | 1.024 | 512 |
| Modern Horror | 2.646 | 129 |
| Tides of Fortune | 732 | 24 |
| Underworld Dynasty | 72 | 36 |
| Wild Dominion | 2.488 | 1.244 |
| **Gesamt** | **26.798** | **2.566** |

Die 203 festen Gegner in Dead Man's Frontier bleiben erhalten, also **419 statt 8.051** Gegnerportrait-Ziele insgesamt (ohne eigene gespeicherte Gegner).

## Installation

Den kleinen Patch als Overlay in das bestehende Worldbound-1.10.0-Projekt entpacken; Dateien ersetzen. Der Patch benötigt keine Datenbankmigration. Das Komplettpaket enthält alle zwölf Module einschließlich Login-Layout- und Rekrutierungs-Hotfix. Es enthält keine Datenbank, generierten Bilder, persönlichen Einstellungen, Modelle oder Geheimnisse.

Bei bestehender Installation den Projektordner und die .env, Module/Assets und Docker-Volumes beibehalten. Vor dem Update sichern; nicht mit `docker compose down -v` löschen. Danach:

`docker compose up -d --build game`

Der normale Neustart behält Profile, Roster, Kampagnen und vorhandene Bilder.
