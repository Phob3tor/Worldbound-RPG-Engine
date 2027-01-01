"""Measured fictional RPG audit report, no realistic weapon model or advice."""
from pathlib import Path
import json
from render_wild_balance import outcomes,score,pct,amount

def render(raw):
    lines=['# Dead Man’s Frontier – Balancing und Duell-Audit','',
        'Ausschließlich virtuelle RPG-Zahlen und serverseitige Spielregeln. Das taktische Duellsystem wird als abstrakte rundenbasierte Spielmechanik ausgewertet, nicht als reale Technik oder Anleitung. Alle Ergebnisse stammen aus vollständigen tatsächlichen Engine-Ausführungen. Keine interpolierten, geschätzten oder analytisch ermittelten Sieger.',
        '',f"**{amount(raw['combat']['actual_battles'])} tatsächliche normale Kämpfe und {amount(raw['duels']['actual_battles'])} tatsächliche zusätzliche Duelle.**",
        f"Darüber hinaus {raw['combat']['additional_equivalence_battles']} tatsächliche vollständige Zustandsvergleiche vorab, nicht in der Hauptzahl enthalten. Seed {raw['combat']['seed']}, {raw['combat']['profiles']} legale Charakterprototypen; {raw['combat']['taxa']} Unterartenkombinationen; {raw['combat']['classes']} Klassen. Paarungen wurden mit gleichem Seed tatsächlich gespiegelt. Kurzlebige Memoisierung ausschließlich reiner KI-Bewertungen und gleicher Startzustände, kontrolliert durch vollständige Gleichheitstests (Zeitstempel ausgenommen)."]
    def line(s=''):lines.append(s)
    def title(s):line();line('## '+s);line()
    def table(name,rows,controlled=None,prefix=''):
        line();line('### '+name);line();line('| ID | Auftritte | Siege | Niederlagen | Remis | Score | Kontrolliert (n / Score) |');line('|---|---:|---:|---:|---:|---:|---:|')
        for k,r in sorted(rows.items(),key=lambda x:-score(x[1],'wins','losses','draws')):
            cr=(controlled or {}).get(prefix+k,{});cn=sum(cr.values())
            line(f"| {k} | {sum(r.values())} | {r.get('wins',0)} | {r.get('losses',0)} | {r.get('draws',0)} | {pct(score(r,'wins','losses','draws'))} | {cn} / {pct(score(cr,'wins','losses','draws')) if cn else '–'} |")
    for key,d in raw.items():
        title('Normale Kämpfe' if key=='combat' else 'Eigenständige taktische Duelle')
        r=d['rounds'];line(f"{amount(d['actual_battles'])} abgeschlossene Kämpfe, {amount(d['unique_matchups'])} unterschiedliche Ausgangsaufstellungen; {amount(d['actions'])} ausgeführte Spielaktionen. {d['elapsed_seconds']:.1f} Sekunden mit {d['workers']} Worker-Prozessen. ∅ {r['mean']} Runden, Median {r['median']}, P95 {r['p95']}, max. {r['max']}; {r['round_limit_draws']} Remis am konfigurierten Rundenlimit ({100*r['round_limit_draws']/d['actual_battles']:.2f} %). Dies sind beendete, endliche Kämpfe, keine Endlosschleifen.")
        line('Teamgrößen: '+', '.join(f'{k}: {v}' for k,v in sorted(d['team_sizes'].items()))+'.')
        line('| Szenario | Kämpfe | Links | Rechts | Remis | Score links | ∅ Runden |');line('|---|---:|---:|---:|---:|---:|---:|')
        for k,v in sorted(d['scenarios'].items()):line(f"| {k} | {outcomes(v)} | {v.get('left',0)} | {v.get('right',0)} | {v.get('draw',0)} | {pct(score(v))} | {r['per_scenario_mean'][k]} |")
        table('Klassenrollen',d['by_class'],d['controlled_focal_comparisons'],'matched_class:' if key=='combat' else 'duel_class:')
        table('Spezies',d['by_species'],None)
        table('Sekundäre Gruppenzugehörigkeiten',d['by_allegiance'],None)
        table('Ränge',d['by_rank'],d['controlled_focal_comparisons'],'rank:')
        line('Score = (Siege + ½ Remis) / Auftritte. Gruppen-/Klassensummen enthalten gemischte Teamauftritte und sind nicht unabhängige Einzelkämpfe. Der kontrollierte Klassenvergleich hält dieselbe Grundidentität, Rang, Level und Begleiter so weit wie möglich gleich. Supportrollen sind einzeln nicht zwingend ebenso nützlich wie im Team.')
        title(('Normalkampf' if key=='combat' else 'Duell')+' – zeitliche Umgebungszustände')
        line('| Zustand | Kämpfe | Links | Rechts | Remis | Score links |');line('|---|---:|---:|---:|---:|---:|')
        for k,v in sorted(d['by_phase'].items()):line(f"| {k} | {outcomes(v)} | {v.get('left',0)} | {v.get('right',0)} | {v.get('draw',0)} | {pct(score(v))} |")
        line('Höchste tatsächlich beobachtete absolute Zeitmodifikatoren: '+', '.join(f'{k}: {v:.3f}' for k,v in sorted(d['time_mod_peak'].items()))+'.')
        line('Höchste tatsächlich beobachtete absolute Zeit-Regenerationskorrekturen: '+', '.join(f'{k}: {v}' for k,v in sorted(d['time_regen_peak'].items()))+'.')
        if d['paired_phase_outcome_transitions']:
            line('Gleiche Ausgangsaufstellungen und Seeds, mit tatsächlich geändertem Zeitpunkt erneut gespielt. Ein Wechsel des Ausgangs ist kein automatischer Beweis eines unausgeglichenen Bonus; beide Seiten erhalten ihre tatsächlich zulässigen Boni.')
            line('| Zustand A gegen B | Gepaarte Ergebnisse | Geänderter Ausgang |');line('|---|---:|---:|')
            for k,v in sorted(d['paired_phase_outcome_transitions'].items()):line(f"| {k} | {sum(v.values())} | {sum(n for l,n in v.items() if l.split('→')[0]!=l.split('→')[1])} |")
        title(('Normalkampf' if key=='combat' else 'Duell')+' – Pakte und Relikte')
        for scenario,label in [('pact','Pakte'),('curse','Verfluchte Ausrüstung'),('duel_pact','Pakte'),('duel_curse','Verfluchte Ausrüstung')]:
            if not d['specific'].get(scenario):continue
            line('**'+label+'** – gleiche Grundidentität; bei Relikten gleiches Ausrüstungs-/Seltenheitsbudget und echte alternative reguläre Ausrüstung, bei Pakten derselbe Charakter mit gültig ausgewählter Bindung vs. ohne Bindung.')
            line('| ID | Kämpfe | Links | Rechts | Remis | Score links |');line('|---|---:|---:|---:|---:|---:|')
            for k,v in sorted(d['specific'][scenario].items()):line(f"| {k} | {outcomes(v)} | {v.get('left',0)} | {v.get('right',0)} | {v.get('draw',0)} | {pct(score(v))} |")
        title(('Normalkampf' if key=='combat' else 'Duell')+' – Beendigung, Kontrolle und Ressourcen')
        z=d['control_bounds'];line(f"Tatsächliche Kontroll-Skip-Ereignisse: {amount(z.get('skip_events',0))}; höchste Folge ohne normale Aktion eines Spielers: {z.get('max_skip_streak',0)}; tatsächliche Extra-Aktionsereignisse: {amount(z.get('extra_actions',0))}; Wiederbelebungen: {amount(z.get('revivals',0))}. Höchste beobachtete Anzahl regulär geloggter Aktionen eines Spielers in einer Runde: {z.get('max_actions_per_unit_round',0)}. Ressourcen-, Lebenspunkte-, Aktionspunkte-, Status-/Stapel- und Wiederbelebungsgrenzen geprüft.")
        line('**Abstrakte Spielressourcen:** '+', '.join(f"{k}: Maximum {v}; Änderungen {amount(d['pool_changes'].get(k,0))}" for k,v in sorted(d['pool_peak'].items()))+'.')
        line('Höchste kombinierte Teamsynergie-Modifikatoren: '+', '.join(f'{k}: {v:+.3f}' for k,v in sorted(d['synergies']['max_per_unit_modifier'].items()))+'.')
        if key=='duels':
            line('Absolute Seitenbilanz: '+', '.join(f'{k}: {v}' for k,v in sorted(d['absolute_side_outcomes'].items()))+'.')
            line('Identischer Charakter auf beiden Seiten, unabhängig gespiegelt: '+', '.join(f'{k}: {v}' for k,v in sorted(d['side_by_scenario']['duel_identical'].items()))+'.')
            line('Tatsächliche taktische Duellereignisse: '+', '.join(f'{k}: {v}' for k,v in sorted(d['duel_events'].items()))+'.')
            line('Die Duelle wurden im echten eigenständigen Duellmodus erstellt und mit regulären Autoritätsfunktionen durchgeführt; normale 1v1-Kämpfe zählen nicht als Duelle.')
        a=d['abilities'];line(f"{a['active_catalog']} aktive und {a['passive_catalog']} passive Fähigkeiten. {a['appeared']} aktive Skills in legalen Start-Loadouts, {a['used']} tatsächlich ausgewählt. Nie gewählt trotz mindestens 20 Auftritten: {sum(x['loadout_appearances']>=20 for x in a['not_used'])}. ")
        for x in a['not_used']:
            if x['loadout_appearances']>=20:line(f"- {x['name']} (`{x['id']}`), {x['loadout_appearances']} Loadout-Auftritte.")
        if a['probe_unreachable']:line('Keine legale Testfigur für gezielte Probe gefunden: '+', '.join(a['probe_unreachable']))
        line('Nicht ausgewählte Skills sind ein Hinweis auf die untersuchte KI-/Kampfsituation, kein automatischer Beweis für Nutzlosigkeit. Passive Skills werden nicht als aktive KI-Wahl gezählt.')
    title('Reproduzierbarkeit und Grenzen')
    d=raw['combat'];line('`PYTHONPATH=backend python tests/balance_frontier.py --workers 5`');line('`PYTHONPATH=backend python tests/render_frontier_balance.py`')
    line(f"Inhalts-SHA-256: `{d['content_sha256']}`. Mechanik-SHA-256: `{d['mechanics_sha256']}`. Engine-SHA-256: `{d['engine_sha256']}`. Nach dem Lauf: `{raw['duels']['engine_sha256_after']}`.")
    line('Maschinenlesbarer Bericht: `docs/dead-mans-frontier-balance.json`. Darin stehen weitere Rang-/Level-/Teamgrößen-Strata, Fähigkeiten, Statusereignisse und exakte Phasenübergangszahlen. Die Spiel-KI wurde verwendet, keine lokale FLUX-/LLM-Inferenz; Hardware-/Bildtests sind getrennt.')
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    p=Path('docs');raw=json.loads((p/'dead-mans-frontier-balance.json').read_text());(p/'DEAD-MANS-FRONTIER-BALANCE.de.md').write_text(render(raw),encoding='utf-8')
