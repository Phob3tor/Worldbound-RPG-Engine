"""Optional, profile-local protection for unlucky sequences of earned recruitment tokens."""
from fastapi import APIRouter,Depends
from pydantic import BaseModel
from .db import Account,get_db
from .auth import account
from .gear_rules import gear_lock
from .progression import is_progression,TOKENS
from .content import module_value

# Each token tier has its own counter; switching token tiers never grants a free upgrade.
RULES=module_value("progression","pity")
router=APIRouter(prefix="/api/pity")

def validate_counts(value):
    if not isinstance(value,dict) or any(k not in RULES or type(v) is not int or not 0<=v<RULES[k][0] for k,v in value.items()):
        raise ValueError("Invalid pity counters")
    return dict(value)

def counters(a):
    value=(a.settings or {}).get("pity_counts",{})
    return {k:min(limit-1,max(0,int(value.get(k,0)))) for k,(limit,_) in RULES.items()}

def enabled(a):
    return is_progression(a) and (a.settings or {}).get("pity_enabled",True) is True

def view(a):
    counts=counters(a)
    return {"enabled":enabled(a),"rules":{k:{"limit":limit,"rank":rank,"misses":counts[k],"until_guaranteed":limit-counts[k]} for k,(limit,rank) in RULES.items()}}

def roll(a,seed,token):
    from .rpg import foundation
    base=foundation(seed,token)
    if not is_progression(a) or token not in RULES:return base,False
    limit,target=RULES[token];counts=counters(a)
    forced=enabled(a) and counts[token]>=limit-1 and base["rank"]<target
    if forced:
        from .progression import token_definitions
        matching=[x for x in token_definitions() if x["min_rank"]>=target]
        base=foundation(seed,matching[0]["id"] if matching else token,{} if matching else {"rank":target})
    # Account at the moment the earned draw is rolled, not when media generation
    # succeeds. Retries reuse the same base and do not increment the counters.
    if enabled(a):
        counts[token]=0 if base["rank"]>=target else min(limit-1,counts[token]+1)
        a.settings={**(a.settings or {}),"pity_counts":counts}
    return base,forced

@router.get("")
def get(a:Account=Depends(account)):return view(a)

class Toggle(BaseModel):
    enabled:bool

@router.patch("")
def toggle(b:Toggle,db=Depends(get_db),a:Account=Depends(account)):
    from fastapi import HTTPException
    with gear_lock:
        db.refresh(a)
        if not is_progression(a):raise HTTPException(403,"Pity is only for Progression profiles")
        a.settings={**(a.settings or {}),"pity_enabled":b.enabled}
        db.commit()
        return view(a)
