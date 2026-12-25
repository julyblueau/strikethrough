#!/usr/bin/env python3
"""Post-sale report: /report/black-friday-2026/ built from the season archive.

Groups every verdict into three plain outcomes:
  held up            Record low, Near record low, Cheapest tracked, Regular price drop
  had a catch        Beaten elsewhere, Cheaper before, Token discount
  couldn't confirm   Check the RRP (house brand with no second store, or a very deep
                     advertised discount with no price history)
"Unverified" deals (no second store and no history) are counted but not scored.
Also writes data/season-2026/deals.csv for journalists.
"""
import csv, html, json, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://strikethrough.com.au"
rows = json.loads((HERE / "data" / "season-2026" / "deals.json").read_text())["rows"]
import build_pages as bp  # reuses CSS, GTM tags, head_common, money, slugify, faq helpers

e = lambda s: html.escape(str(s), quote=True)
money = lambda x: f"${x:,.0f}" if float(x).is_integer() else f"${x:,.2f}"
HELD = {"Record low", "Near record low", "Cheapest tracked", "Regular price drop"}
CATCH = {"Beaten elsewhere", "Cheaper before", "Token discount"}
UNCONF = {"Check the RRP"}


def outcome(v):
    return "held" if v in HELD else "catch" if v in CATCH else "unconf" if v in UNCONF else None


ver = [r for r in rows if outcome(r["verdict"])]
n_all, n_ver = len(rows), len(ver)
cnt = collections.Counter(outcome(r["verdict"]) for r in ver)
vc = collections.Counter(r["verdict"] for r in rows)
pct = lambda a, b: round(100 * a / b) if b else 0
retailers = sorted({r["retailer"] for r in rows})
higher_was = [r for r in rows if r.get("reference") and r["was"] > r["reference"] * 1.10]
hw_by = collections.Counter(r["retailer"] for r in higher_was)
own = sum(1 for r in rows if r["verdict"] == "Check the RRP" and "own brand" in (r.get("reason") or ""))
deep = vc["Check the RRP"] - own

# ---- retailer scorecard ----
by_ret = collections.defaultdict(list)
for r in rows:
    by_ret[r["retailer"]].append(r)
score = []
for ret, rs in by_ret.items():
    v = [r for r in rs if outcome(r["verdict"])]
    c = collections.Counter(outcome(r["verdict"]) for r in v)
    vv = collections.Counter(r["verdict"] for r in v)
    score.append(dict(ret=ret, n=len(rs), v=len(v), held=c["held"], catch=c["catch"], unconf=c["unconf"],
                      beaten=vv["Beaten elsewhere"], before=vv["Cheaper before"], hw=hw_by.get(ret, 0)))
main = sorted([s for s in score if s["v"] >= 5], key=lambda s: (-pct(s["held"], s["v"]), -s["v"]))
small = sorted([s for s in score if s["v"] < 5], key=lambda s: -s["n"])

# ---- categories ----
by_cat = collections.defaultdict(list)
for r in ver:
    by_cat[r["category"]].append(r)
cats = sorted([(c, len(rs), sum(outcome(r["verdict"]) == "held" for r in rs)) for c, rs in by_cat.items() if len(rs) >= 8],
              key=lambda x: -x[2] / x[1])


def bar_svg(items, w=640):
    """Horizontal stacked bars: held / catch / couldn't confirm, as shares of verified deals."""
    rowh, lab = 34, 150
    h = rowh * len(items) + 10
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Share of verified deals that held up, by retailer" style="width:100%;height:auto;font:13px Inter,sans-serif">']
    span = w - lab - 50
    for i, (name, held, catch, unconf, tot) in enumerate(items):
        y = 6 + i * rowh
        out.append(f'<text x="{lab-8}" y="{y+16}" text-anchor="end" fill="currentColor">{e(name)}</text>')
        x = lab
        for val, col in ((held, "#1f9d6b"), (catch, "#d9822b"), (unconf, "#9aa3ad")):
            ww = span * val / tot if tot else 0
            if ww:
                out.append(f'<rect x="{x:.1f}" y="{y+2}" width="{ww:.1f}" height="20" rx="3" fill="{col}"/>')
            x += ww
        out.append(f'<text x="{x+6:.1f}" y="{y+16}" fill="currentColor">{pct(held, tot)}%</text>')
    out.append("</svg>")
    return "".join(out)


chart = bar_svg([(s["ret"], s["held"], s["catch"], s["unconf"], s["v"]) for s in main])
legend = ('<p class="m" style="font-size:13px"><span style="color:#1f9d6b">■</span> Held up &nbsp; '
          '<span style="color:#d9822b">■</span> Had a catch &nbsp; <span style="color:#9aa3ad">■</span> Was-price couldn\'t be confirmed. '
          'Percentages are the share that held up. Retailers with at least 5 verified deals.</p>')

tr = "".join(f'<tr><td>{e(s["ret"])}</td><td class="n">{s["n"]}</td><td class="n">{s["v"]}</td><td class="n"><b>{pct(s["held"], s["v"])}%</b></td>'
             f'<td class="n">{s["beaten"]}</td><td class="n">{s["before"]}</td><td class="n">{s["unconf"]}</td><td class="n">{s["hw"]}</td></tr>' for s in main)
tr_small = ", ".join(f'{e(s["ret"])} ({s["held"]} of {s["v"]} held up)' if s["v"] else f'{e(s["ret"])} (none verifiable)' for s in small)
cat_tr = "".join(f'<tr><td>{e(c)}</td><td class="n">{n}</td><td class="n"><b>{pct(h, n)}%</b></td></tr>' for c, n, h in cats)


def find(pk, ret=None):
    for r in rows:
        if r["product_key"] == pk and (ret is None or r["retailer"] == ret):
            return r


ex = []
a, b = find("switch-2-mkw-bundle", "Amazon AU"), find("switch-2-mkw-bundle", "Kmart")
if a and b:
    ex.append(f"<li><b>Cheaper at another store.</b> The Nintendo Switch 2 + Mario Kart World bundle was {money(a['now'])} at Amazon while Kmart and Target had it for {money(b['now'])}.</li>")
h, s = find("sony-wh1000xm6", "Harvey Norman"), find("sony-wh1000xm6", "Sony AU")
if h and s:
    ex.append(f"<li><b>Big gaps between stores.</b> Sony's WH-1000XM6 headphones were {money(h['now'])} at Harvey Norman and {money(s['now'])} at Sony's own store (with a code).</li>")
t = find("tcl-75-c8l", "The Good Guys")
if t:
    ex.append(f"<li><b>Cheaper earlier in the year.</b> The TCL 75\" C8L was {money(t['now'])} at The Good Guys, about $270 more than JB Hi-Fi charged in September. The Good Guys' was-price ({money(t['was'])}) was also 21% higher than JB Hi-Fi's ({money(t['reference'])}).</li>")
ap = find("airpods-pro-3", "Amazon AU")
if ap:
    ex.append(f"<li><b>Genuinely good.</b> AirPods Pro 3 hit a record low of {money(ap['now'])} at Amazon.</li>")

title = "Black Friday 2026: which Australian discounts held up | Strikethrough"
desc = (f"We checked {n_all} Black Friday and Cyber Monday deals from {len(retailers)} Australian retailers. "
        f"Of {n_ver} we could verify, {pct(cnt['held'], n_ver)}% held up. Retailer scorecard and data.")
ld = [{"@context": "https://schema.org", "@type": "Article", "headline": "Black Friday 2026: which Australian discounts held up",
       "datePublished": "2026-12-01", "author": {"@type": "Person", "name": "Cameron Gibbens"},
       "publisher": {"@type": "Organization", "name": "Strikethrough", "url": SITE}, "url": f"{SITE}/report/black-friday-2026/"},
      {"@context": "https://schema.org", "@type": "Dataset", "name": "Strikethrough Black Friday 2026 deal checks (Australia)",
       "description": f"{n_all} Black Friday and Cyber Monday 2026 deals from {len(retailers)} Australian retailers, with sale price, was-price and verdict.",
       "creator": {"@type": "Person", "name": "Cameron Gibbens"}, "temporalCoverage": "2026-11-17/2026-11-30",
       "spatialCoverage": "Australia", "license": "https://creativecommons.org/licenses/by/4.0/",
       "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE}/data/season-2026/deals.csv"}}]
ldjson = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")

page = f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
{bp.GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{bp.head_common()}
<link rel="canonical" href="{SITE}/report/black-friday-2026/"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{SITE}/report/black-friday-2026/"><meta property="og:image" content="{SITE}/og/tvs-home-theatre.jpg"><meta name="twitter:card" content="summary_large_image">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{bp.CSS} .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:14px 0}} .kpis div{{border:1px solid var(--line);background:var(--card);border-radius:16px;padding:12px 14px}} .kpis b{{display:block;font-family:"Inter Tight",Inter,sans-serif;font-size:28px}} .kpis span{{color:var(--mute);font-size:13px}} table{{font-size:14px}} .scroll{{overflow-x:auto}}</style>
<script type="application/ld+json">{ldjson}</script></head><body>
{bp.GTM_BODY}<div class="w">
<a class="logo" href="/">Strike<s>through</s></a>
<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> › <span>Black Friday 2026 report</span></nav>
<h1>Black Friday 2026: which discounts held up</h1>
<p class="m">From 17 to 30 November we checked {n_all} Black Friday and Cyber Monday deals from {len(retailers)} Australian retailers against other stores' prices and each product's own price history. {n_ver} had enough data to judge. Published 1 December 2026 by Cameron Gibbens.</p>
<div class="kpis">
<div><b>{pct(cnt['held'], n_ver)}%</b><span>held up ({cnt['held']} of {n_ver})</span></div>
<div><b>{pct(cnt['catch'], n_ver)}%</b><span>had a catch ({cnt['catch']})</span></div>
<div><b>{pct(cnt['unconf'], n_ver)}%</b><span>was-price couldn't be confirmed ({cnt['unconf']})</span></div>
<div><b>{len(higher_was)}</b><span>deals with a was-price 10%+ above another store's</span></div>
</div>
<h2 class="s">What we found</h2>
<ul class="m">
<li><b>Most checked deals were real.</b> {cnt['held']} of {n_ver} were the best price we tracked, a record low or near one.</li>
<li><b>The most common catch was price, not the discount.</b> {vc['Beaten elsewhere']} deals were cheaper at another store, and {vc['Cheaper before']} had been cheaper earlier in the season.</li>
<li><b>Was-prices differed between stores.</b> {len(higher_was)} deals used a was-price more than 10% above another retailer's for the same product, {hw_by.most_common(1)[0][1]} of them at {e(hw_by.most_common(1)[0][0])}. We measured those discounts from the lower was-price.</li>
<li><b>Some was-prices couldn't be checked at all.</b> {own} were store-brand products that no other retailer sells, and {deep} were advertised at very deep discounts with no price history to confirm them. That doesn't mean they were wrong, only that we couldn't confirm them.</li>
<li><b>TVs held up best, vacuums least.</b> See the category table below.</li>
</ul>
<h2 class="s">Examples</h2>
<ul class="m">{''.join(ex)}</ul>
<h2 class="s">Retailer scorecard</h2>
{chart}{legend}
<div class="scroll"><table><thead><tr><th>Retailer</th><th>Deals</th><th>Verified</th><th>Held up</th><th>Cheaper elsewhere</th><th>Cheaper earlier</th><th>Was-price unconfirmed</th><th>Was-price 10%+ above another store</th></tr></thead><tbody>{tr}</tbody></table></div>
<p class="m">Fewer than 5 verified deals, so not scored: {tr_small}.</p>
<p class="m">{', '.join(e(x["ret"]) for x in main if x["v"] < 10)} had fewer than 10 verified deals each, so treat their scores as rough.</p>
<p class="m">A low score doesn't mean a retailer misled anyone. Kogan's figure, for example, is mostly its own-brand products, which we had no second store to compare with. Scores depend on which deals were promoted and which ones we could check.</p>
<h2 class="s">By category</h2>
<table><thead><tr><th>Category</th><th>Verified</th><th>Held up</th></tr></thead><tbody>{cat_tr}</tbody></table>
<p class="m">Categories with at least 8 verified deals.</p>
<h2 class="s">How we checked</h2>
<p class="m">For each deal we compared the sale price with the same product at other Australian retailers and with its price history from our own tracking and published reports. <b>Held up</b>: the lowest price we tracked, or a record or near-record low. <b>Had a catch</b>: another store was cheaper by more than 2%, the price had been lower earlier in the season, or the discount was tiny. <b>Was-price couldn't be confirmed</b>: no second store or history to check a large claimed discount against. Deals with neither another store nor any history ({n_all - n_ver}) are counted but not scored. Prices are as last checked during the sale. <a href="/method/">Full method</a>.</p>
<h2 class="s">Use the data</h2>
<p class="m">Download every deal with its prices and verdict: <a href="/data/season-2026/deals.csv">deals.csv</a> ({n_all} rows, CC BY 4.0: credit Strikethrough). Journalists: <a href="mailto:hello@strikethrough.com.au">hello@strikethrough.com.au</a> for breakdowns by retailer or category.</p>
<a class="cta" href="/#deals">See deals still on sale</a>
<p class="fine">Strikethrough is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict or a score. Corrections: <a href="/contact/">contact &amp; corrections</a>. <a href="/method/">Method</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a></p>
</div></body></html>"""

out = HERE / "report" / "black-friday-2026"
out.mkdir(parents=True, exist_ok=True)
(out / "index.html").write_text(page)

cols = ["product", "brand", "category", "retailer", "now", "was", "claimed_pct", "real_pct", "verdict", "reason", "seen", "source"]
with open(HERE / "data" / "season-2026" / "deals.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["product", "brand", "category", "retailer", "sale_price", "was_price", "advertised_discount_pct",
                "measured_discount_pct", "verdict", "outcome", "note", "last_checked", "source"])
    for r in sorted(rows, key=lambda r: (r["category"], r["product"], r["retailer"])):
        lab = bp.LABEL.get(r["verdict"], (r["verdict"],))[0]
        oc = {"held": "Held up", "catch": "Had a catch", "unconf": "Was-price unconfirmed"}.get(outcome(r["verdict"]), "Not scored")
        w.writerow([r["product"], r["brand"], r["category"], r["retailer"], r["now"], r["was"],
                    round(r["claimed_pct"] or 0, 1), "" if r["real_pct"] is None else round(r["real_pct"], 1),
                    lab, oc, r.get("reason") or "", r["seen"], r.get("source") or ""])
print("report:", n_all, "deals,", n_ver, "verified,", dict(cnt), "| scorecard", [(s["ret"], pct(s["held"], s["v"])) for s in main])
