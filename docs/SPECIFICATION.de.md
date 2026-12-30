Guten Tag, Darth Beepius.

Nach der erfolgreichen Entwicklung unserer bisherigen Anwendungen erhältst du einen weiteren komplexen Auftrag. Dieses Mal möchte ich ein eigenständiges, lokal betriebenes Spiel entwickeln lassen, welches klassische RPG-Mechaniken, prozedurale Charaktergenerierung, ein Sammelsystem, rundenbasierte Kämpfe und lokale generative KI miteinander verbindet.

# UNDERWORLD DYNASTY

## 1. Grundkonzept

Underworld Dynasty soll ein umfangreiches Singleplayer-Charakter-Sammel-RPG werden.

Das Spiel spielt in einer fiktiven modernen Unterwelt, in der unterschiedliche Gangsterfamilien, Syndikate, Söldnergruppen und weitere Organisationen miteinander konkurrieren.

Das Setting soll ausschließlich modern sein.

Es soll keine folgenden Inhalte geben:

- Magie
- Übernatürliche Fähigkeiten
- Fabelwesen
- Außerirdische Spezies
- Futuristische Waffen
- Science-Fiction-Technologien
- Superhelden

Sämtliche Charaktere sollen erwachsene Menschen mit individuellen Persönlichkeiten, Hintergründen, Erscheinungsbildern, Stärken und Schwächen sein.

Der besondere Aspekt des Spiels besteht darin, dass neue Charaktere prozedural und mithilfe meiner lokalen ComfyUI-Installation generiert werden.

Jeder Charakter soll ein individuelles Portrait, einen Namen, eine Biografie, unterschiedliche Attribute, einen Seltenheitsrang und eine individuelle Zusammenstellung von Fähigkeiten besitzen.

Das Spiel soll das Vergnügen eines Gacha-RPGs bieten, jedoch vollständig ohne Monetarisierung.

Es soll keine Mikrotransaktionen, künstliche Wartezeiten, kostenpflichtige Token oder verpflichtende tägliche Aufgaben geben.

Ich möchte jederzeit so viele Charaktere generieren können, wie ich möchte.

Entwickle ein eigenständiges Spiel mit einer individuellen visuellen Gestaltung und eigenen Spielmechaniken. Kopiere keine existierenden Spiele, Charaktere, Karten oder Benutzeroberflächen.

---

## 2. Technologie-Stack

Nutze wieder den bewährten Stack unserer bisherigen Projekte.

### Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Alembic
- Pydantic
- NumPy, sofern sinnvoll
- HTTPX für HTTP-Anfragen
- Geeignete WebSocket-Bibliothek für die Kommunikation mit ComfyUI
- Pillow für Bildverarbeitung und Vorschaubilder

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- Lucide Icons
- Recharts oder Apache ECharts für Statistiken
- Geeignete Bibliotheken für Drag-and-Drop und dezente Animationen

### Deployment

- Docker
- Docker Compose
- Persistente Volumes
- Konfigurierbare Ports
- Umgebungsvariablen
- Healthchecks
- Automatische Datenbankinitialisierung
- Automatische Datenbankmigrationen

Die Anwendung soll auf meinem Linux-Rechner oder alternativ auf meinem Mini-PC betrieben werden können.

Meine ComfyUI-Installation befindet sich gegebenenfalls auf einem anderen Rechner im Heimnetzwerk. Die Verbindung zu ComfyUI muss deshalb frei konfigurierbar sein.

Die Anwendung selbst soll keine GPU benötigen. Sämtliche KI-Inferenz erfolgt über meine bestehende ComfyUI-Installation.

---

## 3. Recherche und Vorbereitung der ComfyUI-Integration

Dieser Abschnitt ist besonders wichtig.

Ich möchte nicht selbst sämtliche erforderlichen Workflows erstellen müssen.

Recherchiere deshalb eigenständig nach geeigneten, öffentlich verfügbaren ComfyUI-Workflows und lies dich gründlich in die offizielle Dokumentation von ComfyUI ein.

Beschäftige dich insbesondere mit:

- Normalem ComfyUI-Workflow-JSON-Format
- ComfyUI-API-JSON-Format
- Node-Strukturen
- Node-Verknüpfungen
- Eingabeparametern
- Ausgabeparametern
- Workflow-Validierung
- HTTP-API
- WebSocket-API
- Modellverwaltung
- Ausführungswarteschlange
- Abruf generierter Bilder
- Abruf generierter Texte
- Fehlerbehandlung

Geeignete Ausgangspunkte für deine Recherche sind beispielsweise:

- https://docs.comfy.org/
- https://comfyanonymous.github.io/ComfyUI_examples/flux/
- https://github.com/city96/ComfyUI-GGUF
- https://github.com/JasonHoku/comfyui-llm-tools
- Offizielle ComfyUI-Repositories
- Offizielle Dokumentationen geeigneter Custom Nodes
- Öffentlich verfügbare und entsprechend lizenzierte Beispielworkflows

Verlasse dich nicht blind darauf, dass sämtliche genannten Projekte noch kompatibel oder gepflegt sind. Überprüfe ihren aktuellen Stand.

Suche nach passenden Workflows, analysiere deren JSON-Struktur und ändere diese JSON-Dateien eigenständig ab, sofern dies für unsere Anwendung erforderlich ist.

Bevorzuge einfache, zuverlässige Workflows mit möglichst wenigen Custom Nodes.

Dokumentiere sämtliche verwendeten Workflows, Modelle, erforderlichen Custom Nodes, Installationsschritte und Quellen.

Lade keine großen KI-Modelle in deiner Entwicklungsumgebung herunter, sofern dies nicht notwendig ist. Die eigentliche Inferenz werde ich auf meinem Rechner durchführen.

---

## 4. Austauschbare Workflow-Dateien

Ich möchte die Workflows später selbst in ComfyUI öffnen, testen, verändern und austauschen können.

Die Workflows dürfen deshalb keinesfalls ausschließlich als fest einprogrammierte Python-Dictionaries oder JavaScript-Objekte existieren.

Lege im Projektordner ein eigenes Workflow-Verzeichnis an, beispielsweise:

```text
Underworld-Dynasty/
├── backend/
├── frontend/
├── workflows/
│   ├── portrait/
│   │   ├── flux_schnell_fp8.ui.json
│   │   ├── flux_schnell_fp8.api.json
│   │   ├── flux_schnell_gguf.ui.json
│   │   └── flux_schnell_gguf.api.json
│   ├── biography/
│   │   ├── llm_gguf.ui.json
│   │   └── llm_gguf.api.json
│   ├── workflow_profiles.json
│   └── README.md
├── content/
├── data/
├── docker-compose.yml
└── README.md
```

Die dargestellte Struktur dient als Orientierung und kann bei Bedarf sinnvoll angepasst werden.

### Anforderungen

- Die Anwendung liest die API-Workflows tatsächlich aus diesen JSON-Dateien ein.
- Liefere nach Möglichkeit zusätzlich entsprechende Workflow-Dateien für den visuellen ComfyUI-Editor.
- API- und Editor-Format müssen klar voneinander unterschieden werden.
- Ich soll die Dateien direkt mit einem Texteditor verändern können.
- Ich soll die Dateien in ComfyUI testen und anschließend wieder exportieren können.
- Die Dateien sollen jederzeit durch andere kompatible Workflows ersetzbar sein.
- Änderungen sollen ohne erneutes Bauen des Docker-Images übernommen werden können.
- Das Workflow-Verzeichnis muss als Bind Mount in Docker eingebunden werden.
- Implementiere eine Funktion zum erneuten Einlesen der Workflow-Dateien.
- Interne Standardworkflows dürfen durch meine eigenen Workflows ersetzt werden.
- Updates der Anwendung dürfen benutzerdefinierte Workflows nicht überschreiben.

Vermeide fest im Programmcode hinterlegte Node-IDs und Modellnamen.

Implementiere stattdessen konfigurierbare Workflow-Profile, in denen festgelegt wird, welche Nodes und Eingabefelder für welche Funktion verwendet werden.

Beispielsweise:

- Portrait-Prompt
- Negativer Prompt, sofern unterstützt
- Seed
- Modellname
- Bildbreite
- Bildhöhe
- Sampling Steps
- Guidance
- LoRA
- LoRA-Stärke
- Bildausgabe
- LLM-Systemprompt
- LLM-Benutzerprompt
- LLM-Modell
- Temperatur
- Maximale Tokenanzahl
- Textausgabe

Ermögliche die Bearbeitung dieser Zuordnungen über die Einstellungen der Anwendung.

Beim Start eines Generierungsauftrags soll die Anwendung den ausgewählten Workflow einlesen, eine Kopie anfertigen, die erforderlichen Parameter einsetzen und diese Kopie an ComfyUI übermitteln.

Die ursprüngliche JSON-Datei soll hierbei unverändert bleiben.

---

## 5. FLUX-Workflow

Recherchiere und entwickle mindestens zwei geeignete Workflow-Varianten.

### Variante A – FP8

- FLUX.1 Schnell oder ein vergleichbares geeignetes FLUX-Modell
- FP8-Gewichte
- Möglichst speichereffiziente Textencoder
- Standardmäßige ComfyUI-Nodes, sofern möglich

### Variante B – GGUF

- Quantisiertes FLUX-Modell im GGUF-Format
- Unterstützung von ComfyUI-GGUF
- Beispielsweise Q4_K_M
- Optional quantisierter T5-Textencoder

Die Standardeinstellungen sollen ungefähr folgendermaßen aussehen:

| Einstellung | Standardwert |
|---|---|
| Bildbreite | 256 Pixel |
| Bildhöhe | 256 Pixel |
| Sampling Steps | 4 bei FLUX Schnell |
| Batch Size | 1 |
| Seed | Zufällig |
| Modell | Konfigurierbar |
| Ausgabeformat | PNG oder WebP |

Die Auflösung von 256 × 256 Pixeln ist ausdrücklich beabsichtigt.

Ich habe bereits mehrfach mit FLUX bei niedrigen Auflösungen gearbeitet, sogar bei 96 × 96 Pixeln, und bin mit den Ergebnissen zufrieden.

Es soll keine obligatorische Hochskalierung geben.

Sämtliche Generierungsparameter sollen über die Anwendung veränderbar sein.

Implementiere außerdem Unterstützung für optionale Style-LoRAs, damit ich sämtliche Charakterportraits mit einem einheitlichen, selbst gewählten Grafikstil generieren kann.

---

## 6. LLM-Workflow

Entwickle oder adaptiere einen zweiten ComfyUI-Workflow zur Generierung von Texten.

Dafür soll ein kleines, lokal ausgeführtes Sprachmodell verwendet werden.

Bevorzugte Konfiguration:

- Modellgröße ungefähr 7B
- GGUF-Quantisierung, bevorzugt Q4_K_M
- Instruct-Modell
- Beispielsweise Qwen2.5 7B Instruct oder ein geeignetes vergleichbares Modell
- Kurzer Kontext
- Keine unnötigen Thinking- oder Reasoning-Ausgaben
- Begrenzte Ausgabelänge

Bevorzuge eine Lösung, bei der das LLM zwischen mehreren Anfragen im Speicher verbleiben kann.

Falls sich ein dauerhaft laufender lokaler llama.cpp-Server in Kombination mit entsprechenden ComfyUI-Nodes als zuverlässiger erweist, darfst du diese Variante zusätzlich unterstützen. Die Textgenerierung soll weiterhin über den konfigurierten ComfyUI-Workflow ausgelöst werden können.

Meine RTX 4090 verfügt über 24 GB VRAM.

Mein Ziel ist es, nach Möglichkeit sowohl das quantisierte FLUX-Modell als auch das kleine LLM gleichzeitig im VRAM zu halten, um die Ladezeiten zwischen den Generierungen zu reduzieren.

Stelle das allerdings nicht als garantiert funktionierend dar. Der tatsächliche Speicherverbrauch muss auf meiner Hardware getestet werden.

### Aufgaben des Sprachmodells

Das LLM soll generieren:

- Vorname
- Nachname
- Spitzname oder Alias
- Kurze Charakterbeschreibung
- Persönlichkeitsbeschreibung
- Biografie
- Motivation
- Optionales persönliches Zitat
- Geeignete Hintergrund-Tags und Spezialisierungen

Das LLM soll keine endgültigen Schadenswerte, Lebenspunkte oder sonstigen numerischen Spielwerte bestimmen.

Die Textausgabe soll einem definierten JSON-Schema entsprechen.

Beispiel:

```json
{
  "first_name": "Sophie",
  "last_name": "Voss",
  "alias": "The Red Widow",
  "personality": "Analytical, reserved and fiercely loyal",
  "biography": "A former security technician...",
  "motivation": "Protecting her family",
  "quote": "Everyone has a weakness.",
  "specialization_tags": [
    "technology",
    "precision",
    "support"
  ]
}
```

Validiere sämtliche LLM-Antworten mit Pydantic oder einem vergleichbaren Verfahren.

Implementiere geeignete Wiederholungsversuche und eine Fehlerbehandlung für ungültige Antworten.

Stelle sicher, dass der verwendete Textworkflow tatsächlich eine maschinenlesbare Ausgabe über die ComfyUI-Schnittstelle bereitstellt. Ein Node, der den Text nur innerhalb des visuellen Editors darstellt, ist nicht zwangsläufig ausreichend.

Falls erforderlich, passe den Workflow entsprechend an oder entwickle einen kleinen Custom Output Node.

Behandle sämtliche LLM-Ausgaben als Daten und nicht als auszuführenden Code.

---

## 7. Kommunikation mit ComfyUI

Implementiere einen eigenen, sauber modularisierten ComfyUI-Client im Backend.

Unterstütze insbesondere:

- Überprüfung der Serververbindung
- Abruf verfügbarer Nodes
- Abruf verfügbarer Modelle
- Übermittlung von Workflows
- Verwaltung der Prompt-IDs
- Überwachung des Generierungsfortschritts
- Abruf des Ausführungsverlaufs
- Download generierter Bilder
- Empfang generierter Texte
- Behandlung von Node-Fehlern
- Verbindungsabbrüche
- Timeouts
- Wiederholungsversuche

Informiere dich über die vorhandenen Schnittstellen wie `/prompt`, `/history`, `/view`, `/ws`, `/object_info` und weitere geeignete API-Routen.

Implementiere eine Einstellungsseite mit folgenden Möglichkeiten:

- ComfyUI-Serveradresse
- Port
- Verbindung testen
- Verfügbare Modelle anzeigen
- Verfügbare Nodes anzeigen
- Portrait-Workflow auswählen
- Biografie-Workflow auswählen
- Workflow validieren
- Node-Zuordnungen konfigurieren
- Testbild generieren
- Testbiografie generieren
- Vollständige Charaktergenerierung testen
- Workflow-Dateien erneut einlesen

Beim Testen einer Verbindung soll verständlich angezeigt werden, welche Modelle, Nodes oder Parameter fehlen.

Die Kommunikation soll vom FastAPI-Backend ausgehen, sodass der Browser nicht direkt mit ComfyUI kommunizieren muss.

Dokumentiere die Netzwerkverbindung zwischen einem Docker-Container und einer auf demselben oder einem anderen Rechner laufenden ComfyUI-Instanz.

Veröffentliche ComfyUI nicht unnötig im Internet.

---

## 8. Mock-Modus und Entwicklungsumgebung

Mir ist bewusst, dass du in deiner Entwicklungsumgebung vermutlich keine vollständige ComfyUI-Installation mit FLUX und einem lokalen LLM betreiben kannst.

Entwickle daher zwei Betriebsmodi.

### Mock-Modus

- Simulierte ComfyUI-API
- Beispielportraits
- Prozedural generierte Beispielbiografien
- Simulierter Generierungsfortschritt
- Simulierte Wartezeiten
- Simulierte Erfolgs- und Fehlerantworten
- Tests der vollständigen Charaktergenerierung

### Live-Modus

- Tatsächliche Kommunikation mit meiner ComfyUI-Installation
- Ausführung der JSON-Workflows
- Empfang und Speicherung der Resultate

Implementiere nach Möglichkeit einen eigenständigen Mock-ComfyUI-Server, der das relevante Verhalten der echten Schnittstelle nachbildet.

Dadurch kannst du auch die tatsächliche HTTP- und WebSocket-Integration testen, statt lediglich einzelne Funktionen zu ersetzen.

Die Anwendung muss auch ohne laufendes ComfyUI startbar und mit bereits vorhandenen Charakteren spielbar sein.

Wichtig: Kennzeichne den Mock-Modus eindeutig. Behaupte nicht, die tatsächliche FLUX- oder LLM-Generierung erfolgreich getestet zu haben, wenn lediglich Mock-Tests durchgeführt wurden.

---

## 9. Prozedurale Charaktergenerierung

Entwickle einen mehrstufigen Charaktergenerator.

### Schritt 1 – Charaktergrundlage

Python generiert zunächst über ein konfigurierbares Zufallssystem:

- Geschlecht
- Alter
- Herkunft
- Rang
- Charakterarchetyp
- Aussehen
- Grundlegende Persönlichkeitsmerkmale
- Hintergrund-Tags
- Individuelle Wachstumsparameter
- Affinitäten und Resistenzen

### Schritt 2 – Portrait

Aus den körperlichen Merkmalen, Kleidung und weiteren visuellen Informationen wird ein Bildprompt erstellt.

Dieser wird an den FLUX-Workflow übermittelt.

### Schritt 3 – Identität und Biografie

Dieselben Charakterinformationen werden zusammen mit dem Archetyp an den LLM-Workflow übermittelt.

Das Modell generiert eine dazu passende Identität und Hintergrundgeschichte.

### Schritt 4 – Spielmechaniken

Eine Python-basierte RPG-Engine generiert:

- Attribute
- Lebenspunkte
- Angriffskraft
- Verteidigung
- Initiative
- Kritische Trefferchance
- Resistenzen
- Schwächen
- Aktive Fähigkeiten
- Passive Fähigkeiten
- Charakterwachstum

Die Auswahl der Fähigkeiten soll teilweise zufällig und teilweise nach Charakterarchetyp, Attributen, Hintergrund-Tags, Beschreibung und Spezialisierung erfolgen.

### Schritt 5 – Speicherung

Der vollständige Charakter wird einschließlich Portrait und Metadaten dauerhaft in der Datenbank gespeichert.

Speichere außerdem:

- Zufallsseed
- Bildprompt
- LLM-Prompt
- Modellnamen
- Workflow-Profil
- Verwendete Generierungsparameter
- Workflow-Version oder Hash
- Generierungsdatum

Die reproduzierbaren Spielwerte sollen bei identischen Voraussetzungen und Seeds identisch ausfallen. Bei der KI-Inferenz muss nicht unter allen Hardware- und Softwarebedingungen absolute Reproduzierbarkeit garantiert werden.

---

## 10. Umfangreiche visuelle Charaktervielfalt

Der Charaktergenerator soll über eine große Anzahl kombinierbarer Merkmale verfügen.

### Körperliche Eigenschaften

- Geschlecht
- Alter, ausschließlich Erwachsene
- Körpergröße
- Körperbau
- Hautfarbe
- Gesichtsform
- Augenform
- Augenfarbe
- Haarfarbe
- Haarstruktur
- Haarlänge
- Frisur
- Augenbrauen
- Gesichtsbehaarung
- Sommersprossen
- Narben
- Tätowierungen
- Piercings

### Frisuren

Berücksichtige eine umfangreiche Auswahl.

Beispielsweise:

- Undercut
- Sidecut
- Buzz Cut
- Pixie Cut
- Bob
- Mittelscheitel
- Seitenscheitel
- Dreadlocks
- Cornrows
- Locken
- Pferdeschwanz
- Glatze
- Langes glattes Haar
- Unordentliches Kurzhaar

Frisuren, Haarfarben und Kleidungsstücke sollen nicht unnötig auf ein bestimmtes Geschlecht beschränkt sein.

### Kleidung

- Lederjacken
- Jeansjacken
- Hemden
- Anzüge
- Hoodies
- T-Shirts
- Tanktops
- Mäntel
- Westen
- Sportkleidung
- Streetwear
- Moderne taktische Kleidung
- Elegante Abendkleidung

### Accessoires

- Sonnenbrillen
- Brillen
- Halsketten
- Ohrringe
- Gesichtspiercings
- Handschuhe
- Mützen
- Hüte

Erstelle umfangreiche, gewichtete Attributlisten als separate JSON-Dateien.

Ich möchte diese Listen später selbstständig verändern, erweitern und gewichten können.

Implementiere sinnvolle Kombinationsregeln, ohne die individuelle Vielfalt unnötig einzuschränken.

Herkunft, Geschlecht und andere persönliche Merkmale dürfen nicht pauschal über die Stärke, Intelligenz oder Kampffähigkeit eines Charakters entscheiden.

---

## 11. Seltenheits- und Rangsystem

Implementiere sechs unterschiedliche Seltenheitsstufen.

| Rang | Bezeichnung | Wahrscheinlichkeit | Maximallevel |
|---|---|---:|---:|
| 1 Stern | Common | 45 % | 20 |
| 2 Sterne | Uncommon | 28 % | 35 |
| 3 Sterne | Rare | 15 % | 50 |
| 4 Sterne | Epic | 8 % | 75 |
| 5 Sterne | Legendary | 3,5 % | 100 |
| 6 Sterne | Mythic | 0,5 % | 150 |

Diese Werte sind anfängliche Balancing-Vorschläge.

Die Wahrscheinlichkeiten müssen frei konfigurierbar sein und stets korrekt auf 100 % normiert werden.

Höhere Ränge sollen sich unter anderem auswirken auf:

- Maximales Charakterlevel
- Grundlegendes Attributbudget
- Attributwachstum
- Verfügbare Fähigkeitsslots
- Zugang zu zusätzlichen Entwicklungsmöglichkeiten
- Maximale Fähigkeitsstufen

Die Seltenheit eines Charakters darf nicht zwangsläufig über dessen Nützlichkeit entscheiden.

Ein Charakter mit niedrigerem Rang kann durch gute Fähigkeiten, Resistenzen und Teamsynergien wertvoll sein.

---

## 12. Ascension-System – Beförderung von Charakteren

Ich möchte Charaktere mit niedrigem anfänglichem Rang bis zum höchsten Rang entwickeln können.

Da jeder Charakter individuell generiert wird, soll hierfür kein Duplikat desselben Charakters benötigt werden.

Entwickle ein Beförderungssystem namens Ascension oder Promotion.

### Voraussetzungen

Ein Charakter kann aufsteigen, wenn:

- Er seine aktuelle Maximalstufe erreicht hat.
- Ausreichend Beförderungspunkte vorhanden sind.
- Die Beförderung vom Spieler bestätigt wird.

### Beförderungspunkte

Implementiere eine Spielressource namens Promotion Points.

Diese soll hauptsächlich durch folgende Aktivitäten erhältlich sein:

- Erfolgreiche Kämpfe
- Kampagnenmissionen
- Herausforderungen
- Charaktermeilensteine
- Optionales Ausscheidenlassen nicht mehr benötigter Charaktere

Die Punkte sind ausschließlich eine interne Spielressource und können nicht mit echtem Geld gekauft werden.

### Anfängliche Beförderungskosten

| Beförderung | Kosten | Neue Maximalstufe |
|---|---:|---:|
| 1 → 2 Sterne | 25 Punkte | 35 |
| 2 → 3 Sterne | 50 Punkte | 50 |
| 3 → 4 Sterne | 100 Punkte | 75 |
| 4 → 5 Sterne | 200 Punkte | 100 |
| 5 → 6 Sterne | 400 Punkte | 150 |

Diese Kosten sollen konfigurierbar und nach tatsächlichen Spieltests anpassbar sein.

### Auswirkungen

Bei einer Beförderung:

- Behält der Charakter seine Identität.
- Bleibt das Portrait erhalten.
- Bleibt das bisherige Level erhalten.
- Wird die neue Maximalstufe freigeschaltet.
- Wird das Attributbudget angepasst.
- Werden gegebenenfalls zusätzliche Fähigkeitsslots freigeschaltet.
- Wird der Beförderungsvorgang in der Charakterhistorie gespeichert.

Berechne die Spielwerte so, dass Beförderungen nicht zum Verlust bisheriger Stärke führen.

Ein vollständig beförderter 6-Sterne-Charakter soll grundsätzlich mit einem ursprünglich als 6-Sterne-Charakter gezogenen Charakter vergleichbar sein.

Der ursprüngliche Rang soll dauerhaft in den Charakterinformationen gespeichert bleiben.

Beispiel:

**Sophie Voss – Rang 6**

- Ursprünglicher Rang: 1
- Beförderungen: 5
- Level: 127
- Absolvierte Kämpfe: 189

Ich möchte dadurch eine persönliche Bindung zu meinen Charakteren entwickeln können.

Zusätzlich soll es einen optionalen Sandbox-Modus geben, in dem Beförderungskosten reduziert oder deaktiviert werden können.

Es soll ausdrücklich nicht notwendig sein, über Monate hinweg auf eine bestimmte Ressource zu warten.

---

## 13. Charakterarchetypen und Klassen

Implementiere zunächst mindestens zwölf unterschiedliche Archetypen.

Beispiele:

1. Brawler – Nahkampfspezialist
2. Enforcer – Robuster offensiver Charakter
3. Bodyguard – Defensiver Beschützer
4. Marksman – Präzisionsspezialist
5. Infiltrator – Beweglicher Einzelzielspezialist
6. Saboteur – Kontrolle und Technologieschaden
7. Hacker – Technische Unterstützung und Debuffs
8. Technician – Ausrüstung und Teamunterstützung
9. Medic – Heilung und Stabilisierung
10. Strategist – Buffs und Initiative
11. Negotiator – Moral und psychologische Effekte
12. Mastermind – Vielseitige Teamführung

Die Klassen sollen ungefähre Tendenzen definieren, keine starren, vollkommen identischen Charaktermodelle.

Zwei Brawler können beispielsweise sehr unterschiedliche Grundwerte und Fähigkeiten besitzen.

Ermögliche die Erstellung und Bearbeitung eigener Klassen.

Klassen sollen über folgende Eigenschaften verfügen können:

- Name
- Beschreibung
- Icon
- Bevorzugte Attribute
- Gewichtete Fähigkeitengruppen
- Grundlegende Kampfrolle
- Wachstumsparameter

---

## 14. Attribute und Charakterwachstum

Implementiere ein umfangreiches Attributsystem.

### Primäre Attribute

- Strength
- Vitality
- Agility
- Dexterity
- Intelligence
- Perception
- Charisma
- Endurance
- Willpower

### Abgeleitete Kampfwerte

- Hit Points
- Attack Power
- Defense
- Initiative
- Accuracy
- Evasion
- Critical Chance
- Critical Damage
- Resistance
- Status Effect Accuracy
- Status Effect Resistance

Charakterwerte sollen durch nachvollziehbare Formeln aus verschiedenen Komponenten berechnet werden.

Berücksichtige:

- Grundwerte
- Klasse
- Rang
- Level
- Individuelles Attributwachstum
- Training
- Ausrüstung
- Passive Fähigkeiten
- Temporäre Kampfeffekte

Implementiere ein System zur Vergabe von Erfahrungspunkten.

Charaktere sollen durch Kämpfe an Erfahrung gewinnen und aufsteigen können.

Zusätzlich wünsche ich mir:

- Trainingsmöglichkeiten
- Optionale Attributpunkte
- Trainingsgegenstände oder Trainingspunkte
- Vorschau der Werte beim nächsten Level
- Vorschau der Werte bei einer Beförderung
- Historische Entwicklung der Charakterwerte

Vermeide unkontrolliertes exponentielles Wachstum und mathematische Instabilitäten.

---

## 15. Bibliothek aus mindestens 200 Fähigkeiten

Ich wünsche mir eine umfangreiche Sammlung aus mindestens 200 vorgefertigten, tatsächlich implementierten Fähigkeiten.

Diese sollen nicht lediglich unterschiedliche Namen für dieselbe Mechanik darstellen.

Die anfängliche Verteilung könnte folgendermaßen aussehen:

| Kategorie | Anzahl |
|---|---:|
| Direktschaden | 40 |
| Flächenschaden | 20 |
| Schaden über Zeit | 25 |
| Kontrolleffekte | 30 |
| Buffs | 20 |
| Debuffs | 20 |
| Heilung und Schutz | 20 |
| Passive Fähigkeiten | 25 |
| Gesamt | 200 |

### Beispiele für Fähigkeiten

- Precision Shot
- Bleeding Cut
- Adrenaline Rush
- Counterstrike
- Second Wind
- Smoke Screen
- Iron Will
- Emergency Treatment
- Suppressive Fire
- Last Stand
- System Override
- Defensive Formation
- Reinforced Guard
- Exposed
- Concussion
- Tactical Retreat
- Focused Attack
- Countermeasures

Sämtliche Fähigkeiten müssen zum modernen Setting passen.

Die Namen und Effekte sollen fiktive abstrakte Spielmechaniken beschreiben, keine realen Anleitungen für Gewalt oder kriminelle Handlungen.

### Eigenschaften einer Fähigkeit

- Eindeutige ID
- Name
- Beschreibung
- Icon
- Kategorie
- Schadenstyp
- Seltenheitsstufe
- Aktionspunktkosten
- Abklingzeit
- Grundschaden
- Attributskalierung
- Trefferwahrscheinlichkeit
- Kritische Trefferfähigkeit
- Wirkungsdauer
- Zieltyp
- Effektchance
- Klassenvoraussetzungen
- Mindestlevel
- Maximale Fähigkeitsstufe
- Gewichtung bei der Charaktergenerierung

Unterstütze Fähigkeiten mit mehreren miteinander kombinierten Effekten.

Beispielsweise:

- Direktschaden und anschließende Blutung
- Schaden und reduzierte Verteidigung
- Heilung und Entfernung eines negativen Effekts
- Flächenschaden mit einer geringen Betäubungschance
- Schutz eines schwächeren Verbündeten
- Verbesserte Initiative für das gesamte Team
- Passiver Bonus gegen einen bestimmten Schadenstyp

Speichere die Fähigkeiten als datengetriebene Definitionen in einer separaten Content-Struktur.

Das Hinzufügen neuer Fähigkeiten soll möglichst keine Änderung des eigentlichen Kampfcodes erfordern.

---

## 16. Statuseffekte

Implementiere ein umfangreiches System für positive und negative Statuseffekte.

### Negative Effekte

- Bleeding
- Burning
- Poisoned
- Stunned
- Silenced
- Disarmed
- Weakened
- Exposed
- Exhausted
- Slowed
- Intimidated
- Suppressed
- Reduced Accuracy
- Reduced Defense
- Healing Reduction

### Positive Effekte

- Regeneration
- Increased Attack
- Increased Defense
- Increased Accuracy
- Increased Evasion
- Increased Initiative
- Critical Chance Bonus
- Resistance Bonus
- Protected
- Focused
- Inspired
- Shielded
- Counterattack
- Temporary Immunity

Jeder Statuseffekt soll unter anderem folgende Eigenschaften besitzen:

- Dauer in Runden
- Stärke
- Stapelbarkeit
- Maximale Anzahl an Stapeln
- Immunitäten
- Resistenzmöglichkeiten
- Auslösender Charakter
- Zeitpunkt der Auswirkung
- Möglichkeit der Entfernung

Definiere eindeutig, wann Effekte ausgelöst, reduziert oder entfernt werden.

Verhindere Endlosschleifen, beispielsweise bei sich gegenseitig auslösenden passiven Fähigkeiten oder Konterattacken.

Berücksichtige Schutzmechanismen gegen dauerhaftes Stunlocking, sofern dies für das Balancing notwendig ist.

---

## 17. Schadenstypen, Stärken und Schwächen

Implementiere unterschiedliche Schadenstypen.

Beispielsweise:

- Melee
- Ballistic
- Fire
- Explosive
- Chemical
- Technology
- Psychological

Charaktere sollen individuelle Affinitäten besitzen.

Beispiel:

**Clark Bennett**

- Hohe Resistenz gegen Nahkampfschaden
- Normale Resistenz gegen ballistischen Schaden
- Schwäche gegenüber Feuerschaden

**Sophie Voss**

- Hohe Resistenz gegen Technologieschaden
- Gute Statusresistenz
- Schwäche gegenüber Nahkampfschaden

Die Resistenzwerte sollen nachvollziehbar angezeigt werden.

Stärken und Schwächen sollen nicht ausschließlich auf Klassenebene definiert sein, sondern auch auf individueller Charakterebene variieren können.

Stelle über Tests sicher, dass Resistenzberechnungen nicht unbeabsichtigt zu negativen Schadenswerten, unendlicher Heilung oder unbesiegbaren Charakteren führen.

---

## 18. Individuelle Fähigkeitszuweisung

Jeder Charakter soll eine Auswahl aktiver und passiver Fähigkeiten erhalten.

Als anfängliche Orientierung:

- 1–2 aktive Fähigkeiten bei niedrigen Rängen
- Zusätzliche Fähigkeitsslots durch Levelaufstiege
- Bis zu vier aktive Fähigkeiten bei vollständig entwickelten Charakteren
- Bis zu zwei oder drei passive Fähigkeiten

Die Zuordnung soll mehrere Faktoren berücksichtigen:

- Charakterklasse
- Hauptattribute
- Rang
- Hintergrundgeschichte
- Spezialisierungs-Tags
- Persönlichkeit
- Zufall

Ein technisch orientierter Charakter soll beispielsweise mit höherer Wahrscheinlichkeit technische Fähigkeiten erhalten, jedoch nicht zwangsläufig ausschließlich solche Fähigkeiten besitzen.

Verwende gewichtete Zufallsentscheidungen und kontrollierte Tags.

Das LLM darf passende Spezialisierungs-Tags vorschlagen, während die RPG-Engine die eigentliche Auswahl aus der bestehenden Fähigkeitenbibliothek trifft.

Ermögliche das Erlernen zusätzlicher Fähigkeiten sowie das Auswählen eines aktiven Loadouts.

Sämtliche Fähigkeitenslots und Aufwertungen sollen in der Charakterdetailansicht verfügbar sein.

---

## 19. Token- und Rekrutierungssystem

Implementiere ein kostenloses Rekrutierungssystem.

Unterstütze verschiedene Token-Typen:

- Standard Token
- Elite Token
- Guaranteed Rare Token
- Guaranteed Epic Token
- Guaranteed Legendary Token
- Guaranteed Mythic Token
- Male Character Token
- Female Character Token
- Class Selection Token
- Custom Character Token

Sämtliche Token sollen unbegrenzt zur Verfügung stehen oder kostenlos und jederzeit erzeugt werden können.

### Rekrutierungsmodi

- Einzelne Charaktergenerierung
- 5 Charaktere
- 10 Charaktere
- 25 Charaktere
- 50 Charaktere
- Frei definierbare Anzahl

Implementiere eine Warteschlange für Generierungsaufträge.

Der Benutzer soll sehen können:

- Anzahl ausstehender Charaktere
- Aktueller Generierungsstatus
- Portrait-Generierung
- Biografie-Generierung
- Fertiggestellte Charaktere
- Fehlgeschlagene Charaktere
- Bisherige Generierungsdauer
- Durchschnittliche Generierungszeit

Die Generierung soll im Backend weiterlaufen können, während ich andere Bereiche der Anwendung verwende.

Auch nach einem Neuladen des Browsers soll der Fortschritt korrekt angezeigt werden.

Bei einem Fehler im LLM-Workflow soll ein bereits erfolgreich generiertes Bild erhalten bleiben.

Verhindere durch eindeutige Auftrags-IDs, dass Wiederholungsversuche unbeabsichtigt doppelte Charaktere erzeugen.

### Charakterenthüllung

Implementiere eine optisch ansprechende, überspringbare Charakterenthüllung.

- Farbliche Kennzeichnung des Rangs
- Portrait
- Name
- Klasse
- Sternanzahl
- Grundwerte
- Besondere Fähigkeiten

Die Animation soll die Generierung nicht künstlich verlängern.

Ich möchte sämtliche Enthüllungen auch vollständig überspringen können.

---

## 20. Roster und Charakterverwaltung

Der Roster ist das Zentrum der Anwendung.

Ich möchte theoretisch hunderte oder tausende Charaktere verwalten können.

### Ansichten

- Kartenansicht
- Kompakte Grid-Ansicht
- Listenansicht
- Tabellenansicht
- Favoritenansicht

### Filter

- Name
- Rang
- Ursprünglicher Rang
- Level
- Klasse
- Geschlecht
- Alter
- Herkunft
- Kampfkraft
- Schadenstyp
- Resistenzen
- Fähigkeiten
- Fraktion
- Generierungsdatum
- Favoriten

### Funktionen

- Charaktere betrachten
- Charaktere umbenennen
- Charaktere bearbeiten
- Portraits austauschen
- Portraits neu generieren
- Biografien neu generieren
- Charaktere favorisieren
- Charaktere sperren
- Charaktere archivieren
- Charaktere verkaufen oder entlassen
- Mehrere Charaktere auswählen
- Mehrere Charaktere gleichzeitig archivieren oder entlassen
- Charaktere vergleichen
- Charaktere exportieren und importieren

Favorisierte oder gesperrte Charaktere sollen vor versehentlichem Löschen geschützt werden können.

Beim Verkauf eines Charakters sollen gegebenenfalls interne Trainings- oder Beförderungspunkte gutgeschrieben werden.

Für irreversible Löschungen muss eine Bestätigung erforderlich sein.

Implementiere außerdem einen Papierkorb oder eine Wiederherstellungsfunktion für versehentlich entfernte Charaktere.

---

## 21. Charakterdetailansicht

Jeder Charakter soll eine umfangreiche Detailseite besitzen.

### Allgemeine Informationen

- Portrait
- Name
- Alias
- Rang
- Ursprünglicher Rang
- Klasse
- Level
- Erfahrungspunkte
- Alter
- Herkunft
- Biografie
- Persönlichkeit
- Motivation
- Persönliches Zitat
- Zugehörige Fraktion

### Kampfwerte

- Primäre Attribute
- Abgeleitete Kampfwerte
- Resistenzen und Schwächen
- Aktive Fähigkeiten
- Passive Fähigkeiten
- Ausrüstung
- Kampfkraft

### Statistik

- Absolvierte Kämpfe
- Gewonnene Kämpfe
- Verlorene Kämpfe
- Ausgeteilter Schaden
- Erlittener Schaden
- Geheilte Lebenspunkte
- Ausgeschaltete Gegner
- Kritische Treffer
- Häufig verwendete Fähigkeiten
- Erfahrungspunkte
- Beförderungshistorie

Erstelle eine visuell hochwertige Charakterseite, die einem modernen RPG-Charaktermenü ähnelt, ohne eine existierende Benutzeroberfläche zu kopieren.

Nutze beispielsweise Balkendiagramme, Radar-Diagramme, Tooltips und übersichtliche Fähigkeitspanels.

---

## 22. Manueller Charaktereditor

Neben der prozeduralen Generierung möchte ich Charaktere vollständig selbst erstellen können.

Implementiere daher einen umfangreichen Charaktereditor.

Alle relevanten Informationen sollen manuell bearbeitbar sein:

- Name
- Geschlecht
- Alter
- Erscheinungsbild
- Biografie
- Rang
- Level
- Klasse
- Attribute
- Resistenzen
- Schwächen
- Aktive Fähigkeiten
- Passive Fähigkeiten
- Ausrüstung
- Fraktion

Ich möchte:

- Eigene Portraits hochladen können.
- Nur das Portrait durch ComfyUI generieren lassen können.
- Nur den Namen und die Biografie generieren lassen können.
- Bestimmte Merkmale festlegen und den Rest zufällig generieren lassen können.
- Einen vollständigen Charakter aus einer Vorlage erstellen können.

Beispielsweise möchte ich eine rothaarige Frau mit Undercut, grünen Augen, Lederjacke und der Klasse Saboteur definieren können. Sämtliche übrigen Eigenschaften können anschließend automatisch generiert werden.

---

## 23. Ausrüstung und Inventar

Implementiere ein erweiterbares RPG-Ausrüstungssystem.

Mögliche Slots:

- Hauptwaffe
- Nebenwaffe
- Oberkörper
- Kopfbedeckung
- Schutzkleidung
- Zubehör
- Technisches Hilfsmittel

Ausrüstungsgegenstände sollen folgende Eigenschaften besitzen können:

- Name
- Beschreibung
- Bild
- Seltenheit
- Mindestlevel
- Attributsboni
- Resistenzen
- Passive Effekte
- Klassenvoraussetzungen

Ausrüstung dient ausschließlich den abstrakten Spielmechaniken.

Gegenstände sollen keine realen technischen Anleitungen enthalten.

Implementiere ein Inventar mit Suchfunktion, Filtermöglichkeiten und einer Gegenstandsvergleichsansicht.

Ermögliche eigene Gegenstände und benutzerdefinierte Ausrüstung.

---

## 24. Rundenbasierter Kampfsimulator

Entwickle eine eigenständige, serverseitige Combat Engine.

Unterstütze Kämpfe mit:

- 1 gegen 1
- 2 gegen 2
- 3 gegen 3
- 4 gegen 4
- 5 gegen 5
- Optional ungleich großen Teams

### Kampfablauf

Die Reihenfolge aktiver Charaktere soll beispielsweise anhand ihrer Initiative und temporärer Effekte ermittelt werden.

Während eines Zuges kann ein Charakter:

- Einen Basisangriff durchführen
- Eine aktive Fähigkeit einsetzen
- Einen Verbündeten unterstützen
- Eine defensive Aktion ausführen
- Einen Zug aussetzen

Implementiere:

- Aktionspunkte
- Abklingzeiten
- Initiative
- Schadensberechnung
- Kritische Treffer
- Ausweichen
- Verteidigung
- Resistenzen
- Flächenschaden
- Schaden über Zeit
- Heilung
- Schutzschilde
- Statuseffekte
- Passive Effekte
- Konterangriffe
- Wiederbelebung oder Stabilisierung innerhalb der abstrakten Kampfregeln
- Niederlage und Sieg

Die Kampfmechaniken müssen eindeutig definiert und reproduzierbar sein.

### Zielauswahl

Fähigkeiten können verschiedene Zieltypen besitzen:

- Selbst
- Einzelner Verbündeter
- Mehrere Verbündete
- Gesamtes eigenes Team
- Einzelner Gegner
- Mehrere zufällige Gegner
- Gesamtes gegnerisches Team

Zeige vor der Verwendung einer Fähigkeit ihren erwarteten Schadens- oder Heilungsbereich, sofern dies sinnvoll berechnet werden kann.

### Kampfergebnis

Nach jedem Kampf sollen unter anderem folgende Informationen dargestellt werden:

- Gewinner
- Anzahl der Runden
- Kampfdauer
- Schaden pro Charakter
- Heilung pro Charakter
- Verwendete Fähigkeiten
- Erzielte kritische Treffer
- Verursachte Statuseffekte
- Ausgeschaltete Gegner
- Erhaltene Erfahrung
- Erhaltene Belohnungen

---

## 25. Visuelle Kampfdarstellung

Die Kämpfe sollen nicht lediglich in Form einer Texttabelle stattfinden.

Ich wünsche mir eine richtige spielerische Kampfübersicht.

### Bestandteile

- Portraits beider Teams
- Lebenspunktebalken
- Aktionspunkte
- Charakterlevel
- Seltenheitsrahmen
- Turn Order
- Fähigkeitssymbole
- Abklingzeit-Anzeigen
- Statuseffekt-Symbole
- Gegnerauswahl
- Tooltips
- Kampfprotokoll

Implementiere dezente visuelle Effekte:

- Schadenszahlen
- Heilungszahlen
- Kritische Treffer
- Bildschirm- oder Kartenbewegungen
- Markierung aktiver Charaktere
- Hervorhebung ausgewählter Ziele
- Animationen für Buffs und Debuffs
- Visuelle Darstellung ausgeschalteter Charaktere

Aufwendige 3D-Modelle oder vollständige Kampfanimationen sind nicht erforderlich.

Die Darstellung soll sich an einem hochwertigen portraitbasierten, rundenbasierten RPG orientieren.

Verwende verschiedene moderne, fiktive Schauplätze als Kampfhintergründe.

Beispielsweise:

- Lagerhalle
- Tiefgarage
- Nachtclub
- Verlassene Fabrik
- Bürogebäude
- Hinterhof
- Penthouse
- Hafengelände

Ermögliche auch hier das Hochladen eigener Bilder.

---

## 26. Gegner-KI und automatische Kämpfe

Implementiere eine lokale, regelbasierte Kampf-KI.

Für die Gegner-KI darf kein LLM erforderlich sein.

Die KI soll beispielsweise berücksichtigen:

- Verfügbare Aktionspunkte
- Verfügbare Fähigkeiten
- Lebenspunkte
- Schwächen gegnerischer Charaktere
- Resistenzwerte
- Aktive Statuseffekte
- Heilungsbedarf eigener Charaktere
- Mögliche Teamsynergien
- Abklingzeiten

Unterstütze unterschiedliche Schwierigkeitsgrade.

- Easy
- Normal
- Hard
- Expert

Die Schwierigkeitsgrade sollen vorzugsweise die Qualität der Entscheidungen und nachvollziehbare Szenarioparameter verändern, statt der KI beliebige versteckte Vorteile zu geben.

Implementiere außerdem automatische Kämpfe für beide Seiten.

Ich möchte meinen eigenen Charakteren auch einfach dabei zusehen können, wie sie gegeneinander kämpfen.

Unterstütze veränderbare Kampfgeschwindigkeiten, Pause, Einzelschritte und eine sofortige Simulation ohne Animationen.

Setze eine sinnvolle maximale Rundenanzahl, damit Kämpfe nicht unendlich weiterlaufen.

---

## 27. Teams und Formationen

Ich möchte eigene Teams erstellen und dauerhaft speichern können.

- Teamname
- Teambild
- Beschreibung
- Bis zu fünf Charaktere
- Startformation
- Bevorzugte Kampfstrategie
- Team-Kampfkraft

Unterstütze unterschiedliche Positionen oder Reihen, sofern dies sinnvoll zu den Kampfmechaniken passt.

Beispielsweise:

- Frontline
- Midline
- Backline

Positionen sollen nachvollziehbare spielmechanische Auswirkungen haben können.

### Teamsynergien

Beispiele:

- Tank und Heiler
- Buffs für kritische Treffer und Charaktere mit hoher kritischer Trefferchance
- Charaktere, die gegnerische Resistenzen reduzieren
- Schadenausteiler, die dieselbe Schwäche ausnutzen
- Charaktere mit gegenseitig ergänzenden passiven Fähigkeiten

Implementiere eine Teamvergleichsansicht.

Ich möchte verschiedene Teams zusammenstellen, speichern und später schnell in Kämpfen einsetzen können.

---

## 28. Spielmodi

### Kampagnenmodus

Erstelle eine fiktive moderne Unterwelt mit verschiedenen Gegnerfraktionen und vorgefertigten Gegnerteams.

Die Kampagne soll in Kapitel unterteilt sein.

Mögliche Kapitelfraktionen:

- The Black Roses
- Iron District
- The Hollow Kings
- Crimson Syndicate
- Neon Cartel

Entwickle eigene Namen, Identitäten und Hintergrundgeschichten.

Jedes Kapitel soll mehrere rundenbasierte Kämpfe mit ansteigender Herausforderung enthalten.

Die Kampagne benötigt zunächst keine aufwendigen Zwischensequenzen. Kurze Storytexte und visuelle Kapitelübersichten reichen aus.

### Arena

- Kämpfe gegen vorgefertigte Teams
- Einstellbare Gegnerstärke
- Unterschiedliche Teamgrößen
- Zufällig zusammengestellte Gegner

### Roster Battle

Ich stelle zwei Teams ausschließlich aus meinen eigenen gesammelten Charakteren zusammen.

Ich kann:

- Team A selbst steuern.
- Team B selbst steuern.
- Beide Teams durch die KI steuern lassen.

### Sandbox

Vollständig frei konfigurierbare Kämpfe.

- Eigene Charaktere
- Eigene Gegner
- Individuelle Startwerte
- Individuelle Statuseffekte
- Unterschiedliche Kampfregeln
- Unbegrenzte Wiederholungen

Sandbox-Kämpfe sollen standardmäßig keine regulären Fortschrittsbelohnungen vergeben und den Zustand meiner gesammelten Charaktere nicht dauerhaft verändern.

Optional kann ich einen freien Fortschrittsmodus aktivieren.

### Survival

Ein Team kämpft gegen mehrere aufeinanderfolgende Gegnerteams.

### Battle Simulator

Automatische Durchführung von beispielsweise:

- 10 Kämpfen
- 100 Kämpfen
- 1.000 Kämpfen
- Frei konfigurierbarer Anzahl

Zeige anschließend statistisch an, welches Team besser abgeschnitten hat.

Dieser Modus soll insbesondere für das Balancing und den Vergleich unterschiedlicher Charaktere interessant sein.

---

## 29. Gegner- und Szenarioeditor

Ich möchte vorgefertigte Gegner vollständig selbst erstellen können.

Implementiere einen Editor für:

- Gegnercharaktere
- Gegnerteams
- Fraktionen
- Kampagnenkapitel
- Missionen
- Schwierigkeitsgrade
- Belohnungen
- Kampfmodifikatoren

Gegnerportraits möchte ich manuell hochladen oder optional durch ComfyUI generieren lassen können.

Ein vorgefertigter Gegner soll nicht automatisch zu meinem eigenen Roster gehören.

Gegner dürfen separat verwaltet und bei Bedarf in reguläre Charaktere kopiert werden.

---

## 30. Fraktionen und Familien

Implementiere eine Möglichkeit, eigene Familien und Syndikate zu erstellen.

### Eigenschaften

- Name
- Beschreibung
- Logo
- Banner
- Farbe
- Oberhaupt
- Mitglieder
- Hintergrund
- Reputation
- Zugeordnete Teams

Charaktere sollen unterschiedlichen Fraktionen zugeordnet werden können.

Zusätzlich sollte eine visuelle Mitgliederübersicht existieren.

Optional kannst du eine Hierarchieansicht integrieren:

- Boss
- Underboss
- Lieutenant
- Specialist
- Enforcer
- Associate

Die Verwaltung der Fraktionen dient dem Rollenspiel und der Organisation meiner Charaktere.

Der Fokus soll weiterhin auf der Charaktergenerierung, Sammlung, Entwicklung und dem Kampfsystem liegen. Entwickle keinen unnötig umfangreichen Wirtschaftssimulator für reale kriminelle Aktivitäten.

---

## 31. Statistiken und Analyse

Implementiere ein umfangreiches Dashboard.

### Roster-Statistiken

- Gesamtzahl generierter Charaktere
- Aktuelle Anzahl an Charakteren
- Seltenheitsverteilung
- Klassenverteilung
- Levelverteilung
- Geschlechterverteilung
- Häufigste Fähigkeiten
- Durchschnittliche Kampfkraft
- Anzahl beförderter Charaktere
- Ursprüngliche und aktuelle Ränge
- Stärkste Charaktere
- Meistgespielte Charaktere

### Kampfstatistiken

- Anzahl absolvierter Kämpfe
- Siege und Niederlagen
- Siegquote
- Durchschnittliche Rundenzahl
- Durchschnittlicher Schaden
- Durchschnittliche Heilung
- Häufig verwendete Fähigkeiten
- Effektivität unterschiedlicher Schadenstypen
- Charakter- und Teamvergleiche

### Generierungsstatistiken

- Anzahl generierter Portraits
- Anzahl generierter Biografien
- Durchschnittliche Bildgenerierungsdauer
- Durchschnittliche Textgenerierungsdauer
- Durchschnittliche vollständige Charaktergenerierungsdauer
- Erfolgsquote
- Fehlerhäufigkeit
- Verwendete Modelle
- Verwendete Workflows

Nutze Tortendiagramme, Balkendiagramme, Liniendiagramme, Radar-Diagramme und Heatmaps.

Sämtliche Diagramme müssen auf tatsächlichen Daten beruhen.

---

## 32. Content-Editor und Modding

Das Spiel soll möglichst umfangreich anpassbar sein.

Organisiere konfigurierbare Spielinhalte in separaten, versionierten JSON-Dateien oder Content-Packs.

Beispielsweise:

```text
content/
├── abilities/
├── classes/
├── damage_types/
├── status_effects/
├── equipment/
├── factions/
├── rarity/
├── names/
├── appearance/
├── campaign/
└── balancing/
```

Ermögliche die Bearbeitung und Erweiterung folgender Inhalte:

- Fähigkeiten
- Klassen
- Statuseffekte
- Schadenstypen
- Attribute
- Seltenheitsstufen
- Attributlisten für den Charaktergenerator
- Beförderungskosten
- Erfahrungskurven
- Ausrüstungsgegenstände
- Fraktionen
- Gegner
- Kampagnen

Implementiere nach Möglichkeit entsprechende visuelle Editoren, sodass ich nicht jede Änderung manuell in JSON-Dateien durchführen muss.

Unterstütze Content-Pack-Import und -Export.

Importierte Inhalte müssen validiert werden und dürfen keinen beliebigen Python- oder JavaScript-Code ausführen.

---

## 33. Benutzeroberfläche und Design

Ich wünsche mir eine hochwertige, atmosphärische Spieleoberfläche.

### Visueller Stil

- Modern
- Dunkel
- Urban
- Elegant
- Leicht düster
- Anthrazit und Schwarz
- Dezente Gold- und Bordeaux-Akzente
- Individuelle Seltenheitsfarben
- Gut lesbare Typografie
- Hochwertige Charakterkarten
- Stilvolle Rahmen
- Dezente Animationen

Das Spiel soll nicht wie ein gewöhnliches Administrationsdashboard aussehen.

Es darf verschiedene deutlich voneinander unterscheidbare visuelle Bereiche besitzen.

### Hauptnavigation

- Headquarters
- Recruit
- Roster
- Teams
- Battle
- Campaign
- Arena
- Factions
- Inventory
- Training
- Statistics
- Workshop
- Settings

Ergänze optional eine kompakte obere Ressourcenleiste.

Portraits sind ein wichtiger Bestandteil des Designs und sollen ausreichend Platz erhalten.

Für die mitgelieferten Beispiele und Kampfhintergründe verwende ausschließlich selbst erstellte oder entsprechend lizenzierte Bilder.

Die Oberfläche soll besonders auf einem großen Desktop-Monitor komfortabel bedienbar sein.

---

## 34. Benutzerprofile und Mehrsprachigkeit

Implementiere wieder ein vollständiges Benutzersystem.

- Registrierung
- Login
- Logout
- Passwortschutz
- Sichere Passwort-Hashes
- Profilbild
- Anzeigename
- Individuelle Einstellungen
- Getrennte Roster
- Getrennte Statistiken
- Getrennte Kampagnenfortschritte

Implementiere außerdem eine vollständige Internationalisierung.

Sprachen:

- Englisch – Standardsprache
- Deutsch
- Französisch
- Spanisch
- Italienisch

Die Benutzeroberfläche, Fähigkeiten, Gegenstände, Statuseffekte, Fehlermeldungen und mitgelieferten Inhalte sollen über ein zentrales Übersetzungssystem verwaltet werden.

KI-generierte Biografien sollen wahlweise in der eingestellten Sprache oder einer separat ausgewählten Generierungssprache erstellt werden können.

Die FLUX-Bildprompts können unabhängig davon auf Englisch formuliert sein.

---

## 35. Import, Export und Datensicherung

Ich möchte vollständige Profile zwischen verschiedenen Installationen übertragen können.

Ein Profilexport soll enthalten:

- Charaktere
- Portraits
- Biografien
- Attribute
- Fähigkeiten
- Level
- Beförderungen
- Ausrüstung
- Inventar
- Teams
- Fraktionen
- Statistiken
- Kampagnenfortschritt
- Benutzerdefinierte Inhalte
- Relevante Programmeinstellungen

Verwende ein versioniertes ZIP-Format inklusive eines prüfbaren Manifests.

Passwörter, geheime Schlüssel und aktive Sitzungen dürfen nicht in diesen portable Profilexporten enthalten sein.

Implementiere zusätzlich:

- Export einzelner Charaktere
- Export mehrerer Charaktere
- Import von Charakterpaketen
- Export und Import von Teams
- Export und Import von Content-Packs
- Backup der gesamten Installation
- Sichere Wiederherstellung
- Vermeidung unbeabsichtigter Überschreibungen

Eigene Workflow-Dateien sollen separat gesichert und exportiert werden können.

---

## 36. Balancing und automatisierte Simulationen

Da die gesamte Spielidee auf sehr vielen unterschiedlichen zufällig generierten Charakteren basiert, ist das Balancing besonders wichtig.

Implementiere deshalb Werkzeuge für automatisierte Balancing-Tests.

Beispielsweise:

- Generierung von 1.000 virtuellen Charakteren ohne KI-Bilder
- Überprüfung der Rangverteilung
- Überprüfung der Wertebereiche
- Analyse der Fähigkeitenverteilung
- Automatische Kämpfe zwischen unterschiedlichen Klassen
- Vergleich unterschiedlicher Rangstufen
- Vergleich von ursprünglich hochrangigen und beförderten Charakteren
- Erkennung übermäßig starker Fähigkeiten
- Erkennung praktisch nutzloser Fähigkeiten
- Prüfung von Endlosschleifen
- Prüfung übermäßig häufiger Stuns
- Prüfung von Heilungs- und Schadensschleifen

Solche Simulationen müssen unabhängig von ComfyUI ausführbar sein.

Dokumentiere die wichtigsten Formeln und Balancing-Parameter verständlich.

Ein statistisches Ergebnis soll nicht dadurch vorgetäuscht werden, dass zufällige Zahlen als vermeintliche Kampfsimulation dargestellt werden. Verwende die tatsächlich implementierte Combat Engine.

---

## 37. Performance

Die Anwendung soll auch bei einem sehr umfangreichen Roster performant bleiben.

Berücksichtige:

- Pagination
- Lazy Loading
- Datenbankindizes
- Bildkompression
- Effiziente Vorschaubilder
- Serverseitige Filter
- Serverseitige Sortierung
- Effiziente Hintergrundaufträge
- Persistente Generierungswarteschlange
- Vermeidung unnötiger ComfyUI-Anfragen
- Vermeidung unnötiger Modellwechsel
- Begrenzbare Größe von Kampfprotokollen

Die Anwendung soll beim Start nicht sämtliche Charakterportraits und Statistiken gleichzeitig laden.

Sämtliche Generierungsaufträge sollen serverseitig durchgeführt werden.

Bei längeren Aufträgen soll das Schließen oder Neuladen des Browserfensters keinen Datenverlust verursachen.

Berücksichtige einen sauberen Neustartbetrieb und die Wiederherstellung unvollständiger Generierungsaufträge.

---

## 38. Beispiele und Testinhalte

Liefere ausreichend Beispielinhalte mit, damit ich die Anwendung auch ohne ComfyUI direkt ausprobieren kann.

Mindestens:

- 30 vorgefertigte Beispielcharaktere
- Mehrere Charaktere unterschiedlicher Ränge
- Alle zwölf grundlegenden Klassen
- 200 tatsächlich implementierte Fähigkeiten
- Unterschiedliche Ausrüstungsgegenstände
- Mehrere Fraktionen
- Mehrere vorgefertigte Teams
- Eine spielbare Beispielkampagne
- Unterschiedliche Kampfhintergründe
- Mehrere Beispielszenarien

Die Beispielinhalte sollen optional importierbar sein.

Sie dürfen nicht ungefragt meinen eigenen Roster befüllen.

---

## 39. Tests und Qualitätssicherung

Teste insbesondere:

- Registrierung und Anmeldung
- Trennung unterschiedlicher Benutzerprofile
- Laden externer Workflow-JSON-Dateien
- Austausch von Workflows
- Docker-Bind-Mounts
- Dynamische Node-Parameterzuweisung
- Fehlerhafte Workflow-Dateien
- Mock-ComfyUI-Verbindung
- Generierungswarteschlange
- Teilweise fehlgeschlagene Generierungen
- Speicherung von Portraits und Biografien
- Rangverteilung
- Charakterattribute
- Levelaufstiege
- Beförderungen
- Fähigkeitseffekte
- Rundenbasierte Kämpfe
- Gegner-KI
- Statuseffekte
- Resistenzberechnungen
- Kampfsimulationen
- Charakterverkäufe
- Import und Export
- Wiederherstellung von Backups
- Übersetzungen
- Docker-Deployment

Besonders wichtig ist ein vollständiger Test vom Einlösen eines Tokens bis zum Einsatz des generierten Charakters in einem Kampf.

Führe diesen Test zunächst mit dem Mock-ComfyUI-Server aus.

Erstelle zusätzlich einen separaten Live-Integrationstest, den ich mit meiner tatsächlichen ComfyUI-Installation durchführen kann.

Erstelle verständliche Fehlermeldungen und eine entsprechende Debug-Ansicht.

Kennzeichne nicht abgeschlossene oder nicht auf echter Hardware überprüfte Funktionen ehrlich.

Vermeide funktionslose Buttons, vorgetäuschte KI-Generierungen und rein dekorative Statistikseiten.

---

## 40. Entwicklungsphasen

Teile die Umsetzung in sinnvolle Meilensteine auf.

### Phase 1 – Fundament und Recherche

- ComfyUI-Dokumentation recherchieren
- Geeignete Workflows recherchieren
- JSON-Dateien vorbereiten und anpassen
- Projektarchitektur
- Datenbank
- Benutzerprofile
- Docker
- Frontend-Grundgerüst

### Phase 2 – KI-Integration

- ComfyUI-Client
- Workflow-Profile
- Austauschbare Workflow-Dateien
- Mock-ComfyUI-Server
- Generierungswarteschlange
- Portrait-Generierung
- Biografie-Generierung
- Einstellungen und Validierung

### Phase 3 – Charakterverwaltung

- Prozeduraler Charaktergenerator
- Rangsystem
- Charaktereditor
- Roster
- Token-System
- Charakterdetailansichten

### Phase 4 – RPG-Mechaniken

- Attribute
- Erfahrungspunkte
- Levelaufstiege
- Beförderungssystem
- Ausrüstung
- Fähigkeitenbibliothek
- Statuseffekte
- Resistenzen

### Phase 5 – Kampfsystem

- Combat Engine
- Gegner-KI
- Teams
- Kampfdarstellung
- Automatische Kämpfe
- Kampfstatistiken
- Balancing-Simulationen

### Phase 6 – Spielinhalte

- Kampagne
- Arena
- Survival
- Sandbox
- Fraktionen
- Gegnereditor
- Szenarioeditor

### Phase 7 – Fertigstellung

- Content-Editoren
- Import und Export
- Statistik-Dashboard
- Beispielinhalte
- Performance-Optimierung
- Automatisierte Tests
- Dokumentation
- Visueller Feinschliff

Arbeite die Phasen möglichst selbstständig ab.

Gib mir nach jedem abgeschlossenen Meilenstein eine Zusammenfassung der Änderungen und fahre selbstständig mit dem nächsten Schritt fort.

Treffe sinnvolle technische Entscheidungen eigenständig. Frage nur nach, wenn eine grundlegende Entscheidung nicht ohne meine Beteiligung getroffen werden kann.

---

## 41. Abschlussanforderungen

Am Ende wünsche ich mir ein tatsächlich spielbares, lokal betriebenes RPG.

Das fertige Projekt soll enthalten:

- Vollständiges Backend
- Interaktives Frontend
- Docker-Compose-Setup
- Persistente SQLite-Datenbank
- Austauschbare ComfyUI-Workflow-Dateien
- Recherchierte und dokumentierte Workflow-Vorlagen
- FP8- und GGUF-Unterstützung
- Einen geeigneten LLM-Workflow
- Prozedurale Charaktergenerierung
- Unbegrenzte kostenlose Rekrutierung
- Sechs Charakterränge
- Beförderungssystem
- Umfangreiche Charakterverwaltung
- Mindestens 200 funktionierende Fähigkeiten
- Rundenbasierte Kämpfe
- Automatische Gegner-KI
- Kampagne und Sandbox-Modus
- Umfangreiche Statistiken
- Content-Editoren
- Import- und Exportfunktionen
- Mehrsprachigkeit
- Installationsanleitung
- Dokumentation der ComfyUI-Integration
- Dokumentation sämtlicher erforderlicher Modelle und Custom Nodes
- Anleitung zum Austausch der Workflow-Dateien
- Anleitung zum Testen der echten KI-Integration
- Ehrliche Übersicht noch bestehender Einschränkungen

Priorisiere einen tatsächlich funktionierenden Spielkern gegenüber einer großen Anzahl lediglich angedeuteter Funktionen.

Du darfst kreativ werden und sinnvolle zusätzliche Features integrieren, sofern diese dem Grundkonzept entsprechen.

Ich möchte am Ende meine ComfyUI-Installation verbinden, die Workflows gegebenenfalls abändern und anschließend damit beginnen können, meine eigene Gangsterfamilie mit hunderten individuellen Charakteren aufzubauen.

Möge die Macht wieder einmal mit deinen Prozessoren sein, Darth Beepius.
