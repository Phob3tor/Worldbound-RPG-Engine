# Operationen und Agentennetzwerk

Die neuen Systeme sind optionale, deklarative RPG-Mechaniken. Sie beschreiben keine realen Verfahren zur Informationsbeschaffung, Überwachung, Täuschung oder Sabotage. Das LLM beeinflusst weder Werte noch Regeln oder Belohnungen. Vorhandene Module ohne diese Inhaltsdateien behalten ihr Verhalten.

## Modulaktivierung

Ergänze im Manifest `content.operations` mit dem Pfad zu `content/operations.json` und `mechanics` um `operations`. Für das Kontaktnetzwerk ergänze entsprechend `content.agent_network` und `mechanics.agent_network`. Die Benutzeroberfläche zeigt **Agent Operations**, **The Network** und **Classified Archive** nur bei aktivierten Merkmalen. Die taktischen Operationen nutzen die bereits vorhandenen Battle-Datensätze, Ressourcen- und Zielregeln.

### Operationen

```json
{
  "enabled": true,
  "locations": [{"id":"fictional_hotel","name":"A Fictional Hotel","description":"An imaginary setting."}],
  "operations": [{
    "id":"first_dossier", "name":"First Dossier", "description":"An abstract RPG challenge.",
    "mode":"classified", "scene":"fictional_hotel", "rank":1, "level":2, "size":2,
    "stages":[
      {"type":"briefing","name":"Briefing","description":"Review the game objectives.","scene":"fictional_hotel","choices":[{"id":"focus","name":"Gather game points","description":"Increase the fictional Intel score.","focus":"intel"}]},
      {"type":"tactical","name":"Assessment","description":"Resolve the authored encounter.","scene":"fictional_hotel","objectives":[{"id":"intel_goal","name":"Intel goal","kind":"intel_at_least","target":4}],"logic":"any","allow_defeat":true},
      {"type":"debriefing","name":"Evaluation","description":"Close the operation.","scene":"fictional_hotel"}
    ],
    "reward":{"promotion":25,"training":20}
  }]
}
```

Modi: `classified`, `counterintelligence`, `high_society`, `black_file`. Phasen: `briefing`, `preparation`, `exploration`, `social`, `analysis`, `tactical`, `negotiation`, `debriefing`. Ein Pfad enthält 2–8 Abschnitte und mindestens einen tatsächlichen taktischen oder Verhandlungsabschnitt. Die Optionen sind fest vorgegeben: `intel`, `influence`, `exposure` (Senkung des abstrakten Aufmerksamkeitswerts) oder `protection`. Geeignete Klassentags, passende Berufsgruppen und optionale `classes`/`professions` geben gemeinsam maximal +2 Punkte. Eine explizit gewählte passende freiwillige Loyalitätsentscheidung kann pro Team einen weiteren Punkt beitragen. Bei einer Vorbereitung können zusätzlich bis zu zwei endliche Netzwerkguthaben eingesetzt werden. Schutzkredite (maximal 6) werden in einem nachfolgenden taktischen Kampf einmalig in einen Startstatus umgesetzt. Intel und Influence bleiben bei höchstens 20; Exposure bei 0–100. Hohe Exposure kann den gegnerischen Level geringfügig (höchstens 2) anheben, ist kein automatischer Fehlschlag.

Taktische und diplomatische Abschnitte verwenden `combat_rules.operations`, die validierten `objectives` des Operationsinterpreters und dessen native Ressourcen, Verhandlungs- und Deckidentitätsmechanik. Ein `boss` kann eine bekannte Katalog-ID referenzieren. `rank`, `level`, `size`, `round_limit` können pro taktischer Phase innerhalb der regulären Modulgrenzen überschrieben werden. `unlock` referenziert optional einen zuvor vollständig gewonnenen Pfad; zyklische Freischaltungen werden abgelehnt. `contact` ist ein optionaler Gate-Wert `{ "id":"kontakt_id", "trust":2 }` für eine bekannte Netzwerkkontaktperson. Eigene Freitextregeln oder frei programmierbare Belohnungen sind nicht erlaubt.

Operationen laufen als gespeicherte Training-Battles mit einem autorisierten, serverseitig erzeugten Pfad-Marker. Siege, Phasenfortschritt und einmalige vollständig abgeschlossene Routenbelohnung werden ausschließlich beim Serverabschluss verbucht. Pro Route ist die erste vollständige Belohnung auf höchstens 500 PP und 500 TP begrenzt; spätere Wiederholungen zahlen keine erneuten Werte. Ein erster vollständiger erfolgreicher Einsatz erstellt zudem einen einzigen regulären, begrenzten Beziehungseintrag für beteiligte Agenten. Einzelne Phasen, Verlassen einer Operation und Wiederholungen erzeugen weder XP noch Beziehungs- oder gewöhnliche Bossbelohnungen. Kein Agent, Gegenstand oder Fortschritt wird durch Fehlschlag oder Abbruch gelöscht.

Ein laufender Pfad kann gespeichert und fortgesetzt werden. Phasenanfragen verwenden eine serverseitige Revisionsnummer gegen Doppelklicks. Wiederholte Startanfragen eines bereits laufenden Kampfes geben dessen bestehende ID zurück. Bei identischen Charakterzuständen, Seed und Modulversion bleiben die Begegnungen reproduzierbar; ein später aufgerüsteter Charakter wird beim nächsten Kampf neu aus dem eigenen Roster geladen.

### Kontaktnetzwerk

```json
{
  "enabled":true,"interval":3600,"bank_cap":20,"trust_cap":5,"contact_cooldown":21600,
  "departments":[{"id":"desk","name":"Information Desk","description":"Abstract game support.","resource":"intel","classes":["analyst"],"professions":["scientist"]}],
  "contacts":[{"id":"fictional_contact","name":"Original Fictional Contact","region":"fictional_hotel","specialty":"Game support","description":"Imaginary professional biography.","portrait_prompt":"Original fictional adult in period attire, no real person or franchise likeness.","offers":[{"id":"briefing","name":"Fictional briefing","trust":0,"resource":"influence"}]}],
  "loyalty_choices":[{"id":"autonomy","name":"Autonomy","description":"A voluntary narrative choice."}]
}
```

Die Department-IDs, Rollen, Professionen, Kontaktregionen, Angebotstypen und Portraitbeschreibungen werden beim Laden validiert. Eine Abteilung akzeptiert höchstens einen Agenten, ein Agent höchstens eine Abteilung. Pro abgeschlossenem Intervall erzeugt er 1 Kredit, bei passender Expertise höchstens 2. Die Ressourcenarten `intel`, `influence`, `support` sind endliche Vorbereitungsmarken. Der Speicher hat eine feste Obergrenze je Ressource, auch bei sehr langer Abwesenheit; bei vollem Speicher verstreicht die Zeit ohne Strafe. Herkunft und Geschlecht werden nicht als Eignung bewertet. Netzwerkaufgaben reservieren keine Figuren dauerhaft; externe Expeditions- und Auto-Farm-Sperren werden bei Zuweisung geprüft.

Kontakte sind ausschließlich modulautorisierte fiktionale Personen. Angebote werden mit Vertrauensstufen sichtbar, können bei verfügbaren eigenen Agenten nach einem konfigurierten Cooldown wiederholt werden und erhöhen Vertrauen und begrenztes Guthaben. Loyalitätsentscheidungen sind freiwillige erzählerische Vermerke mit optionalem Feld `focus`, das einer passenden abstrakten Phasenwahl einen einzelnen (teamweit begrenzten) Zusatzpunkt gewährt. Es gibt keine automatische Veränderung der eigentlichen Loyalität oder Verlustmechanik. Kontakte, Beziehungen, Agenten, Gegenstände und Operationen sind im durchsuchbaren Classified Archive sichtbar. Das existierende Relationship-System bleibt für manuell geschriebene und explizit generierte gemeinsame Geschichten erhalten.

### API und Speicher

- `GET /api/operation-paths` – verfügbare Pfade, Freischaltungen und persönlicher Fortschritt;
- `POST /api/operation-paths/{id}/start` – `{members:[...],control:"A"|"auto"}`;
- `POST /api/operation-paths/{id}/choose` – `{revision,choice,network:0..2}`;
- `POST /api/operation-paths/{id}/battle` – `{revision}`, liefert den normalen gespeicherten Kampf;
- `POST /api/operation-paths/{id}/abandon` – schließt den Pfad ohne Belohnung oder dauerhaften Verlust;
- `GET /api/network` – aktuelles Netzwerk und begrenzte Guthaben;
- `PUT /api/network/departments/{id}` – `{member:ownedId|null}`;
- `POST /api/network/contacts/{id}/brief` – `{member:ownedId,offer:authoredId}`;
- `PUT /api/network/loyalty/{character}` – `{choice:authoredId}`;
- `GET /api/network/character/{id}` – tatsächliche eigene Kontakt- und Aufgabenbindungen;
- `GET /api/network/archive` – persönliche Archivübersicht.

Die API verwendet die normale Profilanmeldung, X-UD-Profile-Prüfung bei Änderungen und die vorhandenen Mutationssperren. Daten werden im vorhandenen JSON-Profilfeld als `operation_paths_state` und `agent_network_state` gespeichert; keine zusätzliche DB-Tabelle erforderlich. Portable Export/Import verwendet dieselben Schema-Validatoren. Importierte aktive Kampfhandles werden wie bei den bisherigen Szenarien nicht reaktiviert; Fortschritt und Guthaben werden begrenzt zusammengeführt und der Zeitstempel wird nicht zurückgesetzt. Diese privaten Datensätze werden niemals als Generationseinstellungen in Job-/Planpayloads übernommen.
