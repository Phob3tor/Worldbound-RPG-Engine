"""Offline, deterministic name selection independent of the language model."""
import random
import unicodedata
from .content import read

def name_key(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())

def name_text(pair):
    return f"{pair['first_name']} {pair['last_name']}"

def _unique(values):
    out={}
    for value in values:
        value=" ".join(value.split())
        if value:
            # Respect intentional mixed-case spellings (McCarthy, De Luca).
            if value.islower():value=value.title()
            out.setdefault(name_key(value),value)
    return list(out.values())

def choose_name(base, used=None):
    """Start at a random pair; visit every pair once if the pool is crowded."""
    used=used if used is not None else set()
    n=read("names")
    gender=base.get("gender")
    rng=random.Random(base["seed"]^0x925A)
    # Special pools coexist with modern names; use more ordinary names than
    # occult ones and fall back to the full human pool if a special pool fills.
    special=n.get("pools",{}).get(base.get("name_pool"))
    if n.get("pool_policy")=="strict":
        if not special:raise ValueError("Missing strict cultural name pool")
        pools=[special]
    else:pools=[special,n] if special and rng.random()<.48 else [n]+([special] if special else [])
    for pool in pools:
        candidates=pool.get("first_"+str(gender),pool["first"])
        first,last=_unique(candidates),_unique(pool.get("last_"+str(gender),pool["last"]))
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
