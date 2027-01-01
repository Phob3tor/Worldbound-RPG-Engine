"""Exact server-authoritative rarity probabilities, independent of presentation.

Module configuration is read from the active world; no default probability
table lives here. Custom rule engines can later pass a validated policy.
"""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import json
import random
from types import MappingProxyType

CANONICAL_BOUNDS={
    "standard":(1,3),"elite":(2,4),"rare":(3,4),
    "epic":(4,5),"legendary":(5,6),"mythic":(6,6),
}
PRECISION=9
SCALE=10**PRECISION
TOTAL=100*SCALE

@dataclass(frozen=True)
class TokenPolicy:
    token:str
    weights:tuple[tuple[int,int],...]
    minimum:int
    maximum:int
    pity_limit:int|None
    pity_rank:int|None
    pity_enabled:bool=True
    pity_reset_on_success:bool=True
    def chances(self,guarantee=None):
        weights=dict(self.weights)
        if guarantee is not None:
            weights[guarantee]+=sum(w for rank,w in self.weights if rank<guarantee)
            for rank in weights:
                if rank<guarantee:weights[rank]=0
        return {str(rank):(weight//SCALE if weight%SCALE==0 else weight/SCALE) for rank,weight in weights.items()}
    def allowed(self,rank):
        return any(r==rank and w>0 for r,w in self.weights)

def _error(text):
    return ValueError("Recruitment: "+text)

def _weight(value,token,rank):
    if type(value) not in (int,float,Decimal):
        raise _error(f"{token} rank {rank}: probability must be a JSON number")
    try:d=Decimal(str(value))
    except (InvalidOperation,ValueError):raise _error(f"{token} rank {rank}: invalid probability")
    if not d.is_finite() or d<0 or d>100:raise _error(f"{token} rank {rank}: probability must be finite and between 0 and 100")
    scaled=d*SCALE
    if scaled!=scaled.to_integral_value():raise _error(f"{token} rank {rank}: at most {PRECISION} decimal places are supported")
    return int(scaled)

def compile_policy(progression,ranks,*,custom=False):
    """Validate all token intervals and pity targets before accepting any roll.

    Existing standard/elite/rare/epic/legendary/mythic IDs keep their defined
    allowed bands. A future module can add a separately declared token ID and
    its own validated probabilities over the module's actual rank range.
    """
    if not isinstance(progression,dict):raise _error("missing progression configuration")
    rank_set=set(ranks)
    if not rank_set or any(type(r) is not int or r<1 for r in rank_set):raise _error("invalid module rarity definitions")
    max_rank=max(rank_set)
    raw_tokens=progression.get("token_definitions")
    if raw_tokens is None:
        tokens={k:min(v[0],max_rank) for k,v in CANONICAL_BOUNDS.items()}
    else:
        if not isinstance(raw_tokens,list) or not raw_tokens:raise _error("token definitions must be a nonempty list")
        tokens={}
        for t in raw_tokens:
            if not isinstance(t,dict) or not isinstance(t.get("id"),str) or not t["id"] or t["id"] in tokens or t["id"] in {"custom","male","female","class"}:raise _error("invalid or duplicate token ID")
            minimum=t.get("min_rank")
            if type(minimum) is not int or minimum not in rank_set:raise _error(f"{t['id']}: invalid minimum rank")
            if not custom and t["id"] in CANONICAL_BOUNDS and minimum!=min(CANONICAL_BOUNDS[t["id"]][0],max_rank):raise _error(f"{t['id']}: minimum rank conflicts with canonical token tier")
            tokens[t["id"]]=minimum
    section=progression.get("recruitment")
    if not isinstance(section,dict) or not isinstance(section.get("rarity_probabilities"),dict):
        raise _error("missing recruitment.rarity_probabilities; author valid module probabilities before recruiting")
    notes=section.get("notes",[])
    if not isinstance(notes,list) or len(notes)>20 or any(not isinstance(n,str) or not n.strip() or len(n)>500 for n in notes):raise _error("recruitment notes must be a short list of explanatory strings")
    table=section["rarity_probabilities"]
    if set(table)!=set(tokens):
        raise _error("token probability IDs must exactly match authored token definitions; missing: "+", ".join(sorted(set(tokens)-set(table)))+"; unknown: "+", ".join(sorted(set(table)-set(tokens))))
    pity=progression.get("pity",{})
    if not isinstance(pity,dict) or set(pity)-set(tokens) or (custom and set(pity)!=set(tokens)):raise _error("unknown/missing pity token or invalid pity configuration")
    policies={}
    for token,min_rank in tokens.items():
        values=table[token]
        if not isinstance(values,dict):raise _error(f"{token}: probability row must be an object")
        expected={str(rank) for rank in rank_set}
        if set(values)!=expected:raise _error(f"{token}: rarity keys must exactly match the module's rank definitions")
        weights=tuple((rank,_weight(values[str(rank)],token,rank)) for rank in sorted(rank_set))
        positive=[rank for rank,w in weights if w]
        if not positive:raise _error(f"{token}: at least one rarity must have positive probability")
        if sum(w for _,w in weights)!=TOTAL:raise _error(f"{token}: probability sum must be exactly 100 percent")
        allowed_max=min(CANONICAL_BOUNDS[token][1],max_rank) if token in CANONICAL_BOUNDS else max_rank
        if not custom and (positive[0]<min_rank or positive[-1]>allowed_max):
            raise _error(f"{token}: positive probabilities must stay within ranks {min_rank}–{allowed_max}")
        limit=target=None
        enabled=reset=True
        if custom:
            rule=pity[token]
            if not isinstance(rule,dict) or set(rule)!={"enabled","limit","rank","reset_on_success"}:
                raise _error(f"{token}: invalid Custom pity rule fields")
            enabled,reset,limit,target=rule["enabled"],rule["reset_on_success"],rule["limit"],rule["rank"]
            if type(enabled) is not bool or type(reset) is not bool or type(limit) is not int or not 1<=limit<=10000 or type(target) is not int or target not in rank_set:
                raise _error(f"{token}: invalid Custom pity limit, rank or boolean")
            if enabled and target not in positive:raise _error(f"{token}: enabled pity rank must have positive configured probability")
        elif token in pity:
            rule=pity[token]
            if not isinstance(rule,list) or len(rule)!=2 or type(rule[0]) is not int or not 1<=rule[0]<=10000 or type(rule[1]) is not int:
                raise _error(f"{token}: invalid pity limit or rank")
            limit,target=rule
            if target not in positive:raise _error(f"{token}: pity rank must have a positive probability within the allowed band")
            if len(positive)==1:
                raise _error(f"{token}: deterministic rank already guaranteed; remove redundant pity rule")
        policies[token]=TokenPolicy(token,weights,positive[0],positive[-1],limit,target,enabled,reset)
    return policies

def validate(data):
    return compile_policy(data["progression"],[x["rank"] for x in data["rarity"]])

@lru_cache(maxsize=256)
def _compile_cached(serialized,ranks,custom=False):
    return MappingProxyType(compile_policy(json.loads(serialized),ranks,custom=custom))

def policy(a=None,custom_recruitment=None):
    from .content import read,ranks
    progression=read("progression")
    # Include the complete probability/pity configuration in the cache key;
    # changed authored data or a future valid profile policy cannot reuse a
    # stale table. The returned policies and their rows are immutable.
    relevant={k:progression[k] for k in ("token_definitions","recruitment","pity") if k in progression}
    if custom_recruitment is None and a is not None and getattr(a,"game_mode",None)=="custom":
        from .custom_game import effective_rules
        custom_recruitment=effective_rules(a)["recruitment"]
    custom=custom_recruitment is not None
    if custom:
        relevant["recruitment"]={"rarity_probabilities":custom_recruitment["rarity_probabilities"]}
        relevant["pity"]=custom_recruitment["pity"]
    return _compile_cached(json.dumps(relevant,sort_keys=True,separators=(",",":"),allow_nan=False),tuple(ranks()),custom)

def roll_rank(token,rng,policies=None):
    """The actual draw used by recruitment and large simulation audits."""
    selected=(policy() if policies is None else policies).get(token)
    if selected is None:raise _error(f"unknown token {token}")
    ticket=rng.randrange(TOTAL)
    for rank,weight in selected.weights:
        if ticket<weight:return rank
        ticket-=weight
    raise _error("invalid probability table; no fallback")

def seeded_rank(seed,token,policies=None):
    # Separate stream prevents the change in rarity probabilities from changing
    # the number/order of random draws that determine unrelated appearance.
    return roll_rank(token,random.Random(seed ^ 0x1199A21),policies)

def resolve_roll(seed,token,misses=0,protection=False,policies=None):
    selected=(policy() if policies is None else policies)
    rule=selected.get(token)
    if rule is None:raise _error(f"unknown token {token}")
    rank=seeded_rank(seed,token,selected)
    if rule.pity_limit is None or not rule.pity_enabled or not protection:
        return rank,False,misses
    misses=max(0,min(rule.pity_limit-1,int(misses)))
    forced=misses>=rule.pity_limit-1 and rank<rule.pity_rank
    if forced:rank=rule.pity_rank
    # Redundant final guard for any future modifier path.
    if not rule.allowed(rank):raise _error(f"{token}: recruitment protection produced an illegal rank")
    # For no-reset Custom rules, each threshold is a periodic guaranteed
    # interval. Natural successes before it do not clear the counter;
    # reaching the interval consumes it to avoid unintended eternal pity.
    reset=(rank>=rule.pity_rank and rule.pity_reset_on_success) or misses>=rule.pity_limit-1
    return rank,forced,0 if reset else min(rule.pity_limit-1,misses+1)
