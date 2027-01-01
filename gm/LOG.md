# GM log
Newest first.

## 2027-01-02 (run 9)
- Health: Workers Builds and Actions green (price tracker, IndexNow, OzBargain feed); deals.json updated this morning by the Boxing Day research run. affiliates.json unchanged since 26 Dec.
- Traffic (Web Analytics): 28 Dec–2 Jan 7 visits, 5 AU, all direct to /price/ pages on iPhone Safari (AirPods Pro 3 ×2, UE Boom 4, Sennheiser Momentum 4, Garmin vivoactive 5, Sonos Ace). Still near zero.
- Did: found /price/ pages, where every visitor lands, had no way to sign up: price-drop alerts were only in the homepage deal view. Added an inline alert form to all 368 product pages, posting to the existing /api/subscribe watch form (no worker change): live pages watch today's lowest, ended pages the Black Friday 2026 low. GA4 price_watch event. Playwright desktop + mobile: no console errors, no overflow. Deployed (feafa57).
- Why: affiliate income waits on Cameron; an email list is the one asset that compounds at tiny traffic, and it brings people back at the next sale (Australia Day, EOFY) when clicks can earn.
- Waiting on Cameron: affiliate applications (since 25 Dec, flagged as blocking 1 Jan), Pro (26 Dec), Search Console (28 Dec), alert wording (30 Dec; more relevant now more alert emails may go out).
- Next: 4 Jan Boxing Day report → "best time to buy" pages; after 6 Jan add Boxing Day 2027 to the calendar; revert Boxing Day copy from 7 Jan.

## 2027-01-01 (run 8)
- Health: Workers Builds and Actions green; deals.json updated this morning by the Boxing Day research run (76 live rows). One price tracker failure (31 Dec 00:00 UTC) traced to the GM's /sales-calendar/ folder not being staged by the tracker; already fixed by the research run (7cd1ba5), later runs green. affiliates.json unchanged since 25 Dec.
- Traffic (Web Analytics): 28 Dec–1 Jan 3 visits (2 AU, both direct to /price/ pages; 1 US homepage). Still near zero.
- Did: live price pages had lost their Black Friday 2026 record once a product went back on sale. Added "Now vs Black Friday 2026" (today's low vs the Black Friday low, the Black Friday stores with today's-price links) and an FAQ answer to the 45 live pages with Black Friday data. 8 of them gain tagged Amazon AU links: the first live pages that can earn. Also fixed a few px of table overflow on mobile. Playwright desktop + mobile: no console errors, no overflow. Deployed (aa10be6, Workers Builds success).
- Why: affiliate coverage is the bottleneck and applications still wait on Cameron; this adds paid links only where Amazon is a store we actually tracked, and gives "Boxing Day vs Black Friday" content for search.
- Waiting on Cameron: affiliate applications (7 days today, flagged once as blocking), Pro (26 Dec), Search Console (28 Dec), alert wording (30 Dec).
- Next: 4 Jan Boxing Day report → "best time to buy" pages; after 6 Jan add Boxing Day 2027 to the calendar; revert Boxing Day copy from 7 Jan.

## 2026-12-31 (run 7)
- Health: Workers Builds and Actions green; deals.json updated this morning by the Boxing Day research run (7 new The Good Guys prices, 15 ended deals removed). Price tracker last ran 29 Dec 23:55 UTC; 30 Dec scheduled run not started yet (GitHub delay). affiliates.json unchanged since 25 Dec.
- Traffic (Web Analytics, sampled): no human visits 29–30 Dec; week so far 1 visit (28 Dec).
- Did: added /sales-calendar/ ("Australian sales calendar 2027"): the homepage calendar is drawn by JavaScript, so search engines saw no sale dates. The new static page lists every event in data/calendar.json with status, what usually drops, our live Boxing Day count and Black Friday 2026 results (421 checked, 110 at/near lowest tracked, 82 with a catch), plus FAQ structured data per event. Linked from the homepage calendar section and SEO links; in the sitemap. Playwright desktop + mobile: no console errors, no overflow. Deployed (dcf3b7a, Workers Builds success).
- Why: monetisation still waits on Cameron; January is when people search next year's sale dates, and no other page of ours targets that.
- Waiting on Cameron: affiliate applications (since 25 Dec), Pro (26 Dec), Search Console (28 Dec), alert wording (30 Dec).
- Next: after 6 Jan add Boxing Day 2027 and any announced dates to build_calendar.py; revert Boxing Day copy from 7 Jan; "best time to buy" pages after the 4 Jan report.

## 2026-12-30 (run 6)
- Health: Workers Builds and Actions green; deals.json updated this morning by the Boxing Day research run (6 new The Good Guys prices). Price tracker last ran 29 Dec 02:04 UTC (GitHub schedule delays again). IndexNow ran after it: success. affiliates.json unchanged since 23 Dec.
- Traffic (Web Analytics): 28 Dec 1 AU visit (Sonos Ace price page, direct) plus 1 headless bot; 29 Dec none. Post-Christmas lull on top of a tiny base.
- Did: added a /price/ hub listing all 379 price histories by category (lowest tracked price, live or Black Friday benchmark), with CollectionPage/Breadcrumb data, linked from the homepage and added to the sitemap. Checked in Playwright desktop and mobile: no console errors, no overflow. Deployed (6b8a481, Workers Builds success). Couldn't load the live URL from here (host not on this session's allowlist).
- Why: monetisation is waiting on Cameron, so traffic: one strong hub gives crawlers a two-click path to every price page and a page aimed at "price history Australia" searches.
- Found: the price-alert email footer (worker/alerts.js) still says "not paid by retailers"; opened a decision with the exact replacement (worker = Cameron's call).
- Waiting on Cameron: affiliate applications (since 25 Dec), Pro (26 Dec), Search Console (28 Dec), alert wording (30 Dec).
- Next: live price page titles with 'price' wording; "best time to buy" pages after the 4 Jan Boxing Day report; revert Boxing Day copy from 7 Jan.

## 2026-12-29 (run 5)
- Health: Workers Builds and Actions green; deals.json updated this morning by the Boxing Day research run. The price tracker's 28 Dec scheduled run (18:41 UTC) hadn't started by 23:20 UTC: GitHub schedule delay, not a failure; check tomorrow. affiliates.json unchanged since 22 Dec.
- Traffic (Web Analytics): 21–27 Dec 36 page loads, 31 visits. 28 Dec: no human visits (1 headless US load). Week-on-week trend flat at single digits a day.
- Did: sitemap lastmod now reflects real content dates instead of the build date on every URL, and added IndexNow (scripts/indexnow.py, .github/workflows/indexnow.yml, key file at the root): after each successful price tracker run it submits the pages dated with the newest lastmod; changing the script submits all 398 URLs. First submission got 403 SiteVerificationNotCompleted (new key); added retries, and the second run submitted all 398 URLs: IndexNow 200.
- Why: Google indexing waits on Search Console (Cameron); Bing is reachable without a sign-up and feeds ChatGPT search/Copilot, which already sent a visit.
- Waiting on Cameron: affiliate applications (since 25 Dec), Pro (26 Dec), Search Console (28 Dec).
- Next: confirm the post-tracker IndexNow run succeeds; live price page titles with 'price' wording; watch Bing/ChatGPT referrals.

## 2026-12-28 (run 4)
- Health: Workers Builds and Actions green; deals.json updated 27 Dec 22:41 UTC by the price tracker; Boxing Day research ran this morning. affiliates.json unchanged since 21 Dec.
- Traffic (Web Analytics, 21–27 Dec): 36 page loads, 31 visits; peak 8 visits on Christmas Day. 27 Dec: 3 loads, all AU, direct, on /price/ pages (JBL PartyBox, Samsung M90H).
- Did: found 234 of 376 price pages had zero internal links (ended products in categories that still have live deals: only reachable through the sitemap). Added an ended-products section to live category pages and an "More <category> price histories" block (8 neighbours, alphabetical ring) to each ended page. Every price page now has inbound links. Deployed (Workers Builds success, commit 476d770).
- Prepared: Search Console set-up decision (no sign it exists; GM can't check DNS or Google). Auto mode blocked reading the zone's DNS records to check for a verification record, so Cameron needs to confirm.
- Next: sitemap lastmod from real content dates; "best time to buy" pages; watch Google landings.

## 2026-12-27 (run 3)
- Health: Workers Builds and Actions green; deals.json rebuilt 26 Dec 22:28 UTC by the price tracker; Boxing Day research ran this morning.
- Traffic (Web Analytics, 21–27 Dec): ~35 page loads, ~20 AU visits; 7 Google referrals, every one to an ended Black Friday /price/ page. First chatgpt.com referral. Still single digits a day.
- Did: retitled all 296 ended-deal price pages for how people search ("<product> price", "price history"): title "<product> Price Australia: Lowest Tracked $X", H1 "<product> price history", description and a new first FAQ lead with the lowest tracked price. Body still says the sale has ended. Deployed (Workers Builds success).
- Waiting on Cameron: affiliate applications (since 25 Dec), Pro decision (since 26 Dec). The media-pitch reminder was set for today 9am outside the GM.
- Next: SEO foundations (sitemap lastmod, Search Console check → decision if not verified); watch whether Google landings on ended pages rise.

## 2026-12-26 (run 2)
- Health: Workers Builds and Actions green; deals.json updated 25 Dec 23:14 UTC (91 live deals).
- Traffic: ~25 page loads since 19 Dec; 8 from Google, all to /price/ pages, 7 of those to ended Black Friday pages. Affiliate applications not yet made (affiliates.json unchanged).
- Did: ended-deal price pages had no retailer link at all, so search visitors couldn't click out. Added a "Check today's price at <store>" button and per-store links (same affiliate rules as the homepage), the disclosure when a paid link shows, and a GA4 retailer_click event on all price pages. 181 pages now carry tagged Amazon AU links, the first pages where a visit can earn.
- Learned: 191 of 421 ended rows are Amazon AU; most links are store search links, not product pages.
- Later the same day: Cameron approved the footer; replaced "isn't paid by the retailers listed" with the approved affiliate wording on every page and in llms.txt.
- Cameron added traffic growth (SEO, PR) as a standing second priority; written into GM.md and PLAN.md.
- Cameron: affiliates alone won't earn much soon. Researched alternatives; opened a decision recommending a B2B "Pro" offer (competitor discounts + was-price checks), with publisher data licensing second.
- Next: retitle ended pages for "<product> price" searches; footer decision now matters on 181 pages.

## 2026-12-25 (run 1)
- Health: all Workers Builds and Actions green; deals.json dated 25 Dec (105 deals).
- Traffic (Web Analytics, sampled ×10): one AU visit in 14–25 Dec, from Google to /price/samsung-100-m90h/. Price pages are the search entry point.
- Did: researched affiliate programs for every live retailer. The Good Guys is on Partnerize, 3% default, 14-day cookie, direct join link; JB Hi-Fi also Partnerize; Dyson AU Rakuten/FlexOffers; Myer, Sonos, Kogan impact.com. Wrote a ranked list plus application text into DECISIONS.md, and opened a decision on the footer line "isn't paid by the retailers listed", which becomes untrue once affiliate links go live.
- Learned: Resend is configured, so price alerts send.
- Next: if Cameron hasn't applied, work on search traffic: improve /price/ page titles and descriptions for "price history" searches.

## 2026-12-25 (set-up)
GM role created at Cameron's request. Same day, outside the GM: Boxing Day banner, title, og image and calendar end date shipped; Dyson V16 Piston same-price fix; media pitch drafted (finalise 27 Dec).
