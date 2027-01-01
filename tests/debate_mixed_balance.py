"""Curated mixed-team check using actual legal schools and random unlocked skills."""
import collections,json,random
from pathlib import Path
from ud import combat
from ud.content import module_scope
from ud.module_registry import get_module
from ud.compatibility import matrix
from debate_complex_stress import character,finish,SEED,OFFENSE
import balance_wild as opt
r=get_module("the-grand-debate");assert r["valid"],r["errors"]
data=r["data"];rnd=random.Random(SEED+8);counts=collections.Counter();wins=collections.Counter();actions=collections.Counter()
with module_scope("the-grand-debate",data):
    compat=matrix(data)
    for faction,cl in [("stoics","teacher"),("skeptics","skeptic"),("stoics","logician")]:assert cl in compat[faction]["classes"],(faction,cl,compat[faction])
    mixed=[[character(rnd.randrange(1,2**30),cl,rank,level,faction) for faction,cl in [("stoics","teacher"),("skeptics","skeptic"),("stoics","logician")]] for rank,level in [(3,25),(4,50),(6,100)] for _ in range(3)]
    pure={rank:[character(rnd.randrange(1,2**30),cl,rank,level) for cl in OFFENSE] for rank,level in [(3,25),(4,50),(6,100)]}
    combat.ranked_actions=opt.cached_ranked
    topics=[t["id"] for t in data["combat_rules"]["debate"]["topics"]]
    for i in range(30):
        a=mixed[i%len(mixed)];b=rnd.sample(pure[a[0]["state"]["rank"]],3);seed=rnd.randrange(1,2**30)
        for side,(l,rr) in enumerate(((a,b),(b,a))):
            s=combat.make_battle(l,rr,seed,control="auto",max_rounds=35,debate_setup={"topic":topics[i%len(topics)],"format":"public"})
            finish(s,counts,i%10==0 and side==0);wins["draw" if s["winner"]=="draw" else "mixed" if (s["winner"]=="A")== (side==0) else "offense"]+=1
            mixed_side="A" if side==0 else "B"
            for u in s["units"]:
                k="mixed" if u["side"]==mixed_side else "offense"
                actions[k+"_impact"]+=u["record"]["damage"];actions[k+"_composure"]+=u["record"]["healing"]
                for aid,n in u["record"]["uses"].items():
                    actions[k+"_generic" if aid.startswith("debate_") and aid not in s["abilities"] else k+"_authored_or_basic"]+=n
                if k=="mixed":actions["class_"+u["archetype"]+"_impact"]+=u["record"]["damage"];actions["class_"+u["archetype"]+"_composure"]+=u["record"]["healing"]
        if (i+1)%10==0:print("pairs",i+1,dict(wins),flush=True)
d={"completed_fights":sum(wins.values()),"wins":dict(wins),"aggregate":dict(counts),"contribution":dict(actions)}
Path("docs/debate-mixed-balance.json").write_text(json.dumps(d,indent=2)+"\n");print(d,flush=True)
