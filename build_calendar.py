"""Australia's main sale events for the year ahead, for the homepage countdown and sale calendar.

Rows with fixed=True have dates set by the calendar (Boxing Day, end of financial
year, Black Friday). The rest are announced by retailers a few weeks ahead, so
they show the usual month and "Dates TBC" until confirmed; when a date is
announced, set start/end and fixed=True. The countdown on the site always points
at the next fixed-date event that hasn't ended.
"""
import json, pathlib, sys

rows = [
    # event, start, end, when (shown), what usually drops, fixed date?
    ("Boxing Day sales", "2026-12-26", "2027-01-03", "Sat 26 Dec, into early January",
     "TVs, appliances, furniture, fashion, last year's models", True),
    ("Click Frenzy Mayhem", None, None, "Usually mid-May",
     "Tech, beauty, fashion, travel", False),
    ("End of financial year (EOFY)", "2027-06-01", "2027-06-30", "June, ends Wed 30 June",
     "Laptops, office gear, appliances, cars", True),
    ("Amazon Prime Day", None, None, "Usually July",
     "Amazon devices, tech, home (Prime members)", False),
    ("Singles Day", "2027-11-11", "2027-11-11", "Thu 11 November",
     "Fashion, beauty, marketplace deals", True),
    ("Click Frenzy Main Event", None, None, "Usually mid-November",
     "Tech, beauty, fashion", False),
    ("Black Friday & Cyber Monday", "2027-11-26", "2027-11-29", "Fri 26 – Mon 29 November",
     "Almost everything: TVs, phones, appliances, fashion", True),
]
out_rows = [{"event": e, "start": s, "end": en, "when": w, "what": what, "fixed": f} for e, s, en, w, what, f in rows]

out = sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "calendar.json"
pathlib.Path(out).write_text(json.dumps({"rows": out_rows}, ensure_ascii=False, indent=1))
(pathlib.Path(__file__).parent / "data" / "calendar.json").write_text(json.dumps({"rows": out_rows}, ensure_ascii=False))
print(len(out_rows), "sale events")
