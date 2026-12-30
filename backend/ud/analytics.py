from collections import Counter,defaultdict
from fastapi import APIRouter,Depends
from sqlalchemy import select
from .db import Character,Job,Battle,Account,get_db
from .auth import account
from .rpg import stats
router=APIRouter(prefix="/api")
def count(items):return dict(Counter(items))
@router.get("/statistics")
def statistics(db=Depends(get_db),a:Account=Depends(account)):
    chars=list(db.scalars(select(Character).where(Character.owner==a.id,Character.enemy==False,Character.deleted==False)))
    jobs=list(db.scalars(select(Job).where(Job.owner==a.id,Job.payload["profile_avatar"].as_boolean().is_not(True),
                     Job.payload["flux_test"].as_boolean().is_not(True),Job.payload["llm_lab"].as_boolean().is_not(True),
                     Job.payload["private_art_plan"].as_string().is_(None))))
    battles=list(db.scalars(select(Battle).where(Battle.owner==a.id,Battle.status=="complete",Battle.mode!="training")))
    roster={"total":len(chars),"generated":sum(j.status=="complete" and not j.payload.get("test") and not j.payload.get("target") for j in jobs),"ranks":count(c.rank for c in chars),"original_ranks":count(c.state["original_rank"] for c in chars),"classes":count(c.archetype for c in chars),"levels":count(c.level//10*10 for c in chars),"genders":count(c.state["gender"] for c in chars),"promoted":sum(c.rank>c.state["original_rank"] for c in chars),"abilities":dict(Counter(id for c in chars for id in c.state.get("abilities",{})).most_common(20))}
    from .groupings import groups_for
    from .fame import view as fame_view
    group_counts=defaultdict(Counter)
    for c in chars:
        for k,v in groups_for(c.state).items():group_counts[k][v]+=1
    roster["groups"]={k:dict(v) for k,v in group_counts.items()}
    famous=[{"id":c.id,"name":c.name,**f} for c in chars if (f:=fame_view(c.state)) is not None]
    if famous:roster["fame"]={"total":sum(f["points"] for f in famous),"tiers":count(f["tier"]["id"] for f in famous),"strongest":sorted(famous,key=lambda f:-f["points"])[:10]}
    power=[{"id":c.id,"name":c.name,"power":stats(c.state)["power"],"battles":c.state["combat"]["battles"],"rank":c.rank} for c in chars]
    roster["average_power"]=round(sum(x["power"] for x in power)/max(1,len(power)),1);roster["strongest"]=sorted(power,key=lambda x:-x["power"])[:10];roster["most_played"]=sorted(power,key=lambda x:-x["battles"])[:10]
    wins=count(b.state.get("winner","draw") for b in battles);dt=Counter();uses=Counter();damage=0;heal=0;total_rounds=0;timeline=[]
    for b in sorted(battles,key=lambda x:x.created):
        st=b.state
        stages=st.get("raid",{}).get("stage_results",[]) if st.get("mode")=="raid" else []
        if stages:
            rounds=sum(r["rounds"] for r in stages)
            battle_damage=sum(sum(r["damage"].values()) for r in stages)
            battle_heal=sum(sum(r["healing"].values()) for r in stages)
            for r in stages:
                uses.update(r.get("uses",{}));dt.update(r.get("damage_types",{}))
        else:
            rounds=st["round"];battle_damage=sum(u["record"]["damage"] for u in st["units"]);battle_heal=sum(u["record"]["healing"] for u in st["units"])
            for u in st["units"]:uses.update(u["record"]["uses"])
            for event in st["log"]:
                if event["kind"]=="damage":dt[event.get("damage_type","other")]+=event.get("amount",0)
        damage+=battle_damage;heal+=battle_heal;total_rounds+=rounds
        timeline.append({"time":b.created,"winner":st.get("winner"),"rounds":rounds,"damage":battle_damage})
    combat={"total":len(battles),"wins":wins,"win_rate":round(100*wins.get("A",0)/max(1,len(battles)),1),"mean_rounds":round(total_rounds/max(1,len(battles)),2),"mean_damage":round(damage/max(1,len(battles)),1),"mean_healing":round(heal/max(1,len(battles)),1),"damage_types":dict(dt),"abilities":dict(uses.most_common(20)),"timeline":timeline[-200:]}
    def mean(k):
        vals=[j.result[k] for j in jobs if k in j.result];return round(sum(vals)/max(1,len(vals)),2)
    modes=count(j.payload.get("settings",{}).get("comfy_mode","unknown") for j in jobs)
    generation={"jobs":len(jobs),"status":count(j.status for j in jobs),"modes":modes,"portraits":sum(bool(j.result.get("portrait")) for j in jobs),"bios":sum(bool(j.result.get("identity")) for j in jobs),"mean_portrait":mean("portrait_seconds"),"mean_bio":mean("bio_seconds"),"mean_complete":round(sum(max(0,j.updated-j.created) for j in jobs if j.status=="complete")/max(1,sum(j.status=="complete" for j in jobs)),2),"profiles":count(v.get("profile","unknown") for j in jobs for v in j.result.get("metadata",{}).values() if isinstance(v,dict)),"errors":dict(Counter((j.error or "unknown")[:140] for j in jobs if j.status=="failed").most_common(10))}
    return {"roster":roster,"combat":combat,"generation":generation,"points":a.points,"training":a.training}
