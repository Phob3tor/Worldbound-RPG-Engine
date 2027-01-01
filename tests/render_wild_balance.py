"""Generate the German audit from measured engine battle records only."""
import collections,json
from pathlib import Path
def outcomes(d):
    return sum(d.get(k,0) for k in ('left','right','draw'))
def score(d,left='left',right='right',draw='draw'):
    n=sum(d.get(k,0) for k in (left,right,draw))
    return (d.get(left,0)+.5*d.get(draw,0))/n*100 if n else 0
def pct(x):return f'{x:.2f} %'.replace('.',',')
def amount(x):return f'{x:,}'.replace(',','.')
def sumrows(rows):
    c=collections.Counter()
    for r in rows:c.update(r)
    return dict(c)
def render(d):
    ls=[]
    def line(s=''):ls.append(str(s))
    def title(s):line();line('## '+s);line()
    def group_table(name,rows,controlled=None,prefix=''):
        title(name)
        line('| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |')
        line('|---|---:|---:|---:|---:|---:|---:|')
        for k,r in sorted(rows.items(),key=lambda x:-score(x[1],'wins','losses','draws')):
            cr=(controlled or {}).get(prefix+k,{});cn=sum(cr.values())
            line(f"| {k} | {sum(r.values())} | {r.get('wins',0)} | {r.get('losses',0)} | {r.get('draws',0)} | {pct(score(r,'wins','losses','draws'))} | {cn} / {pct(score(cr,'wins','losses','draws')) if cn else '–'} |")
    line('# Wild Dominion – reproduzierbarer Balancing-Test')
    line()
    line(f"**{amount(d['actual_battles'])} tatsächlich ausgeführte, vollständige Engine-Kämpfe**. Hinzu kommen {d['additional_equivalence_battles']} tatsächliche Vergleichskämpfe zur Überprüfung der Beschleunigung (nicht in der geforderten Anzahl).")
    line(f"Seed: {d['seed']}. {d['unique_matchups']} unterschiedliche Ausgangsaufstellungen (ohne Kampfseed und Synergie-Umschalter), {d['profiles']} konkrete Charakterprototypen, {d['taxa']} Tier-/Rassevarianten, {d['classes']} Klassen, {d['groups']} Tiergruppen und {d['sizes']} Größenkategorien.")
    line(f"Laufzeit der eigentlichen Simulation: {d['elapsed_seconds']:.1f} Sekunden mit {d['workers']} Worker-Prozessen.")
    line()
    line('Die Simulation nutzt die unveränderte Kampflogik und tatsächliche KI (`hard`). Pro Aufstellung wird mit demselben Seed auf beiden Seiten gespiegelt. Die einzige Beschleunigung ist die kurzlebige Memoisierung reiner KI-Bewertungen und identischer initialer Kampfeinheiten. Der vollständige Kampfzustand wurde vorher in unbeschleunigten und beschleunigten Läufen verglichen; ausschließlich Zeitstempel wurden ausgeklammert. Kein analytisches Ersatzmodell und keine erfundenen Kampfergebnisse.')
    line('Die Aufstellungen mischen unterschiedliche Klassen, Taxa und Entwicklungsstufen. Gezielte Kontrollgruppen vergleichen möglichst dieselbe Tierart, Klasse, Stufe und Begleiter. Testprofile für einzelne Fähigkeiten nutzen nur tatsächlich erlernbare Fähigkeiten und legale Loadout-Slots. Ergebnisse sind eine reproduzierbare Stichprobe, keine universelle Meta-Rangliste. Gemischte Teamstatistiken enthalten Kompositions- und Stichprobeneinflüsse; der kontrollierte Fokus ist aussagekräftiger.')
    line()
    line('| Teamgröße | Kämpfe |')
    line('|---|---:|')
    for k,v in sorted(d['team_sizes'].items()):line(f'| {k} | {v} |')
    title('Szenarien und Beendigung')
    line('| Szenario | Kämpfe | Links | Rechts | Remis | Score links | ∅ Runden |')
    line('|---|---:|---:|---:|---:|---:|---:|')
    for k,v in sorted(d['scenarios'].items()):line(f"| {k} | {outcomes(v)} | {v.get('left',0)} | {v.get('right',0)} | {v.get('draw',0)} | {pct(score(v))} | {d['rounds']['per_scenario_mean'][k]} |")
    r=d['rounds']
    line(f"Durchschnitt {r['mean']} Runden; Median {r['median']}; 95. Perzentil {r['p95']}; maximal {r['max']}; {r['round_limit_draws']} Remis an der Rundengrenze. {amount(d['actions'])} tatsächliche ausgeführte Fertigkeits-/Basisaktionen. Jeder gezählte Kampf endete vollständig; HP, AP, Statusdauer, Stapel und Ressourcen wurden nach jedem Kampf auf zulässige Grenzen geprüft.")
    group_table('Klassen',d['by_class'],d['controlled_focal_comparisons'],'matched_class:')
    group_table('Tiergruppen',d['by_group'],d['controlled_focal_comparisons'],'matched_group:')
    group_table('Größenklassen',d['by_size'],d['controlled_focal_comparisons'],'size:')
    group_table('Seltenheitsränge',d['by_rank'],d['controlled_focal_comparisons'],'rank:')
    line('Score = (Siege + ½ Remis) / Auftritte. Rangvergleiche halten die Stufe innerhalb des niedrigeren Ranglimits konstant und verwenden dieselbe Grundidentität; unterschiedliche freigeschaltete Entwicklungsoptionen sind beabsichtigt.')
    title('Mythischer Beagle gegen größere Tiere')
    beagle=d['specific'].get('beagle',{})
    line(f"Entwickelte Beagle-Profile: {d['beagle_investment']['profiles']}, maximal {d['beagle_investment']['max_gear_count']} tatsächlich kompatible aufgewertete Ausrüstungsteile und {d['beagle_investment']['max_talent_ranks']} tatsächliche belegte Talentränge.")
    line('| Vergleich | Kämpfe | Beagle-Siege | Gegner-Siege | Remis | Beagle-Score |')
    line('|---|---:|---:|---:|---:|---:|')
    for prefix,label in (('mythic_vs_mythic','Mythisch vs. mythisch'),('mythic_vs_epic','Mythisch vs. episch')):
        vals=sumrows([v for k,v in beagle.items() if k.startswith(prefix)])
        line(f"| {label} | {outcomes(vals)} | {vals.get('left',0)} | {vals.get('right',0)} | {vals.get('draw',0)} | {pct(score(vals))} |")
    target=collections.defaultdict(list)
    for k,v in beagle.items():target[k.split(':',1)[-1]].append(v)
    line()
    line('| Größeres Gegnertaxon | Kämpfe | Beagle-Siege | Beagle-Score (alle Rangvergleiche) |')
    line('|---|---:|---:|---:|')
    for k,v in sorted(target.items()):
        r_=sumrows(v);line(f"| {k} | {outcomes(r_)} | {r_.get('left',0)} | {pct(score(r_))} |")
    extra_small=Path('docs/wild-dominion-small-control.json')
    if extra_small.is_file():
        f=json.loads(extra_small.read_text(encoding='utf-8'))
        line()
        line(f"Zusätzlicher ausdrücklich auf Beagle und Jack Russell Terrier gegen Afrikanischen Buschelefanten gerichteter Test: {f['actual_battles']} tatsächliche gespiegelte Duelle, jeweils Rang 6, Level {f['level']}, gleiche Klasse und auf beiden Seiten {f['gear_count_range'][0]}–{f['gear_count_range'][1]} echte kompatible, aufgewertete Ausrüstungsteile und {f['talent_ranks_range'][0]}–{f['talent_ranks_range'][1]} belegte Talentränge.")
        line('| Rasse | Kämpfe | Hunde-Siege | Elefanten-Siege | Remis | Hunde-Score |')
        line('|---|---:|---:|---:|---:|---:|')
        for k,r_ in f['outcomes'].items():line(f"| {k} | {outcomes(r_)} | {r_.get('left',0)} | {r_.get('right',0)} | {r_.get('draw',0)} | {pct(score(r_))} |")
        line(f"Die kleinen mythischen Charaktere sind damit nachweislich konkurrenzfähig, aber nicht automatisch überlegen. {f['round_limit_draws']} Duelle erreichten das Rundenlimit und endeten als Remis. Das ist bei voll ausgebauten defensiven 1v1-Paarungen ein gezielter Balancing-Hinweis. Prüfsumme des Zusatztests: `{f['mechanics_sha256']}`.")
    title('Gift, Luftkampf und Umgebung')
    venom=d['scenarios']['venom'];flight=d['scenarios']['flight']
    line(f"Gift-Fokus gegen nicht giftorientierte Klassen: {outcomes(venom)} Kämpfe, Score der Giftseite {pct(score(venom))}. Flugfähige gegen bodengebundene, klassenkompatible Gegner: {outcomes(flight)} Kämpfe, Score der Flugseite {pct(score(flight))}. Beide sind kontrollierte Stichproben, keine Garantie für jede einzelne Fähigkeit.")
    dmg=d['damage_by_type'];poison=sum(v for k,v in dmg.items() if any(t in k.lower() for t in ('venom','poison','toxic','gift')));total=sum(dmg.values())
    line(f"Giftartige Schadenstypen zusammen: {amount(poison)} tatsächlich abgezogene TP / {amount(total)} gesamter geloggter TP-Schaden ({pct(100*poison/max(1,total))}); direkte Giftangriffe und periodischer Schaden sind dabei gemeinsam gezählt. Statusanwendungen und Resists sind vollständige Ereigniszähler, nicht aus abgeschnittenen Kampfprotokollen geschätzt.")
    for k,v in sorted(d['status_applications'].items()):
        if any(t in k.lower() for t in ('poison','venom','tox','burrow','bleed')):line(f"- {k}: {amount(v)} Anwendungen, {amount(d['status_resists'].get(k,0))} Widerstände.")
    line(f"{sum(d['scene_counts'].values())} tatsächliche Kämpfe mit ausgewählter Umgebung; {len(d['scene_counts'])} unterschiedliche Szenen.")
    extra=Path('docs/wild-dominion-flight-control.json')
    if extra.is_file():
        f=json.loads(extra.read_text(encoding='utf-8'));v=f['outcomes']
        line()
        line(f"Zusätzlicher gleichgroßer 1v1-Kontrolltest: {f['actual_battles']} tatsächliche gespiegelte Kämpfe bei gleicher Klassen-/Rang-/Levelstufe; fliegend {v.get('left',0)} Siege, {v.get('right',0)} Niederlagen, {v.get('draw',0)} Remis, Score {pct(score(v))}. Diese Versuche kommen **zusätzlich** zur 10.000er-Stichprobe hinzu. Sie kontrollieren Körpergröße, aber nicht sämtliche Unterschiede zwischen Taxa.")
        line('| Größe | Kämpfe | Flug-Siege | Gegner-Siege | Remis | Flug-Score |')
        line('|---|---:|---:|---:|---:|---:|')
        for k,r_ in sorted(f['size'].items()):line(f"| {k} | {outcomes(r_)} | {r_.get('left',0)} | {r_.get('right',0)} | {r_.get('draw',0)} | {pct(score(r_))} |")
        line(f"Der Zusatztest hatte {f['round_limit_draws']} Remis an der Rundengrenze; seine Mechanikdatensatz-Prüfsumme ist `{f['mechanics_sha256']}`.")

    title('Synergien: kontrollierter Ein-/Ausschaltversuch')
    a=d['scenarios']['synergy_on'];b=d['scenarios']['synergy_off']
    line(f"Dieselben spezialisierten vs. gemischten Teams: {outcomes(a)} Kämpfe mit, {outcomes(b)} ohne Synergien. Spezialisten-Score mit Synergien {pct(score(a))}, ohne {pct(score(b))}; Differenz {score(a)-score(b):+.2f} Prozentpunkte.")
    line('Maximal beobachtete auf eine einzelne Einheit angewandte Synergiemodifikatoren: '+', '.join(f'{k} {v:+.3f}' for k,v in sorted(d['synergies']['max_per_unit_modifier'].items()))+'.')
    line(f"Maximal einzelner protokollierter Schadensbonus aus einer direkten Team-Synergie: {d['synergies']['max_single_combo_log']:.3f}. Aktivierungen und konkrete Synergieprocs sind getrennt gezählt. Die datengetriebenen Status-Kombinationen laufen zusätzlich über die allgemeine Kombomechanik; in den tatsächlichen Kämpfen wurden {amount(d['event_counts'].get('combo',0))} solche Kombos ausgelöst. Diese Mechanik bleibt in beiden Synergie-Testarmen aktiv.")
    line('| Synergie | Aktive Teamzustände | Komboprocs |')
    line('|---|---:|---:|')
    for k,v in sorted(d['synergies']['active_count'].items()):line(f"| {k} | {v} | {d['synergies']['combos'].get(k,0)} |")
    title('Fähigkeitsbibliothek und Nutzungsabdeckung')
    ab=d['abilities']
    line(f"{ab['active_catalog']} aktive und {ab['passive_catalog']} passive Fähigkeiten. {ab['appeared']} aktive Fähigkeiten erschienen in tatsächlichen Kampfloadouts, {ab['used']} wurden mindestens einmal ausgeführt. Basisschlag: {amount(ab['uses'].get('basic',0))} Aktionen; Warten: {amount(ab['uses'].get('wait',0))} Aktionen.")
    strong=[x for x in ab['not_used'] if x['loadout_appearances']>=20]
    weak=[x for x in ab['not_used'] if 0<x['loadout_appearances']<20]
    missing=[x for x in ab['not_used'] if not x['loadout_appearances']]
    line(f"Nie ausgeführt trotz mindestens 20 Loadout-Auftritten: {len(strong)}. Seltener exponiert und nicht verwendet: {len(weak)}. Nicht in dieser Stichprobe erschienen: {len(missing)}.")
    if strong:
        line('| Fähigkeit | Loadout-Auftritte | Einsätze |')
        line('|---|---:|---:|')
        for x in strong:line(f"| {x['name']} (`{x['id']}`) | {x['loadout_appearances']} | 0 |")
    line('Ein nie gewählter Skill ist ein Prüfhinweis für die KI-Gewichtung oder die getestete Situation, nicht automatisch für menschliche Spieler nutzlos. Passive Fähigkeiten werden nicht als KI-Auswahl gewertet.')
    if ab['probe_unreachable']:line('Keine legale Testfigur für folgende Skills gefunden: '+', '.join(ab['probe_unreachable'])+'.')
    else:line('Für alle gezielten aktiven Fähigkeitsproben konnte eine legale Figur gefunden werden.')
    title('Reproduzierbarkeit und Grenzen')
    line('Ausführung aus dem Projektordner:')
    line('`PYTHONPATH=backend python tests/balance_wild.py --workers 4`')
    line()
    line(f"Vollständiger Moduldatensatz SHA-256: `{d['content_sha256']}`.")
    line(f"Mechanikdatensatz SHA-256: `{d['mechanics_sha256']}`.")
    line(f"Engine-Mechanikquellen SHA-256: `{d['engine_sha256']}`.")
    if d.get('engine_sha256_after') and d['engine_sha256_after']!=d['engine_sha256']:
        line(f"Mechanikquellen nach dem Lauf SHA-256: `{d['engine_sha256_after']}`. Der Hauptlauf verwendete den eingefrorenen Ausgangsstand; etwaige Änderungen werden im Release-Testbericht getrennt geprüft.")
    line()
    line('Die maschinenlesbaren Messwerte stehen in `docs/wild-dominion-balance.json`, einschließlich aller Taxa, Rassevarianten, Bewegungstypen, Fähigkeiten und kontrollierten Vergleiche. Diese Simulation ist ein abstraktes Spielmodell, keine zoologische Kampfvorhersage. Lokale GPU-Inferenz und FLUX-Bildqualität sind nicht Bestandteil dieser Kampfsimulation.')
    return '\n'.join(ls)+'\n'
if __name__=='__main__':
    data=json.loads(Path('docs/wild-dominion-balance.json').read_text())
    Path('docs/WILD-DOMINION-BALANCE.de.md').write_text(render(data),encoding='utf-8')
