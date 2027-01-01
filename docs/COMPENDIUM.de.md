# Optionales Artenkompendium (Worldbound 1.8)

Ein Modul aktiviert das Bestiarium über die optionale Mechanik compendium und eine Content-Datei compendium.json. Welten ohne diese Option behalten ihre bisherigen Navigationspunkte und Sammlungen. Das Kompendium verändert keine Kampfwerte.

## Moduldaten

Die vorhandenen species-Profile gruppieren Varianten. Jede subtypes-Definition erhält einen eindeutigen id, name, taxon_id, taxon_name, variant_kind (species, subspecies oder breed) und optional scientific_name. Varianten derselben biologischen Art teilen die taxon_id. Das Kompendium gruppiert alle Varianten nach ihrer taxon_id. Bei aktiviertem Anatomiesystem werden dessen anatomy_id, size_id, movement_ids, habitat_ids und natural_slots angezeigt. Kompatible Klassen werden aus der bestehenden Kompatibilität berechnet; bekannte Fähigkeiten stammen aus tatsächlich erworbenen Fähigkeiten erfasster Individuen.

Die optionale Datei enthält enabled, name, description und achievements. Jeder Meilenstein besitzt id (Präfix compendium_), name, metric, target, label, category und ein reward-Objekt mit training, promotion, tokens, materials (leer), gear_specs (leer), farm_marks. Metriken: compendium_taxa, compendium_variants und compendium_groups. Schwellen dürfen die tatsächlich definierte Anzahl nicht überschreiten. Belohnungen werden durch die vorhandenen Achievements und ihren einmalig einlösbaren Quest-Journal-Mechanismus abgewickelt; es entsteht kein neuer Währungstopf.

## Entdeckungsnachweis und Portabilität

Es zählen nur tatsächlich rekrutierte, eigene Nicht-Gegner. Generierungsproben, generische Gegner, Katalogeinträge und Feindsichtungen zählen nicht. Der individuelle stabile Schlüssel specimen:<uuid> wird bei Speicherung verankert. Ein Datensatz speichert je Abstammungsschlüssel Varianten-ID, höchste erreichte Seltenheit und Stufe sowie erworbene Fähigkeiten. Gelöschte oder verkaufte Individuen bleiben als Entdeckungsnachweis erhalten, zählen aber nicht zum aktuellen Besitz. Import desselben Individuums unter einer neuen lokalen Charakter-ID erhöht die historische Entdeckungszahl nicht erneut. Die aktuellen Besitzsummen zählen dagegen die tatsächlich vorhandenen Charakterdatensätze. Profil-Archive bewahren den Datensatz; die vorhandenen IDs werden nicht als Medienreferenzen interpretiert. Verschiedene Accounts bleiben getrennt. Es werden keine realen Tiere oder Haustiere importiert.

GET /api/compendium unterstützt q, group, taxon, variant_kind, anatomy, size, movement, habitat, status, page und limit. Globale Sammlungszahlen werden unabhängig vom gewählten Filter berechnet. Die UI bietet dieselben Filter und die Navigation von der Sammlung zum Kompendium. Bestehende /api/contracts/achievements/{id}/claim-Aufrufe lösen freigeschaltete Meilensteine ein.

Die Roster-/Team-Auswahl bietet optional taxonbasierte Arten-, Rassen-/Unterarten-, Anatomie-, Größen-, Bewegungs- und Lebensraumfilter. Im Charakterdossier werden nur tatsächliche natürliche Anpassungsslots angezeigt. In Welten ohne Anatomiesystem bleiben die bisherigen Slots und Filter unverändert.
