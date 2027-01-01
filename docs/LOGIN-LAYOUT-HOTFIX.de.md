# Worldbound 1.10.0 – Login-Layout-Hotfix

Frontend-only update (no migration, no version change). Extract the archive into the existing Worldbound RPG Engine project folder with the same directory structure. Back up your own modifications to `frontend/src/ModuleTheme.css` first. The main operational change is only that CSS file.

If an image-gen queue is running, pause it before restarting the app. In the existing project directory run:

```bash
docker compose up -d --build game
```

Reload the browser if necessary (Ctrl+F5). Your local .env, settings, database, accounts, generated assets, models and workflows are not touched. Do not remove Docker volumes.

## Ursache und Test
Die linke, viewport-hohe Sticky-Fläche war als Grid-Item vertikal an der vollständigen Höhe der Modulauswahl zentriert. Die Fläche richtet sich jetzt unabhängig vom Formular oben aus und bleibt beim Scrollen sichtbar. Unter 851px bleibt das Layout einspaltig und ohne Sticky-Position.

- Vorher: Reproduktion mit 12 tatsächlichen Modulen, 2048 × 1011: Oberkante bei y = 727,83 px.
- Nachher: dieselbe Auflösung und 1280 × 720, jeweils vor, während und am Ende des Scrollens; Oberkante bei y = 0 px (maximal 0,33 px Rundungsabweichung am Ende).
- 430 × 900: mobile Einspaltenansicht, kein horizontaler Überlauf, Registrierungsbutton erreichbar.
- Anmeldung mit und ohne aufgeklappte Modulliste, Bildverwaltungsdialog geöffnet/geschlossen.
- TypeScript/Vite-Produktionsbuild und tatsächlicher Chromium-Browsertest erfolgreich.

Die beigefügten Testskripte sind optional für die Entwicklungsumgebung. Die App wurde nicht auf dem Docker-Host des Nutzers neu gestartet.
