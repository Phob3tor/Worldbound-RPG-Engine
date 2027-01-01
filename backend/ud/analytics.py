"""Profile statistics, streamed without a stale cross-profile response cache."""
from collections import Counter,defaultdict,deque
from fastapi import APIRouter,Depends
from sqlalchemy import select
from .db import Character,Job,Battle,Account,get_db
from .auth import account
from .rpg import stats
router=APIRouter(prefix="/api")
def count(items):return dict(Counter(items))

def _top(rows,item,key,limit=10):
    # Input-order tie behaviour matches the prior stable full-list sort.
    if len(rows)<limit or item[key]>rows[-1][key]:
        rows.append(item);rows.sort(key=lambda x:-x[key])
        if len(rows)>limit:rows.pop()

@router.get("/statistics")
def statistics(db=Depends(get_db),a:Account=Depends(account)):
    from .groupings import groups_for
    from .fame import view as fame_view
    # SQL projections avoid retaining the complete ORM identity map. Stream
    # bounded chunks; counters are limited by the authored module catalogs,
    # and top lists/timeline by their existing API limits.
    chars=db.execute(select(Character.id,Character.name,Character.rank,Character.level,Character.archetype,Character.state)
                     .where(Character.owner==a.id,Character.enemy==False,Character.deleted==False)
                     .execution_options(yield_per=128))
    ranks=Counter();original=Counter();classes=Counter();levels=Counter();genders=Counter();abilities_count=Counter()
    group_counts=defaultdict(Counter);strongest=[];most_played=[];famous_top=[];famous_tiers=Counter()
    total=promoted=total_power=famous_total=famous_count=0
    for cid,name,rank,level,archetype,state in chars:
        total+=1;ranks[rank]+=1;original[state["original_rank"]]+=1;classes[archetype]+=1
        levels[level//10*10]+=1;genders[state["gender"]]+=1;promoted+=rank>state["original_rank"]
        abilities_count.update(iter(state.get("abilities",{})))
        # Preserve the old Counter(id for ... in state.get("abilities", {})) semantics.
        for k,v in groups_for(state).items():group_counts[k][v]+=1
        f=fame_view(state)
        if f is not None:
            famous_count+=1;famous_total+=f["points"];famous_tiers[f["tier"]["id"]]+=1
            _top(famous_top,{"id":cid,"name":name,**f},"points")
        power=stats(state)["power"];total_power+=power
        item={"id":cid,"name":name,"power":power,"battles":state["combat"]["battles"],"rank":rank}
        _top(strongest,item,"power");_top(most_played,item,"battles")
    roster={"total":total,"generated":0,"ranks":dict(ranks),"original_ranks":dict(original),"classes":dict(classes),
            "levels":dict(levels),"genders":dict(genders),"promoted":promoted,"abilities":dict(abilities_count.most_common(20)),
            "groups":{k:dict(v) for k,v in group_counts.items()},"average_power":round(total_power/max(1,total),1),
            "strongest":strongest,"most_played":most_played}
    if famous_count:roster["fame"]={"total":famous_total,"tiers":dict(famous_tiers),"strongest":famous_top}
    battles=db.execute(select(Battle.state,Battle.created).where(Battle.owner==a.id,Battle.status=="complete",Battle.mode!="training")
                       .order_by(Battle.created).execution_options(yield_per=64))
    wins=Counter();dt=Counter();uses=Counter();damage=0;heal=0;total_rounds=0;total_battles=0;timeline=deque(maxlen=200)
    for st,created in battles:
        total_battles+=1;wins[st.get("winner","draw")]+=1
        stages=st.get("raid",{}).get("stage_results",[]) if st.get("mode")=="raid" else []
        if stages:
            rounds=sum(r["rounds"] for r in stages)
            battle_damage=sum(sum(r["damage"].values()) for r in stages)
            battle_heal=sum(sum(r["healing"].values()) for r in stages)
            for r in stages:uses.update(r.get("uses",{}));dt.update(r.get("damage_types",{}))
        else:
            rounds=st["round"];battle_damage=sum(u["record"]["damage"] for u in st["units"]);battle_heal=sum(u["record"]["healing"] for u in st["units"])
            for u in st["units"]:uses.update(u["record"]["uses"])
            for event in st["log"]:
                if event["kind"]=="damage":dt[event.get("damage_type","other")]+=event.get("amount",0)
        damage+=battle_damage;heal+=battle_heal;total_rounds+=rounds
        timeline.append({"time":created,"winner":st.get("winner"),"rounds":rounds,"damage":battle_damage})
    combat={"total":total_battles,"wins":dict(wins),"win_rate":round(100*wins.get("A",0)/max(1,total_battles),1),
            "mean_rounds":round(total_rounds/max(1,total_battles),2),"mean_damage":round(damage/max(1,total_battles),1),
            "mean_healing":round(heal/max(1,total_battles),1),"damage_types":dict(dt),"abilities":dict(uses.most_common(20)),"timeline":list(timeline)}
    jobs=db.execute(select(Job.status,Job.payload,Job.result,Job.error,Job.created,Job.updated)
                    .where(Job.owner==a.id,Job.payload["profile_avatar"].as_boolean().is_not(True),
                           Job.payload["flux_test"].as_boolean().is_not(True),Job.payload["llm_lab"].as_boolean().is_not(True),
                           Job.payload["private_art_plan"].as_string().is_(None)).execution_options(yield_per=128))
    status=Counter();modes=Counter();profiles=Counter();errors=Counter();n=portraits=bios=completed=0;duration=0
    measure_sums=Counter();measure_counts=Counter()
    for state,payload,result,error,created,updated in jobs:
        n+=1;status[state]+=1;modes[payload.get("settings",{}).get("comfy_mode","unknown")]+=1
        portraits+=bool(result.get("portrait"));bios+=bool(result.get("identity"))
        if state=="complete":
            completed+=1;duration+=max(0,updated-created)
            roster["generated"]+=not payload.get("test") and not payload.get("target")
        if state=="failed":errors[(error or "unknown")[:140]]+=1
        profiles.update(v.get("profile","unknown") for v in result.get("metadata",{}).values() if isinstance(v,dict))
        for k in ("portrait_seconds","bio_seconds"):
            if k in result:measure_sums[k]+=result[k];measure_counts[k]+=1
    def mean(k):return round(measure_sums[k]/max(1,measure_counts[k]),2)
    generation={"jobs":n,"status":dict(status),"modes":dict(modes),"portraits":portraits,"bios":bios,
                "mean_portrait":mean("portrait_seconds"),"mean_bio":mean("bio_seconds"),"mean_complete":round(duration/max(1,completed),2),
                "profiles":dict(profiles),"errors":dict(errors.most_common(10))}
    return {"roster":roster,"combat":combat,"generation":generation,"points":a.points,"training":a.training}
