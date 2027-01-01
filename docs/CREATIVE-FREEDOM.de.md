# Creative Freedom: Bild- und Textgenerierung

Version 1.20.0 überarbeitet die Bild- und Textkomposition der 21 bestehenden Welten. Die Darstellung bleibt unabhängig von der Spielmechanik: Spezies, Existenzform, Anatomie, individuelle Merkmale und Weltkontext bestimmen das Motiv; gewählte Artstyle-Regeln, Workflows und LoRAs bestimmen die Darstellung.

## Technische Grundlage für FLUX

Als Referenz dienen die offiziellen Black Forest Labs [FLUX Prompting-Grundlagen](https://docs.bfl.ai/guides/prompting_unified_basics), [Prompting Guide](https://docs.bfl.ai/guides/prompting_guide_flux2) und das [offizielle FLUX-Repository](https://github.com/black-forest-labs/flux). Die Guidelines werden auf die bereits unterstützten lokalen Workflow-Profile angewendet, ohne eine neue Modellvariante oder Cloud-API vorauszusetzen. Die einfache, natürliche Satzstruktur priorisiert Motiv und konkrete sichtbare Details. Licht/Komposition/Stil ergänzen die Identität; sie ersetzen sie nicht. Negative Prompts sind bei nativen FLUX-Workflows nicht pauschal wirksam. Die Engine setzt sie nur über explizit gemappte oder tatsächlich kompatible Eingänge um; bei nicht unterstützter Konfiguration wird der Konflikt angezeigt. LoRA-Trigger werden nur nach der gespeicherten Konfiguration ergänzt.

## Altersmodell
Neue Figuren nutzen gewichtete, modulspezifische Altersbereiche und geeignete Klassen-/Spezies-/Subtypenregeln. Menschliche Erwachsene liegen häufiger bei 25–40; ältere und jüngere Erwachsene bleiben möglich. Sichtbares Alter kann vom tatsächlichen Alter abweichen; Wesen mit Material- oder nichtmenschlicher Anatomie erhalten keinen unpassenden menschlichen Altersausdruck. Für vorhandene Figuren wird kein Alter neu ausgewürfelt.

## Prompt Inspector und gezielte Regeneration
Settings → Generation Studio → FLUX test lab. Wähle eine freie Eingabe, strukturierte Spezies/Form, eine vorhandene Figur oder einen Gegner. Inspiziere den **vollständig zusammengesetzten Prompt**, die getrennten Bestandteile, die sichtbare Identität, die angewandte Style-Entscheidung, LoRAs und tatsächliche Workflow-Mappings. Kopieren und Export des redigierten API-Workflows stehen zur Verfügung. Derselbe Seed kann für Legacy-/Creative-Freedom-Vergleiche genutzt werden; der tatsächlich gespeicherte frühere Prompt ist sichtbar, wenn historische Metadaten existieren. Testbilder sind separat und müssen bestätigt werden.

Für aktive Bilder nutze in Art Direction die **Targeted image regeneration**. Modulkontext ist das aktive Profil; Filter nach Figur, Fraktion, Spezies, Subtyp, Assettyp und Prompt-Version. Version `1.20` bedeutet neue Generation, `Legacy / unknown` bedeutet fehlende ältere Versionsmetadaten. Fehlende Bilder sind ein eigener Filter. Vor einer Generation wird die exakte Auswahl berechnet und bestätigt. Manuelle Bilder sind ausgeschlossen. Bestehende Varianten bleiben erhalten; automatische Ersetzung findet nicht statt.

Das lokale LLM erhält gezielte Fakten statt freie Erfindung von Mechaniken. Strukturierte Ergebnisse werden validiert; bei ungültigen oder unvollständigen Antworten greifen begrenzte Wiederholungen und die dokumentierten sprach-/weltgerechten Fallbacks.
