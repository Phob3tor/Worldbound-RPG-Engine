# Fluid Experience (1.21) – Komfortfunktionen

## Gespeicherte Filter
Filter im Roster, in der Teamauswahl und im Ausrüstungsinventar können pro Profil gespeichert, geladen, umbenannt bzw. aktualisiert und gelöscht werden. Maximal 60 benannte Filter, drei getrennte Anwendungsbereiche. Nur die erlaubten Filterfelder werden gespeichert; keine Profilfremddaten, keine Charakterreferenzen und keine Generator- oder Workflow-Einstellungen. Eigene Profilarchive enthalten die Filter, ältere Archive bleiben gültig. Roster-Filter für Ausrüstungsstand und Trainingsbereitschaft verwenden reale Ausrüstungsdaten und das aktuelle TP-Guthaben.

## Teamverwaltung
Ein Team kann benannt, bearbeitet, kopiert und als Favorit markiert werden. Favoriten stehen in der Schnellauswahl zuerst. Teammitglieder, Formation, Beschreibung und Strategie bleiben beim Kopieren erhalten; der neue Datensatz wird nicht automatisch Favorit. Archivierte, entfernte oder anderweitig beschäftigte Mitglieder sind sichtbar gekennzeichnet. Die eigentliche Kampfzulässigkeit wird weiterhin beim Kampfstart geprüft.

## Synergie-Vorschau
Die Vorschau verwendet die tatsächlichen Synergieregeln der aktiven Welt, vorhandene Beziehungen und Fraktionszugehörigkeiten. Permanente Charakterwerte inklusive kompatibler Ausrüstung und Set-Boni werden getrennt von Kampfboni und situativen Effekten angezeigt. Die Formation ist dabei eine Vorschau der ausgewählten Positionen, keine Änderung der Charakterdaten. Teamstärke ist die Summe tatsächlicher permanenter Power-Werte; daraus wird keine garantierte Siegwahrscheinlichkeit abgeleitet. Bereits ausgewählte, aber noch nicht erfüllte Synergien zeigen ihre Voraussetzungen.

## Belohnungszentrum
Die zentrale Ansicht bündelt aktuell abholbare tägliche Login-Belohnungen, tägliche und wöchentliche Verträge, Errungenschaften, Fraktionsverträge, abgeschlossene Expeditionen, verfügbare Auto-Farm-Marken und abholbare Siedlungsproduktion (falls die Welt eine Siedlung besitzt). Einzelabholung und Mehrfachabholung verwenden dieselben autoritativen Anspruchsprüfungen wie die bisherigen Oberflächen. Bereits eingelöste oder abgelaufene Ansprüche werden nicht nochmals vergeben. Unabhängige Ansprüche können teilweise erfolgreich sein; jeder zurückgegebene Status gehört zu einem konkreten Anspruch. Belohnungen, die bereits automatisch bei einem Kampf oder Modulabschluss ausgezahlt werden, sind **kein zweiter Abholanspruch**.

## Persönliche Charakterstatistiken
Die Charakteransicht zeigt die vorhandenen, tatsächlich aufgezeichneten Lebenszeitwerte, Nutzungshäufigkeit von Fähigkeiten und die separat aufbewahrten abgeschlossenen Kämpfe. Der Abgleich ist auf die letzten 1.000 tatsächlich gespeicherten relevanten Kämpfe beschränkt und nennt Anzahl und Abdeckung. Siege, Niederlagen und Unentschieden stammen aus dokumentierten Ergebnissen; unbekannte alte Metriken wie empfangene Heilung werden ausdrücklich als nicht erfasst angezeigt. Schildabsorption, Heilung und MVP werden nur aus vollständig erfassten verfügbaren Kampfberichten abgeleitet. Teampartner und gemeinsame Siege stammen aus gespeicherten Kämpfen bzw. separaten Beziehungsaufzeichnungen; beide Datenquellen werden unterschieden. Alte importierte Profile ohne historische Kampfzeilen erhalten keine erfundenen Statistiken.

## Prüfungen
- `tests/test_fluid_qol.py`: HTTP-Pfade mit echtem Profil und separatem zweiten Profil, Filtervalidierung/CRUD, Favoriten und Kopie, realer Synergie-Power-Abgleich, persönlicher Verlauf mit einem alten Kampfdatensatz, keine erfundenen Messwerte, zentrale Login-Abholung mit Wiederholungsschutz.
- Alte Kampfberichte bleiben lesbar, auch wenn sie die neue Metrik für empfangene Heilung noch nicht enthalten.
- Lokale Komponenten verwenden die vorhandene React-Oberfläche und FastAPI-API; kein zusätzlicher Online-Dienst.
- Zweiter HTTP-Test: realer Profil-ZIP-Export und -Import zwischen getrennten Testprofilen, einschließlich Inventarfilter und Darstellungspräferenzen (erfolgreich).
- `tests/run_fluid_qol_browser.sh`: Produktionsbundle in lokalem Chromium mit isolierter Testdatenbank; Anmeldung, Filter, Statistikansicht, Teamfavorit/-kopie, Synergievorschau und zentrale Belohnungsabholung erfolgreich. Bei 480 px keine horizontale Seitenüberbreite, keine JavaScript-Seitenfehler.
