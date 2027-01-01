#!/usr/bin/env python3
"""Merge authored independent Carnival translations; leave common keys intact."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODULE=ROOT/'modules/carnival_of_shadows'
LANGS=('en','de','fr','es','it')
dicts={k:{} for k in LANGS}
common={p[0]:dict(zip(LANGS[1:],p[1:])) for x in (ROOT/'frontend/src/translations.tsv').read_text(encoding='utf-8').splitlines() if len(p:=x.split('\t'))==5}
for file in sorted((ROOT/'scripts').glob('carnival-*-locales.json')):
    raw=json.loads(file.read_text())
    for lang in LANGS:
        for k,v in raw.get(lang,{}).items():
            if not isinstance(k,str) or not isinstance(v,str):raise ValueError(f'{file}: invalid locale string')
            if lang!='en' and k==v and k in common and common[k][lang]!=k:continue
            if k in dicts[lang] and v==k and dicts[lang][k]!=k:continue
            dicts[lang][k]=v
for lang,d in dicts.items():
    (MODULE/'locales'/f'{lang}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(lang,len(d),'entries;',sum(k!=v for k,v in d.items()),'non-identical')
