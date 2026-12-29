# Decisions for Cameron
Newest first. Status: OPEN, ANSWERED (with his answer, dated) or DROPPED.

## 2026-12-30 OPEN: Price-alert emails still say "not paid by retailers" (worker change, 1 line ×2)
The approved affiliate wording (26 Dec) went on every page and llms.txt, but the price-alert email footer is in the Worker (worker/alerts.js lines 32 and 40) and still says "It is independent and not paid by retailers." Amazon AU links are live on 181 pages, so this is no longer accurate. Worker changes need you, so the GM hasn't touched it.
Exact change (both lines): replace "It is independent and not paid by retailers." with "It is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict." Deploys with the normal push.
Recommendation: approve. Reply "approve alert wording".

## 2026-12-28 OPEN: Set up Google Search Console (about 10 minutes, your Google account)
Nothing in the repo shows Search Console was ever set up (no verification tag or file), and the GM can't log in to Google. Our only search data is the handful of Google referrals Cloudflare sees, so we can't tell which searches show us, which pages are indexed, or whether the 27–28 Dec SEO changes are working. Free; no change to the site needed.
Steps: 1) search.google.com/search-console → Add property → **Domain** → strikethrough.com.au. 2) Google detects Cloudflare: choose "Start verification" and approve the Cloudflare sign-in (it adds one TXT record; nothing else changes). 3) Sitemaps → submit https://strikethrough.com.au/sitemap.xml. 4) Optional, 2 more minutes: Bing Webmaster Tools → "Import from Google Search Console" (Bing feeds ChatGPT and Copilot search, and we already get chatgpt.com referrals). 5) Weekly, or when convenient: Performance → Export (last 28 days, Queries and Pages) and drop the file into gm/ or this chat, so the GM can judge changes by real search data.
Recommendation: do it this week. If it already exists, reply "GSC exists" and say how the GM can see it.

## 2026-12-26 OPEN: Beyond affiliates: make "Strikethrough Pro" (B2B) the main money bet
Cameron (26 Dec): affiliate income stays small until traffic is large; plan other monetisation, martech or otherwise.

Options, ranked by how soon they could earn with today's ~tiny traffic:
1. **Pro for retailers and brands (recommended).** Sell what our tracker already produces: daily competitor discount tracking plus a "was-price check" of the client's own sale tickets against their own price history. Why now: in May 2026 the Federal Court found Coles' "Down Down" was/now tickets misleading where the was-price ran under ~12 weeks (Clayton Utz summary); in June 2025 Michael Hill, MyHouse and Hairhouse each paid $19,800 over Black Friday "sitewide" claims (ACCC). Retailers now have a reason to check their own tickets. Competitor-price tools exist (Prisync starts at US$99, Capterra) but are general price monitors, not was-price checks. Doesn't need site traffic, only sales conversations. The homepage already has a Pro interest form (signups sit in the Worker's KV, readable via the export key).
   - Proposed offer for testing (GM's suggestion, not market data): a one-off "sale-season discount audit" for a retailer or brand, then a monthly plan.
   - Risk: we publish verdicts on the same retailers. Rule needed: paying clients get no say over verdicts or placement, and Pro is disclosed on the site.
2. **Data and content licensing to publishers.** News and deals sites run Boxing Day / Black Friday roundups that earn them affiliate revenue; a verified-discount feed or embeddable "real discount" widget helps them. Doubles as PR (credits link back). Needs Cameron to pitch.
3. **Consumer premium.** Paid watchlist/alerts or a browser extension that checks the real discount on retailer pages. Proven model overseas (Keepa), but needs audience first: later.
4. **Sponsorship / newsletter ads.** Needs an email list in the thousands: later. Grows alongside alerts.

Recommendation: pursue 1, with 2 as the PR-friendly second. If you agree, the GM will (a) build a sample discount audit from our own Black Friday 2026 data (anonymised or for one retailer, your call), (b) draft a clearer Pro page for your approval (pricing is yours to set), (c) build a target list of 20 mid-size AU retailers/brands with a short outreach email for you to send. Also: please read the Pro signups from the export (or tell the GM how) so we know if anyone has already asked.
Reply e.g. "go Pro", with any changes, and whether audits may name a retailer.

## 2026-12-26 ANSWERED: Traffic as part of the GM's job
Cameron (26 Dec): "We need to also think about gaining traffic. Obviously the main focus still with your role is monetisation but taking more steps (SEO, PR, etc) with benefit the overall gain." Written into GM.md under Priorities; backlog in PLAN.md has a traffic track.

## 2026-12-25 ANSWERED: Footer says "isn't paid by the retailers listed"
Cameron (26 Dec): "Approve footer". Shipped 26 Dec on price, category and report pages, the homepage (both spots) and llms.txt.

Every category, price and report page (build_pages.py lines ~180, 310, 372) says "Strikethrough is independent and isn't paid by the retailers listed." Once the first non-Amazon affiliate link goes live that sentence stops being true. The homepage already shows the disclosure line from affiliates.json automatically; these generated pages don't.
Recommendation: approve this replacement, which the GM will ship the same day an affiliate template appears in affiliates.json (or now, if you prefer):
"Strikethrough is independent. Some links are affiliate links, so we may earn a commission if you buy; commissions never change a verdict or a score."
Update 26 Dec: 181 ended-deal price pages now show tagged Amazon AU links with the Amazon disclosure, directly above this footer line, so the two now sit side by side. More urgent than before.
Reply "approve footer" (or give your wording).

## 2026-12-25 OPEN: Affiliate applications (ranked, ready to submit)
Only Amazon is set up, and no live deal is at Amazon, so the site earns nothing. Of 105 live deals: The Good Guys 43, JB Hi-Fi 37, Dyson AU 15, Sonos AU 5, Kogan 4, Myer 1. Researched 25 Dec. Recommendation: apply to 1 and 2 today (one Partnerize account covers both), then 3.

1. **The Good Guys: Partnerize.** 3% default commission, 14-day cookie. Excluded: Apple, PS5, Xbox, Asko, Miele, Loewe, gift cards, Gold Service Extras, Home Services, "Shipped by Supplier". 42 of our 43 live TGG deals are eligible; the average live TGG deal is ~$1,290, so roughly $39 a sale. Join: https://join.partnerize.com/thegoodguys/en (source: https://www.thegoodguys.com.au/affiliates).
2. **JB Hi-Fi: Partnerize** (program since Apr 2026, per affilitizer.com; rate and cookie not published). No public join link: after the Partnerize account from step 1 exists, search "JB Hi-Fi" in Partnerize's brand marketplace and apply.
3. **Dyson AU: Rakuten Advertising** (also listed on FlexOffers with a 10-day cookie; AU rate not published). Sign up as a Rakuten Advertising publisher and apply to Dyson Australia.
4. **impact.com (one account):** Myer (impact.com only), Sonos (moved to impact.com May 2025; AU coverage unconfirmed), Kogan (also on impact.com). Lower priority: 10 live deals between them.

When approved: copy the tracking link into that retailer's "template" in affiliates.json with {url} where the product link goes. For Partnerize it looks like https://prf.hn/click/camref:XXXX/destination:{url}. The site URL-encodes {url}, which Partnerize accepts.

**Application text (paste into the "about your site" / promotional-methods fields):**
> Strikethrough (https://strikethrough.com.au) is an Australian deal-checking site. For each sale price it tracks, it compares the retailer's was-price with what that product actually sold for at other Australian stores and over time, then gives a plain verdict (for example "Record low" or "Cheaper before"). It runs a daily price tracker over retailer product pages and keeps ~375 product price-history pages and category pages written for product searches. Visitors click through to the retailer from each checked deal. Promotional methods: content/editorial site with product price pages, a deal list, price-drop email alerts and a sale calendar. No paid search on brand terms, no coupon or cashback, no incentivised traffic. Operator: Cameron Gibbens.

Note: traffic is still very low (single-digit human visits a week in December), so a program may decline or ask to reapply later. If a form asks for monthly visitors, give the real figure rather than an estimate.

## 2026-12-25 ANSWERED: Traffic visibility
Cameron (25 Dec): "Use Cloudflare for this." Reconnected with full permissions the same day. Web Analytics was already on (since 27 Nov). Done.
