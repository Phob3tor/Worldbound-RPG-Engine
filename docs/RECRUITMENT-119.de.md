# Worldbound Engine 1.19 – Rekrutierung und Rekrutierungsschutz

Die 21 enthaltenen Spielwelten verwenden für **neue Ziehungen** dieselbe
anfängliche Verteilung. Diese betrifft die Seltenheit eines rekrutierten
Charakters, nicht die Chance, eine Marke/Einladung/Urkunde im Kampf zu finden.

| Interner Tokentyp | 1★ | 2★ | 3★ | 4★ | 5★ | 6★ | Schutz nach spätestens |
|---|---:|---:|---:|---:|---:|---:|---|
| Standard | 65 % | 30 % | 5 % | 0 % | 0 % | 0 % | 30 Ziehungen: 3★ |
| Elite | 0 % | 65 % | 30 % | 5 % | 0 % | 0 % | 25 Ziehungen: 4★ |
| Rare | 0 % | 0 % | 80 % | 20 % | 0 % | 0 % | 20 Ziehungen: 4★ |
| Epic | 0 % | 0 % | 0 % | 85 % | 15 % | 0 % | 15 Ziehungen: 5★ |
| Legendary | 0 % | 0 % | 0 % | 0 % | 90 % | 10 % | 12 Ziehungen: 6★ |
| Mythic | 0 % | 0 % | 0 % | 0 % | 0 % | 100 % | Bereits garantiert 6★ |

Die Markennamen bleiben modulabhängig, beispielsweise Standard Contract,
Standardsiegel, Casting Ticket oder Common Credential. Übersetzungen und
Anzeigenamen entscheiden nie über die Seltenheit.

## Rekrutierung

Der Rekrutierungsbereich zeigt direkt aus den aktuellen Moduldaten:

- minimale und maximale Seltenheit des ausgewählten Tokens;
- die sechs Basiswahrscheinlichkeiten inklusive nicht zulässiger Seltenheiten;
- einen eventuell abweichenden **nächsten** garantierten Wurf;
- Status des Rekrutierungsschutzes, aufeinanderfolgende erfolglose Ziehungen,
  garantierte Seltenheit und verbleibende Ziehungen;
- die vollständige Tabelle aller Tokens und etwaige erklärende Modulregeln.

Progression nutzt weiterhin verdiente Tokens und einen optionalen
Rekrutierungsschutz. Jeder Typ führt einen eigenen Zähler. Ein Treffer
mindestens auf dem Garantierang setzt dessen Zähler auf null zurück.
Ein Wechsel zwischen Token-Typen bewegt keinen anderen Zähler. Ein
deaktivierter Schutz pausiert die Zähler, auch wenn ein entsprechender
Charakter zufällig gezogen wird. Mythic benötigt keinen Schutz, da die
Seltenheit bereits deterministisch ist.

Sandbox behält unbegrenzte kostenlose ranked Tokens mit **denselben
Wahrscheinlichkeiten** (ohne optionalen Pity). Die vorhandenen ausdrücklich
freien Sandbox-Auswahlen Custom, Class und Demografie bleiben von bezahlten/
ranggebundenen Ziehungen getrennt. Wer eine bestimmte Seltenheit im Sandbox
erzwingen möchte, wählt Custom. Ein Standard-Token-Auftrag kann keinen
manuellen Rang überschreiben. Szenario-Gegner und Testansichten sind keine
Token-Rekrutierungen.

## Modulentwicklung

Die Wahrscheinlichkeiten stehen jeweils in
`modules/<modul-id>/content/progression.json`:

```json
{
  "recruitment": {
    "rarity_probabilities": {
      "standard": {"1": 64.5, "2": 30.5, "3": 5, "4": 0, "5": 0, "6": 0},
      "elite": {"1": 0, "2": 65, "3": 30, "4": 5, "5": 0, "6": 0},
      "rare": {"1": 0, "2": 0, "3": 80, "4": 20, "5": 0, "6": 0},
      "epic": {"1": 0, "2": 0, "3": 0, "4": 85, "5": 15, "6": 0},
      "legendary": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 90, "6": 10},
      "mythic": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 100}
    }
  },
  "pity": {
    "standard": [30, 3],
    "elite": [25, 4],
    "rare": [20, 4],
    "epic": [15, 5],
    "legendary": [12, 6]
  }
}
```

Der Ausschnitt zeigt bewusst auch eine gültige alternative Verteilung mit
Dezimalstellen. Die ausgelieferten 21 Module besitzen die obige
65/30/5-Standardverteilung. Die bisherige Token-Definition, Kampfdroptabelle,
Starterbelohnung, Ressourcen und Kaufpreise bleiben getrennte Einstellungen.

Jede Wahrscheinlichkeitszeile muss:

1. genau die definierten Ränge des Moduls enthalten, einschließlich aller
   bewusst ausgeschlossenen Ränge mit 0;
2. exakt 100 Prozent ergeben; Zahlen bis zu neun Nachkommastellen sind zulässig;
3. mindestens einen positiven Wert und keine negativen, unendlichen oder
   ungültigen Werte haben;
4. die bindenden Rangbereiche der sechs standardisierten Token-IDs respektieren.

Die Menge der Zeilen muss exakt den Token-Definitionen entsprechen. Ein
zukünftiges Modul kann einen ausdrücklich definierten weiteren Tokentyp und
weitere Ränge integrieren, sofern jede Zeile und deren erlaubter Bereich gültig
ist. Die vorhandenen sechs Rangbänder können nicht durch ein Umbenennen oder
eine fehlerhafte Wahrscheinlichkeit umgangen werden. Pity-Garantien müssen
positive, erlaubte Wahrscheinlichkeiten besitzen; deterministische Tokens
brauchen keine Pity-Regel. Der Schwellenwert ist modulabhängig und frei innerhalb
1–10.000 Ziehungen. Optionale `recruitment.notes` können bis zu 20 kurze
erklärende Modulhinweise enthalten, verändern aber selbst keine Chancen.

Die Engine übersetzt validierte Prozentwerte in ganzzahlige Gewichte.
Dadurch gibt es an den Intervallgrenzen keinen Gleitkommafehler, der eine
unzulässige Seltenheit erzeugen könnte. Fehler werden in der Modulvalidierung
angezeigt; ungültige Daten führen **nicht** zu einer Ersatzverteilung.
Ein fehlender Wahrscheinlichkeitsblock muss durch eine korrekte
Modulkonfiguration ergänzt werden, bevor das Modul rekrutieren kann.

Der kompilierten gemeinsamen Rekrutierungsfunktion kann zukünftig eine
validierte Profil-Regelkonfiguration übergeben werden. Ein neuer Custom-
Game-Mode und individuell editierbare Spielprofile sind ausdrücklich
**noch nicht** Teil von Version 1.19.

## Migration

Bereits vorhandene Ränge, ursprüngliche Ränge, Traits/Potential, Ausrüstung,
Währungen, Fortschritte, Jobs und Historieneinträge bleiben unverändert.
Früher tatsächlich verdiente 4★–6★ Standard-Rekruten bleiben genau solche
Rekruten. Keine bestehende Einheit wird herabgestuft und keine historische
Seltenheit umgeschrieben.

Die bestehenden Pity-Zähler werden unverändert mitgenommen. Die
Schwellenwerte 30/25/20/15/12 bleiben bestehen; die erreichbare Garantie des
Standard-Tokens sinkt von 5★ auf 3★, für Elite und Rare von 5★ auf 4★.
Ein etwaiger früherer Fortschritt von 29/30 Standard-Ziehungen garantiert
somit beim nächsten neuen Standard-Wurf einen 3★-Charakter. Dies ist die
einzige notwendige inhaltliche Umdeutung des alten Zählers.
Bereits reservierte Aufträge speichern den ursprünglichen Charakterentwurf
und bezahlten Typ; Jobs werden bei Fortsetzung oder Wiederholung nicht
neu ausgewürfelt. Gelungene Teilbilder bleiben erhalten. Ein Fehlversuch
verbraucht niemals ein zweites Token und erhöht bei Wiederholung keinen Zähler.

## QA

Der Test `tests/audit_recruitment_119.py` hat für jedes der 21 Module und
jeden der sechs Tokens 100.000 reale Würfe der Engine ohne KI- oder
Bildgenerierung ausgeführt: zusammen **12.600.000 Ziehungen**. Die
beobachteten globalen Anteile (2,1 Millionen pro Token):

| Typ | 1★ | 2★ | 3★ | 4★ | 5★ | 6★ |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 64,9944 % | 30,0210 % | 4,9846 % | 0 % | 0 % | 0 % |
| Elite | 0 % | 64,9712 % | 30,0256 % | 5,0032 % | 0 % | 0 % |
| Rare | 0 % | 0 % | 80,0281 % | 19,9719 % | 0 % | 0 % |
| Epic | 0 % | 0 % | 0 % | 84,9672 % | 15,0328 % | 0 % |
| Legendary | 0 % | 0 % | 0 % | 0 % | 90,0305 % | 9,9695 % |
| Mythic | 0 % | 0 % | 0 % | 0 % | 0 % | 100 % |

Die detaillierten Modulresultate befinden sich in `docs/recruitment-119-audit.json`. Zusätzlich gingen mit `tests/audit_recruitment_seeded_119.py` 600.000 unabhängige, genauso wie reale Aufträge separat gesetzte Zufalls-Seeds in den gemeinsamen Rekrutierungsresolver ein (100.000 je Tokentyp, verteilt auf alle 21 Modulkataloge). Auch hier traten keine verbotenen Seltenheiten auf; siehe `docs/recruitment-119-seeded-audit.json`.

Die deterministischen Intervalltests prüfen zusätzlich die erste und letzte
ganze Zufallszahl jedes erlaubten Bereichs. In allen 105 Modul×Pity-
Kombinationen garantieren die Testsequenzen den vorgesehenen maximalen Rang
genau an der Schwelle. Zufallssimulation allein ersetzt diese strukturelle
Überprüfung nicht. Einheitentests prüfen Dezimalstellen, ungültige
Konfigurationen, zusätzliche autorisierte Token-IDs sowie Gleichheit aller
Nicht-Seltenheitsfelder beim gleichen Seed und Rang.

Die HTTP-Prüfung mit separatem ComfyUI-Mock umfasst bezahlte Einzel-/Stapel-
Ziehungen, bewusst erzeugten Knotenfehler, Wiederholung desselben Characters,
unveränderten Geldbeutel und Pity-Zähler, Verlauf, Sandbox-Schutz und
ungültige Moduldatei. Realer GPU-Bild-/LLM-Inferenztest bleibt abhängig von
der lokalen ComfyUI-Installation des Anwenders.

Der Vergleich mit der tatsächlich ausgelieferten 1.18.0-Basis
(`tests/run_recruitment_rng_comparison.sh`, benötigt die vorherige
Komplett-ZIP) hat zusätzlich **480 echte Seed-Zustände** verglichen
(4 Seeds × 6 Tokens × 20 bisherige Welten). Bei 180 Beispielen änderte
sich der Rang infolge der neuen Verteilung; nach Ausklammerung ausschließlich
von `rank` und `original_rank` waren alle 480 vollständigen Basiszustände
exakt gleich. Der Chromium-Test hat außerdem eine bewusst anders
konfigurierte Testwelt mit 64,5/30,5/5 Prozent live angezeigt und
Pity-Anzeige, deaktivierten Schutz, Sandbox und 390 px mobile Breite
ohne externe Anfragen geprüft.
