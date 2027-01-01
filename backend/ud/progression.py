"""Profile-local recruitment economy. All rolls and accounting are server-side."""
import secrets
from fastapi import HTTPException
from .content import ranks, read, module_value

LEGACY_TOKEN_IDS=("standard","elite","rare","epic","legendary","mythic")
def token_definitions():
    return read("progression",{}).get("token_definitions") or [{"id":k,"name":k.title(),"min_rank":min(i+1,max(ranks()))} for i,k in enumerate(LEGACY_TOKEN_IDS)]
class _TokenIDs:
    def __iter__(self):return iter([t["id"] for t in token_definitions()])
    def __getitem__(self,k):return tuple(self)[k]
    def __contains__(self,k):return k in tuple(self)
    def __len__(self):return len(token_definitions())
    def index(self,k):return tuple(self).index(k)
TOKENS=_TokenIDs()
MODES=("sandbox","progression","custom")
STARTER=10
REWARDED_MODES=("arena","campaign","survival","boss","raid")
# Exclusive outcomes in basis points (one roll per completed victory).
# A first campaign/dungeon/raid clear additionally grants one standard token.
DROP_TABLE=module_value("progression","drop_table")
THRESHOLDS=module_value("progression","thresholds")
TIER_NAMES=module_value("progression","tier_names")
CAP=1_000_000_000

def is_custom(a):
    return getattr(a,"game_mode",None)=="custom"

def is_progression(a):
    """Earned-economy modes (Sandbox privileges never apply to Custom)."""
    return getattr(a,"game_mode",None) in ("progression","custom")

def starter_tokens():
    p=read("progression");return {k:p["starter"] if k==p.get("starter_token",TOKENS[0]) else 0 for k in TOKENS}

def balances(a):
    return {k:int((a.recruit_tokens or {}).get(k,0)) for k in TOKENS}

def validate_balances(value):
    if not isinstance(value,dict) or set(value)!=set(TOKENS) or any(type(v) is not int or not 0<=v<=CAP for v in value.values()):
        raise ValueError("Invalid recruitment token balance")
    return dict(value)

def spend(a,token,count):
    b=balances(a)
    if token not in TOKENS or b[token]<count:
        raise HTTPException(409,"Not enough recruitment tokens")
    b[token]-=count
    a.recruit_tokens=b

def require_sandbox(a):
    if is_progression(a):
        raise HTTPException(403,"This option is available only in Sandbox profiles")

def challenge_score(rank,level,size,difficulty):
    # Rank and effective level matter more than the chosen AI setting.
    level=min(level,ranks()[rank]["max_level"])
    return max(0,2*(rank-1)+(level-1)//12+size-2+{"easy":0,"normal":1,"hard":2,"expert":3}[difficulty])

def drop_odds(state):
    if state["mode"] not in REWARDED_MODES:
        return None
    ep=state["enemy_params"];mode=state["mode"]
    if mode=="raid":
        stages=state["raid"]["route"]["stages"]
        score=max(challenge_score(s["rank"],s["level"],s["size"],s["difficulty"]) for s in stages)+len(stages)+2
    elif mode=="survival":
        score=challenge_score(ep["rank"],ep["level"]+2*max(0,state["waves"]-1),ep["size"],state["difficulty"])+max(0,state["waves"]-1)
    else:
        score=challenge_score(ep["rank"],ep["level"],ep["size"],state["difficulty"])
        if mode=="boss":score+=2+{"street":0,"elite":2,"legendary":4}[state["boss_tier"]]
    tier=sum(score>=x for x in THRESHOLDS)
    table=DROP_TABLE[tier]
    return _tier_details(tier,table)

def grant(a,odds,first_clear=False,roll=None):
    """The token roll is independent of battle RNG, and is committed with settlement."""
    got={}
    if first_clear and read("progression").get("first_clear_standard",1):got[read("progression").get("starter_token",TOKENS[0])]=read("progression").get("first_clear_standard",1)
    roll=secrets.randbelow(10000) if roll is None else roll
    for token,chance in odds["chances"].items():
        if roll<chance:
            got[token]=got.get(token,0)+1
            break
        roll-=chance
    b=balances(a)
    for k,n in got.items():
        b[k]=min(CAP,b[k]+n)
    a.recruit_tokens=b
    return got

def _tier_details(tier,table):
    result={"tier":tier+1,"label":TIER_NAMES[tier],"chances":dict(zip(TOKENS,table)),"none":10000-sum(table)}
    if len(DROP_TABLE)!=len(ranks()):result["total_tiers"]=len(DROP_TABLE)
    return result

def catalog(a=None):
    rows=[_tier_details(i,table) for i,table in enumerate(DROP_TABLE)]
    if a is not None:
        from .custom_combat_rules import snapshot,token_odds
        snap=snapshot(a)
        if snap is not None:rows=[token_odds({"custom_game_rules":snap},row) for row in rows]
    return rows
