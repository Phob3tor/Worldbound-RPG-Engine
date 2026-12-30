import time,copy,random
from collections import Counter
from ud.rpg import foundation,finalize,local_bio,stats
from ud.combat import make_battle,simulate
start=time.monotonic();chars=[]
for i in range(1000):
 b=foundation(i);st=finalize(b,local_bio(b));chars.append({"name":st["identity"]["first_name"],"state":st})
print("1000 characters",Counter(x["state"]["rank"] for x in chars),"seconds",round(time.monotonic()-start,2),flush=True)
start=time.monotonic()
# Identical starting rosters, independent deterministic combat seeds.
a=chars[:3];b=chars[3:6];base=make_battle(a,b,777)
result=Counter();rounds=0
for i in range(1000):
 s=copy.deepcopy(base);s["seed"]=777+i;simulate(s);result[s["winner"]]+=1;rounds+=s["round"];assert all(0<=u["hp"]<=u["max_hp"] for u in s["units"])
print("1000 actual combats",result,"mean rounds",round(rounds/1000,2),"seconds",round(time.monotonic()-start,2))
