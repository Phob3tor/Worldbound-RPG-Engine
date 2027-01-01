"""Measure primary theme contrast and minimally repair failing gradient endpoints."""
from pathlib import Path
import math,json
ROOT=Path(__file__).resolve().parents[1]
def rgb(s):
 s=s.lstrip('#');s=''.join(c*2 for c in s) if len(s)==3 else s[:6]
 return tuple(int(s[i:i+2],16) for i in [0,2,4])
def light(s):
 return sum(k*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,k in zip([v/255 for v in rgb(s)],[.2126,.7152,.0722]))
def ratio(a,b):
 x,y=sorted((light(a),light(b)));return (y+.05)/(x+.05)
def improve(bg,fg,minimum=4.65):
 if ratio(bg,fg)>=minimum:return bg
 edge=0 if light(fg)>.35 else 255
 colors=rgb(bg)
 for i in range(1,101):
  n='#'+''.join(f'{round(x+(edge-x)*i/100):02x}' for x in colors)
  if ratio(n,fg)>=minimum:return n
 return bg
DEFAULT={'background':'#111014','text':'#e7e4df','accent':'#d5b274','panel':'#1b1920','sidebar':'#17151c','header':'#201b24','muted':'#b5abb7','buttonText':'#17131a','buttonStart':'#d2b37a','buttonEnd':'#a27946'}
report=[]
for p in sorted((ROOT/'modules').iterdir()):
 if not p.is_dir() or not (p/'manifest.json').exists():continue
 filename=p/'config/theme.json';data=json.loads(filename.read_text());t={**DEFAULT,**data['theme']}
 before=min(ratio(t['buttonText'],t[k]) for k in ('buttonStart','buttonEnd'))
 change={}
 for k in ('buttonStart','buttonEnd'):
  if ratio(t['buttonText'],t[k])<4.5:
   old=t[k];new=improve(old,t['buttonText']);change[k]=[old,new];data['theme'][k]=new;t[k]=new
 if change:filename.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 report.append(dict(module=p.name,text_bg=round(ratio(t['text'],t['background']),2),text_panel=round(ratio(t['text'],t['panel']),2),muted_panel=round(ratio(t['muted'],t['panel']),2),accent_sidebar=round(ratio(t['accent'],t['sidebar']),2),button_before=round(before,2),button_after=round(min(ratio(t['buttonText'],t[k]) for k in ('buttonStart','buttonEnd')),2),changed=change))
assert len(report)==21
assert all(min(r['text_bg'],r['text_panel'],r['muted_panel'],r['accent_sidebar'],r['button_after'])>=4.5 for r in report)
(ROOT/'test-output/fluid-contrast.json').write_text(json.dumps(report,indent=2)+'\n')
for r in report:print(r['module'],r['button_before'],'→',r['button_after'],r['changed'])
