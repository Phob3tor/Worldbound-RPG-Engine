"""Versioned battle telemetry: exact counters, independent of reward settlement.

Shield layers are credited FIFO to their actual provider. Initial encounter
modifiers have no provider; they count as absorbed on the recipient, but never
inflate a character's MVP score. Older snapshots have no extended telemetry,
so their unknown fields are null rather than guessed from a truncated log.
"""
from copy import deepcopy

VERSION=1
EXTENDED=("healing_received","shield_absorbed","shield_damage","shield_provided","shield_granted","revives","revive_hp","cleanses","dispels","turns_denied","control_credit","misses")
LEGACY=("damage","taken","healing","kills","crits","effects","actions")
FIELDS=LEGACY+EXTENDED


def initialize_report(state,opening_shields=None):
    state["report_version"]=VERSION
    state["report_stages"]=[]
    for unit in state["units"]:
        initial=max(0,unit["shield"])
        attributed=min(initial,max(0,(opening_shields or {}).get(unit["id"],initial)))
        unit["metrics"]={k:0 for k in EXTENDED}
        unit["metrics"]["shield_granted"]=attributed
        unit["shield_layers"]=[{"provider":unit["id"],"amount":attributed}] if attributed else []
        if initial>attributed:unit["shield_layers"].append({"provider":None,"amount":initial-attributed})


def bump(unit,key,amount=1):
    if unit is not None and "metrics" in unit and key in unit["metrics"]:
        unit["metrics"][key]+=amount


def sync_shield(unit,provider=None):
    """Reconcile a direct shield mutation; unknown/environment gains get no credit.

    This is also called after encounter setup, before the first turn. Trimming
    removes newest layers first; consuming damage removes oldest layers first.
    Number of retained positive layers is bounded by the current shield HP.
    """
    if "metrics" not in unit:return
    layers=unit["shield_layers"]
    difference=max(0,unit["shield"])-sum(x["amount"] for x in layers)
    if difference>0:
        key=provider["id"] if provider else None
        if layers and layers[-1]["provider"]==key:layers[-1]["amount"]+=difference
        else:layers.append({"provider":key,"amount":difference})
        bump(provider,"shield_granted",difference)
    elif difference<0:
        excess=-difference
        while excess and layers:
            removed=min(excess,layers[-1]["amount"])
            layers[-1]["amount"]-=removed;excess-=removed
            if not layers[-1]["amount"]:layers.pop()


def absorb_shield(state,target,source,amount):
    if "metrics" not in target:return
    sync_shield(target)
    bump(target,"shield_absorbed",amount)
    bump(source,"shield_damage",amount)
    layers=target["shield_layers"]
    outstanding=amount
    while outstanding and layers:
        layer=layers[0]
        absorbed=min(outstanding,layer["amount"])
        layer["amount"]-=absorbed;outstanding-=absorbed
        provider=next((x for x in state["units"] if x["id"]==layer["provider"]),None)
        bump(provider,"shield_provided",absorbed)
        if not layer["amount"]:layers.pop(0)


def denied_turn(state,target,effect):
    source=next((x for x in state["units"] if x["id"]==effect.get("source")),None)
    # Count exactly a skipped opposing turn, not simply attempts to stun.
    if source and source["side"]!=target["side"]:
        bump(source,"turns_denied")
        bump(source,"control_credit",round(target["max_hp"]*.1))


def _snapshot_unit(unit):
    r=unit.get("record",{})
    metrics=unit.get("metrics",{})
    values={k:r.get(k) for k in LEGACY if k!="actions"}
    uses=r.get("uses")
    values["actions"]=sum(uses.values()) if isinstance(uses,dict) else None
    values.update({k:metrics.get(k) for k in EXTENDED})
    row={k:unit.get(k) for k in ("id","character","name","archetype","side","rank","level","hp","max_hp")}|{"values":values}
    if unit.get("summon"):row.update({k:unit.get(k) for k in ("summon","summon_id","owner_unit","summon_departed")})
    return row


def snapshot(state):
    return {"stage":state.get("wave",1),"name":state.get("raid",{}).get("stage_name"),
            "rounds":state["round"],"winner":state.get("winner"),"status":state["status"],
            "units":[_snapshot_unit(unit) for unit in state["units"]]}


def carry_stages(previous,next_state):
    stages=deepcopy(previous.get("report_stages",[]))
    current=snapshot(previous)
    # Survival and raid transitions are transactional. Keep each completed stage
    # once even when resumed or when old active saves first cross a boundary.
    if not any(x["stage"]==current["stage"] for x in stages):stages.append(current)
    next_state["report_stages"]=stages


def _sum_value(existing,new):
    return existing+new if existing is not None and new is not None else None


def _performance(rows,complete_coverage):
    totals={}
    mvp={}
    for side in ("A","B"):
        group=[u for u in rows if u["side"]==side]
        totals[side]={k:sum(u["values"].get(k) for u in group) if group and all(u["values"].get(k) is not None for u in group) else None for k in FIELDS}
        # Equal HP-equivalent units for effective damage, healing, protection,
        # revived HP; a fully denied enemy turn is worth 10% of its max HP.
        # Damage taken is not rewarded merely for suffering injuries.
        score_fields=("damage","healing","shield_provided","revive_hp","control_credit")
        for u in group:
            vals=u["values"]
            u["score"]=sum(vals.get(k) for k in score_fields) if all(vals.get(k) is not None for k in score_fields) else None
        if complete_coverage and group and all(u["score"] is not None for u in group):
            winner=max(group,key=lambda u:u["score"])
            mvp[side]=winner["key"] if winner["score"]>0 else None
        else:mvp[side]=None
    return {"units":rows,"totals":totals,"mvp":mvp}


def _stage_scope(stage):
    rows=deepcopy(stage["units"])
    for u in rows:u["key"]=f'{stage["stage"]}:{u["id"]}';u["stages"]=[stage["stage"]]
    return {**{k:v for k,v in stage.items() if k!="units"},**_performance(rows,stage["status"]=="complete")}


def report(state):
    """Return a deterministic public projection, without updating battle state."""
    stages=deepcopy(state.get("report_stages",[]))
    current=snapshot(state)
    if not any(x["stage"]==current["stage"] for x in stages):stages.append(current)
    stages.sort(key=lambda x:x["stage"])
    coverage=[x["stage"] for x in stages]==list(range(1,state.get("wave",1)+1))
    merged={}
    for stage in stages:
        for u in stage["units"]:
            # Only persistent owned Team A identities are reused across waves;
            # enemy slots B0/B1 may be entirely different opponents next wave.
            key=f'A:{u["character"]}' if u["side"]=="A" and u["character"] else f'{stage["stage"]}:{u["id"]}'
            if key not in merged:merged[key]={**deepcopy(u),"key":key,"stages":[stage["stage"]]}
            else:
                rec=merged[key]
                rec["values"]={k:_sum_value(rec["values"].get(k),u["values"].get(k)) for k in FIELDS}
                rec["stages"].append(stage["stage"])
                rec.update({"hp":u["hp"],"max_hp":u["max_hp"]})
    scope=_performance(list(merged.values()),coverage and state["status"]=="complete")
    return {"version":VERSION,"complete_coverage":coverage,"stage_count":state.get("wave",1),
            "total_rounds":sum(x["rounds"] for x in stages),"summary":scope,
            "stages":[_stage_scope(stage) for stage in stages],
            "extended_available":all(u["values"]["shield_absorbed"] is not None for u in scope["units"])}
