#!/usr/bin/env python3
"""Apply this morning's price-tracker results to raw_deals.json (runs daily in GitHub Actions).

For every deal whose retailer page the tracker read successfully today:
  - back at (or within 3% of) its was-price, or sold out online  -> removed (deal ended)
  - price moved by 1% or more                                     -> price updated; if it went up,
                                                                     marked "Cheaper before" with the old price
  - otherwise                                                     -> kept, marked as re-checked today
Deals the tracker can't read (e.g. Bing Lee, Amazon) are removed once their last
check is more than MAX_AGE_DAYS old, so nothing unchecked lingers on the site.
Writes a line per change to data/auto_log.json.
"""
import json, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
RAW, STATUS, LOG = ROOT / "raw_deals.json", ROOT / "data" / "scraped_status.json", ROOT / "data" / "auto_log.json"
MAX_AGE_DAYS = 3
SYD = ZoneInfo("Australia/Sydney")

now_utc = dt.datetime.now(dt.timezone.utc)
today = now_utc.astimezone(SYD).date()
d = json.loads(RAW.read_text())
st = json.loads(STATUS.read_text()) if STATUS.exists() else {}
log = json.loads(LOG.read_text()) if LOG.exists() else []


def fresh(v):
    try:
        t = dt.datetime.fromisoformat(v["ts"]).replace(tzinfo=dt.timezone.utc)
    except Exception:
        return False
    return now_utc - t < dt.timedelta(hours=30)


def checked_on(row):
    src = d["sources"].get(row[10]) or {}
    try:
        return dt.date.fromisoformat(src.get("date", ""))
    except ValueError:
        return None


d["sources"]["RTL_PAGE"] = {"name": f"Retailer product pages (Strikethrough price tracker, {today.day} {today:%b})",
                            "url": "https://strikethrough.com.au/method/", "date": today.isoformat()}
keep, changes = [], []
for r in d["deals"]:
    key = f"{r[0]}@{r[4]}"
    v = st.get(key)
    if v and v.get("ok") and fresh(v):
        p, was, old = float(v["price"]), float(r[5]), float(r[6])
        if not v.get("available", True) or p >= was * 0.97:
            changes.append({"date": today.isoformat(), "deal": key, "change": "ended", "from": old, "to": p,
                            "why": "sold out online" if not v.get("available", True) else "back to was-price"})
            continue
        if abs(p - old) / old >= 0.01:
            if p > old:
                r[7], r[8], r[9] = "higher_before", old, f"Was ${old:,.0f} on {(today - dt.timedelta(days=1)).day} {(today - dt.timedelta(days=1)):%b}"
            changes.append({"date": today.isoformat(), "deal": key, "change": "up" if p > old else "down", "from": old, "to": p})
            r[6] = p
        r[10] = "RTL_PAGE"
        keep.append(r)
        continue
    if v and v.get("ts", "") < (now_utc - dt.timedelta(days=MAX_AGE_DAYS)).strftime("%Y-%m-%dT%H:%M"):
        changes.append({"date": today.isoformat(), "deal": key, "change": "retired", "why": f"tracker hasn't read the page since {v.get('ts', '')[:10]}"})
        continue
    c = checked_on(r)
    if c and (today - c).days > MAX_AGE_DAYS and r[10] != "RTL_PAGE":
        changes.append({"date": today.isoformat(), "deal": key, "change": "retired", "why": f"not re-checked since {c.isoformat()}"})
        continue
    keep.append(r)

d["deals"] = keep
RAW.write_text(json.dumps(d, indent=2, ensure_ascii=False))
LOG.write_text(json.dumps((log + changes)[-2000:], indent=1, ensure_ascii=False))
print(f"{len(keep)} deals kept; {len(changes)} changes:", *[f"  {c['change']}: {c['deal']}" for c in changes], sep="\n")
