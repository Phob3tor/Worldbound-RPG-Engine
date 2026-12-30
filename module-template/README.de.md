# Modulvorlage: Lantern Frontier
Außerhalb von `modules/` wird sie nicht vom Spiel angeboten. Kopiere `lantern-frontier/` in das Modulverzeichnis und starte den Dienst neu. Es erscheinen fünf Beispielklassen, 18 Fähigkeiten, zwei Fraktionen, zwei Missionen, ein Boss und ein Raid; die restlichen Modi können mit den beispielhaften generischen Tabellen getestet werden.

**Einstieg:**
1. `manifest.json`: eigene Modul-ID, Autor, Name, Version, Genre, Texte, deklarative Dateizuordnung. Ordnername und ID müssen identisch sein.
2. `content/classes.json`, `abilities.json`, `talents.json`, `mastery.json`: ergänze eigene Rollen, Fähigkeiten und kontrollierte Spielregeln. Bestehende IDs nicht umbenennen.
3. `content/campaign.json`: zwei kleine Beispielmissionen; erstelle echte Kapitel und Begegnungen. Auch die Boss-, Raid- und Weltregel-Dateien sind vollständige Beispiele.
4. `content/gear_rules.json`, `equipment.json`, `factions.json`: Slots, Sets und Fraktionen. Viele Engine-Regelwerte sind als sichere Ausgangsbasis vorhanden, damit du nicht jede Belohnungstabelle neu erfinden musst.
5. `names/names.json`: kurze Vor- und Nachnamenslisten; erweitern, damit keine Duplikate entstehen.
6. `prompts/prompts.json` und `content/generation.json`: alle benötigten Platzhalter-Templates und Workflow-Konfig. Ersetze den Beispielstil durch deinen.
7. `config/theme.json`, `locales/`, `assets/`: Palette, übersetzbare Terminologie, Logo und Vorschau.
8. Nach jeder größeren Änderung den Validator ausführen (`PYTHONPATH=backend python scripts/validate_modules.py`).

JSON unterstützt keine Kommentare; dieses Dokument und `docs/MODDING.de.md` erläutern die Felder. Die Engine lädt ausschließlich deklarative Inhalte. Das beiliegende Skript `scripts/build_module_template.py` dient der Reproduzierbarkeit der Vorlage und wird nicht in der Engine ausgeführt. Eine wiederhergestellte Vorlage darf nicht über eine modifizierte eigene Kopie geschrieben werden.

Version 1.2: Die Vorlage demonstriert deklarative Kompatibilität, Fokus-Ressourcen, eine begrenzte Beschwörung, eine Handwerksstation, zwei Materialrezepte, einen Kristall-Sockel und eine Verzauberung. Optionale Manifest-Definitionen können entfernt bzw. deaktiviert werden, wenn auch abhängige Fähigkeiten/Rezepte entfernt werden. Siehe docs/ENGINE-1.2.de.md und docs/combat-resources-summons.md in der Engine.
