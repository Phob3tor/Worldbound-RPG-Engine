# Neon Divide – Welt, Stadtchroniken und Spielwirtschaft

Neon Divide ist eine eigenständige fiktive Zukunftsstadt und eine Spielwelt der
Worldbound RPG Engine (1.19.0). Die zwölf Stadtbezirke unterscheiden sich
architektonisch und atmosphärisch: Alltag im Unterstadt-Wohnhof, Dämmerung auf
dem Neonmarkt, sonnige Konzernplätze, Gewächshäuser, Labore, offene Ebenen,
Abendbühnen, restaurierte Metrostationen und abstrakte virtuelle Räume. Die
Welt ist nicht ausschließlich nächtlich oder regnerisch.

## Inhalte

- 10 Kapitel mit 50 unterschiedlichen Missionen und 166 ausdrücklich
  angelegten Gegnern/Teilnehmern. Jede der zwölf Körperformen und jede der
  zwölf unabhängigen Stadtfraktionen ist vertreten.
- 35 HP-freie Aufgaben: 10 freiwillige Einigungen, 9 Informationsaufgaben,
  8 symbolische Rätsel und 8 Erinnerungsstücke. Dazu 5 begrenzte
  Überlebensaufgaben und 10 gewöhnliche taktische Begegnungen. Auch
  organische Teams können die alternativen Ziele abschließen.
- 16 Bossbegegnungen mit Schwellenphasen, begrenzten Zuständen und
  unterschiedlichen Mechaniken. The Chrome Architect wechselt Schutz,
  Reserven, Interferenz und Erholung; Neural Sovereign ruft eine begrenzte
  Projektion; Helix Prototype wechselt vier symbolische Anpassungsphasen;
  Silent Core wechselt Schutz, Impuls, Reserve und Erholung; Divided Mind
  erzeugt konkurrierende temporäre Manifestationen.
- 8 dreistufige Konzernoperationen, 40 Signalturm-Ebenen, 12 zeitgebundene
  Bezirksoperationen, 12 Bezirksereignisse und 7 optionale Simulationspfade.
  Cyberware Trials, Virtual Arena, Synthetic Challenges, Implant Research Projects,
  Body Choice Trial, Community Simulation und Null Journey sind eigene
  Simulationspfade; Forschungsprojekte für Implantate gehören zum separaten
  Implantatsystem.
- 14 aufwertbare Untergrundeinrichtungen (je 5 Stufen), mit bevorzugten
  Klassen, Mitarbeiterzuweisung und endlicher Offline-Ressourcenproduktion.
  Bezirksruf enthält 12 Gebiete mit je vier einmaligen Aufgaben, gestaffelter
  Freischaltung, Bezirksbelohnungen und Rekrutierungsperspektiven.
- 104 Basisgegenstände in 17 externen Ausrüstungsslots, 57 Sets und 47
  Werkstattauschrezepte. Die 13 vorgesehenen normalen Plätze werden durch
  externe Interface-, Rahmen-, Sensor- und Projektionsplätze ergänzt, sodass
  frei gewählte anatomisch passende Körperformen nicht in menschliche
  Kleidung gezwungen werden. Klassen- oder fraktionsgebundene Gegenstände
  werden über explizite Anforderungen geprüft. Externe Ausrüstung ändert
  grundsätzlich nicht die Körperidentität und ist nicht gleichbedeutend mit
  einem Implantat. Die prozedurale Ausrüstungsgenerierung bleibt erhalten.
- 12 fiktive Materialien, 3 Sockeltypen, 12 Komponenten und 7 begrenzte
  Ressourcenverbesserungen. Tägliche und wöchentliche Aufträge,
  16 Errungenschaften, Login-Belohnungen sowie sechs Stufen öffentlicher
  Bekanntheit. Die sechs Network Credentials erlauben Rekrutierung mit den
  überarbeiteten Rangverteilungen. Sandbox und Fortschrittsmodus bleiben
  getrennt; keine Echtgeldkäufe oder Werbung.
- Neben gewöhnlicher Ausrüstung können abgeschlossene Kampagnen, Bosse
  und vollständige Raids einen Gegenstand des optionalen Implantatinventars
  gewähren (25 % Kampagne, 40 % Boss/Raid). Der Server verwendet pro
  abgeschlossenem Kampf einen gesonderten deterministischen Drop-Seed;
  wiederholte Einlösung derselben Abrechnung wird nicht vergütet und
  Zwischenstufen von Raids gewähren keinen Implantat-Drop.

Alle Namen, Werte, Gegenstände, digitalen Rätsel, Simulationen,
Körpermodifikationen und Drohnen sind abstrahierte Spielinhalte. Es gibt
keine realen technischen Anleitungen, Angriffsschemata, Baupläne oder
medizinischen Verfahren.

## Wartung

Die eigenständigen JSON-Dateien befinden sich in `modules/neon_divide/content`.
Die reproduzierbare Autorenquelle ist `scripts/author_neon_world.py`;
`scripts/neon-world-locales.json` enthält den Modulanteil für Deutsch,
Französisch, Spanisch und Italienisch. Die vorhandenen Rekrutierungsdaten
werden von der Autorenquelle nur gelesen und nicht überschrieben.
Die gemeinsame Engine-Hook in `backend/ud/arena.py` ist für Module ohne
optionales Implantatsystem wirkungslos.

## Verifikation in der isolierten Testumgebung

`PYTHONPATH=backend .venv/bin/pytest -q tests/test_neon_world.py`

Sieben Integrationsprüfungen liefen in 64,57 Sekunden erfolgreich:
Registry und sechs Weltvalidatoren, tatsächlicher Gegnerbau aller 166
Einträge und Bossbegleiter, prozedurale Ausrüstungswürfe für jede Körperform
in allen sechs Raritäten (zusätzlich anatomiegebundene Plätze), 35 echte
alternativzielgesteuerte Rang-1-Simulationen mit unveränderten HP, HTTP-
Registrierung und echte Personalzuweisung samt Bezirksfreischaltung und
doppeltem Einlösungsversuch, Kampagnenabrechnung und Turmgegner aller
40 Stockwerke, vollständige dreistufige Raid-Abrechnung sowie begrenzte
Bossmanifestationen und Phasenschwellen. Die physische RTX-4090/
ComfyUI-Installation des Nutzers wurde hier nicht verwendet.

Nach der letzten Bossbeschreibung/Manifestationsänderung bestätigte ein
erneuter Lauf die Bossmechanik und den tatsächlichen Implantatabwurf (zwei
Prüfungen in 21,52 Sekunden). Drei Erfüllungen derselben Kampagnenmission
mit gleichem Kampfseed und unterschiedlichen serverseitigen Kampf-IDs
prüften deterministisch einen ausbleibenden und zwei erfolgreiche
Implantatabwürfe; erneute Abrechnung jedes Kampfes führte zu keiner
Duplikation. Damit wurden acht unterschiedliche Welt-Integrationstests
erfolgreich ausgeführt.
