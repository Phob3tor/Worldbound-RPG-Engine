"""Profile-local bad luck protection using the active recruitment policy."""
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel
from .db import Account,get_db
from .auth import account
from .gear_rules import gear_lock
from .progression import is_progression,is_custom,TOKENS,token_definitions
from .content import module_value,read
from .recruitment import policy,resolve_roll

# Existing import remains a live per-world view. Validation is centralized
# in recruitment.compile_policy rather than allowing impossible guarantees.
RULES=module_value("progression","pity")
router=APIRouter(prefix="/api/pity")

def validate_counts(value,policies=None):
    rules=policy() if policies is None else policies
    if not isinstance(value,dict) or any(k not in rules or rules[k].pity_limit is None or type(v) is not int or not 0<=v<rules[k].pity_limit for k,v in value.items()):
        raise ValueError("Invalid pity counters")
    return dict(value)

def counters(a,policies=None):
    policies=policy(a) if policies is None else policies
    values=(a.settings or {}).get("pity_counts",{})
    if not isinstance(values,dict):values={}
    return {k:min(r.pity_limit-1,max(0,values[k] if type(values.get(k)) is int else 0)) for k,r in policies.items() if r.pity_limit is not None}

def enabled(a):
    return is_progression(a) and (a.settings or {}).get("pity_enabled",True) is True

def view(a):
    try:policies=policy(a)
    except (ValueError,TypeError,KeyError) as e:raise HTTPException(422,str(e)[:800])
    counts=counters(a,policies);is_active=enabled(a)
    rules={k:{"limit":r.pity_limit,"rank":r.pity_rank,"misses":counts[k],"until_guaranteed":r.pity_limit-counts[k]} for k,r in policies.items() if r.pity_limit is not None}
    if is_custom(a):
        for k,r in policies.items():
            if k in rules:rules[k].update(enabled=r.pity_enabled,reset_on_success=r.pity_reset_on_success)
    names={x["id"]:x["name"] for x in token_definitions()}
    tokens={}
    for k,r in policies.items():
        p=rules.get(k)
        active=is_active and p is not None and r.pity_enabled
        # If threshold is reached every result below the guarantee is raised
        # to it; compute the actual next odds with integer weights too.
        next_chances=r.chances(p["rank"] if active and p["until_guaranteed"]==1 else None)
        tokens[k]={"id":k,"name":names.get(k,k),"min_rank":r.minimum,"max_rank":r.maximum,
                   "probabilities":r.chances(),"next_probabilities":next_chances,
                   "protection_active":active,"pity":p,"always_guaranteed":r.minimum==r.maximum}
    return {"enabled":is_active,"rules":rules,"tokens":tokens,"module_rules":read("progression").get("recruitment",{}).get("notes",[])}

def roll(a,seed,token,policies=None):
    from .rpg import foundation
    policies=policy(a) if policies is None else policies
    counts=counters(a,policies);active=enabled(a)
    rank,forced,next_count=resolve_roll(seed,token,counts.get(token,0),active,policies)
    base=foundation(seed,token,rolled_rank=rank,rarity_policy=policies)
    if base["rank"]!=rank or base["original_rank"]!=rank:
        raise ValueError("Recruitment rarity was changed outside the validated draw")
    # Account at reservation time, not image completion. Retry reuses the
    # already resolved base and never touches this counter or token wallet.
    if active and policies[token].pity_limit is not None and policies[token].pity_enabled:
        counts[token]=next_count
        a.settings={**(a.settings or {}),"pity_counts":counts}
    return base,forced

@router.get("")
def get(a:Account=Depends(account)):return view(a)

class Toggle(BaseModel):
    enabled:bool

@router.patch("")
def toggle(b:Toggle,db=Depends(get_db),a:Account=Depends(account)):
    with gear_lock:
        db.refresh(a)
        if not is_progression(a):raise HTTPException(403,"Pity is available only in earned-economy profiles")
        a.settings={**(a.settings or {}),"pity_enabled":b.enabled}
        value=view(a)
        db.commit()
        return value
