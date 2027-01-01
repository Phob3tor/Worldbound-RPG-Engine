# The Grand Debate · KI-Bilder

Der Standardstil des Moduls heißt **Renaissance-Inspired Classical Oil Painting**: sichtbare Ölfarbentexturen, geschichtete Pigmente, klassischer Bildaufbau, natürliche Ockertöne, zurückhaltendes Chiaroscuro und nachdenkliche Gesichter. Die Renaissance bezeichnet nur die Maltechnik und Bildkomposition; die dargestellte fiktionalisierte Welt bleibt die griechische Antike. Es werden keine exakten Kopien berühmter Gemälde oder tatsächlicher historischer Personen angefordert.

Weitere auswählbare Medienprofile sind Classical Academic Painting, Renaissance Fresco Inspired, Ancient Greek Vase Painting, Classical Marble Sculpture, Charcoal Portrait, Antique Engraving, Historical Digital Illustration und Cinematic Antiquity. Der bestehende Art Director, eigene Stilprofile, FLUX- und LoRA-Einstellungen sowie eigene Workflows bleiben verfügbar und unverändert. Eine ausdrückliche Stilwahl ersetzt die Maltechnik, nicht Alter, individuelle Anatomie, historische Epoche oder schulische Zugehörigkeit. Schul- und Berufsmotive (Gewänder, Schriftrollen, Wachstafeln, geometrische Lehrstücke) dienen ausschließlich der Optik und haben keine mechanischen Folgen.

## Gemeinsame Assets

Die kompakte wiederverwendbare Gegnerbibliothek basiert auf zwölf philosophischen Schulen und drei Geschlechtspräsentationen, unabhängig von den Klassen. Sie hat 72 Detailed- und 36 Compact-Portraits, zuzüglich 177 individuell benannter Kampagnen- und Bossgegner. Im geprüften Modulstand sind dies 249 bzw. 213 Gegnerportraits. Daneben existieren 1.583 gemeinsame Nicht-Gegner-Artworks. Detailed enthält zwei Varianten pro Schule und Präsentation, Compact eine. Ein fehlendes Bild einer Schule wird nicht durch das einer anderen Schule ersetzt. Die bereits bestehenden Module behalten ihre bisherigen Schlüssel und Profile.

Neben gewöhnlichen Asset-Kategorien werden zehn Argumentationssymbole, elf Fehlschlusssymbole, zwanzig Themensymbole und zwanzig Vorlagen für fiktionale Abhandlungen aus den tatsächlichen Katalog-IDs erzeugt. Pro kanonischem Typ gibt es einen Bildschlüssel, unabhängig von der Anzahl der Charaktere, Debatten, Fortschrittsstufen oder individuellen Werke. Die Texte und mechanischen Zustände bleiben UI-Text, nicht Bestandteil des Bildes. Instrumente, Klassen, Fähigkeiten, Status, Schul-Embleme, Einladungstoken, Akademieräume und -szenen haben antike Promptvorlagen. Verlangt werden friedliche Motive ohne Waffen, Blut, Verletzungen, moderne Objekte oder lesbare Bildbeschriftungen.

Dreißig originale lokale SVG-Szenen sowie Logo und Modulbanner sind Offline-Fallbacks für die Benutzeroberfläche, keine bereits generierten Rasterbilder. Die fehlenden Rasterbilder werden bei ausdrücklichem Auftrag im Modul oder globalen Asset Manager erzeugt; vorhandene Bilder und KI-Einstellungen werden nicht automatisch verändert. Geteilte Modulassets werden plattformüblich als JPEG gespeichert und nicht pro Profil dupliziert.

## Hardwareprüfung

Für die lokale Pipeline stehen HTTP-Mock-Tests bereit; sie prüfen tatsächliche API-Aufträge, gemeinsame JPEG-Assets, Auflösung und Zugriffstrennung ohne echte KI-Inferenz. Echte FLUX-/LLM-GPU-Inferenz und deren künstlerische Qualität werden auf dem lokalen ComfyUI-System geprüft.
