"""Reproducible direct statistics-handler benchmark on synthetic benchmark DB.
Run with baseline and current PYTHONPATH independently and compare result_hash.
No HTTP round-trip, image decode or GPU inference is included.
"""
import json,sys,time,resource,hashlib
from sqlalchemy import select
from ud.db import Account,Session
from ud.content import module_scope
from ud.analytics import statistics
size=int(sys.argv[1])
with Session() as db:
    account=db.scalar(select(Account).where(Account.username==f"fluidbench-{size}"))
    assert account is not None
    with module_scope(account.module_id):
        # Warm the module registry/catalogs consistently without a stats pass.
        from ud.content import read
        read("rarity",[])
        before=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        t=time.perf_counter(); result=statistics(db,account); elapsed=time.perf_counter()-t
        peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        payload=json.dumps(result,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
        assert result["roster"]["total"]==size,(size,result["roster"]["total"])
        print(json.dumps({"characters":size,"elapsed_seconds":round(elapsed,4),"before_peak_rss_kib":before,"peak_rss_kib":peak,
            "payload_bytes":len(payload),"result_hash":hashlib.sha256(payload).hexdigest(),"statistics":result},ensure_ascii=False),flush=True)
