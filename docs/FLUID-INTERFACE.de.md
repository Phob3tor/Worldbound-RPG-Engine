# Fluid Experience – Oberfläche, Navigation und Suche (1.21)

## Profilabhängige Darstellung
Die Einstellungen unter **Display options** werden in den Kontoeinstellungen des aktiven Spielprofils gespeichert. Charakterkarten unterstützen klein, mittel, groß, kompakt und Liste; zusätzliche Karteninformationen lassen sich ausblenden. Im Inventar sind kompakte/detaillierte Karten, Liste und zwei Informationsdichten verfügbar. Die gewählte Navigation (einschließlich eingeklappter Bereiche) und zuletzt ausdrücklich geöffnete Seite werden gespeichert. Nur im jeweiligen Modul vorhandene Seiten können wiederhergestellt werden.

Das Hauptquartier zeigt frei ein- und ausblendbare und über Pfeile umsortierbare Widgets: Ressourcen, Favoriten, bevorzugte Teams, neue Rekruten, verfügbare Belohnungen, Tagesaufgaben, laufende Expeditionen, letzte Kämpfe, Generierung und Kampagne. Die umfangreiche Statistik bleibt als optionales Widget und separate Ansicht verfügbar. Nur angeforderte Widget-Daten werden übermittelt. Einträge verweisen auf die entsprechende Seite; Charakter-, Ausrüstungs-, Missions- und Kampfdetails besitzen direkte Ziele, soweit erreichbar. Bei gesperrten Kampagnenmissionen bleibt die Spielregel erhalten.

## Globale Suche
`Ctrl+K` (bzw. `Cmd+K`) oder die Suchschaltfläche öffnen einen Tastatur-bedienbaren Dialog. Ab zwei Zeichen werden Kategorien durchsucht: eigene aktive Charaktere, Ausrüstung, eigene Familien, modulspezifische Fähigkeiten, Klassen, Fraktionen, Spezies, Missionen, Erfolge und Spielbereiche. Suchergebnisse werden nach Kategorien gruppiert und sind begrenzt; verfeinern Sie die Suche für weitere Treffer. Die Suche lädt keine vollständigen Charakter- oder Bilddaten und keine Inhalte eines zweiten Profils. Suchanfragen werden verzögert ausgeführt und beim Tippen abgebrochen, damit veraltete Antworten die aktuelle Ergebnisliste nicht überschreiben.

## Kampfpräsentation
Die Geschwindigkeit visueller Effekte ist getrennt von der Auto-Kampf-Taktung einstellbar. Effekte sowie Kampfprotokoll können abgeschaltet bzw. eingeklappt werden; Vollbild besitzt einen CSS-Fallback, wenn das Browser-Vollbild nicht verfügbar ist. Status-Effekte werden mit Dauer angezeigt, sofern die Kampfdaten eine Dauer liefern. Abklingzeiten und aktive temporäre Einheiten erhalten Kennzeichnungen. Berichte können kompakt oder detailliert dargestellt werden. Keine dieser Optionen ändert den Kampfzustand, die Berechnungsregeln, Belohnungen oder Aktionen der Automatik.

## Technische Schnittstellen
* `GET/PATCH /api/ui/preferences`: Schema- und Whitelist-validierte Darstellungspräferenzen.
* `GET /api/search?q=...&limit=8`: maximal 100 Zeichen; höchstens 20 Treffer pro Kategorie. Kontoeigene SQL-Projektionen; modulweise sprachabhängiger, begrenzter Index für statische Definitionen. Eigene Content-Packs werden nicht zwischen Profilen geteilt oder zwischengespeichert.
* `GET /api/ui/dashboard?widgets=resources,favorites,...`: explizit gewählte und serverseitig validierte Widgets.
* Datenmodell: keine neue gameplayrelevante Datenstruktur; additive Einstellungen unter `fluid_interface`, bestehende Konten erhalten Standardwerte.

## Lesbarkeit, Bedienung und Prüfung
Alle 21 Module geprüft: Text/Hintergrund, Text/Panel, sekundärer Text/Panel, Akzent/Sidebar sowie Text über den beiden Endpunkten des Button-Verlaufs. In vier Themes wurden nur problematische Farbwerte korrigiert:

| Modul | Verhältnis vorher | danach |
| --- | ---: | ---: |
| Arena of Empires | 3,80:1 | 4,73:1 |
| Ascendant | 4,40:1 | 4,72:1 |
| Dead Man's Frontier | 4,01:1 | 4,72:1 |
| Modern Horror | 3,54:1 | 4,67:1 |

Alle geprüften Farbrollen erreichen mindestens 4,5:1. Dies ist eine Prüfung der definierten Farben, kein vollständiges WCAG-Audit jeder Komponente. Die übrigen 17 Themes blieben unverändert. Gemeinsame Layoutregeln ergänzen gut sichtbare Tastaturfokusse, semantisch beschriftete Navigation, Dialoge sowie responsive Darstellungen, ohne Modulidentität zu ersetzen.

Prüfskripte: `scripts/audit_fluid_contrast.py`, `tests/test_fluid_interface.py`, `tests/run_fluid_interface_browser.sh`. 

HTTP-Test erfolgreich: 10.000 Charaktere, 20.000 Ausrüstungsdatensätze; Suchlimit, Trennung zweier Konten, eigene Missionen, Persistenz und alle Dashboard-Daten geprüft. Der erste Browserlauf stellte bei 560px in den umfangreichen Einstellungen 21px Überbreite fest; schmale Ansichten erhalten deshalb einen lokalen Scrollbereich. Finaler Produktionsbrowser bestätigt: Underworld Dynasty, Tides of Fortune und Modern Horror bei 2560, 1366, 900, 560 und 390 Pixeln ohne horizontalen Seitenüberlauf (15 von 15, jeweils 0 Pixel). Suche, Rückkehr zur gespeicherten Seite, Einstellungs-Persistenz sowie Ein-/Ausklappen wurden in allen drei Welten geprüft. Keine JS-Seitenfehler.
