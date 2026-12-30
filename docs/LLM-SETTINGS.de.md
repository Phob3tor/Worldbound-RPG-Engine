# Lokales LLM – erweiterte Konfiguration

Worldbound benötigt weiterhin keinen separaten llama.cpp-Server. Bei einer
bestehenden ComfyUI-Installation kopiere den mitgelieferten Custom Node
`comfy_custom_nodes/underworld_text` nach `ComfyUI/custom_nodes/underworld_text`
und starte ComfyUI neu. Der unveränderte Workflow `local_gguf` bleibt für ältere
Konfigurationen verfügbar. Für die neuen Regler und die rohe Antwort inklusive
Tokenstatistiken wähle `local_transformers`.

**Modelle:** GGUF-Dateien gehören in `ComfyUI/models/llm`; native Modelle als
lokaler Unterordner mit `config.json`, Tokenizer und Safetensors. Die automatische
Erkennung liest die verfügbaren Modellnamen vom ausgewählten ComfyUI-Node.
Bei PyTorch/Transformers kann ein GGUF beim Laden dequantisiert werden. Auch
ein 7B-Q4-Modell kann daher im GPU-Modus ungefähr 14 GB für Gewichte benötigen,
zuzüglich Cache und weiterer Speicherbelegung. Auf kleineren Karten sind
kleinere Modelle oder CPU-Ausführung sinnvoll. Die Docker-Installation bietet
passende Ausgangsprofile, keine VRAM-Garantie.

**Priorität:** bisherige Profileinstellungen → aktives LLM-Preset → einzeln
überschriebene LLM-Parameter → temporäre Laboreinstellungen. Die Engine
kennzeichnet nicht gemappte Parameter als nicht unterstützt. Beim mitgelieferten
PyTorch-Node gelten `GPU Layers = -1` (GPU) oder `0` (CPU); partielles
Layer-Offloading und mehrere Textsamples pro Batch werden nicht angeboten.
KV-Cache-Modi (dynamisch, offloaded, deaktiviert) sind modell- und
Transformers-abhängig. `CPU Threads = 0` verändert die Threadzahl nicht.
Der Modellcache bleibt standardmäßig in RAM erhalten, nicht im VRAM, damit FLUX
anschließend wieder Platz hat. Für weniger RAM-Belegung den Modellcache abschalten.

**Prompts:** Im Prompt-Editor können Modulvorlagen geändert, exportiert,
importiert und zurückgesetzt werden. `$language`, `$facts`, `$name` und
`$module` sind die erlaubten Platzhalter. Charakterfakten, Namen und die
ursprünglichen Modulvorgaben bleiben verbindlich. Eigene Vorlagen für
Persönlichkeit und Motivation ergänzen die entsprechende Biografie ohne
zusätzlichen Modellaufruf. Neue Mechaniken oder Statistikwerte kann das LLM
nicht vergeben.

**JSON und Testlabor:** Die Engine prüft vollständige JSON-Objekte, wiederholt
ungültige Ausgaben begrenzt und kann bei abgeschnittenem Text die Token-Grenze
erhöhen. Ein optionaler lokaler Fallback übernimmt nach erfolgloser
Schema-Validierung; Fehler bleiben sichtbar, fertige Portraits erhalten.
Im Testlabor lassen sich Prompt, rohe Ausgabe, JSON, Validierungsfehler,
Laufzeit, Modell und angewandte Parameter prüfen. Tokenzahl und Tokens pro
Sekunde werden nur angezeigt, wenn der Node sie tatsächlich liefert. Der
Legacy-Node kann Antworten bereits normalisieren; der neue Node gibt sie roh
zurück. Der Mock-Modus erzeugt keine echte KI-Textausgabe.

Details zu Workflow-Mappings, Backend-Einschränkungen und den konsultierten
Transformers-Quellen: [Englische Dokumentation](LLM-SETTINGS.md).
