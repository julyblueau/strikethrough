"""Build one static page per category, plus sitemap.xml and robots.txt.

Category pages are plain HTML that search engines can read without running
JavaScript: the checked deals for that category, each linking to its full price
story on the main page (/#d-<slug>) and to the retailer. Run after build.py.
"""
import html
import json
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).parent
SITE = "https://strikethrough.com.au"
rows = json.loads((HERE / "data" / "deals.json").read_text())["rows"]
aff = json.loads((HERE / "affiliates.json").read_text()) if (HERE / "affiliates.json").exists() else {"retailers": {}}

# Ended (Black Friday 2026) products by category, so live category pages and other ended
# pages can link to them; without this most ended /price/ pages had no internal links (GM, 28 Dec 2026).
_live_keys = {r["product_key"] for r in rows}
_arch_path = HERE / "data" / "season-2026" / "deals.json"
ENDED_BY_CAT = {}
_ak = {}  # product_key -> Black Friday 2026 rows (also used on live price pages, GM 1 Jan 2027)
if _arch_path.exists():
    for _r in json.loads(_arch_path.read_text())["rows"]:
        _ak.setdefault(_r["product_key"], []).append(_r)
    for _k, _rs in _ak.items():
        if _k not in _live_keys:
            _b = min(_rs, key=lambda r: r["now"])
            ENDED_BY_CAT.setdefault(_b["category"], []).append((_k, _b))
    for _v in ENDED_BY_CAT.values():
        _v.sort(key=lambda kb: (kb[1]["product"].lower(), kb[0]))


def ended_neighbours(cat, key, n=8):
    """The next n ended products in the category (alphabetical, wrapping), so every ended page gets inbound links."""
    lst = ENDED_BY_CAT.get(cat, [])
    keys = [k for k, _ in lst]
    if key not in keys:
        return lst[:n]
    i = keys.index(key)
    return [lst[(i + j) % len(lst)] for j in range(1, min(n, len(lst) - 1) + 1)]

LABEL = {
    "Record low": ("Record low", "good"), "Near record low": ("Near record low", "good"),
    "Cheapest tracked": ("Best price tracked", "good"), "Regular price drop": ("Often this price", "mid"),
    "Unverified": ("Not yet verified", "mid"), "Check the RRP": ("Was-price unconfirmed", "flag"),
    "Token discount": ("Small discount", "flag"), "Beaten elsewhere": ("Lower elsewhere", "flag"),
    "Cheaper before": ("Was cheaper recently", "flag"),
}


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def money(x):
    return f"${x:,.0f}" if x >= 100 or float(x).is_integer() else f"${x:,.2f}"


def affiliate(r):
    """Same rules as the main page: Amazon tag, or a network template with {url}."""
    url = r.get("link") or ""
    a = aff.get("retailers", {}).get(r["retailer"], {})
    if not url:
        return "", False
    if a.get("amazon_tag") and "amazon.com.au" in url:
        return url + ("&" if "?" in url else "?") + "tag=" + urllib.parse.quote(a["amazon_tag"]), True
    if a.get("template") and "{url}" in a["template"]:
        return a["template"].replace("{url}", urllib.parse.quote(url, safe="")), True
    return url, False


CLICK_JS = ("<script>document.addEventListener('click',function(ev){var a=ev.target.closest('a.buy');if(!a||typeof gtag!=='function')return;"
            "gtag('event','retailer_click',{retailer:a.dataset.retailer||'',product:a.dataset.product||'',affiliate:a.rel.indexOf('sponsored')>-1?'yes':'no',page_type:'price'});});</script>")

e = html.escape


# Price-drop alert on every price page (GM, 2 Jan 2027). Posts to the Worker's existing /api/subscribe "watch" form,
# the same one the homepage deal view uses; the daily alert job emails when the cheapest tracked price for this
# product_key falls at least 3% under the watched price. No worker change.
ALERT_CSS = (".alert{border:1px solid var(--line);background:var(--card);border-radius:20px;padding:14px 18px;margin:4px 0 22px}"
             ".alert p{margin:0 0 10px}.alert form{display:flex;gap:8px;flex-wrap:wrap}"
             ".alert input[type=email]{flex:1 1 220px;padding:11px 14px;border-radius:999px;border:1px solid var(--line);background:#0f0f11;color:inherit;font:inherit}"
             ".alert button{padding:11px 20px;border-radius:999px;border:0;background:linear-gradient(180deg,#ff5a4f,#e0362c);color:#fff;font:inherit;font-weight:600;cursor:pointer}"
             ".alert button:disabled{opacity:.6;cursor:default}.alert .fmsg{margin:8px 0 0;font-size:14px;color:var(--mute)}.alert .fmsg.ok{color:var(--green)}")
ALERT_JS = ("<script>(function(){var f=document.getElementById('alert-f');if(!f)return;var msg=document.getElementById('alert-msg');"
            "try{var s=localStorage.getItem('st-email');if(s)f.email.value=s;}catch(x){}"
            "f.addEventListener('submit',function(ev){ev.preventDefault();var em=f.email.value.trim();"
            "if(!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(em)){msg.textContent='Enter a valid email address.';return;}"
            "if(!/strikethrough\\.com\\.au$/.test(location.hostname)){msg.textContent='This only works on the live site, so nothing was sent from this preview.';return;}"
            "var b=f.querySelector('button');b.disabled=true;"
            "fetch('/api/subscribe',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(f)).toString()})"
            ".then(function(r){if(!r.ok)throw 0;msg.textContent=f.dataset.ok;msg.className='fmsg ok';try{localStorage.setItem('st-email',em);}catch(x){}"
            "if(typeof gtag==='function')gtag('event','price_watch',{product:f.product.value,page_type:'price'});})"
            ".catch(function(){b.disabled=false;msg.textContent=\"That didn't go through. Try again in a minute.\";});});})();</script>")


def alert_box(key, deal_id, price, lead):
    ok = f"Done. We'll email you if we see it below {money(price)}."
    return (f'<div class="alert" id="alert"><p><b>Price-drop alert.</b> {lead} One email per drop, and you can stop any time.</p>'
            f'<form id="alert-f" data-ok="{e(ok)}"><input type="hidden" name="form-name" value="watch">'
            f'<input type="hidden" name="product" value="{e(key)}"><input type="hidden" name="deal" value="{e(deal_id)}">'
            f'<input type="hidden" name="price" value="{price}"><p hidden><label>Leave blank<input name="bot-field"></label></p>'
            f'<input type="email" name="email" placeholder="Your email" aria-label="Email for price-drop alerts" autocomplete="email" required>'
            f'<button type="submit">Alert me</button></form><p class="fmsg" id="alert-msg" role="status"></p></div>')


def clip(text, n=158):
    """Trim a meta description to about n characters on a word boundary."""
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0].rstrip(",.;:") + "…"


def head_common():
    return ('<link rel="icon" href="/icons/icon-192.png"><link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">'
            '<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#0a0a0b">'
            '<meta property="og:site_name" content="Strikethrough"><meta property="og:locale" content="en_AU">')


def faq_html(qas):
    return '<h2 class="s">Questions</h2>' + "".join(f'<details class="qa"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in qas)


def faq_ld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}


history = json.loads((HERE / "data" / "history.json").read_text()) if (HERE / "data" / "history.json").exists() else {}
CSS = """:root{color-scheme:dark;--bg:#0a0a0b;--ink:#f5f5f7;--mute:#a1a1a6;--line:#26262a;--red:#ff453a;--green:#30d158;--card:#121214}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit}.w{max-width:1000px;margin:0 auto;padding:24px max(4vw,16px) 64px}
.logo{font-family:"Inter Tight",Inter,sans-serif;font-weight:700;letter-spacing:-.03em;font-size:24px;text-decoration:none}.logo s{text-decoration:none;position:relative}.logo s::after{content:"";position:absolute;left:-2px;right:-2px;top:52%;height:3px;background:var(--red);transform:rotate(-4deg)}
h1{font-family:"Inter Tight",Inter,sans-serif;font-weight:700;font-size:clamp(34px,5vw,54px);line-height:1.04;letter-spacing:-.03em;margin:28px 0 10px}
.lede{color:var(--mute);font-size:17px;max-width:62ch}.cta{display:inline-block;margin:14px 0 26px;padding:11px 20px;border-radius:999px;background:linear-gradient(180deg,#ff5a4f,#e0362c);color:#fff;text-decoration:none;font-weight:600}.cta.ghost{background:none;border:1px solid var(--line);color:inherit;margin-left:6px}
.d{border:1px solid var(--line);background:var(--card);border-radius:20px;padding:12px;margin-bottom:12px;display:grid;grid-template-columns:96px minmax(0,1fr) auto;gap:6px 16px;align-items:start}
.pic{width:96px;height:72px;border-radius:12px;background:radial-gradient(ellipse 60% 55% at 50% 42%,#2e2e40,transparent 70%),#18181b;display:grid;place-items:center}.pic img{width:84%}
.d h2{font-size:17px;margin:0;font-weight:600}.p{font-family:"Inter Tight",Inter,sans-serif;font-weight:700;font-size:26px;white-space:nowrap;text-align:right}
.was{color:var(--mute);text-decoration:line-through;text-decoration-color:var(--red);font-size:15px;font-weight:400;margin-left:8px}
.m{color:var(--mute);font-size:14px;margin:0}.v{font-size:13px;font-weight:600}.good{color:var(--green)}.flag{color:var(--red)}.mid{color:var(--mute)}
.l{font-size:14px;display:flex;gap:14px;flex-wrap:wrap;margin:6px 0 0}.l a{text-decoration:underline}.cats{display:flex;flex-wrap:wrap;gap:8px;margin-top:30px}.cats a{border:1px solid var(--line);background:#141416;border-radius:999px;padding:7px 13px;text-decoration:none;font-size:14px}
.fine{color:var(--mute);font-size:13px;margin-top:28px;max-width:75ch}
.bc{color:var(--mute);font-size:14px;margin-top:22px}.bc a{color:var(--mute)}.d h2 a{text-decoration:none}.d h2 a:hover{text-decoration:underline}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:15px}th,td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line)}th{color:var(--mute);font-weight:500;font-size:13px}td.n{white-space:nowrap;font-variant-numeric:tabular-nums}
.sum{border:1px solid var(--line);background:var(--card);border-radius:20px;padding:16px 18px;margin:8px 0 18px}.sum .big{font-family:"Inter Tight",Inter,sans-serif;font-weight:700;font-size:34px}
h2.s{font-size:20px;margin:30px 0 6px}.qa{border-bottom:1px solid var(--line);padding:10px 0}.qa summary{cursor:pointer;font-weight:600;list-style:none}.qa summary::-webkit-details-marker{display:none}.qa summary::after{content:" +";color:var(--mute)}.qa[open] summary::after{content:" –"}.qa p{color:var(--mute);margin:8px 0 2px}.rel{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;margin-top:10px}.rel a{border:1px solid var(--line);background:var(--card);border-radius:14px;padding:10px 12px;text-decoration:none;font-size:14px}.rel b{display:block;font-size:16px;margin-top:2px}
@media(max-width:600px){table{font-size:14px}th,td{padding:8px 5px}.d{grid-template-columns:72px minmax(0,1fr)}.pic{width:72px;height:56px}.p{grid-column:2;text-align:left}}"""

cats = sorted({r["category"] for r in rows})
latest = max(r["seen"] for r in rows)
latest_h = __import__("datetime").date.fromisoformat(latest).strftime("%-d %B %Y")
any_aff = False
urls = [SITE + "/"]
# Per-URL sitemap lastmod (GM, 29 Dec 2026): the date the page's content last changed, not the build date,
# so crawlers (and IndexNow, see scripts/indexnow.py) can tell which pages are new. Bump TEMPLATE_DATE
# when a page template's wording or layout changes.
TEMPLATE_DATE = "2026-12-28"  # ended pages retitled 27 Dec, linked 28 Dec
STATIC_DATE = {"method": "2026-12-22", "privacy": "2026-12-22", "terms": "2026-12-22", "contact": "2026-12-22"}
REPORT_DATE = "2026-12-26"
lastmod = {SITE + "/": latest}
for cat in cats:
    slug = slugify(cat)
    items = sorted([r for r in rows if r["category"] == cat], key=lambda r: -r["score"])
    good = sum(1 for r in items if LABEL.get(r["verdict"], ("", ""))[1] == "good")
    rets = sorted({r["retailer"] for r in items})
    best = items[0]
    title = f"{cat} Deals Australia, Checked | Strikethrough"
    desc = clip(f"{len(items)} {cat} deals from {len(rets)} Australian retailers, checked against price history "
                f"and other stores. {good} hold up. Best right now: {best['product']}, {money(best['now'])}.")
    body = []
    for r in items:
        lab, g = LABEL.get(r["verdict"], (r["verdict"], "mid"))
        href, is_aff = affiliate(r)
        any_aff = any_aff or is_aff
        rel = "sponsored nofollow noopener" if is_aff else "nofollow noopener"
        buy = f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(r["link_label"])}</a>' if href else ""
        pic = f'<img src="{e(r["image"])}" alt="{e(r["product"])}" loading="lazy" referrerpolicy="no-referrer">' if r.get("image") else f'<img src="/art/{slug}.svg" alt="" loading="lazy">'
        body.append(f"""<article class="d"><div class="pic">{pic}</div><div><h2><a href="/price/{e(r['product_key'])}/">{e(r['product'])}</a></h2>
<p class="m">{e(r['retailer'])} · <span class="v {g}">{e(lab)}</span> · real {round(r['real_pct'])}% off</p>
<p class="m">{e(r['reason'])}</p>
<p class="l"><a href="/price/{e(r['product_key'])}/">Price check</a><a href="/#d-{e(r['slug'])}">Price story</a>{buy}</p></div>
<div class="p">{money(r['now'])}<span class="was">{money(r['was'])}</span></div></article>""")
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"{cat} deals in Australia, checked",
          "url": f"{SITE}/deals/{slug}/", "numberOfItems": len(items), "itemListElement": []}
    for i, r in enumerate(items, 1):
        prod = {"@type": "Product", "name": r["product"], "brand": {"@type": "Brand", "name": r["brand"]}, "category": cat,
                "offers": {"@type": "Offer", "price": f"{r['now']:.2f}", "priceCurrency": "AUD",
                           "seller": {"@type": "Organization", "name": r["retailer"]}}}
        if r.get("link"):
            prod["offers"]["url"] = r["link"]
        if r.get("image"):
            prod["image"] = r["image"]
        ld["itemListElement"].append({"@type": "ListItem", "position": i, "url": f"{SITE}/price/{r['product_key']}/", "item": prod})
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Strikethrough", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": f"{cat} deals", "item": f"{SITE}/deals/{slug}/"}]}
    flag = sum(1 for r in items if LABEL.get(r["verdict"], ("", ""))[1] == "flag")
    agg = {}
    for r in items:
        a = agg.setdefault(r["retailer"], [0, 0]); a[0] += r["real_pct"]; a[1] += 1
    ranked = sorted(((v[0] / v[1], k, v[1]) for k, v in agg.items() if v[1] >= 3), reverse=True)
    best_good = next((r for r in items if LABEL.get(r["verdict"], ("", ""))[1] == "good"), None)
    qas = [(f"How many {cat} deals are genuine right now?",
            f"Of {len(items)} {cat} deals we checked, {good} hold up (a record low or the best price at any store we track) "
            f"and {flag} come with a catch, such as being cheaper at another store or a was-price we couldn't confirm. Checked {latest_h}.")]
    if ranked:
        top3 = ", ".join(f"{k} ({round(a)}% average real discount across {n} deals)" for a, k, n in ranked[:3])
        qas.append((f"Which retailer has the best {cat} discounts?", f"By average real discount, measured from the lowest was-price any store uses: {top3}."))
    if best_good:
        qas.append((f"What's the best {cat} deal right now?",
                    f"{best_good['product']} for {money(best_good['now'])} at {best_good['retailer']}: {best_good['reason']}"))
    ldjson = json.dumps([ld, crumbs, faq_ld(qas)], ensure_ascii=False).replace("</", "<\\/")
    other = "".join(f'<a href="/deals/{slugify(c)}/">{e(c)}</a>' for c in cats if c != cat)
    disc = f'<p class="fine">{e(aff.get("disclosure", ""))}</p>' if any(affiliate(r)[1] for r in items) else ""
    _ended = ENDED_BY_CAT.get(cat, [])
    ended_sec = (f'<h2 class="s">{e(cat)} price history: Black Friday 2026</h2><p class="m">Lowest prices we tracked on {len(_ended)} more {e(cat)} product{"s" if len(_ended) != 1 else ""} during Black Friday 2026. Those sales have ended; use them as benchmarks.</p>'
                 f'<div class="rel">' + "".join(f'<a href="/price/{e(k)}/">{e(b["product"])}<b>{money(b["now"])}</b></a>' for k, b in _ended) + '</div>') if _ended else ""
    page = f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','GTM-N8LGLSV5');</script>
<!-- End Google Tag Manager -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-DBGC2DTVBK"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-DBGC2DTVBK');</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{head_common()}
<link rel="canonical" href="{SITE}/deals/{slug}/"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/deals/{slug}/"><meta property="og:image" content="{SITE}/og/{slug}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:site_name" content="Strikethrough"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}/og/{slug}.jpg">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">{ldjson}</script></head><body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-N8LGLSV5" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) --><div class="w">
<a class="logo" href="/">Strike<s>through</s></a>
<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> › <span>{e(cat)}</span></nav>
<h1>{e(cat)} deals, checked</h1>
<p class="lede">We checked {len(items)} {e(cat)} deal{'s' if len(items) != 1 else ''} from {e(', '.join(rets))} against price history and the same product at other stores. {good} hold up. Prices last checked {e(latest_h)}.</p>
<a class="cta" href="/#c-{slug}">Filter, compare and see price stories</a>
{''.join(body)}
{faq_html(qas)}
{ended_sec}
<div class="cats">{other}</div>
{disc}
<p class="fine">Prices come from retailer pages and dated deal reports, change through the day, and may be member-only or colour-specific. Always confirm the price at checkout. Strikethrough is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict or a score. <a href="/method/">Method</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact &amp; corrections</a></p>
</div>{CLICK_JS}</body></html>"""
    out = HERE / "deals" / slug
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    urls.append(f"{SITE}/deals/{slug}/")
    lastmod[urls[-1]] = max(TEMPLATE_DATE, max(r["seen"] for r in items))


# ---- one page per product: /price/<product_key>/ ----
GTM_HEAD = """<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-N8LGLSV5');</script>
<!-- End Google Tag Manager -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-DBGC2DTVBK"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-DBGC2DTVBK');</script>"""
GTM_BODY = '<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-N8LGLSV5" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'

by_key = {}
for r in rows:
    by_key.setdefault(r["product_key"], []).append(r)
keys_by_cat = {}
for k, rs in by_key.items():
    keys_by_cat.setdefault(rs[0]["category"], []).append(k)

price_dir = HERE / "price"
price_dir.mkdir(exist_ok=True)
made = set()
for key, rs in by_key.items():
    rs = sorted(rs, key=lambda r: r["now"])
    best, top = rs[0], max(rs, key=lambda r: r["score"])
    name, cat = best["product"], best["category"]
    cslug = slugify(cat)
    lab, g = LABEL.get(best["verdict"], (best["verdict"], "mid"))
    n = len(rs)
    lo, hi = min(r["now"] for r in rs), max(r["now"] for r in rs)
    seen = max(r["seen"] for r in rs)
    seen_h = __import__("datetime").date.fromisoformat(seen).strftime("%-d %B %Y")
    title = f"{name}: {money(best['now'])} at {best['retailer']} | Strikethrough"
    if len(title) > 65:
        title = f"{name} price check | Strikethrough"
    if len(title) > 65:
        title = f"{name} | Strikethrough"
    stores = f"{n} Australian stores" if n > 1 else best["retailer"]
    desc = clip(f"Is {name} at {money(best['now'])} a good deal? Lowest price we track is {money(best['now'])} at {best['retailer']} "
                f"({lab.lower()}), checked against price history and {stores}. Last checked {seen_h}.")
    if n > 1:
        verdict_line = (f"The lowest price we track is <b>{money(best['now'])} at {e(best['retailer'])}</b>, "
                        f"{money(hi - lo)} less than the highest ({money(hi)}). Our verdict: <span class=\"v {g}\">{e(lab)}</span>.")
    else:
        verdict_line = f"Tracked at <b>{e(best['retailer'])}</b> for <b>{money(best['now'])}</b>. Our verdict: <span class=\"v {g}\">{e(lab)}</span>."
    trs = []
    for r in rs:
        l2, g2 = LABEL.get(r["verdict"], (r["verdict"], "mid"))
        href, is_aff = affiliate(r)
        rel = "sponsored nofollow noopener" if is_aff else "nofollow noopener"
        go = f'<a class="buy" href="{e(href)}" rel="{rel}" target="_blank" data-retailer="{e(r["retailer"])}" data-product="{e(name)}">Shop</a>' if href else ""
        trs.append(f'<tr><td>{e(r["retailer"])}</td><td class="n"><b>{money(r["now"])}</b></td><td class="n">{money(r["was"])}</td>'
                   f'<td class="n">{round(r["real_pct"])}%</td><td><span class="v {g2}">{e(l2)}</span></td><td>{go}</td></tr>')
    # price history summary from the tracked series for the cheapest store
    hist = history.get(best["id"], [])
    hnote = ""
    if len(hist) >= 2:
        ph = [p[1] for p in hist]
        first = __import__("datetime").date.fromisoformat(hist[0][0][:10]).strftime("%-d %B")
        hnote = (f'<p class="m">We have tracked {e(best["retailer"])}\'s price since {first}: lowest {money(min(ph))}, '
                 f'highest {money(max(ph))}, now {money(best["now"])}.</p>')
    # Black Friday 2026 benchmark for products on sale again (GM, 1 Jan 2027): without this the live page
    # dropped the season record its ended page had. Factual comparison only; verdicts are unchanged.
    bf = sorted(_ak.get(key, []), key=lambda r: r["now"])
    bf_html = ""
    if bf:
        b0 = bf[0]
        b_seen = __import__("datetime").date.fromisoformat(b0["seen"]).strftime("%-d %B %Y")
        gap = lo - b0["now"]
        if abs(gap) <= max(2, 0.01 * b0["now"]):
            cmp_txt = f"about the same as the lowest we tracked during Black Friday 2026: {money(b0['now'])} at {b0['retailer']}"
            cmp_ans = f"About the same. The lowest price we track now is {money(lo)}; during Black Friday 2026 it was {money(b0['now'])} at {b0['retailer']} (last checked {b_seen})."
        elif gap < 0:
            cmp_txt = f"{money(round(-gap))} less than the lowest we tracked during Black Friday 2026: {money(b0['now'])} at {b0['retailer']}"
            cmp_ans = f"Yes. The lowest price we track now is {money(lo)} at {best['retailer']}, {money(round(-gap))} less than the Black Friday 2026 low of {money(b0['now'])} at {b0['retailer']} (last checked {b_seen})."
        else:
            cmp_txt = f"{money(round(gap))} more than the lowest we tracked during Black Friday 2026: {money(b0['now'])} at {b0['retailer']}"
            cmp_ans = f"No. It was {money(round(gap))} cheaper during Black Friday 2026: {money(b0['now'])} at {b0['retailer']} (last checked {b_seen}), against {money(lo)} at {best['retailer']} now."
        def bflink(r):
            href, is_aff = affiliate(r)
            if not href:
                return ""
            rel = "sponsored nofollow noopener" if is_aff else "nofollow noopener"
            return f'<a class="buy" href="{e(href)}" rel="{rel}" target="_blank" data-retailer="{e(r["retailer"])}" data-product="{e(name)}">Today&rsquo;s price</a>'
        btrs = "".join(f'<tr><td>{e(r["retailer"])}</td><td class="n"><b>{money(r["now"])}</b></td><td class="n">{money(r["was"])}</td>'
                       f'<td class="n">{__import__("datetime").date.fromisoformat(r["seen"]).strftime("%-d %b")}</td><td>{bflink(r)}</td></tr>' for r in bf)
        bf_html = (f'<h2 class="s">Now vs Black Friday 2026</h2><p class="m">Today&rsquo;s lowest price, {money(lo)}, is {e(cmp_txt)}. '
                   f'Those Black Friday sales have ended; the prices below are as last checked during the sale.</p>'
                   f'<table><thead><tr><th>Store</th><th>Black Friday price</th><th>Was</th><th>Last checked</th><th></th></tr></thead><tbody>{btrs}</tbody></table>')
    def note(r):
        extra = r.get("history_note") or ""
        txt = r.get("reason") or ""
        return txt + (" " + extra if extra and extra not in txt else "")
    reasons = "".join(f'<li>{e(r["retailer"])}: {e(note(r).strip())}</li>' for r in rs if note(r).strip())
    related = [k for k in sorted(keys_by_cat.get(cat, []), key=lambda k: -max(x["score"] for x in by_key[k])) if k != key][:6]
    rel_html = "".join(f'<a href="/price/{e(k)}/">{e(by_key[k][0]["product"])}<b>{money(min(x["now"] for x in by_key[k]))}</b></a>' for k in related)
    img = best.get("image") or ""
    pic = (f'<img src="{e(img)}" alt="{e(name)}" referrerpolicy="no-referrer" style="max-width:220px;border-radius:14px">' if img else "")
    prod = {"@context": "https://schema.org", "@type": "Product", "name": name, "brand": {"@type": "Brand", "name": best["brand"]},
            "category": cat, "url": f"{SITE}/price/{key}/",
            "offers": {"@type": "AggregateOffer", "priceCurrency": "AUD", "lowPrice": f"{lo:.2f}", "highPrice": f"{hi:.2f}", "offerCount": n,
                       "offers": [{"@type": "Offer", "price": f"{r['now']:.2f}", "priceCurrency": "AUD",
                                   "seller": {"@type": "Organization", "name": r["retailer"]}, **({"url": r["link"]} if r.get("link") else {})} for r in rs]}}
    if img:
        prod["image"] = img
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Strikethrough", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": f"{cat} deals", "item": f"{SITE}/deals/{cslug}/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": f"{SITE}/price/{key}/"}]}
    qas = [(f"What's the cheapest price for {name} in Australia right now?",
            f"{money(best['now'])} at {best['retailer']}, as of {seen_h}." + (f" Across the {n} stores we track, prices range from {money(lo)} to {money(hi)}." if n > 1 else ""))]
    before = [r for r in rs if r["verdict"] == "Cheaper before"]
    if before:
        b = before[0]
        qas.append((f"Has {name} been cheaper before?", f"Yes. {b['retailer']} has had it for less earlier this season. {b.get('reason') or ''}".strip()))
    elif len(hist) >= 2:
        qas.append((f"Has {name} been cheaper before?", f"Not in our tracking. {best['retailer']}'s lowest price since {first} is {money(min(ph))}, and it's {money(best['now'])} now."))
    if best.get("claimed_pct") and best.get("real_pct") is not None:
        same = abs(best["claimed_pct"] - best["real_pct"]) < 2
        qas.append((f"Is the advertised discount on {name} real?",
                    f"{best['retailer']} advertises {round(best['claimed_pct'])}% off. " + ("That matches what we measure against other stores' was-prices." if same else
                    f"Measured from the lowest was-price any store uses for this product, the real discount is {round(best['real_pct'])}%.")))
    if bf:
        qas.append((f"Is {name} cheaper now than on Black Friday?", cmp_ans))
    ldjson = json.dumps([prod, crumbs, faq_ld(qas)], ensure_ascii=False).replace("</", "<\\/")
    has_aff = any(affiliate(r)[1] for r in rs + bf)
    disc = f'<p class="fine">{e(aff.get("disclosure", ""))}</p>' if has_aff else ""
    page = f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
{GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{head_common()}
<link rel="canonical" href="{SITE}/price/{key}/"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/price/{key}/"><meta property="og:image" content="{SITE}/og/{cslug}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}/og/{cslug}.jpg">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}{ALERT_CSS}</style>
<script type="application/ld+json">{ldjson}</script></head><body>
{GTM_BODY}<div class="w">
<a class="logo" href="/">Strike<s>through</s></a>
<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/deals/{cslug}/">{e(cat)}</a> › <span>{e(name)}</span></nav>
<h1>{e(name)}: is it a good deal?</h1>
<div class="sum"><div class="big">{money(best['now'])}</div><p class="m" style="margin-top:4px">{verdict_line}</p>{hnote}</div>
{pic}
{alert_box(key, top["id"], best["now"], f"We&rsquo;ll email you if any store we track sells it for less than {money(best['now'])}, today&rsquo;s lowest price.")}
<a class="cta" href="/#d-{e(top['slug'])}">See the full price story</a>
<h2 class="s">Prices at {'each store' if n > 1 else best['retailer']}</h2>
<table><thead><tr><th>Store</th><th>Now</th><th>Was</th><th>Real discount</th><th>Verdict</th><th></th></tr></thead><tbody>{''.join(trs)}</tbody></table>
<p class="m">Prices last checked <time datetime="{seen}">{e(seen_h)}</time>. "Real discount" is measured from the lowest was-price any store uses for this product, not each store's own.</p>
{f'<h2 class="s">Notes</h2><ul class="m">{reasons}</ul>' if reasons else ''}
{bf_html}
{faq_html(qas)}
<h2 class="s">How we check</h2>
<p class="m">We compare the same product across Australian retailers and against its recent price history. A price more than 2% above the cheapest store is marked "Lower elsewhere". If one store's was-price is more than 10% above another's, we measure the discount from the lower one. <a href="/method/">More on our method</a>.</p>
{f'<h2 class="s">More {e(cat)} price checks</h2><div class="rel">{rel_html}</div>' if rel_html else ''}
{disc}
<p class="fine">Prices change through the day and may be member-only or colour-specific. Always confirm the price at checkout. Strikethrough is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict or a score. <a href="/method/">Method</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact &amp; corrections</a></p>
</div>{CLICK_JS}{ALERT_JS}</body></html>"""
    d = price_dir / key
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page)
    made.add(key)
    urls.append(f"{SITE}/price/{key}/")
    lastmod[urls[-1]] = max(TEMPLATE_DATE, max(r["seen"] for r in by_key[key]))


# ---- ended deals: keep their pages (and indexed URLs) alive as a season price record ----
ARCH = HERE / "data" / "season-2026" / "deals.json"
arch_rows = json.loads(ARCH.read_text())["rows"] if ARCH.exists() else []
arch_by_key = {}
for r in arch_rows:
    arch_by_key.setdefault(r["product_key"], []).append(r)
ended_by_cat = {}
for key, rs in arch_by_key.items():
    if key in made:
        continue
    rs = sorted(rs, key=lambda r: r["now"])
    best = rs[0]
    name, cat = best["product"], best["category"]
    cslug = slugify(cat)
    ended_by_cat.setdefault(cat, []).append((key, best))
    seen_h = __import__("datetime").date.fromisoformat(best["seen"]).strftime("%-d %B %Y")
    # Titles aim at "<product> price" / "price history" searches (GM, 27 Dec 2026), not the ended sale.
    m = money(best['now'])
    title = next(t for t in (f"{name} Price Australia: Lowest Tracked {m} | Strikethrough",
                             f"{name} Price Australia: Lowest Tracked {m}",
                             f"{name} Price: Lowest Tracked {m}",
                             f"{name} Price History | Strikethrough",
                             f"{name} Price History", name) if len(t) <= 65 or t == name)
    desc = clip(f"{name} price history in Australia: the lowest price we tracked was {m} at {best['retailer']} "
                f"(Black Friday 2026, last checked {seen_h}). Compare today's price before you buy.")
    def golink(r, text):
        href, is_aff = affiliate(r)
        if not href:
            return ""
        rel = "sponsored nofollow noopener" if is_aff else "nofollow noopener"
        return f'<a class="buy" href="{e(href)}" rel="{rel}" target="_blank" data-retailer="{e(r["retailer"])}" data-product="{e(name)}">{text}</a>'
    trs = "".join(f'<tr><td>{e(r["retailer"])}</td><td class="n"><b>{money(r["now"])}</b></td><td class="n">{money(r["was"])}</td>'
                  f'<td><span class="v {LABEL.get(r["verdict"], (r["verdict"], "mid"))[1]}">{e(LABEL.get(r["verdict"], (r["verdict"], "mid"))[0])}</span></td>'
                  f'<td>{golink(r, "Today&rsquo;s price")}</td></tr>' for r in rs)
    first_link = next((r for r in rs if r.get("link")), None)
    main_cta = (golink(first_link, f"Check today&rsquo;s price at {e(first_link['retailer'])}").replace('class="buy"', 'class="buy cta"', 1)
                if first_link else "")
    has_aff = any(affiliate(r)[1] for r in rs)
    disc = f'<p class="fine">{e(aff.get("disclosure", ""))}</p>' if has_aff else ""
    live = sorted(keys_by_cat.get(cat, []), key=lambda k: -max(x["score"] for x in by_key[k]))[:6]
    rel_html = "".join(f'<a href="/price/{e(k)}/">{e(by_key[k][0]["product"])}<b>{money(min(x["now"] for x in by_key[k]))}</b></a>' for k in live)
    sib_html = "".join(f'<a href="/price/{e(k)}/">{e(b["product"])}<b>{money(b["now"])}</b></a>' for k, b in ended_neighbours(cat, key))
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Strikethrough", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": f"{cat} deals", "item": f"{SITE}/deals/{cslug}/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": f"{SITE}/price/{key}/"}]}
    qas = [(f"What is the lowest price for {name} in Australia?",
            f"The lowest price we tracked was {money(best['now'])} at {best['retailer']}, during Black Friday 2026 (last checked {seen_h})."),
           (f"What was the Black Friday 2026 price for {name}?",
            f"The lowest price we tracked was {money(best['now'])} at {best['retailer']}, last checked {seen_h}. That sale has ended."),
           (f"Is {name} still on sale?",
            "We're no longer tracking it as a live deal. Check the retailer for today's price, and compare it with the Black Friday price above before you buy.")]
    ldjson = json.dumps([crumbs, faq_ld(qas)], ensure_ascii=False).replace("</", "<\\/")
    page = f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
{GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{head_common()}
<link rel="canonical" href="{SITE}/price/{key}/"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}/og/{cslug}.jpg">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}{ALERT_CSS}</style>
<script type="application/ld+json">{ldjson}</script></head><body>
{GTM_BODY}<div class="w">
<a class="logo" href="/">Strike<s>through</s></a>
<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/deals/{cslug}/">{e(cat)}</a> › <span>{e(name)}</span></nav>
<h1>{e(name)} price history</h1>
<div class="sum"><div class="big">{money(best['now'])}</div><p class="m" style="margin-top:4px">The lowest price we tracked was <b>{money(best['now'])} at {e(best['retailer'])}</b> (last checked {e(seen_h)}). <b>This deal has ended.</b> Use this price as a benchmark for the next sale.</p></div>
{main_cta} <a class="cta ghost" href="/#deals">See deals still on sale</a>
{alert_box(key, best.get("id", ""), best["now"], f"We&rsquo;ll email you if we see it on sale for less than {money(best['now'])}, its Black Friday 2026 low.")}
<h2 class="s">Black Friday 2026 prices</h2>
<table><thead><tr><th>Store</th><th>Sale price</th><th>Was</th><th>Our verdict then</th><th></th></tr></thead><tbody>{trs}</tbody></table>
<p class="m">Compare today&rsquo;s price with the Black Friday price above: if it&rsquo;s higher, the next big sale may be worth waiting for.</p>
{faq_html(qas)}
{f'<h2 class="s">{e(cat)} deals still on sale</h2><div class="rel">{rel_html}</div>' if rel_html else ''}
{f'<h2 class="s">More {e(cat)} price histories</h2><div class="rel">{sib_html}</div>' if sib_html else ''}
{disc}
<p class="fine">Prices are as last checked during the sale and are no longer current. Strikethrough is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict or a score. <a href="/method/">Method</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact &amp; corrections</a></p>
</div>{CLICK_JS}{ALERT_JS}</body></html>"""
    d = price_dir / key
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page)
    made.add(key)
    urls.append(f"{SITE}/price/{key}/")
    lastmod[urls[-1]] = max(TEMPLATE_DATE, best["seen"])

# categories with no live deals left: a short page listing their Black Friday prices
for cat, items in ended_by_cat.items():
    if cat in cats:
        continue
    cslug = slugify(cat)
    lis = "".join(f'<a href="/price/{e(k)}/">{e(b["product"])}<b>{money(b["now"])} at {e(b["retailer"])}</b></a>' for k, b in sorted(items, key=lambda kb: kb[1]["product"]))
    page = f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
{GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(cat)} Black Friday 2026 prices | Strikethrough</title><meta name="description" content="{e(clip(f'Black Friday 2026 prices for {len(items)} {cat} products in Australia. The sale has ended; use these as benchmarks for the next sale.'))}">{head_common()}
<link rel="canonical" href="{SITE}/deals/{cslug}/">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
{GTM_BODY}<div class="w">
<a class="logo" href="/">Strike<s>through</s></a>
<h1>{e(cat)}: Black Friday 2026 prices</h1>
<p class="m">There are no live {e(cat)} deals right now. These are the lowest prices we tracked during Black Friday 2026, to use as benchmarks for the next sale.</p>
<a class="cta" href="/#deals">See deals still on sale</a>
<div class="rel">{lis}</div>
<p class="fine">Prices are as last checked during the sale and are no longer current. <a href="/method/">Method</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact &amp; corrections</a></p>
</div>{CLICK_JS}</body></html>"""
    out = HERE / "deals" / cslug
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    urls.append(f"{SITE}/deals/{cslug}/")
    lastmod[urls[-1]] = max(TEMPLATE_DATE, max(b["seen"] for _, b in items))
ended_cats = {slugify(c) for c in ended_by_cat}

# ---- /price/ hub (GM, 30 Dec 2026): every price history on one crawlable page, by category ----
hub = {}
for k, rs in by_key.items():
    b = min(rs, key=lambda r: r["now"])
    hub.setdefault(b["category"], []).append((b["product"], k, b["now"], b["retailer"], True))
for cat, items in ended_by_cat.items():
    for k, b in items:
        hub.setdefault(cat, []).append((b["product"], k, b["now"], b["retailer"], False))
n_hub = sum(len(v) for v in hub.values())
n_live_hub = sum(1 for v in hub.values() for x in v if x[4])
hub_secs = []
for cat in sorted(hub):
    items = sorted(hub[cat], key=lambda x: x[0].lower())
    cards = "".join(f'<a href="/price/{e(k)}/">{e(n)}<b>{money(p)} at {e(st)}</b>'
                    f'<span class="m">{"On sale now" if live else "Lowest tracked, Black Friday 2026"}</span></a>'
                    for n, k, p, st, live in items)
    hub_secs.append(f'<h2 class="s" id="{slugify(cat)}"><a href="/deals/{slugify(cat)}/">{e(cat)}</a> '
                    f'<span class="m">({len(items)})</span></h2><div class="rel">{cards}</div>')
jump = " · ".join(f'<a href="#{slugify(c)}">{e(c)}</a>' for c in sorted(hub))
hub_title = "Price History Australia: Lowest Tracked Prices | Strikethrough"
hub_desc = clip(f"Price history for {n_hub} products sold in Australia: the lowest price we've tracked for each, "
                f"across TVs, vacuums, headphones, phones, appliances and more. {n_live_hub} are on sale now. Last checked {latest_h}.")
hub_ld = json.dumps([{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Price history Australia",
                      "url": f"{SITE}/price/", "description": hub_desc},
                     {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                         {"@type": "ListItem", "position": 1, "name": "Strikethrough", "item": f"{SITE}/"},
                         {"@type": "ListItem", "position": 2, "name": "Price history", "item": f"{SITE}/price/"}]}],
                    ensure_ascii=False).replace("</", "<\\/")
(price_dir / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
{GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(hub_title)}</title><meta name="description" content="{e(hub_desc)}">{head_common()}
<link rel="canonical" href="{SITE}/price/"><meta property="og:title" content="{e(hub_title)}"><meta property="og:description" content="{e(hub_desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/price/">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}.rel .m{{display:block;font-size:12px;margin-top:2px}}h2.s a{{text-decoration:none}}</style>
<script type="application/ld+json">{hub_ld}</script></head><body>
{GTM_BODY}<div class="w">
<a class="logo" href="/">Strike<s>through</s></a>
<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> › <span>Price history</span></nav>
<h1>Price history, Australia</h1>
<p class="lede">The lowest price we've tracked for {n_hub} products at Australian stores. {n_live_hub} are on sale now and re-checked every morning; the rest are Black Friday 2026 prices, kept as a benchmark for the next sale.</p>
<a class="cta" href="/#deals">See deals on sale now</a>
<p class="m">{jump}</p>
{''.join(hub_secs)}
<p class="fine">Prices last checked {e(latest_h)} for deals on sale now; ended prices are as last checked during the sale. Strikethrough is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict or a score. <a href="/method/">Method</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact &amp; corrections</a></p>
</div></body></html>""")
urls.insert(1, f"{SITE}/price/")
lastmod[f"{SITE}/price/"] = latest

# ---- /sales-calendar/ (GM, 31 Dec 2026): crawlable sale calendar for "sales calendar 2027", ----
# "when is Black Friday 2027" and "EOFY sales 2027" searches. Built from data/calendar.json
# (build_calendar.py) and our own deal data; the homepage calendar is drawn by JavaScript.
import datetime as _dt
CAL_DATE = "2026-12-31"
_cal = json.loads((HERE / "data" / "calendar.json").read_text())["rows"]
_today = _dt.date.fromisoformat(latest)
_arch = json.loads(_arch_path.read_text())["rows"] if _arch_path.exists() else []
_bf_good = sum(1 for r in _arch if LABEL.get(r["verdict"], ("", ""))[1] == "good")
_bf_flag = sum(1 for r in _arch if LABEL.get(r["verdict"], ("", ""))[1] == "flag")
_live_good = sum(1 for r in rows if LABEL.get(r["verdict"], ("", ""))[1] == "good")


def _d(s):
    return _dt.date.fromisoformat(s) if s else None


def _fmt(d):
    return d.strftime("%a %-d %B %Y")


cal_rows, cal_qas = [], []
for ev in _cal:
    s, en = _d(ev["start"]), _d(ev["end"])
    if s and en and s <= _today <= en:
        status = '<span class="good">On now</span>'
    elif en and en < _today:
        status = "Ended"
    elif s:
        status = _fmt(s) + (f" – {_fmt(en)}" if en and en != s else "")
    else:
        status = "Dates TBC"
    note = ""
    if ev["event"].startswith("Boxing Day") and status.startswith("<span"):
        note = (f'<br><span class="m">We\'re tracking {len(rows)} deals now; {_live_good} are the lowest price we\'ve tracked or close to it. '
                f'<a href="/#deals">See them</a></span>')
    if ev["event"].startswith("Black Friday") and _arch:
        note = (f'<br><span class="m">Last year we checked {len(_arch)} Black Friday 2026 deals: {_bf_good} were at or near the lowest price we tracked, '
                f'{_bf_flag} had a catch. <a href="/report/black-friday-2026/">Read the report</a></span>')
    cal_rows.append(f'<tr><td><b>{e(ev["event"])}</b>{note}</td><td>{e(ev["when"])}</td><td>{e(ev["what"])}</td><td class="n">{status}</td></tr>')
    if s and ev["fixed"] and (not en or en >= _today):
        yr = s.year
        if s == en or not en:
            a = f"{ev['event']} {yr} falls on {_fmt(s)}."
        else:
            a = f"{ev['event']} {yr} runs from {_fmt(s)} to {_fmt(en)}."
        a += f" Expect discounts on {ev['what'][0].lower() + ev['what'][1:]}."
        qn = {"Boxing Day sales": "are the Boxing Day sales", "End of financial year (EOFY)": "are the EOFY sales",
              "Black Friday & Cyber Monday": "are Black Friday and Cyber Monday"}.get(ev["event"], "is " + ev["event"])
        cal_qas.append((f"When {qn} {yr} in Australia?", a))
    elif not s:
        cal_qas.append((f"When is {ev['event']} {_today.year + (1 if _today.month == 12 else 0)} in Australia?",
                        f"{ev['when']}. Retailers announce the exact dates a few weeks ahead; this page shows them once they're confirmed."))
cal_qas.append(("How do I know if a sale price is a real discount?",
                "Compare the sale price with what the product sold for recently at the same store and at other Australian stores, "
                "not only with the was-price on the ticket. Strikethrough does this for every deal it lists and explains each verdict on the product's price page."))
cal_title = "Australian Sales Calendar 2027: Sale Dates and What to Buy | Strikethrough"
cal_desc = clip("Australia's big sales for 2027 in one place: Boxing Day, Click Frenzy, EOFY in June, Amazon Prime Day, "
                "Singles Day and Black Friday (Fri 26 November 2027), with what usually goes on sale.")
cal_ld = json.dumps([{"@context": "https://schema.org", "@type": "WebPage", "name": "Australian sales calendar 2027",
                      "url": f"{SITE}/sales-calendar/", "description": cal_desc, "dateModified": CAL_DATE},
                     {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                         {"@type": "ListItem", "position": 1, "name": "Strikethrough", "item": f"{SITE}/"},
                         {"@type": "ListItem", "position": 2, "name": "Sales calendar", "item": f"{SITE}/sales-calendar/"}]},
                     faq_ld(cal_qas)], ensure_ascii=False).replace("</", "<\\/")
_cal_dir = HERE / "sales-calendar"
_cal_dir.mkdir(exist_ok=True)
(_cal_dir / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8">
{GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(cal_title)}</title><meta name="description" content="{e(cal_desc)}">{head_common()}
<link rel="canonical" href="{SITE}/sales-calendar/"><meta property="og:title" content="{e(cal_title)}"><meta property="og:description" content="{e(cal_desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}/sales-calendar/">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}td .m{{display:inline-block;margin-top:4px}}@media(max-width:600px){{.cal thead{{display:none}}.cal tr{{display:block;border-bottom:1px solid var(--line);padding:8px 0}}.cal td{{display:block;border:0;padding:3px 0}}}}</style>
<script type="application/ld+json">{cal_ld}</script></head><body>
{GTM_BODY}<div class="w">
<a class="logo" href="/">Strike<s>through</s></a>
<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> › <span>Sales calendar</span></nav>
<h1>Australian sales calendar 2027</h1>
<p class="lede">The big sale events in Australia over the next year, and what usually goes on sale in each. Some dates are fixed by the calendar; the rest are set by retailers a few weeks ahead, so we show the usual month until they're announced.</p>
<a class="cta" href="/#deals">See deals on sale now</a><a class="cta ghost" href="/price/">Price history</a>
<table class="cal"><thead><tr><th>Sale</th><th>When</th><th>What usually drops</th><th>Dates</th></tr></thead><tbody>{''.join(cal_rows)}</tbody></table>
<h2 class="s">Before you buy in a sale</h2>
<p class="m" style="font-size:15px;max-width:70ch">A was-price on a ticket tells you what the store says it charged, not what the product usually sells for. We check each deal against its recent price at the same store and at other Australian stores, so you can see whether a sale price is the lowest it has been. Look up any product in our <a href="/price/">price histories</a>, or browse deals by category: {" · ".join(f'<a href="/deals/{slugify(c)}/">{e(c)}</a>' for c in cats)}.</p>
{faq_html(cal_qas)}
<p class="fine">Sale dates as known on {_fmt(_dt.date.fromisoformat(CAL_DATE))}; deal counts as last checked {e(latest_h)}. Strikethrough is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict or a score. <a href="/method/">Method</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact &amp; corrections</a></p>
</div></body></html>""")
urls.insert(2, f"{SITE}/sales-calendar/")
lastmod[f"{SITE}/sales-calendar/"] = max(CAL_DATE, latest)

# remove product pages that are no longer tracked
for d in price_dir.iterdir():
    if d.is_dir() and d.name not in made:
        for f in d.iterdir():
            f.unlink()
        d.rmdir()

# ---- static links on the homepage (crawlable without JavaScript) ----
idx = HERE / "index.html"
ih = idx.read_text()
top_keys = sorted(by_key, key=lambda k: -max(x["score"] for x in by_key[k]))[:24]
links = ('<details class="fl"><summary>Browse deals by category</summary><p>'
         + " · ".join(f'<a href="/deals/{slugify(c)}/">{e(c)}</a>' for c in cats) + '</p></details>'
         + '<details class="fl"><summary>Popular price checks</summary><p>'
         + " · ".join(f'<a href="/price/{e(k)}/">{e(by_key[k][0]["product"])}</a>' for k in top_keys)
         + f' · <a href="/price/">All {n_hub} price histories</a> · <a href="/sales-calendar/">Sales calendar 2027</a></p></details>')
ng = sum(1 for r in rows if LABEL.get(r["verdict"], ("", ""))[1] == "good")
nf = sum(1 for r in rows if LABEL.get(r["verdict"], ("", ""))[1] == "flag")
nret = len({r["retailer"] for r in rows})
ih = re.sub(r'(<h1 class="disp" id="headline">).*?(</h1>)', lambda m: m.group(1) + "Is that discount real?" + m.group(2), ih, count=1, flags=re.S)
ih = re.sub(r'(<p class="lede" id="sub">).*?(</p>)', lambda m: m.group(1) + f"We check Australian deals against price history and other stores, and re-check them every morning. Tracking {len(rows)} deals on {len(by_key)} products right now." + m.group(2), ih, count=1, flags=re.S)
ih = re.sub(r"<!--SEO-LINKS-->.*?<!--/SEO-LINKS-->", lambda m: "<!--SEO-LINKS-->" + links + "<!--/SEO-LINKS-->", ih, flags=re.S)
idx.write_text(ih)
print(len(made), "product pages")

# remove pages for categories that no longer exist
for d in (HERE / "deals").iterdir():
    if d.is_dir() and d.name not in {slugify(c) for c in cats} | ended_cats:
        for f in d.iterdir():
            f.unlink()
        d.rmdir()

urls += [f"{SITE}/{p}/" for p in ("method", "privacy", "terms", "contact")]
lastmod.update({f"{SITE}/{p}/": d for p, d in STATIC_DATE.items()})
lastmod[f"{SITE}/report/black-friday-2026/"] = REPORT_DATE
if (HERE / "report" / "black-friday-2026" / "index.html").exists():
    urls.insert(1, f"{SITE}/report/black-friday-2026/")
(HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + "".join(f"  <url><loc>{u}</loc><lastmod>{lastmod.get(u, latest)}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /share/\n\nSitemap: {SITE}/sitemap.xml\n")
print(len(cats), "category pages")
