# Optionale Expeditionsmittel (Worldbound 1.5)

Tides of Fortune nutzt das erste vollständige Beispiel dieses Systems: Segelschiffe mit eigener Erfahrung, Qualitätsstufe, Mannschaft, Ausrüstung und persönlichen Bildern. Das System arbeitet **ausschließlich** mit der bestehenden serverseitigen, rundenkampfunabhängigen Expeditionsmechanik. Es führt weder eine separate Gefechts-Engine noch Echtgeldkosten oder einen verpflichtenden Fahrzeugmodus in anderen Modulen ein.

## Im Spiel

1. **Expeditionen → Schiffe** öffnen und das erste Fahrzeug mit einem frei gewählten Namen erstellen. Das Starterfahrzeug ist kostenlos; zusätzliche Fahrzeuge kosten die im Modul definierten Ressourcen. Das Modul legt die maximale Flottengröße fest.
2. Unter **Mannschaftsaufgaben** Rekruten auswählen. Jede Position hat bevorzugte Attribute, optional passende Charakterklassen und eine klar definierte Aufgabe. Auch andere Klassen sind zulässig; Spezialisten erhalten einen Kompetenzbonus.
3. Das Schiff kann eigene Teile kaufen, einbauen, ausbauen und um bis zu fünf Ausbaustufen verbessern. Gekaufte Teile bleiben im Inventar genau dieses Schiffs und können später kostenfrei wieder eingebaut werden. Diese Gegenstände sind **keine Rekrutenausrüstung** und besitzen eigene Slots.
4. Eine passende Expedition auswählen. Die Oberfläche prüft nötige Rollen, Mindestqualität, Schiffslevel und Mindeststufe der **gesamten aktiven Mannschaft**. Die Vorschau zeigt erwartete Dauer, Belohnungen, Erfolgschance und Chance auf ein Zufallsereignis.
5. Vorsichtig, ausgewogen oder kühn aufbrechen. Die gesamte zugewiesene Mannschaft nimmt teil. Sobald der Timer abgelaufen ist, können die Belohnungen einmalig abgeholt werden.
6. Das Schiff erhält Erfahrung, steigt im Level auf und kann mit erspielten Ressourcen auf größere Schiffstypen mit anderen Qualitätsstufen, Kapazitäten und Eigenschaften umgebaut werden. Bereits erworbene Fahrzeugteile und Erfahrung bleiben beim Umbau erhalten. Falls der neue Typ weniger Mannschaftsplätze besitzt, muss die Mannschaft vor dem Umbau verkleinert werden.

### Mannschaft und Verfügbarkeit

- Eine Figur kann genau einer Position eines einzigen Schiffs zugewiesen sein. Wird sie im selben Schiff auf eine andere Position versetzt, wird ihre vorherige Position freigegeben.
- Eine Zuweisung im Hafen reserviert keinen Rekruten dauerhaft. Der **Aufbruch** prüft atomar, dass sämtliche zugewiesenen Rekruten weder kämpfen noch auto-farmen noch auf einer anderen Expedition unterwegs sind.
- Aktive Expeditionen belegen dieselben drei serverseitigen Expeditionsslots wie bisher. Dasselbe Fahrzeug kann nicht gleichzeitig auf zwei Expeditionen sein.
- Während der Reise sind Umbau, Mannschaftsentscheidungen und Teilewechsel gesperrt. Kosmetische Bilder dürfen weiterhin geändert werden.
- Ein archivierter, gelöschter oder nicht mehr vorhandener Rekrut muss vor dem nächsten Aufbruch ersetzt werden.
- Die Expedition läuft weiter, wenn das Browserfenster geschlossen wird. Lokale Client-Uhren bestimmen weder Belohnungen noch Fortschritt.

### Progression, Risiko und Belohnungen

Die sechs generischen Fahrzeugwerte sind Rumpfstabilität (durability), Geschwindigkeit (speed), Manövrierfähigkeit (maneuver), Ladekapazität (cargo), Mannschaftskapazität (crew) und Bewaffnung (armament). Module können die angezeigten Bezeichnungen ändern. Fahrzeuglevel und passende Teile verbessern die Werte; die Mannschaftskapazität hängt vom Typ ab.

Die Rollen bewerten die durchschnittlichen primären Attribute des zugewiesenen Rekruten. Bevorzugte Klassen geben einen zusätzlichen Kompetenzbonus. Die Beiträge pro Bonusart sind begrenzt. Rollen können Dauer, Belohnung, Materialausbeute, Erfolgschance oder Ereignisschutz beeinflussen, anstatt alle dieselbe abstrakte Stärke zu liefern.

Der Server berechnet die Faktoren beim Aufbruch und speichert sie als unveränderlichen Expeditions-Snapshot:

| Vorgehen | Dauerfaktor (vor Begrenzung) | Erfolg | Belohnungsmultiplikator (vor Begrenzung) | Ereignischance |
|---|---:|---:|---:|---:|
| Cautious | ×1,10 | +8 Prozentpunkte | ×0,90 | 35 % |
| Balanced | ×1,00 | keine Änderung | ×1,00 | 55 % |
| Bold | ×0,95 | −10 Prozentpunkte | ×1,15 | 80 % |

- Der gesamte Dauerfaktor liegt zwischen 0,55 und 1,20. Ein Auftrag dauert mindestens 60 Sekunden.
- Grundfaktoren für PP/TP und Materialien liegen zwischen 0,70 und 1,60; ein Zufallsereignis kann sie weiter verändern, bis zum begrenzten Faktor 2,20.
- Die Erfolgswahrscheinlichkeit bleibt zwischen 10 und 100 %. Jeder Aufbruch besitzt einen serverseitig bestimmten, gespeicherten Zufallsseed. Das konkrete Ergebnis und ausgewürfelte Ereignis erscheinen erst beim Abholen, nicht als vorzeitige Browserinformation.
- Bei einem Rückschlag erhält die Mannschaft einen Teil der normalen Ressourcen (25 % nach Faktoren), aber keine Rekrutierungstoken. Fahrzeug- und Rekruten-EP betragen dann 35 % der regulären Routen-EP. Abbrechen bedeutet keine Belohnung.
- Bereits vorhandene modulspezifische Charaktereigenschaften können einen separaten, beim Aufbruch eingefrorenen Belohnungsbonus von höchstens ±15 % auf PP/TP/Materialien geben. Rekrutierungstoken werden nie durch diese Faktoren vervielfacht.
- Charakter-EP verwenden dieselbe normale Aufstiegsfunktion wie andere Spielarten, einschließlich tatsächlich wirksamer individueller EP-Boni. Der Expeditionsbericht zeigt sowohl Basis- als auch tatsächlich vergebene Mannschafts-EP.
- Fahrzeug-EP steigen pro Level mit 80 + 40 × aktuellem Fahrzeuglevel. Die individuelle Fahrzeuggrenze ist modulspezifisch.

## Fahrzeugportraits

Im Fahrzeugdossier können Bilder hochgeladen oder mit dem bestehenden ComfyUI-System generiert werden. Der neue optionale Art-Direction-/FLUX-Kategorietyp ist `vehicle_portrait`. Der Modulautor liefert eine konkrete, sichtbare Typbeschreibung; die Engine ergänzt die getrennten Stil- und LoRA-Einstellungen und eine auf das vollständige Fahrzeug zentrierte Komposition. Die Standardgröße ist 512 × 288 Pixel, kann aber über passende FLUX-Kategorieparameter geändert werden.

Die Bildarbeit läuft in derselben persistierten Warteschlange wie andere private Generierungen. Die Anzeige nutzt gemessene ETA-Werte und zeigt Jobstatus, Fehler, aktuelle Kategorie und Wiederholungsversuche. Bei einem Fehler bleiben bisherige Bilder sichtbar. Wird während eines laufenden Jobs ein eigenes Bild hochgeladen oder der Fahrzeugtyp umgebaut, überschreibt der alte Auftrag den neuen Zustand **nicht**. Ein bekanntes, nur abgelaufenes ComfyUI-Ergebnis kann erneut abgerufen werden; laufende Aufgaben auf dem gemeinsamen Server werden nicht gewaltsam abgebrochen. Bildformate und Komprimierung kommen aus den vorhandenen FLUX-Einstellungen.

Fahrzeugbilder sind **Profilbesitz**, keine gemeinsam generierte Modulgrafik. Sie sind nur über die vorhandene authentifizierte Medien-API zugänglich.

## Modding

Das System ist rein deklarativ. Füge innerhalb von `content/world_rules.json` optional `expedition_vehicles` hinzu und ergänze die gewünschte Route in `expeditions` um ein `vehicle`-Objekt. Ohne Aktivierung bleiben alle bisherigen Routen und die Oberfläche unverändert. Ein Modul kann Fahrzeugrouten und herkömmliche Routen nebeneinander anbieten.

Beispiel für ein sehr kleines Expeditionsmittel-Modul (Verweise wie Klassen, Attribute, Materialien und Hintergrund müssen in diesem konkreten Modul vorhanden sein):

```json
{
  "expedition_vehicles": {
    "enabled": true,
    "name": "Caravans",
    "singular": "Caravan",
    "starter_type": "cart",
    "max_level": 30,
    "max_owned": 8,
    "stats_labels": {
      "durability": "Chassis",
      "speed": "Travel speed",
      "maneuver": "Terrain handling",
      "cargo": "Supply storage",
      "crew": "Crew capacity",
      "armament": "Protection"
    },
    "types": [
      {
        "id": "cart",
        "name": "Travel Cart",
        "description": "A sturdy, compact wagon.",
        "portrait_prompt": "A complete wooden travel wagon under canvas, centered three-quarter view on a mountain road.",
        "quality": 1,
        "min_level": 1,
        "cost": {"promotion": 5, "materials": {"components": 2}},
        "stats": {"durability": 35, "speed": 45, "maneuver": 40, "cargo": 25, "crew": 2, "armament": 10}
      }
    ],
    "slots": [{"id": "supply", "name": "Supply Storage"}],
    "equipment": [
      {
        "id": "supply-basket",
        "name": "Reinforced Supply Basket",
        "slot": "supply",
        "description": "Keeps extra cargo safely packed.",
        "min_level": 1,
        "cost": {"promotion": 3, "materials": {"components": 1}},
        "bonuses": {"cargo": 8}
      }
    ],
    "roles": [
      {
        "id": "guide",
        "name": "Guide",
        "attributes": ["perception", "intelligence"],
        "benefit": "duration",
        "weight": 0.1
      }
    ],
    "events": [
      {
        "id": "clear-road",
        "name": "Clear Road",
        "description": "The caravan finds a safe passage.",
        "kind": "bonus",
        "reward_bonus": 0.1,
        "material_bonus": 0.05,
        "success_bonus": 0.02,
        "weight": 1
      }
    ]
  },
  "expeditions": [
    {
      "id": "supply-journey",
      "name": "Supply Journey",
      "description": "Transport supplies to the next settlement.",
      "rank": 1,
      "level": 1,
      "size": 1,
      "seconds": 900,
      "reward": {
        "promotion": 3,
        "training": 5,
        "materials": {"components": 3, "alloy": 0, "cores": 0},
        "tokens": {}
      },
      "vehicle": {
        "required_roles": ["guide"],
        "min_vehicle_level": 1,
        "min_quality": 1,
        "success_chance": 0.95,
        "xp": 30,
        "member_xp": 20,
        "events": ["clear-road"]
      }
    }
  ]
}
```

Diese Ausschnitte sind in die **vollständigen** vorhandenen Weltregeln einzufügen; die weiteren Pflichtfelder des Moduls bleiben erforderlich. `module-template/lantern-frontier` enthält ein funktionierendes generisches Beispiel.

### Feldgrenzen und Referenzen

- Typen: 1–40, Qualität 1–6, jedes der sechs Basisattribute muss vorhanden sein; numerische Basiswerte 0–100, Crew 1–9.
- Flottengröße 1–20, individuelles Fahrzeug-Maximallevel 1–100.
- Ausrüstung: 1–20 eigene Slots, 1–200 Teile; passende Slotreferenz, eindeutige ID, bekannte Modulmaterialien, Kosten und Bonuswerte 0–30. Mannschaftskapazität wird nicht durch Teile erhöht. Teilegrad 1–5; Aufwertung kostet das neue Grad-Vielfache der ursprünglichen Teilekosten, Boni wachsen um 25 % des Grundwerts je zusätzlichem Grad.
- Rollen: 1–9, Referenzen auf reale Modulattribute, optional bevorzugte reale Klassen, Bonusgewicht 0,01–0,20; `benefit` ist einer von `duration`, `reward`, `materials`, `success`, `event`.
- Ereignisse: 1–100; `kind` ist `bonus`, `hazard` oder `neutral`; Einzelmodifikatoren −0,30 bis +0,40; positive Auswahlgewichtung.
- Routengröße bleibt aus Kompatibilitätsgründen 1–3. Bei Fahrzeugrouten bedeutet sie die **Mindestmannschaft**; zusätzlich erforderliche Rollen können bis zur Kapazität des passenden Fahrzeugtyps verlangt werden. Alle tatsächlich eingesetzten Rollen fahren mit.
- Die Engine validiert unter anderem Typ-/Part-/Rollen-/Ereignisreferenzen, existierende Kostenmaterialien, Rollenattribute/Klassen, Kapazität und Erreichbarkeit von Routen. Ein unbekannter Bezeichner oder ungültiger Modulwert wird nicht stillschweigend mit fremden Moduldaten ersetzt.

Für weitere Module können die gleichen semantischen Werte anders benannt werden: Raumschiffe, Luftschiffe, Karawanen, Fahrzeuge und Konvois. Schiffsspezifische Beschreibung und Kunststil bleiben vollständig im Modul. Es ist kein Python-Code im Modul nötig.

## HTTP-Schnittstelle

Alle Operationen setzen ein authentifiziertes Profil voraus und sind auf dessen eigenes Modul und seine eigenen Entitäten beschränkt.

| Methode und Pfad (ab `/api`) | Zweck |
|---|---|
| GET /expedition-vehicles | Aktivierung, Konfiguration, Flotte, Rollen, Ressourcen, Jobstatus |
| POST /expedition-vehicles | Erstes Starterfahrzeug/weitere Starterfahrzeuge erstellen (`name`) |
| PATCH /expedition-vehicles/{id} | Umbenennen |
| POST /expedition-vehicles/{id}/refit | Typ ändern (`type`) |
| PATCH /expedition-vehicles/{id}/crew | Einzelrolle setzen (`role`, `character`; null entfernt) |
| POST /expedition-vehicles/{id}/equipment | Teil kaufen/einbauen oder ausbauen (`slot`, `part`; null entfernt) |
| POST /expedition-vehicles/{id}/equipment/{part}/upgrade | Besessenes Teil um eine Stufe verbessern |
| GET /expedition-vehicles/{id}/preview?route_id=…&risk=balanced | Unverbindliche, serverseitige Expeditionsvorschau |
| POST /expedition-vehicles/{id}/portrait | Bildauftrag, optionaler Prompt und Seed |
| PUT /expedition-vehicles/{id}/portrait | Eigene hochgeladene Media-ID zuweisen |
| POST /expedition-vehicles/{id}/portrait/cancel | Wartenden Bildauftrag abbrechen |
| POST /expeditions | Start mit `route`, `vehicle_id`, optional `risk` (statt manuell ausgewählter Mitglieder) |
| POST /expeditions/{id}/claim | Fälligen Auftrag einmalig abrechnen |
| POST /expeditions/{id}/cancel | Ohne Belohnung abbrechen |

Nicht aktivierte Module antworten auf die Fahrzeugübersicht mit `enabled: false`; andere Fahrzeugoperationen sind für sie gesperrt.

## Speicherung, Profilarchive und Tests

Fahrzeuge werden als JSON-Entitäten des vorhandenen `Entry`-Systems gespeichert, ohne neue datenbankspezifische Pflichtspalten. Die bestehende Sperrenreihenfolge schützt Aufbruch und Abrechnung. Die Fahrzeugdaten bewegen sich mit dem **vollständigen Profilarchiv**, inklusive persönlicher Bilder, Crewzuordnungen, Erfahrung, eingebauter und erworbener Teile. Eine aktive Progressionsexpedition kann beim Restore in ein frisches Progressionprofil fortgesetzt werden; Bild-, Fahrzeug- und Charakter-IDs werden neu zugeordnet. Beim erlaubten Zusammenführen von Sandboxprofilen werden importierte aktive Timer aus Sicherheitsgründen abgebrochen, wie schon beim normalen Expeditionssystem. Verwaiste, purgierte, inaktive Crewreferenzen werden beim Import entfernt. Aktive Schiffs- und Rollenreferenzen sowie Timer, Bonusgrenzen und Überschneidungen werden streng validiert.

Automatisierte Validierung und Regression:
- `PYTHONPATH=backend .venv/bin/python -m pytest -q tests/test_expedition_vehicles.py tests/test_expeditions.py`
- `tests/run_expedition_vehicles_http.sh` (echte HTTP-App mit separatem ComfyUI-Mock, Bildauftrag + ETA, Upload, aktive Profilrestore, Crew- und Medienzuordnung)
- `tests/run_expedition_vehicles_browser.sh` (echter Chromium, Mannschaftsauswahl und Expeditionsoberfläche)

Mit `WB_TEST_MODULE=lantern-frontier` prüfen die HTTP- und Browsertests dasselbe System im generischen Beispielmodul. Das ComfyUI-Mock prüft Eingaben, Workflows, Job- und Medienabläufe, erzeugt aber **keine echte FLUX-Inferenz**. Visuelle Qualität und GPU-Laufzeiten werden auf Zielhardware geprüft.

Nicht Bestandteil dieser Version: simulierte Seeschlachten, Echtzeitnavigation, Kollisionsphysik, Brennstoffsimulation oder direkte taktische Teilnahme von Fahrzeugen. Das System ist absichtlich ein wiederverwendbarer Fortschritts- und Expeditionsmechanismus.
