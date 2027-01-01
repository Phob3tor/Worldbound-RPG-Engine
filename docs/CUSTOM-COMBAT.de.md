# Creative Freedom: Custom Game-Kämpfe

Die dritte Profilart verwendet weiterhin die reguläre verdiente Spielökonomie (kein automatischer Sandbox-Zugang). Regeln sind profil- und modulspezifisch. Der Server kopiert die normalisierten Kampfregeln mit ihrer Revisionsnummer bei Beginn eines Kampfes; Survival-Wellen, Raid-Stufen, Szenario-Etappen und bereits gestartete Operationsrouten behalten diese Kopie. Auch eine Auto-Farm-Reihe verwendet für sämtliche Läufe die bei Anforderung gespeicherte Regelrevision. Abgebrochene/portabel wiederhergestellte Kämpfe und Farmreihen werden nicht nachträglich ausgezahlt.

## Belohnungen

- Ausschließliche Token-Tabelle: Prozentwerte in Schritten von 0,01; Summe maximal 100 %, Differenz ist das Ergebnis „kein Token“. Ein separates First-Clear-Geschenk bleibt erhalten, sofern sein Mengenmultiplikator nicht null ist. Garantierte Spezial-Aktivitätsbelohnungen können durch eine explizite Token-Tabelle ersetzt werden. First-Clear-Berechtigung bleibt unverändert.
- Ausrüstung: unabhängige Wahrscheinlichkeit je geplantem Roll; maximal zehn Rolls pro Kampf, keine Änderung der Kompatibilitäts- oder Ausrüstungsvalidierung. Seltenheitstabelle muss die kompletten modulspezifischen Seltenheiten umfassen und genau 100 % ergeben. Falls ein definierter Spezial-Set-Gegenstand in seiner gewünschten Seltenheit und für die Gruppe unmöglich ist, wird ein kompatibler gewöhnlicher Gegenstand derselben Seltenheit versucht; bei Unmöglichkeit entfällt der Roll. Preview zeigt die bedingte Seltenheitsverteilung und Chance für mindestens einen Roll; eine Garantie für eine anatomisch unmögliche Kombination wird nicht erzeugt.
- Materialchance je gewöhnlichem Materialroll und Mengenmultiplikator auch für reguläre fest definierte Materialien. Feste Materialgeschenke sind nicht zufällig und deshalb nur mengenabhängig.
- XP, Promotionswährung und Trainingspunkte werden aus dem regulären tatsächlichen Kampfresultat multipliziert. Das Wallet bleibt begrenzt; das XP-System behält Levelgrenzen und Charakterkompatibilität.
- Auto-Farm-Marken: unabhängige Gewinnwahrscheinlichkeit je berechtigtem Kampf; die Anzahl ist getrennt konfigurierbar. Auto-Farm-Kämpfe erzeugen keine eigenen Marken. Tagesmarken bleiben eine einmalige UTC-Tagesgutschrift; Regeländerungen bewirken keine erneute Gutschrift.
- Fraktionsreputation und -währung, Fame, Patronengunst aus dem Kampf und Frontier-Standing werden im bereits vorhandenen Vergabesystem skaliert. Im Neon Divide kann die Chance auf einen implantatspezifischen Drop verändert werden; pro berechtigtem Abschluss höchstens ein Implantat.
- Beziehungsgewinn-/Verlust-/Unentschieden-Punkte wirken je berechtigter gemeinsamer Aktivität im Bereich -100 bis +100; Gesamtwert bleibt auf -100 bis +100 begrenzt.
- Pro Aktivität überschreibbare Felder für die regulären Kampfarten und spezielle Routen. Ein nicht gesetztes Feld erbt die Standardregel. Nichtbelohnende Übung, wiederholte Einmalmissionen und Zwischenstufen bleiben nichtbelohnend. Kampagnenfortschritt, Erfolgsauslöser, Freischaltungen, Fachidentitäten und Meisterschafts-Historie bleiben eigenständige Mechaniken. Nicht im Kampf verdiente Belohnungen aus Ausflügen, Produktionen, täglichen Verträgen oder anderen zivilen Nebenaktivitäten verwenden die bestehenden Modulregeln.

## Schwierigkeit

Story, Easy, Normal, Hard, Nightmare und freie Custom-Werte; die Modulvorgabe verwendet Faktor 1. Gegnerische HP, Angriff, Verteidigung, Initiative und Heilung 0,25–3; Ressourcenregeneration 0–3. Kampagnen- und Bossfaktoren werden einmal auf geeignete Gegner angewandt. Kombinierte Faktoren für HP, Angriff und Verteidigung sind auf 0,125–6 begrenzt. Positive Ressourcengutschrift bleibt begrenzt; negative/inverse Belastungspools behalten ihre kanonische Bedeutung. Phasengrenzen, abgeschlossene Ziele, HP-freie Vergleiche, Debatten, Behördenabläufe und humanitäre Unterstützung bleiben intakt; für diese nichtgewaltsamen Aktivitäten werden keine generischen HP-, Schadens-, Heilungs- oder Verteidigungsmultiplikatoren angewandt. Initiative und positive Ressourcenregeneration können weiterhin die abstrahierte Spielmechanik beeinflussen. Rundenlimits und die vorhandene Schutzlogik bleiben erhalten.

Belohnungsmultiplikator 0–10 wirkt zusätzlich zu Mengen-/Punktemultiplikatoren. Multiplikatoren sind getrennt von Wahrscheinlichkeiten und werden in den tatsächlichen ganzzahligen Auszahlungen berücksichtigt. Module mit besonderen Definitionen behalten diese (keine neuen Dropquellen).

## Kosten

Kostenmultiplikator für Attributtraining, Fähigkeitenlernen/Verbesserung und Promotion. Die Custom-Roster-Antwort enthält serverseitig berechnete Kosten. Der Werkstattmultiplikator gilt für Upgrade und Affix-Neuwurf (Trainingspunkte und Materialien), mit gleicher konkreter Berechnung in der Vorschau und beim Erwerb. Modulinterne Crafting-, Implantat-, Talentrefund-, Karriere- und Spezialshopkosten bleiben bestehende Mechaniken.

## Verifikation

`tests/test_custom_combat.py` übt die echte Kampfengine, serverseitige Regeln, exakte Dropverteilungen bei 0/100 %, fünf verschiedene Module (einschließlich nichtgewaltsamer Systeme), Settlement, Auto-Farm, Duplikatschutz und laufende Regelrevisionen aus. Legacy Regressionen verwenden die unveränderten Sandbox- und Progression-Pfade.
