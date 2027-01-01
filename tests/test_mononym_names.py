"""Opt-in single-name identity remains compatible with original two-name modules."""
import json
import pytest
from ud.content import pack_context,read
from ud.names import choose_name,name_text
from ud.rpg import Biography,parse_bio


def test_mononym_pool_and_authoritative_llm_name():
    n={'name_mode':'mononym','first':['Flint','Ash','Echo'],'last':['Unused'],'alias':['Echo']}
    token=pack_context.set({'names':n})
    try:
        used=set();pairs=[choose_name({'seed':seed,'gender':'female'},used) for seed in range(3)]
        assert len(used)==3 and {p['first_name'] for p in pairs}==set(n['first'])
        assert all(p['last_name']=='' and name_text(p)==p['first_name'] for p in pairs)
        with pytest.raises(ValueError):choose_name({'seed':4},used)
        fake={'first_name':'Renamed','last_name':'Surname','personality':'alert','biography':'Renamed Surname rests in a clearing.','motivation':'Shelter'}
        bio=parse_bio(json.dumps(fake),pairs[0]);assert bio['first_name']==pairs[0]['first_name'] and bio['last_name']=='' and bio['biography'].startswith(pairs[0]['first_name']+' rests')
    finally:pack_context.reset(token)
    with pytest.raises(ValueError):Biography(first_name='Flint',last_name='',personality='Alert',biography='A traveler',motivation='Home')
