# Worldbound RPG Engine 1.2.0 — Module und Systeme

Die neue Welt ist ein Datenmodul, keine zweite, separat implementierte Engine. Bestehende Spielstände bleiben in ihren Welten. Module mit Manifest-Format 1.0/1.1 können weiterhin geladen werden, soweit sie der strikten Validierung entsprechen. Ein Datenmodul ist JSON plus lokale Darstellungsassets, kein ausführbares Plugin.

## Kompatibilitätsregeln
Optionaler Manifest-Eintrag `"compatibility": "content/compatibility.json"`. Beispiel:

```json
{"version":1,"rules":[{"target":"class","when":{"faction":["undead"]},"deny":["exorcist"],"weights":{"necromancer":3}},{"target":"ability","when":{"class":["exorcist"],"species":["human"]},"allow":["purify"]}]}
```

Die IDs sind Beispielwerte und müssen im betreffenden Modul definiert sein. Selektoren: faction, species, subtype, class, group:<dimension>. Innerhalb der Liste gilt ODER, zwischen Selektoren UND. Mehrere allow-Regeln werden geschnitten, deny hat Vorrang, positive Gewichte multiplizieren sich. Targets: class, ability, equipment, talent, summon. Ohne Regeln greifen weiterhin die vorhandenen Klassen-, Spezies- und Gegenstandsvoraussetzungen. Module werden auf gültige IDs, mindestens eine mögliche Klasse je Zugehörigkeit/Unterart und startfähige Charaktere geprüft.

Neue Rekrutierungen, manuelle Klassenänderungen, Ausbildung, Ausrüstung, Talentvergabe und Beschwörungen werden serverseitig kontrolliert, nicht nur in der Oberfläche. Alte Charaktere werden nicht gelöscht; bereits gelernte Fähigkeiten und bisher angelegte Ausrüstung bleiben mit Bestandskennung verfügbar. Neue Änderungen unterliegen der aktuellen Regel. Unterworld Dynasty behält die frühere Seed-Fraktion für Bestandscharaktere, neue Charaktere erhalten eine explizite legale Fraktion. Nationen in Arena erhalten gewichtete Präferenzen auf Grundlage der Ausbildung, keine willkürliche absolute Herkunftssperre.

## Handwerk, Sockel, Verzauberung
Manifest-Eintrag crafting; ein Modul kann das System mit enabled:false deaktivieren. Die Stationen, Rezeptgruppen, verwendeten Materialien, Dauer, Kosten, Outputs, Anforderungen, Fassungen und Verzauberungsstufen werden in JSON definiert. Aufträge werden beim Start atomar bezahlt, die Reihenfolge und der Fertigstellungszeitpunkt gespeichert. Abholung ist eine einmalige serverseitige Aktion; mehrfaches Klicken darf keine Items erzeugen. Materialien und Gear sind profilgebunden. Sandbox bleibt unbegrenzt; Progression hat echte Kosten. Die Previews zeigen Aufwand und Auswirkungen, gesperrte angelegte Gegenstände werden nicht ohne Prüfung zerlegt. Rückgewinnung bleibt unter den Kosten, damit keine Materialschleifen entstehen.

Eine vollständige Konfigurationsreferenz mit Rezepten, Stationen, Sockelregeln, Verzauberungen und API-Verhalten: [CRAFTING.de.md](CRAFTING.de.md).

## Kampfsystem
Die optionalen Definitionsdateien combat_resources und summons erweitern AP, ohne es aus bestehenden Modulen zu entfernen. Jede Schlacht speichert einen Snapshot der angewandten Regeln. Ressourcenobergrenzen, Regeneration, Kosten, Übertragung und Begrenzungen werden serverseitig umgesetzt. Beschwörungen besitzen eigene Kampfwerte, Dauer, Aktionen und Limits, werden nicht dauerhaft zum Roster hinzugefügt und lösen keine zusätzlichen Rekrutierungs- oder Beutebelohnungen aus. Die bisherigen drei Module behalten ihre bewährte AP-Mechanik; nur Arcane Realms und die Beispielvorlage besitzen die neuen parallelen Ressourcen und temporären Einheiten. Alle drei alten Welten haben thematisch eigene Werkstätten, Komponenten und Aufwertungen erhalten. Details und Beispielschema: [combat-resources-summons.md](combat-resources-summons.md).

## Arcane Realms
Die Reiche von Eldervale sind eine eigens entworfene Fantasywelt; Völker, Klassen, Kräfte, Namenspools, Kampagne, Dungeons, Raids, Ausrüstung, Talentgraphen, Schauplätze und Darstellung liegen unter modules/arcane-realms. Ein neu registriertes Arcane-Profil kann im Sandbox- oder Progression-Modus spielen. Die lokale ComfyUI-Anbindung nutzt die gewohnten Modell- und Workflowdefaults. Weltweite Icons, feste Gegner-/Beschwörungsportraits und Schauplätze sind in modules/<id>/assets/generated gemeinsam nutzbar; individuelle Charaktere und benutzerspezifische Daten gehören zum Profil. Mock erzeugt lokal Testbilder und Beispieltexte, aber keine echte Modellinferenz.

Die Vorlage Lantern Frontier demonstriert einen legalen Klassengewichtungs-Selektor, einen Talentbaum, zwei materialbasierte Rezepte, die einfache Fassung eines Kristalls, eine begrenzte Verzauberung, eine zusätzliche Fokus-Ressource und die Beschwörung eines Irrlichts. Dateien und IDs können völlig unabhängig vom Hauptspiel erweitert werden.
