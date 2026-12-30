"""Generate 200 authored data-driven abilities; combination effects are executed by combat.py."""
import json
from pathlib import Path
C=Path(__file__).resolve().parents[1]/"content"
def save(name,v):(C/name).write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n")
status=[]
def st(id,name,kind,mod=None,dot=0,hot=0,stack=1,**kw):
 status.append({"id":id,"name":name,"kind":kind,"mods":mod or {},"dot":dot,"hot":hot,"stack":stack,**kw})
st("bleeding","Bleeding","negative",dot=.055,stack=3);st("burning","Burning","negative",dot=.065,stack=2);st("poisoned","Poisoned","negative",dot=.045,stack=3)
st("stunned","Stunned","negative",stun=True);st("silenced","Silenced","negative",silence=True);st("disarmed","Disarmed","negative",disarm=True)
st("weakened","Weakened","negative",{"attack":-.22});st("exposed","Exposed","negative",{"damage_taken":.25})
st("exhausted","Exhausted","negative",{"ap":-1});st("slowed","Slowed","negative",{"initiative":-.25})
st("intimidated","Intimidated","negative",{"crit":-.18,"status_accuracy":-.15});st("suppressed","Suppressed","negative",{"accuracy":-.16,"initiative":-.12})
st("reduced_accuracy","Reduced Accuracy","negative",{"accuracy":-.26});st("reduced_defense","Reduced Defense","negative",{"defense":-.35});st("healing_reduction","Healing Reduction","negative",{"healing":-.45})
st("regeneration","Regeneration","positive",hot=.065,stack=2);st("increased_attack","Increased Attack","positive",{"attack":.25});st("increased_defense","Increased Defense","positive",{"defense":.30})
st("increased_accuracy","Increased Accuracy","positive",{"accuracy":.16});st("increased_evasion","Increased Evasion","positive",{"evasion":.14})
st("increased_initiative","Increased Initiative","positive",{"initiative":.25});st("critical_bonus","Critical Chance Bonus","positive",{"crit":.18});st("resistance_bonus","Resistance Bonus","positive",{"resistance":.20,"status_resistance":.15})
st("protected","Protected","positive",{"damage_taken":-.25});st("focused","Focused","positive",{"accuracy":.10,"crit":.08});st("inspired","Inspired","positive",{"attack":.12,"initiative":.12,"ap":1})
st("shielded","Shielded","positive",shield=True);st("counterattack","Counterattack","positive",counter=True);st("temporary_immunity","Temporary Immunity","positive",immunity=True)
save("status_effects.json",status)
a=[]
def dmg(power,kind="melee",**kw):return {"op":"damage","power":power,"type":kind,**kw}
def eff(id,duration=2,chance=1,**kw):return {"op":"status","status":id,"duration":duration,"chance":chance,**kw}
def heal(power,**kw):return {"op":"heal","power":power,**kw}
def add(name,cat,target,ap,cd,effects,tags,rank=1,level=1,accuracy=.94,critical=True,description=None):
 id=name.lower().replace(" ","_").replace("-","_").replace("'","")
 assert not any(x["id"]==id for x in a),id
 desc=description or ", ".join((f"{x['type']} damage ×{x['power']}" if x['op']=="damage" else f"{x['status'].replace('_',' ')} ({x['duration']} turns, {round(x['chance']*100)}%)" if x['op']=="status" else x["op"].replace("_"," ")+(" "+str(x.get("power")) if "power" in x else "")) for x in effects)
 a.append({"id":id,"name":name,"category":cat,"target":target,"ap":ap,"cooldown":cd,"rank":rank,"level":level,"max_level":5,"accuracy":accuracy,"critical":critical,"effects":effects,"tags":tags,"classes":[],"weight":1,"icon":cat,"description":desc})
# 40 Direct damage: specific mechanical archetypes and separate factors.
damage_sets=[
("Close Quarters","melee","melee",.88),
("Precision Shot","ballistic","ballistic",1.02),
("Thermal Surge","fire","fire",.98),
("Shockwave","explosive","explosive",1.05),
("Chemical Pressure","chemical","chemical",.94),
("System Override","technology","technology",.99),
("Mind Games","psychological","psychological",.93),
("Calculated Strike","melee","focus",1.08)]
direct_variants=[
("",1.1,1,0,{},[],1),
("Breaker",1.45,2,2,{"pierce":.40},[],2),
("Finisher",1.12,2,2,{"execute":.45},[],2),
("Reversal",1.03,1,1,{"hurt_bonus":.55},[eff("focused",1,1,to="self")],1),
("Momentum",1.18,2,2,{"crit_bonus":.18},[{"op":"ap","power":1,"to":"self"}],3)]
for name,typ,tag,mult in damage_sets:
 for suffix,p,ap,cd,mods,extra,rank in direct_variants:add((name+" "+suffix).strip(),"direct","enemy",ap,cd,[dmg(round(p*mult,2),typ,**mods),*extra],[tag,"precision"],rank)
# 20 area: distinct patterns, targets, status, economy
for i,(name,typ,tag,_) in enumerate(damage_sets[:5]):
 for suffix,target,ap,cd,p,extra,rank in [
 ("Arc","all_enemies",2,3,.72,[],2),("Sweep","random_enemies",1,2,.82,[eff("slowed",1,.5)],1),
 ("Disruption","all_enemies",3,4,.63,[eff("exposed",2,.50)],3),("Rush","random_enemies",2,2,1.08,[eff("increased_attack",1,1,to="self")],2)]:
  add(name+" "+suffix,"area",target,ap,cd,[dmg(p,typ),*extra],[tag,"area"],rank)
# 25 DOT: mixed impact plus ongoing attrition, stacking, trade-offs.
for name,typ,condition in [("Bleeding Cut","melee","bleeding"),("Ember Mark","fire","burning"),("Long Game","chemical","poisoned"),("Pressure Point","psychological","bleeding"),("Fault Line","technology","burning")]:
 for suffix,target,ap,cd,p,dur,ch,extra,rank in [
 ("","enemy",1,1,.62,3,.88,[],1),("Persistent","enemy",2,3,.38,5,1,[],2),("Cascade","random_enemies",2,3,.48,3,.85,[],2),
 ("Exposure","enemy",2,2,.66,2,.9,[eff("exposed",2,.7)],2),("Attrition","all_enemies",3,4,.40,3,.78,[eff("healing_reduction",2,.65)],3)]:
  add((name+" "+suffix).strip(),"dot",target,ap,cd,[dmg(p,typ),eff(condition,dur,ch),*extra],[typ,"dot"],rank)
# 30 control: specific disabling effects, effect durations and targets, immunity counter.
for name,condition,typ in [("Concussion","stunned","melee"),("Signal Lock","silenced","technology"),("Off Balance","disarmed","melee"),("Suppression","suppressed","ballistic"),("Intimidation","intimidated","psychological"),("Slowdown","slowed","technology")]:
 for suffix,target,ap,cd,p,dur,ch,extra,rank in [
 ("","enemy",1,2,.58,1,.68,[],1),("Deep","enemy",2,4,.52,2,.78,[],2),
 ("Field","all_enemies",3,5,.36,1,.5,[],3),("Feint","enemy",1,2,.40,1,.65,[eff("increased_evasion",2,1,to="self")],1),
 ("Sequence","random_enemies",2,3,.50,1,.7,[{"op":"drain_ap","power":1}],2)]:
  add((name+" "+suffix).strip(),"control",target,ap,cd,[dmg(p,typ),eff(condition,dur,ch),*extra],[typ,"control"],rank)
# 20 buffs: 5 families with team variants and real AP/cleanse/shield effects.
for name,cond,tag in [("Adrenaline Rush","increased_attack","melee"),("Defensive Formation","increased_defense","guard"),("Focused Attack","focused","focus"),("Quick Thinking","increased_initiative","technology"),("Iron Will","resistance_bonus","psychological")]:
 for suffix,target,ap,cd,dur,extra,rank in [
 ("","self",1,2,3,[],1),("Partner","ally",1,2,2,[heal(.06)],1),("Command","all_allies",2,4,2,[],2),("Overdrive","self",2,3,2,[{"op":"ap","power":2},{"op":"cleanse","power":1}],3)]:
  add((name+" "+suffix).strip(),"buff",target,ap,cd,[eff(cond,dur),*extra],[tag,"buff"],rank,critical=False)
# 20 debuffs: 5 groups, genuine reductions and dispel.
for name,cond,typ in [("Exposed","exposed","psychological"),("Weakening","weakened","chemical"),("Blind Spot","reduced_accuracy","technology"),("Defense Fracture","reduced_defense","melee"),("Recovery Lock","healing_reduction","chemical")]:
 for suffix,target,ap,cd,p,dur,extra,rank in [
 ("","enemy",1,1,.50,2,[],1),("Deep","enemy",2,3,.64,3,[],2),("Network","all_enemies",2,4,.32,2,[],2),("Purge","enemy",2,3,.45,2,[{"op":"dispel","power":2}],3)]:
  add((name+" "+suffix).strip(),"debuff",target,ap,cd,[dmg(p,typ),eff(cond,dur,.9),*extra],[typ,"debuff"],rank)
# 20 healing/support definitions, differing targets and mechanics.
for name,base,tag in [("Emergency Treatment",heal(.27),"heal"),("Reinforced Guard",{"op":"shield","power":.23},"guard"),("Second Wind",eff("regeneration",3),"heal"),("Countermeasures",eff("temporary_immunity",2),"guard"),("Last Stand",eff("counterattack",2),"guard")]:
 for suffix,target,ap,cd,extra,rank in [
 ("","ally",1,2,[],1),("Personal","self",1,2,[heal(.09)],1),("Team","all_allies",3,4,[heal(.07)],2),("Recovery","ally",2,4,[{"op":"cleanse","power":2},{"op":"revive","power":.18}],3)]:
  add((name+" "+suffix).strip(),"support",target,ap,cd,[dict(base),*extra],[tag,"heal"],rank,critical=False)
# 25 passives are actual continuous or triggered bonuses.
for name,key,value in [("Resilient","defense",.14),("Hardened","hp",.12),("Alert","initiative",.15),("Precise","accuracy",.08),("Evasive","evasion",.08),("Driven","attack",.12),("Steady","status_resistance",.12),("Focused Mind","crit",.08),("Deep Breath","healing",.15),("Tenacious","resistance",.12),("First Move","ap",1),("Force of Will","status_accuracy",.10)]:
 add(name,"passive","self",0,0,[{"op":"passive_mod","stat":key,"power":value}],[key,"passive"],1,critical=False)
for typ in ["melee","ballistic","fire","explosive","chemical","technology","psychological"]:
 add(typ.title()+" Specialist","passive","self",0,0,[{"op":"passive_type","type":typ,"power":.18}],[typ,"passive"],2,critical=False)
for name,op,p,tag in [("Counterstrike","counter",.32,"melee"),("Survivor","survive",.2,"guard"),("Field Medic","round_heal",.045,"heal"),("Opening Gambit","opening_shield",.14,"guard"),("Finishing Instinct","kill_ap",1,"precision"),("Team Spirit","team_attack",.06,"buff")]:
 add(name,"passive","self",0,0,[{"op":op,"power":p}],[tag,"passive"],3,critical=False)
assert len(a)==200,len(a)
from collections import Counter
print(Counter(x["category"] for x in a))
save("abilities.json",a)
items=[]
for slot,variants in {"accessory":[("Focus Lens",{"accuracy":.04,"crit":.04}),("Lucky Token",{"crit":.06}),("Signal Watch",{"initiative":5}),("Composure Badge",{"status_resistance":.07})],"armor":[("Padded Jacket",{"defense":8,"hp":35}),("Urban Coat",{"evasion":.04,"hp":45}),("Reinforced Vest",{"defense":14}),("Guard Suit",{"hp":70,"defense":5})],"tool":[("Precision Kit",{"attack":7,"accuracy":.03}),("Support Kit",{"hp":45,"status_accuracy":.04}),("Recovery Pack",{"hp":65}),("Signal Module",{"attack":5,"initiative":4})]}.items():
 for i,(name,bonuses) in enumerate(variants):
  items.append({"id":name.lower().replace(" ","_"),"name":name,"slot":slot,"bonuses":bonuses,"cost":5+i*4,"rank":1+i%3})
save("equipment.json",items)
