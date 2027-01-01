# Midnight Society · KI-Bilder und Portraits

Midnight Society nutzt dieselben lokalen ComfyUI-, FLUX-, LLM- und LoRA-Workflows wie die anderen Welten. Die globale Konfiguration wird nicht geändert. Als Modulstandard ist **Classic Espionage Cinema** hinterlegt. Acht weitere optionale Stile variieren das Medium und können pro Kategorie oder für das gesamte Modul gewählt werden. Die Inhalte bleiben eine fiktive alternative Welt der 1960er/1970er: erwachsene Originalfiguren, zeittypische Anzüge, Frisuren, Accessoires und analoge Technologie. Die Prompts verlangen keine bekannten Schauspieler, keine Filmfranchise-Motive, keine echten Geheimdienstabzeichen und keine technischen Bau- oder Operationsanleitungen.

## Compact-Pool und gemeinsame Assets

Ein Mensch bleibt derselbe visuelle Archetyp unabhängig von Herkunft, Organisation, beruflichem Hintergrund, Deckidentität, Seltenheit oder Missionsort. Midnight Society verwendet daher einen optionalen, klassen- und präsentationsbezogenen Gegnerpool ohne diese kombinierten Dimensionen. Detailed generiert zwei, Compact eine wiederverwendbare Variante pro Klasse und Geschlechtspräsentation. Benannte Kampagnengegner und Antagonisten behalten eigenständige Portraits. Im getesteten Modulstand umfasst Detailed 357 Gegnerportraits (180 wiederverwendbar), Compact 267 (90 wiederverwendbar). Hinzu kommen insgesamt 1.518 kanonische Nicht-Gegner-Artworks, einschließlich 18 Kontaktportraits und zehn Fahrzeugtypen. Die alten Module behalten ihre bestehenden Pool-Schlüssel und Einstellungen.

Der globale Asset-Manager zeigt vorhandene, fehlende und geplante gemeinsame Bilder sowie die geschätzte Laufzeit. Für die kanonischen Kontakte kann je ein individuelles Portrait gerendert werden; für jeden Fahrzeugtyp genau ein gemeinsames typbezogenes Bild. Ein persönlich angepasstes Fahrzeug kann weiterhin separat ein privates Portrait erhalten. Die generierten Typbilder dienen als Fallback, nicht als Ersatz einer vorhandenen privaten Fahrzeugillustration. Organisationsembleme, Klassen-, Fähigkeits-, Ressourcen- und Statusicons werden wie gewohnt aus kanonischen Moduldefinitionen abgeleitet.

Dreißig lokale SVG-Szenen, Banner und Logo sind ohne Internet verwendbare visuelle Platzhalter. Sie werden als Theme-Fallbacks behandelt und nicht als bereits generierte Rasterbilder gewertet. Dadurch kann sowohl der lokale als auch der globale Missing-only-Plan die Hintergründe ergänzen. Der globale Manager kann weiterhin gezielt eine Modulvorschau generieren.

## Deckidentitäten

Alternative Portraits für Deckidentitäten werden ausschließlich auf ausdrückliche Anforderung in einem Spielerprofil über das vorhandene Kostüm-/Portrait-System erzeugt. Die Fiktion des Charakters, physiognomische Merkmale und der bestehende Seed bleiben als Prompt-Vorgaben erhalten; andere Kleidung und Zubehör dürfen abweichen. Die Standard-ComfyUI-Workflows sind Text-zu-Bild-Workflows ohne echtes Gesichtsreferenzverfahren. **Konstante Gesichtszüge sind deshalb ausdrücklich nicht garantiert.** Ein kompatibler eigener Referenzbild-Workflow kann nur genutzt werden, wenn er tatsächlich als funktionierender Workflow konfiguriert ist; diese Auslieferung fügt keinen unbeprüften Referenzbild-Knoten hinzu. Es gibt keine automatische Generierung aller möglichen Deckidentitäten.

## Hardwaretests

Tests verifizieren Promptvorlagen, Auswahl und Queue-Verhalten, getrennte Eigentümerschaft, Import/Export und echte HTTP-Kommunikation mit einem lokalen Mock-ComfyUI. Sie führen keine GPU-Inferenz aus. Das Aussehen echter FLUX-Bilder und Modell-/LoRA-spezifische Gesichtskonsistenz müssen auf Hardware überprüft werden.
