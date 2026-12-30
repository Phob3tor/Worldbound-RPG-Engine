# ComfyUI auf deinem eigenen Rechner verbinden
Unterworld Dynasty sendet alle KI-Aufträge an die lokal laufende ComfyUI-Instanz; die 4090 übernimmt Bild- und Textinferenz. Der Spielcontainer braucht keinen GPU-Passthrough. Neue Profile sind standardmäßig auf Live-Modus mit Patricks Modellnamen konfiguriert. Bestehende Profile behalten ihre Einstellungen. Der Mock-Modus ist jederzeit für Tests verfügbar.

## 1. FLUX-Varianten
Siehe [offizielle FLUX-Beispiele](https://comfyanonymous.github.io/ComfyUI_examples/flux/).
- FP8: `flux_fp8` nutzt den regulären CheckpointLoaderSimple. Ein All-in-one-Schnell-FP8-Checkpoint gehört in `ComfyUI/models/checkpoints/`. Dateiname im Graphen oder in Settings überschreiben. CFG 1, vier Schritte, Euler/simple, 256 × 256, kein Upscaler. Die Beispielbezeichnung ist ein Platzhalter, kein mitgeliefertes Modell.
- GGUF: [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) installieren (README des Repos und Abhängigkeiten deiner ComfyUI-Python-Umgebung beachten). Schnell-Q4_K_M unter `models/unet/` (oder diffusion_models), CLIP-L und passender T5 unter `models/clip/` (oder text_encoders), FLUX ae.safetensors unter `models/vae/`. Die Graphen verwenden `UnetLoaderGGUF`, `DualCLIPLoaderGGUF`, `VAELoader`. Ein vorhandener, kompatibler T5 safetensors kann statt GGUF ausgewählt werden.
- Optional `flux_fp8_lora` oder `flux_gguf_lora`: LoraLoaderModelOnly, Style-Lora in models/loras, Dateiname und Gewicht in Settings. Nicht jede LoRA passt zu Schnell oder zum GGUF-Modell; selbst testen.
- Editor- und API-Dateien sind separat. Öffne die **.ui.json** im visuellen Editor, passe insbesondere Loader-Widgets, Modelle und Seed an und teste sie. Exportiere danach die **API-JSON** über die ComfyUI-Exportfunktion (Entwicklermodus, falls nötig) in den Ordner. Wir haben die Vorlagen aus dokumentierten Node-Signaturen erstellt, aber nicht mit echter ComfyUI-Inferenz oder dessen Editor geprüft.

## 2. Text direkt in ComfyUI (PyTorch)
Die beigefügte Node `UDLocalGGUF` verwendet die bereits vorhandene PyTorch- und Transformers-Umgebung von ComfyUI. Sie unterstützt GGUF (beim Laden in FP16 auf der GPU entpackt) und native Hugging-Face-Safetensors-Modellordner. Kein llama.cpp, separater LLM-Server, CUDA-Wheel oder Netzwerkzugriff erforderlich.

1. ComfyUI beenden. Den Node-Ordner `comfy_custom_nodes/underworld_text` nach `ComfyUI/custom_nodes/underworld_text` kopieren. Vorhandene ältere Fassungen außerhalb `custom_nodes` sichern; nicht gleichzeitig laden.
2. Mit demselben Python-Interpreter, der ComfyUI startet, die Abhängigkeiten installieren: `python -m pip install -r custom_nodes/underworld_text/requirements.txt` (im ComfyUI-Verzeichnis). `gguf` und `accelerate` ergänzen die vorhandene PyTorch-/Transformers-Installation, keine Treiber- oder PyTorch-Neuinstallation.
3. GGUF-Datei unter `models/llm/` ablegen oder einen nativen vollständigen Modellordner (Config, Tokenizer, Safetensors-Gewichte) unter `models/llm/Qwen2.5-3B-Instruct/` ablegen. Die Default-Einstellung ist Patricks `qwen2.5-3b-instruct-q4_k_m.gguf`. Für das native Modell unter Settings → Biography workflow als Modell `Qwen2.5-3B-Instruct/config.json` eintragen. Das Profil heißt weiterhin `local_gguf`. Keine automatischen Downloads.
4. GPU layers `-1` für alle Schichten auf CUDA, `0` für CPU (keine partiellen GPU-Layer). Keep LLM in VRAM zunächst aus; das Modell wird zwischen Aufträgen im Host-RAM zwischengespeichert, nicht erneut entpackt. Die Biografie ist per `UDTextOutput` als STRING in `/history` verfügbar. Bei unvollständiger JSON-Ausgabe greift die bestehenden App-Validierung mit bis zu drei Seeds; der Rohtext wird im ComfyUI-Terminal angezeigt, der Modellcache bleibt erhalten.
5. Test bio aus der App starten. Die vollständige Einrichtungsanleitung und Modelldownload-Befehle stehen in [HOTFIX.de.md](../comfy_custom_nodes/underworld_text/HOTFIX.de.md).

### Upgrade von v1.0.0 oder v1.0.1
Daten sichern. Neue Projektdateien im bestehenden Compose-Projektordner einspielen, eigene Workflows/Content und `.env` erhalten. `workflows/workflow_profiles.json` bei alten v1.0.0-Profilen mit der neuen Datei zusammenführen. `docker compose up -d --build` ohne Volumen-Löschung. Vorhandene Standard-LLM-Serverprofile werden auf `local_gguf` umgestellt; ein alter Serveralias wird verworfen. Den Node-Ordner wie oben aktualisieren. Fertige Portraits, Charaktere, Einstellungen und Spielfortschritt bleiben erhalten. Für alte fehlgeschlagene Jobs **Retry with current settings** verwenden.

## 3. Netzwerk
- Game und ComfyUI auf demselben Linux-Host: im Container ist `localhost` der Container selbst. In den Einstellungen `http://host.docker.internal:8188` verwenden. Der Compose-Eintrag host-gateway löst den Hostnamen auf. ComfyUI muss auf einer für die Docker-Bridge erreichbaren Adresse lauschen, nicht ausschließlich auf 127.0.0.1.
- Anderer Rechner: `http://192.168.x.y:8188` (tatsächliche IP einsetzen). ComfyUI passend an LAN-Interface binden und Firewall nur für das vertrauenswürdige lokale Netz oder die IP des Spielservers öffnen. Keinen Port im Router weiterleiten.
- Nur Singleplayer / vertrauenswürdiges WG-LAN. ComfyUI-Endpunkte haben typischerweise keine Benutzeranmeldung und erlauben Workflow-Ausführung. Keine öffentliche Exposition. Die App hat eigene Profile, aber ihre ComfyUI-Serveradresse ist eine vertrauenswürdige lokale Einstellung.

## 4. In der App
Settings → Live → ComfyUI URL → Save settings → Test connection. Wähle Profil, Modellnamen, Textencoder, LoRA und Parameter. Validate graphs prüft Node-Typen und Eingabefelder anhand von /object_info (lokal vor Ausführung, serverseitig validiert /prompt nochmals). Test portrait, Test bio und Test full legen reine Testaufträge an, keine regulären Rekruten. Die Ergebnisse stehen in Queue und Debugansicht. Danach Recruit.

Eigene Workflows: `workflows/workflow_profiles.json` hat je Profil `kind`, `file`, `map`, `output`:
```json
{"kind":"portrait","file":"portrait/custom.api.json","map":{"prompt":["12","text"],"seed":["31","seed"],"width":["5","width"],"height":["5","height"]},"output":{"node":"42","key":"images"}}
```
Datei in den bind mount legen, Profil hinzufügen, Reload profiles. In Settings lassen sich map/output/file je Profil per JSON überschreiben. Das Runtime-System lädt die API-Datei neu je Auftrag; die Quelldatei wird nie überschrieben. Änderungen überschreibe bei Updates nicht ungefragt mit neuen Vorlagen. LoRA-Variante ist ein eigener Graph. Ein benutzerdefinierter Textgraph muss maschinenlesbar in /history ausgeben; `UDTextOutput` unterstützt jeden STRING-Output.

## 5. Echter Integrationstest
Im entpackten Projekt bei laufendem Compose:
```bash
docker compose exec game python scripts/live_test.py --url http://host.docker.internal:8188 --portrait flux_fp8 --bio local_gguf --validate-only
docker compose exec game python scripts/live_test.py --url http://host.docker.internal:8188 --portrait flux_gguf --bio local_gguf --params '{"model":"dein-flux.gguf","llm_model":"qwen2.5-3b-instruct-q4_k_m.gguf"}' --output /data/live-test
```
Alle Dateinamen nach Bedarf anpassen. `--portrait ""` bzw. `--bio ""` überspringt eine Variante. Das Skript verweigert den Mock-Server. Dieser Test erzeugt echte Bilder/Texte nur auf deiner eigenen Installation. Das Programm hat im Entwicklungsrechner die Mock-Integration real getestet; hier sind keine Modelle vorhanden.

API-Quellen: [Server-Routen](https://docs.comfy.org/de/development/comfyui-server/comms_routes), [Workflow-Schema](https://docs.comfy.org/specs/workflow_json), [WebSocket-Beispiel](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py), [GGUF Node-Quellcode](https://github.com/city96/ComfyUI-GGUF/blob/main/nodes.py), [Transformers GGUF](https://huggingface.co/docs/transformers/main/en/gguf).
