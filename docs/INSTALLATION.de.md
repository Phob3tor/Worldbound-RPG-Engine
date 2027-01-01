# Installation
Voraussetzungen: Docker Engine/Compose oder Docker Desktop. Seit 1.3.0 steht zusätzlich zur manuellen Installation ein optionaler Linux-/Windows-Installer bereit (`./install.sh` bzw. `.\install.ps1`). Siehe [Deployment](DEPLOYMENT.de.md). Alle Spielkomponenten laufen ohne GPU im Container; nur ComfyUI nutzt die lokale GPU. Eine vorhandene externe ComfyUI-Installation bleibt weiterhin unterstützt.

## Manuelle Installation

1. Vollständiges Release entpacken.
2. `cp .env.example .env` (Windows PowerShell: `Copy-Item .env.example .env`).
3. Optional `UD_PORT` ändern, `UD_SETUP_KEY` setzen und Registrierung beschränken.
4. `docker compose up -d --build`, dann Browser auf `http://localhost:61984`.
5. Settings → ComfyUI-Verbindung konfigurieren. Unter Linux kann ComfyUI über seinen üblichen Startparameter `--listen 0.0.0.0 --port 8188` für den Docker-Host erreichbar sein. Port nicht öffentlich exponieren. Bei Docker Desktop ist `host.docker.internal` üblicherweise bereits verfügbar.
6. ComfyUI-Workflows/Modelle wie in [der bisherigen Anleitung](UNDERWORLD-1.7.2.de.md) installieren. `flux1-schnell-Q6_K.gguf` liegt in `models/unet`; CLIP/T5/VAE in den jeweiligen Modellordnern. Bei PyTorch-GGUF-Textgenerierung ggf. accelerate in der bestehenden Python-Umgebung verwenden; nativer Safetensors-Textworkflow erspart die GGUF-Dequantisierung. Keine CUDA-12-Wheels in einer CUDA-13-Umgebung blind installieren.

## Datenverzeichnisse
- Named Volume `underworld-data`: unverändert benannte SQLite-Datei, Medien, Backups und Konfiguration.
- `modules/`: Hostbind; Definitionen und eigene Assets, gemeinsame generierte Assets in `assets/generated/`.
- `workflows/`: Hostbind; globale API-/Editor-JSONs. Modulindividuelle JSONs können diese Profile übersteuern.
- Module hinzufügen: Ordner kopieren und `docker compose restart game`. Kein Image-Neubau nötig.
- Module nicht während aktiver Jobs entfernen oder ersetzen; zuerst Warteschlangen anhalten, vollständiges Backup erstellen und Dienst stoppen.

Das Docker-Entrypoint richtet nur das jeweilige `assets/generated/`-Verzeichnis ein, bevor er auf den unprivilegierten Benutzer der Engine wechselt. Bei Bare-Metal-Betrieb muss der ausführende Account dort Schreibrechte besitzen. Die restlichen Moduldefinitionen werden nicht verändert.

## Bestehende Installation auf 1.8.0 aktualisieren

Befolge [Update 1.7.x → 1.8.0](UPDATE-1.8.de.md). Bestehende Spielstände
und gemeinsame Modulbilder bleiben im bisherigen Volume bzw. Modulordner.
Wild Dominion benötigt Engine 1.8.x; das Einzelmodul kann danach separat in
`modules/wild-dominion/` installiert werden. Anatomie, Bestiarium und
Tierbild-Prompts verwenden die bestehenden ComfyUI-Workflows. Ein bestehender
CUDA- oder Modellwechsel ist für das Upgrade nicht erforderlich.

## Upgrade von 1.11.x auf 1.12.0

Spiel anhalten, persistenten Datenträger, Modulordner (inklusive generierter
Bilder), Workflows und .env sichern. Update-ZIP im bisherigen Projektordner
entpacken, ggf. gepinnte `WB_ENGINE_VERSION` auf `1.12.0` ändern und mit
`docker compose up -d --build` starten. Keine Neuinstallation notwendig.
Das Einzelmodul Midnight Society in `modules/` kopieren; bestehende Profile
unverändert lassen. Siehe [Update 1.12](UPDATE-1.12.de.md).

## Upgrade von 1.15.x auf 1.16.0

Profile, SQLite-Daten, eigene Definitionen, generierte Assets und `.env`
sichern. `docker compose down` (niemals mit `-v`), Update-ZIP in den
Projektordner entpacken, ggf. gepinnte `WB_ENGINE_VERSION=1.16.0` setzen,
`docker compose up -d --build`. Der bestehende Port bleibt unverändert.
Siehe [Update 1.15](UPDATE-1.16.de.md).
