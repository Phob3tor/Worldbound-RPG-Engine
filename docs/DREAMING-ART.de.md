# The Dreaming · Bildgenerierung

The Dreaming verwendet die vorhandenen lokalen ComfyUI-Workflows. Der voreingestellte Stil ist **Cinematic Surrealism**, mit optionalen visuellen Akzenten für die jeweilige Existenzform (z. B. analog verblasste Memory Echoes, reflektierende Mirrorborn, gezeichnete Sketchborn, gefaltete Paperfolk). Die artspezifische Anatomie bleibt eine eigene, priorisierte Prompt-Ebene. Wenn Sie in Art Direction ausdrücklich einen Bildstil für die Welt oder die Portrait-Kategorie auswählen (auch Cinematic Surrealism), werden diese zusätzlichen Medienakzente unterdrückt; die individuellen Anatomie-, Farb- und Materialmerkmale bleiben bestehen. Die weiteren angebotenen Stile ändern nur die Darstellung, nicht die Spielmechanik oder Morphologie.

## Begrenzter Gegnerportrait-Pool

Dieses Modul verwendet einen opt-in-Pool nach visueller Identität (Existenzform, Unterart, tatsächliche Erscheinungsform und Geschlecht, sofern visuell relevant). Eine Lebensform muss nicht für jede kompatible Charakterklasse neu gerendert werden. Compact generiert genau eine, Detailed zwei Varianten pro visueller Identität. Benannte Kampagnengegner und Bossidentitäten bleiben eigenständige Portraits. Im getesteten Modulstand umfasst Detailed insgesamt 902 Gegnerporträts (728 wiederverwendbar), Compact insgesamt 538 (364 wiederverwendbar). Weder ein Spielerprofil noch der globale Manager muss ein kartesisches Produkt aus Klasse, Status, Fraktion, Emotion, Umgebung oder weiteren Attributen generieren. Der alte Portrait-Pool aller zwölf vorherigen Welten bleibt unverändert.

Der globale Asset-Manager im Anmeldescreen zeigt die geplanten gemeinsamen Bilder sowie vorhandene/fehlende Bilder an; pro Welt lassen sich Compact/Detailed einstellen. Im Modul gibt es die entsprechende Einstellung unter Settings → Enemy portraits. Stoppen Sie wartende Jobs und lassen Sie einen laufenden Job enden, bevor Sie die Poolgröße ändern. Die Generierung ist weiterhin explizit und fehlende Bilder werden standardmäßig ergänzt, vorhandene Bilder nicht überschrieben.

## Alternative Portraits

Eine bereits rekrutierte Entität mit einer autorisierten alternativen Erscheinungsform kann auf ihrer Charakterseite ein zusätzliches Portrait generieren lassen. Dieses Bild wird privat im Profil gespeichert und nicht im Modulpool oder der allgemeinen Bildwarteschlange aller Welten erzeugt. Das ursprüngliche Portrait, die Identität und der Spielstand bleiben unverändert. Sind passende Portraits vorhanden, können die Kampfphasen diese beim expliziten Gestaltwechsel verwenden. Der portable Charakterexport enthält die private Bilddatei; beim Import wird der Media-Identifier sicher auf ein neues Bild im Zielprofil abgebildet.

## Szenen und das Erscheinungsbild

Die eingebauten SVGs sind offline-fähige Platzhalter für die Modulauswahl und 35 Umgebungen. Sie dienen nur als Theme-Fallback und zählen nicht als bereits generierte Rasterbilder; lokale und globale Missing-only-Pläne können daher auch diese Hintergründe ergänzen. Jede der 16 Traumregionen besitzt einen eigenen Prompt und ein Landschaftsmotiv. Dungeon-, Raid-, Kampagnen- und Expeditionsbilder, Tiefenebenen, Icons (einschließlich Emotionen und Traumsymbole), Rekrutierungstoken, Logo und Banner werden bei Bedarf über ComfyUI gerendert. Einzelne generierte Icons und Hintergründe können wie gewohnt ausgewählt oder als fehlend ergänzt werden. Alle Artefaktprompts legen ein zentriertes vollständiges Objekt auf neutralem Mittelgrau nahe.

**Hardwareprüfung:** Die Tests prüfen lokale Workflows und echte HTTP-Warteschlangen mit einem ComfyUI-Mock, JPEG-Erstellung, Datentrennung und Asset-Planung. Sie führen keine echte FLUX- oder LLM-Inferenz auf einer GPU durch.
