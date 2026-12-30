# Arcane Realms: Völker, Klassen, Fähigkeiten und Spezialisierungen

Arcane Realms ist ein eigenständiges, fiktives High-Fantasy-Modul auf dem Kontinent Eldervale unter dem Ätherglasbund. Sämtliche hier verwendeten Herkunftsgruppen, Schulen, Namenskonventionen, Charaktere und Fähigkeiten sind für dieses Spiel formuliert und stellen keine Abbildung realer Ethnien dar.

## Charaktererstellung

Die 16 Völker sind Menschen (Humans), Hochelfen, Dunkelelfen, Waldelfen, Zwerge, Orks, Goblins, Trolle, Untote, Drachenvolk, Echsenvolk, Feenwesen, Infernalwesen, Himmelswesen, Elementarwesen und Konstrukte. Sie können jeweils unterschiedliche kulturelle oder körperliche Unterarten besitzen. So sind unter den Untoten etwa Skelette, Wiederkehrer und lichartige Wesen vertreten. Elementarwesen treten in sechs Erscheinungsformen auf; Konstrukte bestehen beispielsweise aus Stein, Metall, Kristall oder einer belebten Rüstung.

Die verschiedenen Körpermerkmale und individuellen Kombinationen werden direkt im Spiel aus gewichteten, volksspezifischen Listen gewählt. Die KI erzeugt keine beliebigen, widersprüchlichen Völker oder Eigennamen. Erwachsene humanoide, nichtbiologische Lebensformen werden ohne menschliche Anatomieerwartungen beschrieben. Geschlecht und Erscheinungsmerkmale beeinflussen nicht die Kampfwerte.

Es gibt 16 strikt getrennte Namenspools mit 3.547 Vornamensformen und 311.328 Kombinationen aus Vornamen und Zweitnamen vor möglichen Überschneidungen. Die Namen wurden aus eigenständigen Fantasy-Namenskonventionen erstellt: zum Beispiel Elfenlautfolgen mit unterschiedlichen regionalen Beinamen, zwergische Handwerksnamen, Drachennamen mit Schuppen- und Elementmotiven, sowie Konstruktbenennungen nach Material und Runenkern. Doppelte vollständige Namen werden mit dem Namensindex verhindert. Bereits bekannte Namensbestandteile aus realer Sprache können unabhängig vorkommen; die Pools sind keine Kopien bekannter Rollenspieluniversen.

## Kompatibilität

Die 20 Klassen besitzen jeweils 16 eigene Fähigkeiten, eine Haupt- und Nebenrolle, Attributaffinitäten, Ausrüstungshinweise, Meisterschaft und eine primäre Kampfressource. Die vollständige Volk-Klassen-Matrix befindet sich in `content/species.json` und wird durch `content/compatibility.json` mit gewichteten Klassenwahrscheinlichkeiten ergänzt. Bevorzugte Klassen haben vierfaches Gewicht gegenüber seltenen, zulässigen Klassen. Die Generierung prüft die Klasse serverseitig. Es gibt keinen durch Zugehörigkeit erhöhten Seltenheitsrang.

Einige ungewöhnliche Kombinationen sind Teil der Welt (etwa Ork-Magier und Zwergen-Zauberklingen). Andere sind aus Gründen der fiktiven Ausbildungstradition nicht vorgesehen: etwa untote Priester und Paladine oder himmlische Nekromanten und Todesritter. Die 42 expliziten Kompatibilitätsregeln ergänzen die bereits direkt in Fähigkeiten vermerkten Klassen-, Volks- und Unterartenzugänge. Untote und Infernalwesen können beispielsweise keinen Lichtgeist beschwören; Himmelswesen keine infernalen oder untoten Diener. Der Engine-Mechanismus berücksichtigt die gleichen Regeln in Generierung und Kampf. Bestehende Spielstände der anderen Module werden durch die Engine separat als Legacy-Charaktere behandelt.

| Klasse | Ressource | Pfad A | Pfad B |
|---|---|---|---|
| Krieger | Ausdauer | Eiserner Wächter | Waffenmeister |
| Paladin | Göttliche Kraft | Göttlicher Beschützer | Heiliger Rächer |
| Berserker | Wut | Blutsturm | Ungebrochene Wut |
| Waldläufer | Fokus | Wilde Jagd | Pfadfinder |
| Assassine | Energie | Schattenklinge | Giftmeister |
| Schurke | Energie | Trickkünstler | Duellant |
| Nekromant | Mana | Totenrufer | Fluchweber |
| Hexenmeister | Mana | Infernaladept | Seelenbinder |
| Magier | Mana | Arkaner Gelehrter | Elementalist |
| Zauberer | Mana | Sturmrufer | Gletscherherz |
| Druide | Mana | Naturwächter | Wildherz |
| Schamane | Geisterkraft | Geisterhüter | Sturmsprecher |
| Priester | Mana | Lichtbringer | Barmherzige Hand |
| Todesritter | Runenkraft | Grabwächter | Winterklinge |
| Barde | Inspiration | Balladensänger | Kampfsänger |
| Mönch | Ki | Ruhige Hand | Windfaust |
| Runenmeister | Arkane Ladungen | Steinschreiber | Lebende Rune |
| Alchemist | Fokus | Elixierweiser | Katalysator |
| Beschwörer | Mana | Elementarbeschwörer | Geistermeister |
| Zauberklinge | Arkane Kraft | Arkaner Duellant | Runenritter |

## Fähigkeiten

350 rekrutierbare Fähigkeiten, darunter 320 Klassentechniken, acht allgemeine Techniken, 16 volksspezifische Signaturen und sechs extra elementare Unterartensignaturen. Sie verfügen über mindestens 329 unterschiedliche Kombinationen aus Ziel und Effektdefinition (Ressourcenverbrauch, Klassenregeln, Abklingzeit und weitere Felder kommen noch hinzu). Einige über mehrere Beschwörungsschulen verfügbare Beschwörungen haben absichtlich dasselbe Ergebnis; die zugelassenen Anwender und Ressourcen sind verschieden. Jede Fähigkeit besitzt eine eigene Beschreibung mit tatsächlichen Effektwerten, Ziel, Rang- und Stufenanforderungen, Animation und Bildprompt. Passivfähigkeiten belegen keinen Aktionszug; allgemeine und volksspezifische Fähigkeiten verwenden das traditionelle AP-System, Klassentechniken die konfigurierten Kampfressourcen.

Die Effekte sind nicht nur Namen für Schadensmultiplikatoren: Einzelangriff, zufällige Mehrfachziele, Flächenschaden, zwei verschiedenartige Schadenskomponenten, bedingter Schaden auf geschwächte Ziele, Heilung, Schutzschild, Reinigung, Bannung, Wiederbelebung, Lebensraub, Konter, Reflexion, Ressourcenregeneration und -entzug, Transfer sowie temporäre Begleitbeschwörungen. Einige besonders starke Fähigkeiten benötigen zwei Kampfressourcen.

14 Schadenstypen, 42 Statuseffekte mit kontrollierten Stapelobergrenzen, 20 Synergien für klassenspezifische und gemischte Volkszusammenstellungen. Elementare Widerstände sind begrenzte Modifikatoren auf individuell gewürfelte Grundresistenzen. Die resultierenden Werte variieren bewusst; ein Feuerwesen hat gegenüber einem ansonsten gleichen Frostwesen deutlich höhere Feuerresistenz, aber keine pauschale vollständige Immunität. Untote können Blutung besser abwehren, sind aber nicht komplett unverwundbar; Himmels- und Infernalwesen erhalten begrenzte gegensätzliche Affinitäten.

## Talente und Builds

Pro Klasse ein Baum mit Grundknoten, zwei Spezialisierungspfaden aus jeweils drei Knoten, alternativen exklusiven Meisterschaften, klassenspezifischen Fähigkeitsfreischaltungen und einem optional erhöhten Kampfressourcenmaximum. Hinzu kommen sieben universelle Bäume: Kampfkunst, Arkankunde, Elementarbeherrschung, Überleben, Kampftaktik, Handwerksmeisterschaft und magischer Schutz. Insgesamt 27 Bäume und 189 Knoten. Der thematische Handwerksbaum verbessert hier tatsächlich Verteidigung, Schild-/Waffeneffekte und Resistenzen; er erlaubt keine kostenlose Herstellung oder Ressourcenvervielfachung.

Talente werden durch Stufe, Rang und ausgewählte Kampferfolge freigeschaltet, verbrauchen ein gemeinsames begrenztes Punktekonto und haben echte Voraussetzungen. Eine freigeschaltete Beschwörungsfähigkeit unterliegt weiterhin den Beschwörungsgrenzen und den Verträglichkeitsregeln. Alternative Spezialisierungen bleiben wählbar, ohne dass derselbe Charakter unbegrenzt alle Effekte erwerben kann.

## Reproduzierbarkeit

Die Content-Dateien sind deklaratives JSON unter `modules/arcane-realms/`. Die Autorenquelle `scripts/author_arcane_characters.py` (mit `scripts/arcane_matrix.py`) kann die Charakterkataloge offline regenerieren. Die eigentliche Spielmechanik liegt in der generischen Engine. Andere Moduldateien und bestehende Profile werden nicht über diese Autorenquelle geändert. Die Testdatei `tests/test_arcane_characters.py` prüft Kataloge, Kompatibilität, Namensgenerierung, Geschlechtergleichheit, sämtliche Fähigkeiten im echten Kampfsimulator und die Talentpfade. `tests/balance_arcane.py` führt gespiegelte Stichprobenkämpfe durch; Einzelheiten stehen im separaten Balancing-Bericht.
