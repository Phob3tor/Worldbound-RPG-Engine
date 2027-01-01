"""Actual strict alternative goals, deterministic non-LLM adjudication."""
import collections,json,random
from pathlib import Path
from ud import combat,debate
from ud.content import module_scope
from ud.module_registry import get_module
from debate_complex_stress import character,goal,finish,SEED
import balance_wild as opt
r=get_module("the-grand-debate");assert r["valid"],r["errors"];d=r["data"];rnd=random.Random(SEED+12);counts=collections.Counter();results={}
with module_scope("the-grand-debate",d):
    pool=[character(rnd.randrange(1,2**30),cl,4,50) for cl in ("teacher","skeptic","logician","mediator","orator","rhetorician")]
    combat.ranked_actions=opt.cached_ranked
    topics=[x["id"] for x in d["combat_rules"]["debate"]["topics"]]
    goals={"arguments_completed":2,"evidence_at_least":7,"coherence_at_least":10,"insight_at_least":7,"fallacies_identified":1,"corrections_made":1,"audience_at_least":8,"shared_understanding":10,"position_held":3}
    for ix,(kind,n) in enumerate(goals.items()):
        results[kind]={"attempts":0,"success":0}
        for j in range(5):
            s=combat.make_battle(pool[:3],pool[3:],rnd.randrange(1,2**30),control="auto",max_rounds=30,
              debate_setup={"topic":topics[(ix+j)%len(topics)],"format":"symposium" if kind=="shared_understanding" else "logical","cooperative":kind=="shared_understanding"},operation_setup={"objectives":[goal(kind,n)],"allow_defeat":False})
            finish(s,counts,j==0);results[kind]["attempts"]+=1
            if s["winner"]=="A":
                assert s["operation"]["reason"]=="objective_completed" and all(o["complete"] for o in s["operation"]["objectives"])
                results[kind]["success"]+=1
        print(kind,results[kind],flush=True)
d={"goals":results,"aggregate":dict(counts)}
Path("docs/debate-objectives-stress.json").write_text(json.dumps(d,indent=2)+"\n")
print(d,flush=True)
