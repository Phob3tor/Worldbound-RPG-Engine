"""German audit generated exclusively from measured fictional RPG counters."""
from pathlib import Path
import json
from render_wild_balance import outcomes,score,pct,amount

def render(d):
    lines=[]
    def line(s=''):lines.append(str(s))
    def title(s):line();line('## '+s);line()
    def table(name,rows,controlled=None,prefix=''):
        title(name)
        line('| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |')
        line('|---|---:|---:|---:|---:|---:|---:|')
        for k,r in sorted(rows.items(),key=lambda x:-score(x[1],'wins','losses','draws')):
            cr=(controlled or {}).get(prefix+k,{});cn=sum(cr.values())
            line(f"| {k} | {sum(r.values())} | {r.get('wins',0)} | {r.get('losses',0)} | {r.get('draws',0)} | {pct(score(r,'wins','losses','draws'))} | {cn} / {pct(score(cr,'wins','losses','draws')) if cn else '–'} |")
    line('# Microcosmos – reproduzierbarer Balancing-Test')
    line()
    line(f"**{amount(d['actual_battles'])} tatsächlich ausgeführte, vollständige RPG-Engine-Kämpfe**, zusätzlich {d['additional_equivalence_battles']} tatsächliche Gleichheitsprüfungen der reinen Memoisierung (nicht in der geforderten Zahl).")
    line(f"Seed: {d['seed']}. {d['unique_matchups']} unterschiedliche Ausgangsaufstellungen, {d['profiles']} konkrete legale Charakterprototypen, {d['taxa']} Morphologie-/Grundtypvarianten, {d['groups']} Spielgruppen, {d['classes']} Klassen. Ausführungszeit {d['elapsed_seconds']:.1f} Sekunden mit {d['workers']} Worker-Prozessen.")
    line()
    line('Diese Auswertung untersucht ausschließlich fiktionale, abstrakte Zahlen und Aktionen eines rundenbasierten Sammel-RPG. Sie ist keine Simulation realer Mikroorganismen, Erkrankungen, Verbreitungswege, biologischer Fitness oder medizinischer Eingriffe. Die biologisch inspirierten Gruppennamen sind lediglich die Spielkategorien.')
    line('Jede Aufstellung wurde tatsächlich mit der Engine-KI und identischem Seed auf beiden Seiten gespiegelt. Die einzige Beschleunigung besteht aus kurzlebiger Memoisierung reiner KI-Bewertungen und identischer initialer Kampfeinheiten. Vollständige Zustände einschließlich Ressourcen und temporärer Unterstützungseinheiten wurden vorab unbeschleunigt gegen die beschleunigten Ergebnisse verglichen; Zeitstempel allein wurden ausgeklammert. Es wurden weder errechnete Ergebnisse hochgerechnet noch Kämpfe als abgeschlossen gezählt, die den Endzustand nicht erreichten.')
    line()
    line('| Teamgröße | Kämpfe |')
    line('|---|---:|')
    for k,v in sorted(d['team_sizes'].items()):line(f'| {k} | {v} |')
    title('Szenarien und Beendigung')
    line('| Szenario | Kämpfe | Links | Rechts | Remis | Score links | ∅ Runden |')
    line('|---|---:|---:|---:|---:|---:|---:|')
    for k,v in sorted(d['scenarios'].items()):line(f"| {k} | {outcomes(v)} | {v.get('left',0)} | {v.get('right',0)} | {v.get('draw',0)} | {pct(score(v))} | {d['rounds']['per_scenario_mean'][k]} |")
    r=d['rounds']
    line(f"Durchschnitt {r['mean']} Runden; Median {r['median']}; 95. Perzentil {r['p95']}; maximal {r['max']}; {r['round_limit_draws']} Remis an der fest konfigurierten Rundengrenze. {amount(d['actions'])} tatsächliche ausgeführte Fertigkeits-/Basisaktionen. Jeder gezählte Kampf endete vollständig. Remis am Rundenlimit sind endliche Ergebnisse, keine Endlosschleifen.")
    table('Klassenrollen',d['by_class'],d['controlled_focal_comparisons'],'matched_class:')
    table('Fiktionale Spielgruppen',d['by_group'],d['controlled_focal_comparisons'],'matched_group:')
    table('Seltenheitsränge',d['by_rank'],d['controlled_focal_comparisons'],'rank:')
    line('Score = (Siege + ½ Remis) / Auftritte. Gemischte Teamstatistiken sind durch Stichproben und Zusammensetzung beeinflusst; die kontrollierten Fokusvergleiche halten Klasse bzw. Grundtyp, Rang, Level und Begleiter so weit wie möglich gleich. Supportrollen werden im 1v1 zwangsläufig anders bewertet als im Team; ein niedriger Score ist zunächst ein Prüfhinweis, kein Nachweis einer nutzlosen Klasse.')
    title('Abstrakte Sekundärressourcen')
    q=d['resources']
    line(f"{amount(q['resource_battles'])} Kämpfe mit Ressourcenpools; {amount(q['initial_pool_units'])} anfängliche Einheiten mit Pools; {amount(q['resource_changes'])} tatsächliche Änderungen. {amount(q['transfer_attempts'])} Transfer-Versuche, davon {amount(q['transfer_success'])} erfolgreiche Transfers in {amount(q['transfer_battles'])} Kämpfen. Jeder erfolgreiche Transfer wurde direkt vor/nach der echten Engine-Operation auf Erhaltung der übertragenen Spielpunkte geprüft. Alle erreichten Ressourcenwerte lagen innerhalb ihres autoritativen Maximums.")
    line('| Ressourcen-ID | Maximal beobachteter Spielwert | Größte Kapazität | Erzeugt/erhalten | Verbrauch/Abzug | Übertragene Spielpunkte |')
    line('|---|---:|---:|---:|---:|---:|')
    for id in sorted(q['max_capacity']):
        line(f"| {id} | {q['peak_game_counter'].get(id,0)} | {q['max_capacity'][id]} | {amount(q['gain'].get(id,0))} | {amount(q['spend'].get(id,0))} | {amount(q['transferred_amount'].get(id,0))} |")
    line(f"Höchster einzelner Transfer: {q['max_transfer']} Spielpunkte. {amount(q['upkeep_events'])} bezahlte Unterhalteffekte, {amount(q['upkeep_expired'])} wegen fehlender Ressourcen beendete Statuseffekte. Die Summen zählen reale Spielereignisse, keine biologischen Mengen; interne Transfers werden bei Quelle und Empfänger korrekt als Abzug bzw. Zugang erfasst.")
    res=d['scenarios']['resource']
    line(f"Kontrollierter Ressourcentransfer-Loadoutvergleich: {outcomes(res)} Kämpfe, Transferseite Score {pct(score(res))}. Die Vergleichsgruppe verwendet dieselbe Charaktergrundlage, aber alternative legale Fähigkeiten ohne den getesteten Transfereffekt. Nicht jede ausgerüstete Fähigkeit wird zwangsläufig von der KI gewählt.")
    title('Temporäre Kampfeinheiten')
    t=d['temporary_support'];line(f"In {amount(t['battles'])} Kämpfen entstanden temporäre RPG-Unterstützungseinheiten; {amount(t['attempts'])} tatsächliche Erzeugungsversuche, {amount(t['blocked'])} ohne neue Einheit. {t['recursive_attempts']} Versuche durch bereits temporäre Einheiten. Alle erzeugten Einheiten hatten keine persistente Roster-ID.")
    line(f"Konfigurierte Obergrenzen: {t['configured_limits']}. Höchste beobachtete Anzahl gleichzeitig aktiv je Team: {t['max_active_team']}; je Erzeuger: {t['max_active_owner']}; kumulativ je Team: {t['max_total_team']}; je Erzeuger: {t['max_total_owner']}; maximale verbleibende Lebensdauer: {t['max_duration']} Spielschritte gemäß Template. Diese Grenzen wurden während tatsächlicher Erzeugung, Entfernung und an jedem Kampfende geprüft.")
    line('| Temporäres RPG-Template | Erzeugte Einheiten |')
    line('|---|---:|')
    for k,v in sorted(t['created'].items()):line(f'| {k} | {v} |')
    line('| Endgrund | Einheiten |');line('|---|---:|')
    for k,v in sorted(t['departures'].items()):line(f'| {k} | {v} |')
    tcase=d['scenarios']['temporary_support'];line(f"Kontrollierter Vergleich desselben Charakters mit temporärer Hilfsfähigkeit gegen legales alternatives Loadout: {outcomes(tcase)} Kämpfe, Score der Seite mit Hilfsfähigkeit {pct(score(tcase))}. Endlichkeit und Beschränkung sind Eigenschaften der abstrakten Spielmechanik.")
    title('Optionale Entwicklungspfade')
    e=d['evolution'];line('Jedes kontrollierte Paar nutzte dieselbe Grundidentität, dieselbe Stufe und dieselbe investierte Spielpunktmenge, aber alternative tatsächlich gültige Pfade im bestehenden Entwicklungssystem. Jeder Knoten wurde über die echte Freischaltfunktion mit Voraussetzungen aktiviert, keine frei erfundenen Statistiken.')
    line('| Entwicklungspfad | Auftritte | Siege | Niederlagen | Remis | Score | Gleiches Punktebudget |')
    line('|---|---:|---:|---:|---:|---:|---|')
    for k,v in sorted(e['scores'].items(),key=lambda x:-score(x[1],'wins','losses','draws')):
        line(f"| {e['path_names'].get(k,k)} | {sum(v.values())} | {v.get('wins',0)} | {v.get('losses',0)} | {v.get('draws',0)} | {pct(score(v,'wins','losses','draws'))} | {', '.join(map(str,e['equal_budget_costs'][k]))} |")
    title('Symbiose und Teambeziehungen als Spielboni')
    a=d['scenarios']['symbiosis_on'];c=d['scenarios']['symbiosis_off']
    line(f"Dieselben kompatiblen Teams und Seeds mit einer gültig entwickelten Beziehung bzw. ohne diese Beziehung: {outcomes(a)} Kämpfe mit, {outcomes(c)} ohne; Score der Beziehungsseite {pct(score(a))} vs. {pct(score(c))}, Differenz {score(a)-score(c):+.2f} Prozentpunkte. Andere Teamsynergien blieben in beiden Armen aktiv. Der Vergleich misst den kompletten regulären Spielbonus aus Beziehung/Symbiose, nicht isoliert einen biologischen Effekt.")
    line('Tatsächlich aufgelöste Beziehungstypen: '+', '.join(f'{k}: {v}' for k,v in sorted(d['symbiosis']['resolved_pair_types'].items()))+'.')
    line('Maximale beobachtete einzelne Beziehungsmodifikatoren: '+', '.join(f'{k}: {v:+.3f}' for k,v in sorted(d['symbiosis']['max_per_pair_modifier'].items()))+'.')
    line('Maximale kombinierte Teamsynergie-Modifikatoren: '+', '.join(f'{k}: {v:+.3f}' for k,v in sorted(d['synergies']['max_per_unit_modifier'].items()))+'.')
    line(f"Tatsächlich ausgelöste allgemeine RPG-Statuskombinationen: {amount(d['event_counts'].get('combo',0))}.")
    title('Fähigkeitsbibliothek und Nutzungsabdeckung')
    ab=d['abilities']
    line(f"{ab['active_catalog']} aktive und {ab['passive_catalog']} passive Fähigkeiten. {ab['appeared']} aktive Skills erschienen in legalen Start-Loadouts, {ab['used']} tatsächlich gewählt. Basisschlag: {amount(ab['uses'].get('basic',0))} Aktionen; Warten: {amount(ab['uses'].get('wait',0))}.")
    strong=[x for x in ab['not_used'] if x['loadout_appearances']>=20]
    weak=[x for x in ab['not_used'] if 0<x['loadout_appearances']<20]
    missing=[x for x in ab['not_used'] if not x['loadout_appearances']]
    line(f"Nie ausgewählt trotz mindestens 20 Loadout-Auftritten: {len(strong)}. Seltener exponiert und nicht verwendet: {len(weak)}. Nicht in dieser Stichprobe erschienen: {len(missing)}.")
    if strong:
        line('| Fähigkeit | Loadout-Auftritte | Einsätze |');line('|---|---:|---:|')
        for x in strong:line(f"| {x['name']} (`{x['id']}`) | {x['loadout_appearances']} | 0 |")
    line('Ein nie gewählter Skill ist ein Hinweis auf die untersuchte KI-/Kampfsituation, nicht automatisch für menschliche Spieler nutzlos. Passive Fähigkeiten werden nicht als KI-Auswahl gewertet.')
    if ab['probe_unreachable']:line('Keine legale Testfigur für folgende Skills gefunden: '+', '.join(ab['probe_unreachable'])+'.')
    else:line('Für alle gezielten aktiven Fähigkeitsproben konnte eine legale Figur gefunden werden.')
    title('Reproduzierbarkeit und Grenzen')
    line('`PYTHONPATH=backend python tests/balance_microcosmos.py --workers 5`')
    line(f"Content SHA-256: `{d['content_sha256']}`.")
    line(f"Mechanikdatensatz SHA-256: `{d['mechanics_sha256']}`.")
    line(f"Engine-Mechanikquellen SHA-256: `{d['engine_sha256']}`.")
    if d.get('engine_sha256_after') and d['engine_sha256_after']!=d['engine_sha256']:
        line(f"Quellen nach dem Lauf SHA-256: `{d['engine_sha256_after']}`; der Hauptlauf verwendete den eingefrorenen Ausgangsstand. Etwaige Änderungen werden im Releasebericht separat untersucht.")
    line('Vollständige maschinenlesbare Messdaten: `docs/microcosmos-balance.json`. Lokale FLUX-/LLM-Inferenz und medizinische oder naturwissenschaftliche Prozesse sind ausdrücklich nicht Bestandteil dieser abstrakten Spielprüfung.')
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    d=json.loads(Path('docs/microcosmos-balance.json').read_text())
    Path('docs/MICROCOSMOS-BALANCE.de.md').write_text(render(d),encoding='utf-8')
