"""Canonical UTC calendar helpers for rotating fictional game content."""
import hashlib
from datetime import datetime,timezone,date,timedelta
from .db import now

def day_key(ts=None):
    return datetime.fromtimestamp(now() if ts is None else ts,timezone.utc).date().isoformat()

def valid_day(value):
    try:
        if not isinstance(value,str):return False
        d=date.fromisoformat(value)
        return d.isoformat()==value and 2000<=d.year<=9998
    except (ValueError,TypeError):
        return False

def expiry(day):
    if not valid_day(day):raise ValueError("Invalid daily date")
    return datetime.combine(date.fromisoformat(day)+timedelta(days=1),datetime.min.time(),timezone.utc).timestamp()

def daily_seed(namespace,day,slot):
    if not valid_day(day):raise ValueError("Invalid daily date")
    return int.from_bytes(hashlib.sha256((namespace+":"+day+":"+slot).encode()).digest()[:8],"big")%2147483648
