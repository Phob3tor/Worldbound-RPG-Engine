# Worldbound 1.3 – automatisierte Installation (Linux und Windows)

Der optionale Installer installiert Worldbound und auf Wunsch ComfyUI in
getrennten Linux-Docker-Containern. Bestehende Accounts und Volumes werden
nicht zurückgesetzt. Die bisherige externe ComfyUI-Integration bleibt nutzbar.
Kein separater llama.cpp-Server und keine hostseitige CUDA-Toolkit-Installation
sind erforderlich.

## Voraussetzungen
- Docker Engine + Compose v2 unter Linux oder Docker Desktop mit WSL2 unter
  Windows, Docker-Zugriff für den eigenen Benutzer, Python 3.10+ auf dem Host
  für den kleinen Installer (keine zusätzlichen Host-Python-Pakete).
- Für KI: geeignete NVIDIA-GPU und aktueller Treiber (Container verwendet
  PyTorch 2.8 mit CUDA 12.8). Unter Linux NVIDIA Container Toolkit manuell
  einrichten; unter Windows Linux-Container, WSL2 und GPU-Unterstützung nutzen.
- Ausreichend RAM (16–32 GiB+ empfohlen), Speicherplatz für die KI-Modelle,
  zusätzliche Docker-Images und Build-Cache (ca. 20–35 GiB Reserve).
- Keine Treiber, Sicherheits- oder Systemeinstellungen werden ohne Zutun geändert.

## Linux
Im entpackten Hauptordner ausführen:

```bash
# Zuerst Vorschau mit konkreten Größen/Lizenzen (ohne Download):
bash install.sh --mode complete --hardware enthusiast --plan
# A: Komplettinstallation mit heruntergeladenen Modellen
bash install.sh --mode complete --hardware enthusiast
# B: Nur Worldbound, bestehendes ComfyUI
bash install.sh --mode external --external-url http://host.docker.internal:8188
# C: Komplettinstallation, vorhandener Modellordner
bash install.sh --mode existing --hardware enthusiast --models-dir /pfad/zu/ComfyUI/models
# D: Mock-Modus (kein GPU- oder KI-Modellbedarf; Standard ohne Argumente)
bash install.sh --mode mock
```

## Windows
PowerShell im entpackten Hauptordner öffnen; Docker Desktop mit WSL2 starten.

```powershell
.\install.ps1 --mode complete --hardware enthusiast --plan
.\install.ps1 --mode complete --hardware enthusiast
.\install.ps1 --mode external --external-url http://host.docker.internal:8188
.\install.ps1 --mode existing --hardware enthusiast --models-dir "D:/ComfyUI/models"
.\install.ps1 --mode mock
```

Falls PowerShell-Skripte gesperrt sind, muss die Ausführungsrichtlinie nicht
verändert werden. Alternativ direkt ausführen:
`py -3 deployment/manage.py install --mode complete --hardware enthusiast`.

## Profile und Modelle

| Profil | VRAM | Bildmodell | LLM |
|---|---:|---|---|
| low | 8 GB | FLUX Schnell Q4_K_S | Qwen2.5 1.5B Q4 |
| medium | 12 GB | FLUX Schnell Q4_K_S | Qwen2.5 1.5B Q4 |
| high | 16 GB | FLUX Schnell Q6_K | Qwen2.5 1.5B Q4 |
| enthusiast | 24 GB | FLUX Schnell Q6_K | Qwen2.5 7B Q4 |
| workstation | ab 32 GB | FLUX Schnell FP8 | Qwen2.5 7B Q6 |

Die Profile sind Empfehlungen, keine Funktionsgarantie. Bei Transformers werden
GGUF-LLM-Gewichte für die Inferenz dequantisiert: 7B benötigt allein für FP16
etwa 14 GiB zuzüglich Kontext und Zwischenspeicher. Auf kleineren Karten
ggf. Offloading nutzen, Kontext reduzieren oder das kleine Modell belassen.
Modelle können per `--flux flux-q4|flux-q6|flux-fp8` und
`--llm qwen-1.5b|qwen-7b-q4|qwen-7b-q6` abgewandelt werden.
Das Enthusiast-Profil lädt ohne vorhandene Dateien ca. 20 GB Modellgewichte
(vor Peripheriedateien/Docker-Images). Alle Downloadvarianten sind öffentlich
zugänglich und laut Modellkarten Apache-2.0-lizenziert. Es werden keine
Authentifizierungen oder Lizenzdialoge umgangen. Bei FLUX Dev und anderen
manuell hinzugefügten Modellen Lizenzbedingungen selbst prüfen.

Der Installer verifiziert Dateilänge und SHA-256. Abgebrochene Downloads
werden über `.part`-Dateien fortgesetzt. Vorhandene abweichende Dateien werden
nicht überschrieben. Standardordner: `deployment-data/models`. FLUX-GGUF in
`unet/`, FP8-Komplettcheckpoint in `checkpoints/`, Textencoder in `clip/`,
VAE in `vae/`, LLM in `llm/`. Eigene LoRAs bleiben in `loras/`.
Im Existing-Modus lassen sich mit `--model-name` und `--llm-name` auch
bereits installierte kompatible Varianten ausdrücklich auswählen.

## Start und Test
Nach erfolgreichem Setup im Browser `http://localhost:61984` öffnen. Bei
belegtem Port in `.env` einen freien UD_PORT wählen. Der Installer verwendet
für neue Profile den eingerichteten Backend-Modus. Bestehende Profile behalten
ihre Einstellungen; ggf. unter Settings den internen Host
`http://comfy:8188` wählen. ComfyUI wird nicht nach außen veröffentlicht.

```bash
bash start.sh
bash stop.sh
bash doctor.sh
bash test.sh
docker compose logs -f game comfy
```

Windows: entsprechende `.ps1`-Skripte oder
`py -3 deployment/manage.py start|stop|doctor|test`.

Der Integrationstest verwendet einen temporären SQLite-Spielstand, überprüft die
API-Verbindung, Nodes und beide Workflows, rekrutiert einen vollständigen
Charakter, liest sein Portrait zurück und prüft die Biografie sowie den
Roster-Eintrag. Der Test unterscheidet Mock und echte GPU-Inferenz;
im Mock-Modus entstehen ausdrücklich keine KI-Ausgaben.
Mit `--no-test` ist die Installation möglich, aber nicht verifiziert.
Test bei langsameren Karten mit `--timeout 1800` erneut ausführen.

## Backup, Update, Wiederherstellung
```bash
bash backup.sh
bash update.sh --release /pfad/zum/Update.zip
bash restore.sh backups/worldbound-DATUM.zip
bash restore.sh backups/worldbound-DATUM.zip --rollback-image
```

Windows: `.\backup.ps1`, `.\update.ps1`, `.\restore.ps1`.
Vor dem Update wird konsistente lokale Sicherung inklusive Datenbank,
Bilddateien, Modulordnern und Workflows erstellt, soweit sie vorhanden sind.
Originalmodelle werden nicht erneut heruntergeladen. Modellgewichte und
LoRAs gehören nicht in das Backup. Alte Container-Images erhalten möglichst
ein lokales Rollback-Tag. Backup-Archive enthalten private Spielstände und
Passwort-Hashes: nicht veröffentlichen; `.env` mit privaten Zugangsdaten separat
sichern. **Kein `docker compose down -v` ausführen.**
Vorhandene Dateien, die im Update nicht überschrieben werden, bleiben bestehen.
Eigene geänderte Workflow-Graphen und zugehörige Mappings bleiben unter dem
bisherigen Pfad aktiv; neue offizielle Varianten werden separat daneben
gespeichert. Frühere Konfigurationen und abweichende Moduldateien liegen
zusätzlich unter `backups/preserved-config/` zur manuellen Zusammenführung.
Bei Rollback müssen das lokale getaggte Container-Image und das Datenbackup
weiterhin vorhanden sein.

## Quellen und Einschränkungen
- [Docker Desktop/WSL2 GPU](https://docs.docker.com/desktop/features/gpu/)
- [NVIDIA Container Toolkit für Linux](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
- [Docker Compose GPU-Beschleunigung](https://docs.docker.com/compose/how-tos/gpu-support/)
- [PyTorch CUDA-Binaries](https://pytorch.org/get-started/previous-versions/)

Details, Versionen, Modellquellen und Lizenzen:
[Englische Deployment-Dokumentation](DEPLOYMENT.en.md),
[Modelldownload-Manifest](../deployment/models.json).
Bei einem Import von Workflows installiert die Engine keine fremden Nodes.
AMD/ROCm und Apple Silicon können nur über ein separat konfiguriertes
externes Backend bzw. per Mock getestet werden. Die tatsächliche GPU-Inferenz
des gebündelten Containers muss auf einem geeigneten Zielgerät geprüft werden.

**Engine 1.12.0:** Beim Upgrade `WB_ENGINE_VERSION=1.12.0` setzen, unveränderte ComfyUI-, Modell- und Operator-Konfiguration behalten. Siehe [Upgrade](UPDATE-1.12.de.md).

**Engine 1.16.0:** Bestehende Modelle, CUDA-, ComfyUI- und Operator-Konfiguration
beibehalten. Nur ggf. die gepinnte Engine-Version auf 1.16.0 setzen.
Siehe [Upgrade](UPDATE-1.16.de.md).
