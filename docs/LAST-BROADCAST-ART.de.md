# Last Broadcast – Art Direction und visuelle Identitäten

Last Broadcast ist das erste Modul, in dem das Standardbildmedium auch vom fiktiven Fernsehsender und von der Existenzform abhängt. Alle Programme, Bildmotive, Senderembleme und Figuren sind eigenständige Fiktionen.

## Reihenfolge bei der Bildgenerierung

1. **Unveränderliche Form:** Die genaue zugewiesene Anatomie, Körperkonstruktion, Erscheinungsform und der erkennbare Charakter sind bei jedem Medium verbindlich. Eine Handpuppe behält ihre textile Konstruktion; ein Stop-Motion-Wesen bleibt ein Modell; eine Zeichentrickfigur bleibt eine gezeichnete Figur, auch wenn ein Foto der ursprünglichen Cel-Zeichnung gewünscht ist.
2. **Ausdrückliche Stilwahl:** Ein Job-Override (einzelnes Bild) übersteuert Modul/Kategorie, Kategorie, Modul, Profilglobalstil und Moduldefault. Die vorhandenen FLUX-, LoRA- und Workflow-Auswahlmöglichkeiten bleiben erhalten.
3. **Ohne ausdrückliche Stilwahl:** Der Sender liefert den thematischen Stil-Akzent. Die konkrete Existenzform bestimmt ihr eigenes Standardmedium. Bei den gezeichneten Figuren unterscheiden sich weitere Untertypen, etwa traditionelles Action-Cel, Fantasy-Cel, Slapstick, Education, Retro-Science-Fiction, animierte Reklame und Dark Adventure.
4. **Bundled-Moduldefault:** „1980s Analog Broadcast“ ist das neutrale gemeinsame Fernsehsende-Finish für Last Broadcast. Er zwingt kein bestimmtes Darstellungsmedium auf. Andere Module behalten ihre eigenen Standardeinstellungen.

Die UI zeigt die Netzwerk-Stilbeschreibung in **Settings → Generation Studio → Art Direction**. Die Netzwerke und Formen werden im Modulordner in `content/generation.json` unter `subject_visual_styles` konfiguriert. In anderen Modulen ist das Feld optional; ohne Konfiguration bleibt der bestehende Promptpfad unverändert.

### Autoren-Konfiguration

- `group_dimension`: ID einer vorhandenen Gruppenachse.
- `networks`: Zuordnung der Mitglieds-IDs zu einem natürlichen Satz mit dem jeweiligen Medien-Akzent.
- `forms`: Zuordnung einer existierenden Arten-/Form-ID zu `required` (geschützte genaue Form), `default_medium` (Standardmedium), `protected` (formunverträgliche allgemeine menschliche Vorlagenklauseln werden gefiltert) und optional `variants` (Untertyp-ID → Standardmedium).
- Die Dateien werden als Daten validiert; keine ausführbaren Vorlagen. Die Autorenregeln werden mit der Warteschlangen-Konfiguration gespeichert. Der interne Form-/Sender-Marker im Rohprompt wird vor der Übergabe an ComfyUI entfernt.
- Stilprompts ändern weder Charakterdaten noch Spielwerte. Alternative Gastzeichnungen behalten die echte Identität; sie sind als optionale Abbildung und nicht als zusätzlicher global zu generierender Stapel gedacht.

### Vorschaubilder und generierte Assets

Das Modul enthält 28 unterschiedliche regionale und Studio-Bildvorlagen sowie ein originales Emblem und Vorschaubild als statische SVG-Dateien. Die tatsächliche ComfyUI-Generierung verwendet vollständige englische Sätze und die vorhandenen konfigurierbaren Workflows. Cartoon Dimension wird beispielsweise als vollständig handgezeichnete Cel-Landschaft beschrieben, Midnight Frequency als praktisches Filmset, Music District als Neon-Bühne eines fiktiven Musikprogramms.

Die kompakte Gegnerbildliste bewahrt die tatsächliche Existenzform, den Untertyp und die sichtbare Geschlechtsdarstellung; die Bilder werden nicht zusätzlich mit allen Klassen, Fraktionen und optionalen Gastdarstellungen multipliziert. Benannte Kampagnenfiguren, Bosse und private Charaktere bekommen weiterhin eigene Bilder. Geteilte Modulbilder nutzen die bestehende JPEG-Kompression, Variantenverwaltung und persistente Warteschlange.

VHS-Archivbilder werden pro individuell gesammeltem Exemplar auf Anforderung erzeugt, einschließlich des fiktiven Titels, Genres, Produktionsjahrs und Erhaltungszustands. Globale Symbolbilder repräsentieren nur die festen Archivkategorien. Es werden keine echten Videoaufzeichnungen oder geschützte Cover verwendet.

### Barrierearme Retro-Oberfläche

Optional unter **Settings → Retro-Fernsehansicht**: dezente statische Rahmenakzente für Kopfzeilen, Emblem und Bildvorschau. Standardmäßig sind sie aus. Sie werden nur für das aktuelle angemeldete Profil im eigenen Browser gespeichert und können jederzeit abgeschaltet werden. Keine Scanlines, blinkenden Anzeigen, Filter über Text oder animierten Effekte.

Die Hauptpalette verwendet dunkles Marineblau, Cyan, Magenta, warmes Orange und helle Textfarben. Die semantischen Kontrastrollen bestehender Bedienelemente bleiben erhalten.
