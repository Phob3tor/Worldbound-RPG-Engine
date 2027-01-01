"""Install the 1.19 authored starting distribution without touching other rules."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TABLE={
    "standard":[65,30,5,0,0,0],
    "elite":[0,65,30,5,0,0],
    "rare":[0,0,80,20,0,0],
    "epic":[0,0,0,85,15,0],
    "legendary":[0,0,0,0,90,10],
    "mythic":[0,0,0,0,0,100],
}
TARGET={"standard":3,"elite":4,"rare":4,"epic":5,"legendary":6}
for p in sorted([*(ROOT/"modules").glob("*/content/progression.json"),*(ROOT/"module-template").glob("*/content/progression.json")]):
    d=json.loads(p.read_text())
    d["recruitment"]={"rarity_probabilities":{token:{str(i+1):v for i,v in enumerate(values)} for token,values in TABLE.items()}}
    for token,target in TARGET.items():
        d["pity"][token][1]=target
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n")
    print(p.relative_to(ROOT))
