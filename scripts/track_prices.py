#!/usr/bin/env python3
"""Daily price tracker.

1. data/track.json maps a deal id ("product@Retailer") to its product page URL.
   Ids without a URL are discovered automatically where the retailer allows it
   (Shopify stores via /search/suggest.json), and checked against the product
   name so a wrong match is not saved.
2. Each URL is fetched politely (robots.txt respected, identified user agent,
   a pause between requests) and the price is read from, in order:
   Shopify product .js -> schema.org JSON-LD -> price meta tags.
3. Prices are appended to data/scraped_history.json as [timestamp, price],
   and the latest status per id goes to data/scraped_status.json.

Standard library only, so it runs on a bare GitHub Actions runner.
"""
import json, re, sys, time, html, urllib.parse, urllib.request, urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEALS = ROOT / "data" / "deals.json"
TRACK = ROOT / "data" / "track.json"
HIST = ROOT / "data" / "scraped_history.json"
STATUS = ROOT / "data" / "scraped_status.json"

UA = "StrikethroughBot/1.0 (+https://strikethrough.com.au/method/; hello@strikethrough.com.au)"
PAUSE = 2.5          # seconds between requests to the same site
MAX_FETCH = 400      # safety cap per run
SKIP = {"Amazon AU"} # blocks automated access; needs an official data source instead

# Retailers on Shopify (product discovery via /search/suggest.json)
SHOPIFY = {
    "JB Hi-Fi": "https://www.jbhifi.com.au",
}

# Retailers whose product URLs are discovered from their published sitemaps
SITEMAPS = {
    "JB Hi-Fi": "https://www.jbhifi.com.au/sitemap.xml",
    "The Good Guys": "https://www.thegoodguys.com.au/sitemap.xml",
    "Target": "https://www.target.com.au/sitemap.xml",
    "Myer": "https://www.myer.com.au/sitemap.xml",
    "Officeworks": "https://www.officeworks.com.au/sitemap.xml",
    "Big W": "https://www.bigw.com.au/sitemap.xml",
    "Bing Lee": "https://www.binglee.com.au/sitemap.xml",
}

_robots, _last, _maps = {}, {}, {}


def load(p, default):
    try:
        return json.loads(p.read_text())
    except Exception:
        return default


def allowed(url):
    host = urllib.parse.urlsplit(url)
    base = f"{host.scheme}://{host.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                rp.parse(r.read().decode("utf-8", "ignore").splitlines())
        except Exception:
            rp.parse([])  # no robots.txt reachable -> treat as allowed
        _robots[base] = rp
    return _robots[base].can_fetch(UA, url)


def get(url, accept="text/html,application/json"):
    host = urllib.parse.urlsplit(url).netloc
    wait = PAUSE - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept,
                                               "Accept-Language": "en-AU,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore"), r.geturl()


# ---------- price extraction ----------

def _num(v):
    try:
        f = float(str(v).replace(",", "").replace("$", "").strip())
        return f if 0 < f < 100000 else None
    except Exception:
        return None


def from_shopify(url):
    if "/products/" not in url:
        return None
    parts = urllib.parse.urlsplit(url)
    variant = urllib.parse.parse_qs(parts.query).get("variant", [None])[0]
    js_url = f"{parts.scheme}://{parts.netloc}{parts.path.rstrip('/')}.js"
    body, _ = get(js_url, "application/json")
    data = json.loads(body)
    vs = data.get("variants") or []
    pick = next((v for v in vs if str(v.get("id")) == str(variant)), None) if variant else None
    pick = pick or next((v for v in vs if v.get("available")), None) or (vs[0] if vs else None)
    cents = (pick or {}).get("price", data.get("price"))
    return {"price": round(cents / 100, 2), "title": data.get("title"),
            "available": bool((pick or {}).get("available", data.get("available"))),
            "method": "shopify"} if cents else None


def _walk(node):
    if isinstance(node, list):
        for x in node:
            yield from _walk(x)
    elif isinstance(node, dict):
        yield node
        for k in ("@graph", "mainEntity", "itemListElement"):
            if k in node:
                yield from _walk(node[k])


def from_jsonld(page):
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(html.unescape(block.strip()))
        except Exception:
            continue
        for n in _walk(data):
            t = n.get("@type")
            if t != "Product" and not (isinstance(t, list) and "Product" in t):
                continue
            offers = n.get("offers") or {}
            offers = offers if isinstance(offers, list) else [offers]
            for o in offers:
                p = _num(o.get("price") or o.get("lowPrice")
                         or (o.get("priceSpecification") or {}).get("price"))
                if p:
                    avail = str(o.get("availability", "")).lower()
                    return {"price": p, "title": n.get("name"),
                            "available": "outofstock" not in avail and "soldout" not in avail,
                            "method": "jsonld"}
    return None


def from_meta(page):
    for pat in (r'property=["\'](?:product|og):price:amount["\'][^>]*content=["\']([\d.,]+)',
                r'content=["\']([\d.,]+)["\'][^>]*property=["\'](?:product|og):price:amount',
                r'itemprop=["\']price["\'][^>]*content=["\']([\d.,]+)'):
        m = re.search(pat, page, re.I)
        if m and _num(m.group(1)):
            t = re.search(r'<title>(.*?)</title>', page, re.S | re.I)
            return {"price": _num(m.group(1)), "title": html.unescape(t.group(1).strip()) if t else None,
                    "available": True, "method": "meta"}
    return None


def from_embedded(page):
    """Retailer state blobs (e.g. Officeworks "edlpPrice":"685.00")."""
    m = re.search(r'"edlpPrice"\s*:\s*"?([\d.]+)', page)
    if m and _num(m.group(1)):
        t = re.search(r'<title>(.*?)</title>', page, re.S | re.I)
        return {"price": _num(m.group(1)), "title": html.unescape(t.group(1).strip()) if t else None,
                "available": True, "method": "embedded"}
    return None


def price_of(url):
    try:
        r = from_shopify(url)
        if r:
            return r
    except Exception:
        pass
    page, final = get(url)
    r = from_jsonld(page) or from_meta(page) or from_embedded(page)
    if not r and len(page) < 5000:
        raise RuntimeError("blocked (bot check page)")
    if not r and urllib.parse.urlsplit(final).path.rstrip("/") != urllib.parse.urlsplit(url).path.rstrip("/"):
        raise RuntimeError("redirected - product page gone: " + final)
    return r


# ---------- discovery ----------

STOP = {"the", "and", "with", "for", "in", "of", "a", "smart", "inch", "tv", "4k"}


def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+", (s or "").lower()) if t not in STOP]


# Words that mark an accessory, part or second-hand listing rather than the product
NOT_PRODUCT = {"kit", "strap", "straps", "case", "cover", "cable", "charger", "protector", "refurbished",
               "renewed", "screen", "mount", "bracket", "replacement", "filter", "filters", "skin",
               "band", "bands", "dock", "stand", "sleeve", "pouch", "adapter", "polisher", "prismshield",
               "compatible", "for", "game", "edition", "voucher"}


def same_product(name, title):
    want, have = tokens(name), set(tokens(title))
    raw_have = set(re.findall(r"[a-z0-9]+", (title or "").lower()))
    raw_want = set(re.findall(r"[a-z0-9]+", (name or "").lower()))
    if not want:
        return False
    if want[0] not in have:
        return False  # brand (first word) must appear
    if (raw_have & NOT_PRODUCT) - raw_want:
        return False  # accessory / refurbished / other listing
    if not all(t in raw_have for t in raw_want if t.isdigit()):
        return False  # every number in the name (size, generation) must appear
    wseq = re.findall(r"[a-z0-9]+", (name or "").lower())
    hseq = " " + " ".join(re.findall(r"[a-z0-9]+", (title or "").lower())) + " "
    for a, b in zip(wseq, wseq[1:]):
        if b.isdigit() and not a.isdigit() and a not in STOP and f" {a} {b} " not in hseq:
            return False  # "ring 5" must not match "ring 4 size 5"
    models = [t for t in want if re.search(r"\d", t) and re.search(r"[a-z]", t)]
    if models and not all(m in have for m in models):
        return False  # model numbers must agree
    return sum(t in have for t in want) / len(want) >= 0.6


def sitemap_urls(index_url, depth=0):
    """All product URLs listed in a sitemap (index), cached per run."""
    if index_url in _maps:
        return _maps[index_url]
    out = []
    try:
        if allowed(index_url):
            body, _ = get(index_url, "application/xml,text/xml")
            locs = re.findall(r"<loc>\s*(.*?)\s*</loc>", body)
            if "<sitemapindex" in body and depth < 2:
                for loc in locs:
                    if re.search(r"product", loc, re.I) or not any(re.search(r"product", l, re.I) for l in locs):
                        out += sitemap_urls(html.unescape(loc), depth + 1)
            else:
                out = [html.unescape(l) for l in locs]
    except Exception as e:
        print("sitemap error", index_url, e)
    _maps[index_url] = out
    if depth == 0:
        print("sitemap", index_url, len(out), "urls")
    return out


def slug_text(url):
    path = urllib.parse.urlsplit(url).path
    return re.sub(r"[-_/]+", " ", urllib.parse.unquote(path))


def discover_sitemap(row):
    urls = sitemap_urls(SITEMAPS[row["retailer"]])
    want = tokens(row["product"])
    best, best_score = None, 0
    for u in urls:
        st = slug_text(u)
        if not same_product(row["product"], st):
            continue
        have = set(tokens(st))
        score = sum(t in have for t in want) / len(want) - 0.002 * len(have)  # prefer tighter slugs
        if score > best_score:
            best, best_score = u, score
    if not best:
        discover.seen = ["(no sitemap match in %d urls)" % len(urls)]
    return best


def discover(row):
    if row["retailer"] in SITEMAPS:
        return discover_sitemap(row)
    base = SHOPIFY.get(row["retailer"])
    if not base:
        return None
    q = urllib.parse.quote(row["product"])
    url = f"{base}/search/suggest.json?q={q}&resources[type]=product&resources[limit]=5"
    if not allowed(url):
        discover.seen = ["(search disallowed by robots.txt)"]
        return None
    body, _ = get(url, "application/json")
    prods = (((json.loads(body).get("resources") or {}).get("results") or {}).get("products")) or []
    for p in prods:
        if same_product(row["product"], p.get("title")):
            return urllib.parse.urljoin(base, p["url"].split("?")[0])
    discover.seen = [p.get("title") for p in prods][:3] or ["(no results) " + body[:80]]
    return None


# ---------- main ----------

def probe(urls):
    r = None
    """Test extraction on sample URLs: python3 scripts/track_prices.py --probe URL..."""
    for u in urls:
        try:
            ok = allowed(u)
            r = price_of(u) if ok else None
            print(("OK  " if r else "FAIL"), u, "robots=" + str(ok), json.dumps(r) if r else "")
        except Exception as e:
            print("ERR ", u, str(e)[:150])
        if "--debug" in sys.argv and not r:
            try:
                page, final = get(u)
                print("  DBG len", len(page), "final", final, "ldjson", page.count("application/ld+json"))
                for m in list(re.finditer(r'(?i)(price|amount)["\']?\s*[:=]\s*["\']?\$?[\d.,]{2,}', page))[:6]:
                    print("  DBG", page[max(0, m.start()-60):m.end()+20].replace("\n", " "))
                for m in list(re.finditer(r'application/ld\+json[^>]*>', page))[:3]:
                    print("  DBG LD", page[m.end():m.end()+220].replace("\n", " "))
                if "shopify" in page.lower():
                    print("  DBG shopify mentioned", page.lower().count("shopify"))
            except Exception as e:
                print("  DBG err", e)


def main():
    if "--raw" in sys.argv:  # debug: print the start of any URL's response
        for u in [a for a in sys.argv if a.startswith("http")]:
            try:
                ua = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)" if "--googlebot" in sys.argv else UA
                req = urllib.request.Request(u, headers={"User-Agent": ua})
                with urllib.request.urlopen(req, timeout=30) as r:
                    body = r.read().decode("utf-8", "ignore")
                    print("RAW", u, "->", r.geturl(), r.status, len(body))
                    for k, v in r.headers.items():
                        print("  HDR", k, ":", v)
                print(body[:600])
            except Exception as e:
                print("RAW ERR", u, e)
        return
    if "--probe" in sys.argv:
        return probe([a for a in sys.argv[sys.argv.index("--probe") + 1:] if a.startswith("http")])
    rows = load(DEALS, {}).get("rows", [])
    track = load(TRACK, {})
    hist = load(HIST, {})
    status = load(STATUS, {})
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M")
    fetched = found = priced = 0

    for row in rows:
        rid = row["id"]
        if row["retailer"] in SKIP or fetched >= MAX_FETCH:
            continue
        entry = track.get(rid)
        if isinstance(entry, str):
            entry = {"url": entry}
        if not entry or not entry.get("url"):
            if (entry or {}).get("rejected") or (entry or {}).get("tried") == "manual":
                continue  # a person rejected the match: never rediscover automatically
            if (entry or {}).get("tried") == ts[:10]:
                continue  # one discovery attempt per day
            try:
                url = discover(row)
                fetched += 1
            except Exception as e:
                url = None
                status[rid] = {"ts": ts, "ok": False, "error": f"discover: {e}"[:200]}
            entry = {"url": url, "auto": True} if url else {"tried": ts[:10], "seen": getattr(discover, "seen", None)}
            discover.seen = None
            track[rid] = entry
            if not url:
                continue
            found += 1
        url = entry["url"]
        if not allowed(url):
            status[rid] = {"ts": ts, "ok": False, "error": "blocked by robots.txt", "url": url}
            continue
        try:
            r = price_of(url)
            fetched += 1
        except Exception as e:
            status[rid] = {"ts": ts, "ok": False, "error": str(e)[:200], "url": url}
            continue
        if not r:
            status[rid] = {"ts": ts, "ok": False, "error": "no price on page", "url": url}
            continue
        if entry.get("auto") and not entry.get("checked"):
            lo, hi = 0.6 * float(row.get("now") or 0), 1.3 * float(row.get("was") or row.get("now") or 0)
            if lo and not (lo <= r["price"] <= hi):
                track[rid] = {"tried": ts[:10], "rejected": url, "seen": [f"price {r['price']} outside {lo:.0f}-{hi:.0f}"]}
                status[rid] = {"ts": ts, "ok": False, "error": "auto match rejected on price", "url": url}
                continue
            entry["checked"] = ts[:10]
        priced += 1
        series = hist.setdefault(rid, [])
        if not series or series[-1][1] != r["price"] or series[-1][0][:10] != ts[:10]:
            series.append([ts, r["price"]])
        status[rid] = {"ts": ts, "ok": True, "price": r["price"], "available": r["available"],
                       "title": r["title"], "method": r["method"], "url": url}

    TRACK.write_text(json.dumps(track, indent=1, sort_keys=True))
    HIST.write_text(json.dumps(hist, separators=(",", ":"), sort_keys=True))
    STATUS.write_text(json.dumps(status, indent=1, sort_keys=True))
    print(f"requests={fetched} new_urls={found} priced={priced} tracked_urls="
          f"{sum(1 for v in track.values() if isinstance(v, dict) and v.get('url') or isinstance(v, str))}")


if __name__ == "__main__":
    sys.exit(main())
