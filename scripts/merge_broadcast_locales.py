#!/usr/bin/env python3
"""Merge the independent Last Broadcast localization fragments into five
existing engine dictionaries. Identical-English fallback entries do not
override the common translation table. Print auditable content coverage."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
MODULE=ROOT/'modules/last_broadcast'
LANGS=('en','de','fr','es','it')
dictionaries={lang:{} for lang in LANGS}
# UI keys used across worlds continue to be supplied by the common TSV.
common={line[0]:dict(zip(LANGS[1:],line[1:])) for x in (ROOT/'frontend/src/translations.tsv').read_text(encoding='utf-8').splitlines() if len(line:=x.split('\t'))==5}
fragments=sorted((ROOT/'scripts').glob('broadcast-*-locales.json'))
for file in fragments:
    raw=json.loads(file.read_text())
    for lang in LANGS:
        for key,value in raw.get(lang,{}).items():
            if not isinstance(key,str) or not isinstance(value,str):raise ValueError(f'{file}: invalid locale string')
            if lang!='en' and key==value and key in common and common[key][lang]!=key:continue
            dictionaries[lang][key]=value
# Status descriptions are mechanically derived from their authored effects.
# Translate the label and numeric modifier explicitly in every language.
labels={
 'attack':('Angriff','Attaque','Ataque','Attacco'),
 'defense':('Verteidigung','Défense','Defensa','Difesa'),
 'damage taken':('erlittener Schaden','dégâts reçus','daño recibido','danno subito'),
 'initiative':('Initiative','Initiative','Iniciativa','Iniziativa'),
 'accuracy':('Genauigkeit','Précision','Precisión','Precisione'),
 'status resistance':('Statusresistenz','Résistance aux états','Resistencia a estados','Resistenza agli stati'),
 'crit':('kritische Trefferchance','chance critique','probabilidad crítica','probabilità critica'),
 'evasion':('Ausweichen','Esquive','Evasión','Schivata'),
 'status accuracy':('Statusgenauigkeit','Précision des états','Precisión de estados','Precisione degli stati'),
 'healing':('Heilung','Soins','Curación','Cura'),
 'The effect is temporary and uses bounded engine rules.':('Der Effekt ist vorübergehend und folgt begrenzten Spielregeln.','L’effet est temporaire et suit des règles de jeu limitées.','El efecto es temporal y sigue reglas de juego limitadas.','L’effetto è temporaneo e segue regole di gioco limitate.')
}
import re
for row in json.loads((MODULE/'content/status_effects.json').read_text()):
    name=row['name'];desc=row.get('description','')
    if not desc.startswith(name+': '):continue
    for i,lang in enumerate(LANGS[1:]):
        if desc in dictionaries[lang]:continue
        detail=desc[len(name)+2:]
        if detail in labels:detail=labels[detail][i]
        else:
            detail='; '.join(labels.get(m.group(1),(m.group(1),)*4)[i]+' '+m.group(2) if (m:=re.fullmatch(r'(.+?) ([+-][0-9]+%)',c)) else c for c in detail.split('; '))
        dictionaries[lang][desc]=dictionaries[lang].get(name,name)+': '+detail
# Generated adversary epithets are readable lore names rather than English
# placeholders. Translate the authored color + kind compounds; keep ordinary
# character first/last names intact.
colors={
 'Azure':('Azurblauer','azur','azur','azzurro'),'Blueglass':('Blaugläserner','de verre bleu','de vidrio azul','di vetro blu'),
 'Cobalt':('Kobaltblauer','cobalt','cobalto','cobalto'),'Copper':('Kupferner','de cuivre','de cobre','di rame'),
 'Copperlight':('Kupferleuchtender','aux reflets cuivrés','de reflejos cobrizos','dai riflessi ramati'),
 'Coral':('Korallfarbener','corail','coral','corallo'),'Crimson':('Karmesinroter','cramoisi','carmesí','cremisi'),
 'Cyan':('Cyanfarbener','cyan','cian','ciano'),'Fuchsia':('Fuchsiafarbener','fuchsia','fucsia','fucsia'),
 'Golden':('Goldener','doré','dorado','dorato'),'Indigo':('Indigofarbener','indigo','índigo','indaco'),
 'Ivory':('Elfenbeinfarbener','ivoire','marfil','avorio'),'Lemon':('Zitronengelber','citron','limón','limone'),
 'Magenta':('Magentafarbener','magenta','magenta','magenta'),'Mercury':('Quecksilberfarbener','de mercure','de mercurio','di mercurio'),
 'Mint':('Mintgrüner','menthe','menta','menta'),'Neon':('Neonfarbener','néon','neón','neon'),
 'Peach':('Pfirsichfarbener','pêche','melocotón','pesca'),'Plum':('Pflaumenfarbener','prune','ciruela','prugna'),
 'Silver':('Silberner','argenté','plateado','argentato'),'Tangerine':('Mandarinenfarbener','mandarine','mandarina','mandarino'),
 'Velvet':('Samtener','de velours','de terciopelo','di velluto'),'Violet':('Violetter','violet','violeta','viola')
}
kinds={
 'Miniature Wanderer':('Miniaturwanderer','voyageur miniature','viajero en miniatura','viandante in miniatura'),
 'Reel Walker':('Spulenwanderer','marcheur de bobine','caminante de bobina','viandante delle bobine'),
 'Snow Sprite':('Bildrauschgeist','esprit de neige vidéo','espíritu de nieve televisiva','folletto della neve televisiva'),
 'Spectral Performer':('Spektraldarsteller','artiste spectral','artista espectral','artista spettrale'),
 'Bounce Sprite':('Hüpfgeist','lutin bondissant','duende saltarín','folletto saltellante'),
 'Colour Wedge':('Farbkeil','coin chromatique','bloque cromático','cuneo cromatico'),
 'Dialbot':('Drehknopfroboter','robot à cadran','robot de dial','robot a manopola'),
 'Puppet Host':('Puppenmoderator','présentateur-marionnette','presentador títere','presentatore marionetta'),
 'Frame Shard':('Bildsplitter','fragment d’image','fragmento de imagen','frammento d’immagine'),
 'Practical Creature':('Maskenkreatur','monstre d’effets pratiques','monstruo de efectos prácticos','mostro di effetti pratici'),
 'Living Prop':('Requisitengeist','accessoire vivant','atrezo viviente','oggetto di scena vivente'),
 'Package Mascot':('Verpackungsmaskottchen','mascotte d’emballage','mascota de envase','mascotte della confezione')
}
def authored_names(value):
    if isinstance(value,dict):
        if isinstance(value.get('name'),str):yield value['name']
        for v in value.values():
            if isinstance(v,(dict,list)):yield from authored_names(v)
    elif isinstance(value,list):
        for v in value:yield from authored_names(v)
campaign=MODULE/'content/campaign.json'
if campaign.exists():
    for name in set(authored_names(json.loads(campaign.read_text()))):
        m=re.fullmatch(r'The (\w+) (.+?)( \d+)?',name)
        if not m or m[1] not in colors or m[2] not in kinds:continue
        color,kind,num=colors[m[1]],kinds[m[2]],m[3] or ''
        for i,lang in enumerate(LANGS[1:]):
            if name in dictionaries[lang]:continue
            dictionaries[lang][name]=(f'{color[i]} {kind[i]}' if lang=='de' else f'{("Le","El","Il")[i-1]} {kind[i]} {color[i]}')+num
# Local terms take precedence in the established module config loader;
# include no duplicate aliases that would mask the common table.
for lang,strings in dictionaries.items():
    (MODULE/'locales'/f'{lang}.json').write_text(json.dumps(strings,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(lang,len(strings),'entries;',sum(k!=v for k,v in strings.items()),'non-identical')
# Translation readiness remains measurable; untranslated literary text is
# explicitly allowed to use the original English fallback, not pseudo-localized.
def fields(value,field):
    if isinstance(value,dict):
        for k,v in value.items():
            if k==field and isinstance(v,str) and v.strip():
                yield v
            elif isinstance(v,(dict,list)):yield from fields(v,field)
    elif isinstance(value,list):
        for v in value:yield from fields(v,field)
term=json.loads((MODULE/'config/theme.json').read_text())['terminology']
for cat in ('classes','abilities','status_effects','species','factions','individualization','equipment','campaign','fame','broadcast_production','expedition_journeys','discovery_museum'):
    p=MODULE/'content'/f'{cat}.json'
    if not p.exists():continue
    data=json.loads(p.read_text())
    for field in ('name','description'):
        keys=set(fields(data,field))
        if not keys:continue
        coverage=[]
        for lang in LANGS[1:]:
            found={k for k in keys if k in term.get(lang,{}) or (k in dictionaries[lang] and dictionaries[lang][k]!=k) or (k in common and common[k][lang]!=k)}
            coverage.append(f'{lang} {len(found)}/{len(keys)}')
        print(cat,field,'; '.join(coverage))
