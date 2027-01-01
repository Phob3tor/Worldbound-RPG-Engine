"""Offline, deterministic name selection independent of the language model."""
import random
import unicodedata
from .content import read

def name_key(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())

def name_text(pair):
    return f"{pair['first_name']} {pair['last_name']}".strip()

def _unique(values):
    out={}
    for value in values:
        value=" ".join(value.split())
        if value:
            # Respect intentional mixed-case spellings (McCarthy, De Luca).
            if value.islower():value=value.title()
            out.setdefault(name_key(value),value)
    return list(out.values())

def name_mode(base=None,names=None):
    """Select the immutable cultural name schema of this entity."""
    from .compatibility import _peek
    names=_peek("names",{}) if names is None else names
    pool=names.get("pools",{}).get((base or {}).get("name_pool"),{})
    return pool.get("name_mode",names.get("name_mode","pair"))

def allows_mononym(names=None):
    from .compatibility import _peek
    names=_peek("names",{}) if names is None else names
    return names.get("name_mode")=="mononym" or any(p.get("name_mode")=="mononym" for p in names.get("pools",{}).values())

def validate_identity_name(base,identity):
    """Biography is shared by all pools; validate its identity-specific schema."""
    if not identity.get("last_name") and name_mode(base)!="mononym":
        raise ValueError("Family name required for this name pool")
    from .compatibility import _peek
    if name_mode(base)=="mononym" and identity.get("last_name") and any(p.get("name_mode")=="mononym" for p in _peek("names",{}).get("pools",{}).values()):
        raise ValueError("This name pool uses a single name or title")

def choose_name(base, used=None):
    """Start at a random pair; visit every pair once if the pool is crowded."""
    used=used if used is not None else set()
    from .compatibility import _peek
    n=_peek("names",{})
    gender=base.get("gender")
    rng=random.Random(base["seed"]^0x925A)
    # Special pools coexist with modern names; use more ordinary names than
    # occult ones and fall back to the full human pool if a special pool fills.
    special=n.get("pools",{}).get(base.get("name_pool"))
    if n.get("pool_policy")=="strict":
        if not special:raise ValueError("Missing strict cultural name pool")
        pools=[special]
    elif special and special.get("name_mode",n.get("name_mode","pair"))!=n.get("name_mode","pair"):
        # Never fall back to a differently shaped name, even in a mixed module.
        pools=[special]
    else:pools=[special,n] if special and rng.random()<.48 else [n]+([special] if special else [])
    for pool in pools:
        candidates=pool.get("first_"+str(gender),pool["first"])
        first=_unique(candidates)
        last=[""] if pool.get("name_mode",n.get("name_mode"))=="mononym" else _unique(pool.get("last_"+str(gender),pool["last"]))
        count=len(first)*len(last)
        if not count:continue
        start=rng.randrange(count)
        # Typical allocation succeeds at the first random pair, with a bounded
        # fallback that never falsely reports exhaustion due to random collisions.
        for offset in range(count):
            i,j=divmod((start+offset)%count,len(last))
            name={"first_name":first[i],"last_name":last[j]}
            key=name_key(name_text(name))
            if key not in used:
                used.add(key)
                return name
    raise ValueError("All name combinations in this pool are used. Expand your module’s names/names.json or your active content pack.")


def choose_alias(base):
    """Optional deterministic epithet independent of the language model and name collision retries.

    The default preserves the previous module behavior; only explicitly opted-in
    modules use this result. The seed and cultural name pool remain immutable.
    """
    from . import identity_rules
    if identity_rules.enabled():
        if "assigned_alias" in base:return base["assigned_alias"]
        if base.get("identity",{}).get("alias") is not None:return base["identity"]["alias"]
        return identity_rules.choose_alias(base)
    from .compatibility import _peek
    names=_peek("names",{})
    if names.get("alias_policy")!="deterministic":return None
    pool=names.get("pools",{}).get(base.get("name_pool"))
    if names.get("pool_policy")=="strict" and not pool:
        raise ValueError("Missing strict cultural name pool")
    aliases=_unique((pool or names).get("alias",names.get("alias",[])))
    rng=random.Random(int(base["seed"])^0xA11A5)
    probability=float(names.get("alias_probability",1))
    if not aliases or rng.random()>=max(0.,min(1.,probability)):return ""
    return rng.choice(aliases)
