# Worldbound 1.9.0 – Testbericht

## Reproduzierbare Prüfungen

- `bash tests/run_worldbound_190_regressions.sh`: isolierte pytest-Shards aller Module.
- `bash tests/run_worldbound_190_upgrade.sh`: tatsächliche Auslieferung 1.8.0
  als Ausgangspunkt; alle zehn vorhandenen Welten durch Login, Charaktere,
  Ausrüstung, gespeicherte Bilder, Einstellungen, aktive Kämpfe und Profilimport
  überprüft; automatisches SQLite-Vor-Migrationsbackup und Integrität.
- `bash tests/run_microcosmos_browser.sh`: echte Chromium-Interaktionen.
- Neue Tests für modulare Ressourcen, temporäre Einheiten, Evolution,
  Beziehungen und Kolonien, Kompendium, Namen, Morphologie- und
  Ausrüstungskompatibilität.
- Die Balancing-Prüfung simuliert reale vollständige Engine-Kämpfe,
  nicht nur zufällige Gewinner oder statistisch geschätzte Ergebnisse.

## Hardwaregrenzen

In der Entwicklungsumgebung steht keine NVIDIA-GPU und keine Docker-Engine
zur Verfügung. Lokale ComfyUI-Kommunikation wird über HTTP-Mocks geprüft;
echte FLUX-/LLM-Inferenz und der vollständige Docker-Neustart auf einem realen
Zielsystem müssen weiterhin lokal geprüft werden. Der Installer verwendet
unveränderte bestehende Modelle und Workflows. Es findet keine automatische
Neugenerierung vorhandener Bilder statt.

## Bereits verifizierte gezielte Integrationsprüfungen

- Strikte Registry: 11 installierte Welten; Microcosmos v1.0.0 mit 256
  fiktionalen Varianten, 16 Gruppen, 24 Klassen, 504 Fähigkeiten, 40 Missionen.
- Tatsächlicher Upgrade-Test von der ausgelieferten 1.8-Archivversion:
  zehn vorhandene Welten mit unveränderten Character-JSON-Zeilen, Stats,
  Ausrüstung, gespeicherten Bildern, Modelleinstellungen, aktiven Kämpfen,
  Profil-Export/Import und SQLite-Integrität erfolgreich.
- Kerninhalte: alle 256 Formen generiert, 6.144 Klassen-/Formkombinationen
  geprüft, alle 504 Fähigkeiten als Aktion oder Passiv-Effekt geprüft.
- Welt: 158 feste Gegner und 32 Boss-/Begleitereinheiten mit exakter Form.
  2.816 Morphologie-/Slot-Prüfungen, 512 gezielte Ausrüstungswürfe,
  alle 66 Katalogbasen der höchsten Seltenheit. 38 lokale SVGs parsebar.
  Kampagne, Arena, Survival, Boss, Raid, Tower, Bounty, Daily Boss,
  Weekly Challenge, Training, Sandbox, Roster, Erkundung und Login-Reward.
- Entwicklungs- und Kolonie-API: Knotensperren, TP-Kosten, Besitzgrenzen,
  Profiltrennung, Ressourcensammlung, Forschung, Symbioseschwellen und
  Profil-Rundreise; zusätzlicher realer Kampf prüft den maximalen HP-Bonus.
- Tatsächliche HTTP-Verbindung zu einem ComfyUI-Mock: 16 Gruppen rekrutiert,
  32 Text-/Bildphasen mit Morphologie und mononymer Identität, JPEG 256×256;
  2 Gegner-/Formbilder, 2 private Symbolvorschauen sowie 11 geteilte
  Asset-Kategorien. Keine Mock-Bilder im ausgelieferten Modul.
- Microcosmos- und Arcane-Realms-HTTP-Kämpfe: Ressourcen, bezahlte Skills,
  temporäre Einheiten, Ablauf und Auto-Battle erfolgreich.
- Deployment-Unit-Tests: 8/8. Template-Manifest eigenständig validiert.
- Alle fünf UI-Sprachen aktiv, EN/DE vollständig als Hauptsprachen; FR/ES/IT
  mit übersetzter Spielmechanik und dokumentiertem englischem Fallback für einige
  längere sekundäre Lore-Texte (siehe Modul-LOCALIZATION.md).
- Chromium: tatsächliche Oberfläche, sexlose Anlage, Morphologie-Filter,
  Evolution, Symbiose-Dossier, Kompendium, Kolonie mit zwei Mitgliedern,
  tägliche Gutschrift, gemeinsames Symbol via ComfyUI-Mock, echte Kampf-
  Ressourcenbalken sowie 430 px mobile Breite ohne horizontalen Überlauf.
  Keine JavaScript-Seitenfehler. Vorhandenes Wild-Dominion-Kompendium 2/2.
- Finaler Produktionsbuild `npm run build` (TypeScript + Vite) erfolgreich.
  Der übliche Vite-Hinweis auf einen größeren JS-Bundle-Chunk blieb eine
  nicht blockierende Warnung, keine Build-Fehlermeldung.
- Finale strikte Registry 11/11 gültig; zusätzlich Lantern Frontier
  (Beispielvorlage) separat validiert.

## 10.000 vollständige Balancing-Kämpfe

Reproduzierbarer Hauptlauf abgeschlossen: 10.000 tatsächliche vollständige
Kämpfe, 4.578 unterschiedliche Paarungen, 4.661 legale Profile, 896.192
ausgeführte Aktionen; zusätzlich 45 vollständige Kämpfe für die Gleichheitsprüfung
der reinen Memoisierung. Jeder Kampf endete nach maximal 45 Runden.
Durchschnitt 26,668 Runden, 1.128 reguläre Rundengrenzen-Remis (11,28 %);
in 2.600 zufällig zusammengesetzten Kämpfen lediglich 74 Remis (2,85 %).
Das hohe Gesamt-Remisaufkommen stammt besonders aus gezielt symmetrischen
Evolutions-/Verteidigungs-Stresstests (439/900 Evolutionsvergleiche).

3.774 erfolgreiche, auf Erhaltung geprüfte Transfers; keine Überschreitung
der Ressourcenbounds. 2.435 tatsächlich erschienene temporäre Unterstützer,
höchstens zwei gleichzeitig je Team (Grenze drei), einer je Erzeuger
(Grenze eins), höchstens sechs kumulativ je Team (Grenze neun), höchstens drei
kumulativ je Erzeuger (Grenze drei), null rekursive Erzeugungsversuche.
Alle 406 aktiven Fähigkeiten waren in legalen Start-Loadouts vertreten, 404
wurden im Hauptlauf tatsächlich gewählt; separate Skill-Smoke-Tests
überprüften alle 504 Fähigkeiten inklusive passiver Effekte.

Die defensiven Fokusrollen und temporären Unterstützer verdienen weitere
Beobachtung im manuellen Spiel: im kontrollierten Vergleich war das
Support-Loadout mit einem Score von 64,28 % stärker, während einzelne
defensive Klassen in vereinfachten Fokusduellen 74–77 % erreichten.
Gemischte Teamwerte liegen deutlich näher an 50 %; diese Stichprobe beweist
keine allgemeine Dominanz. Die Engine beendet jeden Kampf zuverlässig,
auch im stressgetesteten defensiven Spiegel. Das Balancing ist reproduzierbar,
aber nicht mit einer endgültigen menschlichen Multiplayer-Metaspielanalyse
gleichzusetzen. Der vollständige Bericht enthält weitere Unterschiede nach
Gruppen, Klassen, Rängen, Entwicklungspfaden und Symbiose.

Siehe [ausführlichen Balancing-Bericht](MICROCOSMOS-BALANCE.de.md) und
[maschinenlesbare Daten](microcosmos-balance.json).

Ein zusätzlicher Kontrolllauf mit 120 vollständigen Kämpfen (und sechs
Gleichheitsprüfungen) verglich absichtlich rein defensive Spiegelteams mit
Mischteams: 40/60 gegen 4/60 Remis. In den defensiven 3v3- und 5v5-Spiegeln
waren es 38/40; das ist ein Extremfall und wird ausdrücklich als mögliche
spätere Balancing-Aufgabe dokumentiert. Alle Kämpfe endeten regulär; globale
Schadens-/Heilungsdruckgrenzen (1,85 bzw. 0,20) blieben gewahrt.
Die Daten stehen in `microcosmos-defense-control.json`.

## Abschließende Regression und Importkorrektur

Vier isolierte Shards sammelten 474 pytest-Fälle; 472 bestanden im ersten
Durchlauf. Die zwei Befunde wurden gezielt bearbeitet: Ein Test erwartete
fälschlich das alte Geschlechts-Label für geschlechtsunspezifische Mikroformen;
und ein Versionspräfix im Profilimport aktivierte die PNG-/WebP-Erhaltung
nicht für 1.9.0. Der Import nutzt jetzt fortlaufende numerische Versionsgrenzen
statt einer bei jedem Release zu erweiternden Präfixliste. Damit bleiben auch
Kompatibilitäts- und Anatomieprüfungen in nachfolgenden Releases aktiv.
Der bereinigte Microcosmos-/Entwicklungs-Testlauf bestand 11/11;
die erneuten Importtests einschließlich PNG-Rundreise, Crafting, Settlement
und neuem Versionsgrenzen-Test bestanden 4/4. Beide ursprünglichen Befunde
sind damit durch gezielte Wiederholungen abgedeckt; die gesamte ursprüngliche
474er-Suite wurde nicht nochmals komplett durchlaufen.
