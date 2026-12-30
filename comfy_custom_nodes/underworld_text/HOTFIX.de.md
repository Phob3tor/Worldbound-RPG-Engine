# Underworld Dynasty – PyTorch-Biografie-Hotfix für v1.0.1

Dieser Ersatz für `UDLocalGGUF` verwendet das bereits in ComfyUI vorhandene CUDA-PyTorch und Transformers. Er importiert kein `llama_cpp`, öffnet keine Netzwerkverbindung und startet keinen LLM-Server. Er verwendet weiterhin dein vorhandenes Qwen2.5-3B-Instruct-GGUF oder ein natives Safetensors-Modell. Transformers entpackt die Gewichte beim Laden, bei GPU-Inferenz in FP16 (3B Parameter: rund 6 GB Gewichte, zusätzlich Kontext und weitere Speicher). Anders als bei llama.cpp bleiben die Gewichte nicht 4-Bit-quantisiert.

## Installation auf Patrick's Linux-PC

1. ComfyUI beenden.
2. Den bisherigen Ordner `~/AI/All_in_One/ComfyUI/custom_nodes/underworld_text` **aus `custom_nodes` heraus sichern**, dann durch den gleichnamigen Ordner aus dem Hotfix-ZIP ersetzen. Nicht beide Node-Varianten gleichzeitig in `custom_nodes` ablegen: gleiche Node-IDs.
3. In der bereits vorhandenen Python-Umgebung ausführen:

   ```bash
   cd ~/AI/All_in_One
   source venv/bin/activate
   python -m pip install -r ComfyUI/custom_nodes/underworld_text/requirements.txt
   python -c "import torch, transformers, gguf; print(torch.version.cuda, torch.cuda.is_available(), transformers.__version__)"
   ```

   Die vorhandene PyTorch- und Transformers-Installation bleibt unangetastet. Falls Transformers GGUF nicht unterstützt bzw. das Modell nicht lädt, die genaue Fehlermeldung prüfen, statt PyTorch oder Treiber ungefragt zu aktualisieren. Den bereits installierten `llama-cpp-python`-Build braucht die neue Node nicht mehr; er kann installiert bleiben, andere Nodes könnten ihn benötigen. Der bisherige `LD_LIBRARY_PATH`-Workaround ist für diese Node nicht nötig.
4. ComfyUI wie bisher mit `--listen` neu starten; das Qwen-GGUF bleibt in `ComfyUI/models/llm/`.
5. Underworld Dynasty unverändert: `local_gguf`, GPU Layers `-1`, Kontext 4096, Keep LLM in VRAM aus. `0` nutzt CPU, andere GPU-Layer-Zahlen werden bei dieser PyTorch-Fassung nicht unterstützt. Beide vorhandenen API-Workflows bleiben unverändert. Kein Docker-Neubau nötig.
6. Erst **Test bio**, bei Erfolg **Retry with current settings** für den fehlgeschlagenen Rekruten. Bereits erzeugte Bilder bleiben erhalten. Bei einer abgeschnittenen JSON-Antwort Maximum tokens auf 900 oder 1024 setzen. Die App hat weiterhin JSON-Validierung und erneute Versuche mit anderen Seeds.

Die erste Textgenerierung kann länger dauern, weil GGUF entpackt wird. Das Modell wird auf dem Host im RAM zwischengespeichert; zwischen Textaufträgen wird es bei ausgeschaltetem Keep LLM in VRAM von der GPU zurück in den RAM verschoben. Die Node gibt ComfyUIs Modellcache vor der GPU-Ausführung frei. Gleichzeitige Residency von FLUX und Qwen ist nicht garantiert.

Referenz: https://huggingface.co/docs/transformers/main/en/gguf . Vertragstests mit simulierten Python-/ComfyUI-Modulen bestanden; tatsächliche Modellinferenz und CUDA-Ausführung bleiben auf dem Zielrechner zu prüfen.

## Neu in Hotfix 2: native FP16/BF16-Safetensors

Die Node unterstützt jetzt GGUF und native lokale Hugging-Face-Modellordner. Empfohlen für Patricks 4090: [Qwen/Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct). Das native Modell ist größer auf der Platte, muss aber nicht dequantisiert werden. Lege alle Modell-Shards (`*.safetensors`), `config.json`, `model.safetensors.index.json` (sofern vorhanden), `generation_config.json`, `tokenizer.json`, `tokenizer_config.json`, `vocab.json`, `merges.txt` und sonstige zum Tokenizer gehörende Dateien in `ComfyUI/models/llm/Qwen2.5-3B-Instruct/`. Alternativ mit der Hugging-Face-CLI im aktiven venv herunterladen:

```bash
hf download Qwen/Qwen2.5-3B-Instruct --local-dir ~/AI/All_in_One/ComfyUI/models/llm/Qwen2.5-3B-Instruct --include '*.json' '*.safetensors' '*.txt' '*.model' '*.jinja'
```

Nach dem Neustart in den bisherigen App-Settings unter Biography workflow im Feld **LLM GGUF filename** (Name aus v1.0.1) `Qwen2.5-3B-Instruct/config.json` eintragen. Das gleiche Profil `local_gguf` und dieselbe Node-ID bleiben gültig. Native Daten werden lokal geladen (`local_files_only=True`, `trust_remote_code=False`, ausschließlich Safetensors-Gewichte). Die auf CUDA gespeicherte Präzision des Modells wird beibehalten; Qwen2.5-3B-Instruct ist nativ BF16. Auf CPU wird FP32 genutzt. GGUF bleibt weiter verfügbar.

Die neue Node gibt unvollständiges JSON als rohen Text an die bestehende Schema-Prüfung der App weiter. Dadurch greifen die bereits vorhandenen drei Versuche mit verschiedenen Seeds; ein ungültiges JSON leert den Modellcache nicht mehr. Die genaue Ausgabe erscheint bei Fehlern außerdem in ComfyUIs Terminal. Keine neue Bilderzeugung, wenn ein Porträt bereits gespeichert ist.
